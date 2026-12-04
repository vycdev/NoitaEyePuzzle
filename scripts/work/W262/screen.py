"""W262 qualification and the fixed atlas/199-packet screen."""

import argparse
import hashlib
import json
import random
import re
import sys
from collections import Counter
from itertools import combinations, product
from pathlib import Path
from time import perf_counter, process_time

from replay import pairwise_periods, verify
from solver import CpuLimit, check_limit, solve

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from tier1_numeric_isomorphs import pattern_and_order
from work.W007.delayed_parity import CSV_ORDER, INPUT, ORDER, no_doubles, read_eye_bodies

ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
MESSAGES = ROOT / "data/derived/messages.json"
OUT = ROOT / "results/work/W262"
COUNT = 199
SEED = 202612040262
ATLAS_ROW = re.compile(
    r"^\| (P\d\d) \| (\w+) \[(\d+),(\d+)\) / (\w+) \[(\d+),(\d+)\) \|",
    re.M,
)


def signature(word):
    return pattern_and_order(word)[0]


def periods_of(word):
    return tuple(p for p in range(1, len(word)) if signature(word[:-p]) == signature(word[p:]))


def equal_positions(word):
    return {pair for pair in combinations(range(len(word)), 2) if word[pair[0]] == word[pair[1]]}


def load_atlas():
    csv_bodies = dict(zip(ORDER, read_eye_bodies()))
    messages = json.loads(MESSAGES.read_text(encoding="utf-8"))["messages"]
    # Reuse the CSV adapter for slicing, and independently compare every raw
    # index (including zero) to the JSON's numerical values.
    from csv import DictReader

    raw = {name: [] for name in CSV_ORDER}
    with INPUT.open(encoding="utf-8", newline="") as handle:
        for record in DictReader(handle):
            raw[record["message"]].append((int(record["index"]), int(record["value"])))
    for short, raw_name in zip(ORDER, CSV_ORDER):
        assert raw[raw_name] == list(enumerate(messages[raw_name]["values"]))
        assert tuple(messages[raw_name]["values"][1:]) == csv_bodies[short]

    entries = {}
    rows = ATLAS_ROW.findall(ATLAS.read_text(encoding="utf-8"))
    assert [row[0] for row in rows] == [f"P{i:02}" for i in range(1, 19)]
    for pid, left, a, b, right, c, d in rows:
        a, b, c, d = map(int, (a, b, c, d))
        left_word = csv_bodies[left][a:b]
        right_word = csv_bodies[right][c:d]
        assert len(left_word) == b - a == d - c == len(right_word)
        assert equal_positions(left_word) == equal_positions(right_word)
        key = signature(left_word)
        assert key == signature(right_word) and no_doubles(key)
        entry = entries.setdefault(key, {"id": pid, "signature": key, "legs": []})
        entry["legs"].extend([
            {"passage": pid, "body": left, "start": a, "end": b},
            {"passage": pid, "body": right, "start": c, "end": d},
        ])
    assert sum(len(entry["legs"]) for entry in entries.values()) == 36
    return list(entries.values()), csv_bodies


def canonical_words(length, alphabet, word=(0,), used=1):
    if len(word) == length:
        yield word
        return
    for label in range(min(used + 1, alphabet)):
        yield from canonical_words(length, alphabet, word + (label,), max(used, label + 1))


def checked_result(word, deadline, probes=32):
    check_limit(deadline)
    periods = periods_of(word)
    assert periods == pairwise_periods(word)
    result = solve(len(word), periods, deadline, probes=probes)
    result["proof_leaves"] = verify(len(word), periods, result, deadline)
    check_limit(deadline)
    return {"periods": periods, **result}


