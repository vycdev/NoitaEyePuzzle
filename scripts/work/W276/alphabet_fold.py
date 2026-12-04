"""Certify same-ciphertext folds in a relaxed Finnish alphabet model."""

import time
from collections import Counter, defaultdict
from pathlib import Path

from model import BOOK, BULK, LABELS, LENGTHS, RESULTS, WIDTH, Capped
from model import chart_rows, copy_sources, draw_cycle, draw_windows, schedules, source_runes, true_period
from histogram import erase_clock
from panel import encode, sha256
from score import additive_certificate
from transfer_run import NULL_GROUPS, dump, save

NAMESPACE = "W276|alphabet|hold"
LAYOUTS = 128
INCREMENTS = (1, 2, 4, 8)


def constraints(packet, period, cuts, letters=range(28), labels=83):
    masks = [sum(1 << ((label - letter) % labels) for letter in letters) for label in range(labels)]
    domains = [(1 << labels) - 1] * period
    forbidden = [set() for _ in range(period)]
    for body, sequence in enumerate(packet):
        for t, label in enumerate(sequence):
            domains[t % period] &= masks[label]
            if t + 1 < len(sequence) and t + 1 not in cuts[body]:
                forbidden[t % period].add((sequence[t + 1] - label) % labels)
    choices = [[shift for shift in range(labels) if bits >> shift & 1] for bits in domains]
    return choices, forbidden


def folded_key(packet, period, cuts, letters=range(28), labels=83):
    domains, forbidden = constraints(packet, period, cuts, letters, labels)
    if not all(domains):
        return None
    for first in domains[0]:
        paths = {first: [first]}
        for r in range(1, period):
            next_paths = {}
            for shift in domains[r]:
                for previous, key in paths.items():
                    if (shift - previous) % labels not in forbidden[r - 1]:
                        next_paths[shift] = [*key, shift]
                        break
            paths = next_paths
            if not paths:
                break
        for last, key in paths.items():
            if (first - last) % labels not in forbidden[-1]:
                return key
    return None


def make_case(runes, index):
    shifts, phases, delta = schedules(NAMESPACE, index, doses=(0, 4, 8))
    base = shifts["dose0"][:17]
    for increment in INCREMENTS:
        for dose in (4, 8):
            active = set(phases[:dose])
            shifts[f"inc{increment}_{dose}"] = base + [(s + increment * (r in active)) % LABELS for r, s in enumerate(base)]
    charts = {kind: chart_rows(rows) for kind, rows in shifts.items()}
    pool = range(17, 34) if index % 24 < 12 else range(34, 51)
    sources, windows = draw_windows(runes, NAMESPACE, index, charts, pool, "last_third")
    clean = {kind: [encode(source, chart) for source in sources] for kind, chart in charts.items()}
    try:
        erased = erase_clock({"clean": clean["dose0"], "index": index, "period": 17, "copies": []}, NAMESPACE)
    except RuntimeError as error:
        raise Capped(str(error)) from error
    clean["histogram"] = erased["clean"]
    copied, order, start, attempt = draw_cycle(NAMESPACE, index, clean, charts)
    copied_sources = copy_sources(sources, order, start)
    return {
        "index": index, "windows": windows, "source_portion": "last_third",
        "shifts": shifts, "phase_order": phases, "delta": delta,
        "fundamentals": {kind: true_period(rows) for kind, rows in shifts.items()},
        "histogram_attempts": erased["attempts"], "order": order, "start": start, "layout_attempts": attempt,
        "packets": {kind: {"independent": packet, "cycle": copied[kind]} for kind, packet in clean.items()},
    }, {"independent": sources, "cycle": copied_sources}


def decode_and_verify(packet, key, cuts):
    text = [[(label - key[t % len(key)]) % 83 for t, label in enumerate(body)] for body in packet]
    assert all(0 <= letter < 28 for body in text for letter in body)
    assert all(a != b or t + 1 in cuts[body] for body, sequence in enumerate(text)
               for t, (a, b) in enumerate(zip(sequence, sequence[1:])))
    assert [[(letter + key[t % len(key)]) % 83 for t, letter in enumerate(body)] for body in text] == list(map(list, packet))
    return text


def main():
    begun = time.perf_counter()
    here = Path(__file__).resolve().parent
    inputs = {path.name: sha256(path) for path in (
        BOOK, BULK / "alphabet_fold_protocol.md", *(here / name for name in ("alphabet_fold.py", "model.py", "score.py"))
    )}
    runes = source_runes()
    counts = defaultdict(Counter)
    caps = []
    bulk = BULK / "alphabet_fold_hold.jsonl"
    rows_path = BULK / "alphabet_fold_cases.jsonl"
    with bulk.open("x", encoding="utf-8") as plants, rows_path.open("x", encoding="utf-8") as rows:
        for index in range(LAYOUTS):
            try:
                case, sources = make_case(runes, index)
            except Capped as limit:
                caps.append({"index": index, "reason": str(limit)})
                continue
            dump(plants, case)
            boundary = case["start"] + 34
            cuts_by_arm = {
                "independent": [set() for _ in LENGTHS],
                "cycle": [{boundary, boundary + WIDTH} if i in case["order"][1:] else set() for i in range(len(LENGTHS))],
            }
            for kind, arms in case["packets"].items():
                for arm, packet in arms.items():
                    cuts = cuts_by_arm[arm]
                    fold_key = folded_key(packet, 17, cuts)
                    double_key = folded_key(packet, 34, cuts)
                    c = counts[f"{kind}/{arm}"]
                    c["n"] += 1
                    c["feasible17"] += fold_key is not None
                    c["feasible34"] += double_key is not None
                    call = fold_key is None and double_key is not None
                    c["call_34_only"] += call
                    row = {"index": index, "kind": kind, "arm": arm, "key17": fold_key, "key34": double_key, "call": call}
                    for key in (fold_key, double_key):
                        if key is not None:
                            alternative = decode_and_verify(packet, key, cuts)
                            if arm == "cycle":
                                start = case["start"]
                                assert copy_sources(alternative, case["order"], start) == alternative
                    if kind in case["shifts"]:
                        assert double_key is not None
                        source = sources[arm]
                        certificate = additive_certificate(source, packet)
                        row["same_source_fold"] = certificate
                        c["same_source_infeasible"] += certificate["minimum_errors"] > 0
                        if fold_key is not None and certificate["minimum_errors"]:
                            alternative = decode_and_verify(packet, fold_key, cuts)
                            assert alternative != list(map(list, source))
                            c["different_source_aliases"] += 1
                    dump(rows, row)

    qualified = all(counts[group]["n"] == LAYOUTS and counts[group]["call_34_only"] <= 10 for group in NULL_GROUPS)
    qualified = qualified and all(counts[f"dose{dose}/{arm}"]["n"] == LAYOUTS
                                  and counts[f"dose{dose}/{arm}"]["call_34_only"] >= 96
                                  for dose in (4, 8) for arm in ("independent", "cycle"))
    save(RESULTS / "alphabet_fold_holdout.json", {
        "namespace": NAMESPACE, "caps": caps, "summary": counts, "qualification": qualified,
        "bulk_sha256": sha256(bulk), "cases_sha256": sha256(rows_path), "inputs_sha256": inputs,
        "seconds": time.perf_counter() - begun,
    })
    print(f"Alphabet-filter qualification {qualified}; caps {len(caps)}", flush=True)


if __name__ == "__main__":
    main()
