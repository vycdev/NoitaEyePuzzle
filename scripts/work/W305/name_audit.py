"""Reconcile per-name accuracy of the sealed five-name predictions."""

from collections import Counter
import time

from common import ALPHABET, DOMAINS, N, RESULTS, ROOT, dump, file, load, pin, unpack, utc
from novel import file as novel_file
from orders import file as order_file
from replay import decode_rows


def tally(calls, direct_truth, sites, literal_chart, exposed):
    by_name = {}
    literal = bytes.fromhex(calls)
    assert len(literal) == len(direct_truth) == len(sites)
    bins = {s: Counter(c for c, site in zip(literal, sites) if site == s) for s in set(sites)}
    for char, found in zip(direct_truth, literal):
        count = by_name.setdefault(char, Counter())
        count.update(cells=1, correct=found == ALPHABET.index(char), called=found < len(ALPHABET))
    grouped = {ALPHABET[literal_chart[s]]: Counter(cells=sum(row.values()), correct=row[literal_chart[s]],
                                                   called=sum(n for x, n in row.items() if x < len(ALPHABET)),
                                                   absent_cells=sum(row.values()) if s not in exposed else 0,
                                                   absent_correct=row[literal_chart[s]] if s not in exposed else 0)
               for s, row in bins.items()}
    for char, counts in grouped.items():
        assert by_name[char] == {k: counts[k] for k in ("cells", "correct", "called")}
    return grouped


def audit(packet, answer, folds, primary):
    rows = decode_rows(packet["vector"])
    hidden = set(packet["sites"]) - {i for i, v in enumerate(packet["mapping"]) if v >= 0}
    assert len(hidden) == 5
    output = {}
    for i, (row, body, fold) in enumerate(zip(rows, answer["text"], folds)):
        donor = rows[(i + 1) % 9][32:64]
        sites = [s for s in row if s in hidden]
        truth = [name for s, name in zip(row, body) if s in hidden]
        if primary:
            arms = {k: fold["arms"][k][0] for k in ("partial", "full", "exact_single", "exact_multi")}
        else:
            arms = {k: dict(v, starts=list(range(29))) for k, v in fold["orders"].items()}
        for name, result in arms.items():
            if name.startswith("exact") and not result["starts"]:
                continue
            exposed = {donor[p] for s in result["starts"] for p in range(s, s + 4)}
            by_name = tally(result["calls"], truth, sites, answer["ring"]["lambda_"], exposed)
            for letter, counts in by_name.items():
                output.setdefault(name, {}).setdefault(letter, Counter()).update(counts)
    return output


def metrics(data, left, right):
    low, high = (data[key] for key in (left, right))
    names = sorted(high)
    assert set(low) == set(high) and all(low[a]["cells"] == high[a]["cells"] for a in names)
    changes = {a: high[a]["correct"] - low[a]["correct"] for a in names}
    weights = {a: high[a]["cells"] for a in names}
    leave_one = {a: (sum(changes.values()) - changes[a]) / (sum(weights.values()) - weights[a])
                 for a in names}
    return dict(by_name={a: changes[a] / weights[a] for a in names}, leave_one=leave_one,
                macro=sum(changes[a] / weights[a] for a in names) / len(names),
                micro=sum(changes.values()) / sum(weights.values()))


def run():
    begun = time.monotonic()
    sources = {"primary": (file, DOMAINS), "orders": (order_file, DOMAINS), "novel": (novel_file, ("prose",))}
    reports = {}
    for label, (path, domains) in sources.items():
        groups = {d: {} for d in domains}
        for ticket in range(1, N + 1):
            if label == "primary":
                packet, answer = load(path("input", ticket))["packets"], load(path("answer", ticket))
                forecasts = {d: row["folds"] for d, row in unpack(path("forecasts", ticket, True)).items() if d in domains}
            elif label == "orders":
                packet, answer = unpack(path("input", ticket)), unpack(path("answer", ticket))
                forecasts = unpack(path("forecast", ticket))
            else:
                packet = {"prose": unpack(path("input", ticket))}
                single = unpack(path("answer", ticket))
                answer = dict(ring=single["ring"], prose=single)
                forecasts = {"prose": unpack(path("forecast", ticket))["folds"]}
            for d in domains:
                source = dict(answer[d], ring=answer["ring"])
                grades = audit(packet[d], source, forecasts[d], label == "primary")
                for arm, names in grades.items():
                    for name, counts in names.items():
                        groups[d].setdefault(arm, {}).setdefault(name, Counter()).update(counts)
        receipt = load(RESULTS / f"{label}.json")
        for d in domains:
            if label == "primary":
                existing = receipt["totals"][d]["arms"]
            elif label == "orders":
                existing = receipt["totals"][d]["arms"]
            else:
                existing = receipt["arms"]
            for arm, names in groups[d].items():
                for field in ("cells", "correct", "called"):
                    assert sum(row[field] for row in names.values()) == existing[arm][field]
        comparisons = (("partial", "full"), ("exact_single", "exact_multi")) if label == "primary" else (("1", "2"), ("1", "full"))
        reports[label] = dict(totals=groups, gains={d: {b + "_minus_" + a: metrics(rows, a, b)
                                                      for a, b in comparisons}
                                                   for d, rows in groups.items()})
    dump(RESULTS / "names.json", dict(
        results=reports, utc=utc(), wall_seconds=time.monotonic() - begun,
        source=[pin(RESULTS / (name + ".json")) for name in sources],
        script=pin(ROOT / "scripts/work/W305/name_audit.py"),
    ))
    print({k: v["gains"]["prose"] for k, v in reports.items()}, flush=True)


if __name__ == "__main__":
    run()