def qualify():
    start = process_time()
    deadline = start + 90
    totals = Counter()
    summaries = []
    nonbinary_fixtures = []
    for length in range(1, 13):
        oracle = {
            pairwise_periods((0,) + tail)
            for tail in product((0, 1), repeat=length - 1)
        }
        seen_ternary = {}
        ternary_count = 0
        if length <= 8:
            for word in canonical_words(length, 3):
                periods = pairwise_periods(word)
                assert periods == periods_of(word)
                seen_ternary.setdefault(periods, word)
                ternary_count += 1
        menu = set(oracle) | set(seen_ternary)
        if 2 <= length <= 9:
            menu.update(tuple(i for i, flag in enumerate(flags, 1) if flag) + (length - 1,)
                        for flags in product((0, 1), repeat=length - 2))
        summary = Counter(binary_words=1 << (length - 1), ternary_words=ternary_count,
                          binary_sets=len(oracle), ternary_sets=len(seen_ternary), tested_sets=len(menu))
        for periods in sorted(menu):
            for probes in (32, 0):
                result = solve(length, periods, deadline, probes=probes)
                assert (result["status"] == "SAT") == (periods in oracle), (length, periods, result)
                verify(length, periods, result, deadline)
                summary["checked_certificates"] += 1
                if probes == 0:
                    summary["split_path_witnesses"] += result["status"] == "SAT" and result["nodes"] > 1
                    summary["branch_proofs"] += result["status"] == "UNSAT" and result["nodes"] > 1
                    if periods in seen_ternary and periods not in oracle:
                        summary["nonbinary_ternary_sets"] += 1
                        nonbinary_fixtures.append({"word": seen_ternary[periods], "periods": periods,
                                                   "proof": result["proof"]})
        summaries.append({"length": length, **summary})
        totals.update(summary)

    # Rejection checks for tampered certificate types, rows, leaves and bit words.
    fixture = nonbinary_fixtures[0]
    bad_certificates = [
        (len(fixture["word"]), fixture["periods"], {"status": "UNSAT", "proof": fixture["periods"][-1]}),
        (len(fixture["word"]), fixture["periods"], {"status": "UNSAT", "proof": [1, fixture["proof"]]}),
        (4, (3,), {"status": "UNSAT", "proof": 1}),
        (4, (1, 2, 3), {"status": "SAT", "bits": "0001"}),
    ]
    for length, periods, result in bad_certificates:
        try:
            verify(length, periods, result, deadline)
        except (AssertionError, ValueError):
            continue
        raise AssertionError(("forged certificate accepted", result))
    return {"rows": summaries, "totals": totals, "nonbinary_fixtures": nonbinary_fixtures,
            "rejected_mutations": len(bad_certificates), "cpu_seconds": process_time() - start}


def shuffle_word(word, rng, deadline):
    draws = 0
    while True:
        check_limit(deadline)
        order = list(range(len(word)))
        rng.shuffle(order)
        draws += 1
        candidate = tuple(word[i] for i in order)
        if no_doubles(candidate):
            assert Counter(candidate) == Counter(word)
            return candidate, order, draws


def screen(entries):
    start = perf_counter()
    targets = []
    for entry in entries:
        cpu = process_time()
        try:
            result = checked_result(entry["signature"], cpu + 90)
        except CpuLimit:
            result = {"status": "UNKNOWN"}
        targets.append({**entry, **result, "cpu_seconds": process_time() - cpu})

    rng = random.Random(SEED)
    controls = []
    for number in range(1, COUNT + 1):
        cpu = process_time()
        deadline = cpu + 2
        slots = []
        for entry in entries:
            try:
                shuffled, order, draws = shuffle_word(entry["signature"], rng, deadline)
                result = checked_result(shuffled, deadline)
                slots.append({"id": entry["id"], "order": order, "draws": draws, **result})
            except CpuLimit:
                slots.append({"id": entry["id"], "status": "UNKNOWN"})
        controls.append({"packet": number, "slots": slots, "cpu_seconds": process_time() - cpu})

    eye_score = score(targets)
    scores = [score(packet["slots"]) for packet in controls]
    complete = not any(high != low for low, high in [eye_score, *scores])
    tail = (1 + sum(low >= eye_score[0] for low, _ in scores), COUNT + 1) if complete else None
    return {"targets": targets, "controls": controls, "eye_score_range": eye_score,
            "control_score_ranges": scores, "upper_tail_fraction": tail,
            "wall_seconds": perf_counter() - start}


def score(slots):
    statuses = Counter(row["status"] for row in slots)
    return statuses["UNSAT"], statuses["UNSAT"] + statuses["UNKNOWN"]


def write_report(name, report, compact=False):
    data = json.dumps(report, separators=(",", ":")) if compact else json.dumps(report, indent=2)
    assert len(data.encode("utf-8")) + 1 < 1024 * 1024
    (OUT / name).write_text(data + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("qualify", "screen"))
    args = parser.parse_args()
    if args.stage == "qualify":
        report = qualify()
        write_report("qualification.json", report)
        print(report["totals"], "CPU seconds", report["cpu_seconds"])
        return

    qualification = OUT / "qualification.json"
    assert qualification.exists()
    entries, _ = load_atlas()
    report = screen(entries)
    report["input_sha256"] = {
        str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in (ATLAS, INPUT, MESSAGES)
    }
    write_report("screen.json", report, compact=True)
    print("Eye menu:", len(entries), "signatures,", sum(len(row["signature"]) - 1 for row in entries),
          "shifts. Eye score:", report["eye_score_range"])
    print("Control ranks:", Counter(report["control_score_ranges"]),
          "tail:", report["upper_tail_fraction"], "wall seconds:", report["wall_seconds"])
    for row in report["targets"]:
        print(row["id"], len(row["signature"]), row.get("periods"), row["status"],
              row.get("bits", row.get("proof")))


if __name__ == "__main__":
    main()
