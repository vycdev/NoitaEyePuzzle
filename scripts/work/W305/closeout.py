"""Recount decisions, exact nulls and total CPU from W305's sealed receipts."""

from collections import Counter
import argparse
import time

from common import ALPHABET, DOMAINS, NAME_NONE, N, OUT, RESULTS, ROOT, dump, file, load, pin, unpack, utc
from interaction import ticket_path
from replay import decode_rows


PRIMARY = ("prepare", "seal", "audit", "reveal", "mask_seal", "mask_audit", "mask_reveal")
FRESH = tuple(f"{name}_{step}" for name, steps in (
    ("interaction", ("prepare", "seal", "audit", "reveal")),
    ("entropy", ("seal", "audit", "reveal")),
    ("dose", ("seal", "audit", "reveal"))) for step in steps)
ORDERS = tuple("orders_" + step for step in ("prepare", "seal", "audit", "reveal"))
NOVEL = tuple("novel_" + step for step in ("prepare", "seal", "audit", "reveal"))


def exact_tail(outcomes, observed):
    counters = [Counter(values) for values in outcomes]
    assert all(sum(counts.values()) == 120 for counts in counters)
    denominator = 120 ** len(counters)
    bits = denominator.bit_length()
    chunk = (bits + 7) // 8
    floors = [min(counts) for counts in counters]
    spans = [max(counts) - shift for counts, shift in zip(counters, floors)]
    sparse = Counter({0: 1})
    packed = 1
    for counts, shift, span in zip(counters, floors, spans):
        packed *= int.from_bytes(b"".join(counts.get(shift + i, 0).to_bytes(chunk, "little")
                                          for i in range(span + 1)), "little")
        stage = Counter()
        for a, first in sparse.items():
            for b, second in counts.items():
                stage[a + b - shift] += first * second
        sparse = stage
    offset = sum(floors)
    direct = sum(n for x, n in sparse.items() if x + offset >= observed)
    raw = packed.to_bytes(chunk * (1 + sum(spans)), "little")
    dense = [int.from_bytes(raw[i:i + chunk], "little") for i in range(0, len(raw), chunk)]
    assert dense == [sparse.get(i, 0) for i in range(len(dense))]
    assert sum(dense) == denominator and dense[0] and dense[-1]
    assert direct == sum(dense[max(0, observed - offset):])
    return dict(observed=observed, support=[offset, offset + sum(spans)],
                numerator=direct, denominator=denominator, exact_probability=direct / denominator)


def hidden_truth(input_packet, plaintexts):
    anonymous = {site for site in input_packet["sites"] if input_packet["mapping"][site] < 0}
    assert len(anonymous) == 5
    return [[ALPHABET.index(letter) for site, letter in zip(row, text) if site in anonymous]
            for row, text in zip(decode_rows(input_packet["vector"]), plaintexts)]


def accuracy(calls, truth):
    names = bytes.fromhex(calls)
    assert len(names) == len(truth)
    return dict(cells=len(truth), correct=sum(candidate == gold for candidate, gold in zip(names, truth)),
                called=sum(candidate != NAME_NONE for candidate in names))


