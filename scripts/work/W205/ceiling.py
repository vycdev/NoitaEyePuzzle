"""Exact conditional reach of the planted-schedule alias's moved slots."""

import argparse
import math
from fractions import Fraction
from pathlib import Path

from anchors import rejection_slots, trace
from common import BOOK, ROOT, SIZE, Budget, codes, file_pin, load, oracle, save, verified_menu
from datasets import ENDPOINTS, WITNESSES, reference_cases
from physical import literal_map


WRITTEN = ROOT / "results/work/W205/ceiling.json"
CUTOFFS = (32, 40, 48, 64, 80)


def study(case, verse, choices, budget):
    schedule, horizon = case["planted"], case["horizon"]
    actual, wrong = [codes(case[key][:horizon]) for key in ("actual", "wrong")]
    a = trace(actual, schedule)
    b = trace(wrong, schedule)
    target_map = literal_map(b, a)
    assert target_map is not None
    support = rejection_slots(target_map, list(range(SIZE)))
    left = oracle.trace(actual, range(SIZE), schedule)[0]
    right = oracle.trace(wrong, range(SIZE), schedule)[0]
    assert support == {slot for x, y in zip(left, right) if x != y for slot in (x, y)}
    by_runo = []
    for offsets in choices:
        clean_prefix = 0
        noncontact = [0] * len(CUTOFFS)
        for offset in offsets:
            budget.check()
            tokens = codes(verse[offset:offset + CUTOFFS[-1]])
            literal, _ = oracle.trace(tokens, range(SIZE), schedule)
            assert literal == trace(tokens, schedule)
            first = next((i for i, slot in enumerate(literal) if slot in support), len(literal))
            if first < 24:
                continue
            clean_prefix += 1
            for i, cutoff in enumerate(CUTOFFS):
                by_cutoff = first >= cutoff
                assert by_cutoff == support.isdisjoint(literal[:cutoff])
                noncontact[i] += by_cutoff
        by_runo.append({"rows": len(offsets), "conditional_rows": clean_prefix, "avoids_support": noncontact})
    areas = {}
    denominator = math.prod(row["conditional_rows"] for row in by_runo)
    for i, cutoff in enumerate(CUTOFFS):
        if not denominator:
            areas[str(cutoff)] = None
            continue
        never = math.prod(row["avoids_support"][i] for row in by_runo)
        check = math.prod(Fraction(row["avoids_support"][i], row["conditional_rows"]) for row in by_runo)
        probability = 1 - Fraction(never, denominator)
        assert probability == 1 - check
        areas[str(cutoff)] = {"ratio": [probability.numerator, probability.denominator],
                              "probability": float(probability)}
    return {"case": case["index"], "horizon": horizon, "schedule": schedule,
            "support": sorted(support), "by_runo": by_runo, "at_least_one_reachable": areas}


def main(utc):
    budget = Budget(limit=27)
    verse, choices, cases = reference_cases(load(WITNESSES), load(ENDPOINTS), verified_menu("FI30"))
    output = []
    try:
        for case in cases:
            output.append(study(case, verse, choices, budget))
    except TimeoutError:
        pass
    save(WRITTEN, {"utc": utc, "case_rows": output, "unknown": list(range(len(output), len(cases))),
                   "program": file_pin(Path(__file__)), "book": file_pin(BOOK), "cpu_seconds": budget.elapsed})
    print(f"Physical reach for {len(output)} cases in {budget.elapsed:.2f} CPU seconds")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True)
    main(parser.parse_args().utc)