def audit_counts(primary, interaction):
    per_ticket_cpu = {group: {} for group in ("primary", "interaction")}
    audited = Counter()
    rotations = {d: [] for d in DOMAINS}
    primary_arms = ("partial", "full", "exact_single", "exact_multi", "wrong_partial", "wrong_full",
                    "wrong_exact_single", "wrong_exact_multi", "reverse_single", "reverse_multi")

    for group, result in (("primary", primary), ("interaction", interaction)):
        for ticket in result["tickets"]:
            started = time.process_time()
            i = ticket["ticket"]
            assert ticket["status"] == "complete"
            if group == "primary":
                packet = load(file("input", i))["packets"]
                literal = load(file("answer", i))
                forecasts = unpack(file("forecasts", i, True))
            else:
                packet = unpack(ticket_path("input", i))
                literal = unpack(ticket_path("answer", i))
                forecasts = unpack(ticket_path("forecast", i))
            for domain in DOMAINS:
                decoded = hidden_truth(packet[domain], literal[domain]["text"])
                folded = forecasts[domain]["folds"] if group == "primary" else forecasts[domain]
                assert len(decoded) == len(folded) == 9
                if group == "primary":
                    recomputed = {arm: Counter() for arm in primary_arms}
                else:
                    recomputed = {arm: Counter() for arm in ("full", "add_full")}
                    permuted = [0] * 120
                for truth, forecast in zip(decoded, folded):
                    if group == "primary":
                        for arm in primary_arms:
                            mask, = forecast["arms"][arm]
                            if any(tag in arm for tag in ("exact", "reverse")) and not mask["starts"]:
                                continue
                            recomputed[arm].update(accuracy(mask["calls"], truth))
                    else:
                        full = forecast["models"]["epic"]["full"]
                        recomputed["full"].update(accuracy(full["calls"], truth))
                        recomputed["add_full"].update(accuracy(full["additive"]["calls"], truth))
                        for j, rotated in enumerate(full["rotations"]):
                            permuted[j] += accuracy(rotated["calls"], truth)["correct"]
                if group == "primary":
                    stored = ticket["grades"][domain]["arms"]
                else:
                    stored = ticket["grades"][domain]["models"]["epic"]
                    assert permuted == ticket["grades"][domain]["rotation"]
                    rotations[domain].append(permuted)
                    audited.update(rotation_forecasts=len(permuted) * sum(map(len, decoded)))
                for arm, observed in recomputed.items():
                    assert observed == {key: stored[arm][key] for key in ("cells", "correct", "called")}
                    audited.update(main_forecasts=observed["cells"])
            per_ticket_cpu[group][i] = time.process_time() - started
    return rotations, dict(audited), per_ticket_cpu


def audit_runtime(groups, extra):
    reports = {}
    manifest = {}
    for group, stages in groups.items():
        by_ticket = Counter()
        by_stage = {}
        for stage in stages:
            path = OUT / (stage + ".json")
            receipt = load(path)
            manifest[stage] = dict(digest=pin(path), tickets=receipt["tickets"])
            by_stage[stage] = receipt["wall"]
            for row in receipt["tickets"]:
                assert row["status"] == "complete"
                by_ticket[row["ticket"]] += row["cpu"]
        by_ticket.update(extra.get(group, {}))
        assert set(by_ticket) == set(range(1, N + 1))
        assert max(by_ticket.values()) < 60.0
        reports[group] = dict(max_ticket_seconds=max(by_ticket.values()), ticket_seconds=by_ticket,
                              wall_seconds=by_stage)
    return reports, manifest


def run():
    begun = time.monotonic()
    primary, interaction = (load(RESULTS / f"{name}.json") for name in ("primary", "interaction"))
    rotations, counts, used = audit_counts(primary, interaction)
    tails = {domain: exact_tail(rotations[domain], interaction["totals"][domain]["counts"]["epic"]["full"]["correct"])
             for domain in DOMAINS}
    times, seals = audit_runtime({"primary": PRIMARY, "interaction": FRESH, "orders": ORDERS, "novel": NOVEL}, used)
    paths = [RESULTS / f"{name}.json" for name in ("primary", "masks", "interaction", "entropy", "dose", "orders", "novel")]
    assert all(p.stat().st_size < 1024 ** 2 for p in paths)
    scripts = ["common", "benchmark", "replay", "masks", "interaction", "entropy", "dose", "orders", "novel", "closeout"]
    dump(RESULTS / "closeout.json", dict(
        finished_utc=utc(), wall_seconds=time.monotonic() - begun,
        tails=tails, independent_counts=counts, runtime=times, seals=seals,
        scripts=[pin(ROOT / f"scripts/work/W305/{name}.py") for name in scripts],
        results=[pin(p) for p in paths],
    ))
    print(tails, counts, {k: v["max_ticket_seconds"] for k, v in times.items()}, flush=True)


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    run()
