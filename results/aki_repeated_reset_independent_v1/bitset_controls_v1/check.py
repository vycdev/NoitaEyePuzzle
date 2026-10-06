"""Post-audit differential controls for the frozen independent bitset matcher."""
from __future__ import annotations
import importlib.util, json, random, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
AUDIT_PATH = "results/aki_repeated_reset_independent_v1/audit.py"
AUDIT_SHA = "c00977860c7c4314455599aaa012242765f694ce1c143c386bb0505cc6079dfd"
NAIVE_PATH = "results/aki_repeated_reset_independent_v1/check.py"
NAIVE_SHA = "e995e64c2189848c4a0283aca208edc1119e3eb5835184d78ba263dc83da6a72"
SEED = 2026100627

def load_frozen_audit():
    path = ROOT / AUDIT_PATH
    spec = importlib.util.spec_from_file_location("frozen_independent_audit", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def load_naive():
    path = ROOT / NAIVE_PATH
    spec = importlib.util.spec_from_file_location("frozen_naive_oracle", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def expected_matches(tape, text, naive):
    offsets = naive.starts(tape, text)
    first = {}
    for i, lab in enumerate(tape): first.setdefault(lab, i)
    return [{"offset": i, "mapping": {str(lab): text[i + pos] for lab, pos in first.items()}}
            for i in offsets]

def main():
    audit = load_frozen_audit()
    naive = load_naive()
    rng = random.Random(SEED)
    deadline = time.monotonic() + 600
    tested = 0

    # Named edge cases: repeated, injective-pattern, many-to-one text, empty/small source,
    # and a match at the final legal source offset.
    cases = [
        ([0, 0, 0, 0], "AAAAA"),
        ([0, 1, 2, 3, 4], "AAAAAAA"),
        ([0, 1, 0], "AAA"),
        ([0, 1, 0], "BBAAACA"),
        ([0, 1, 2], ""),
        ([4], "XYZ"),
        ([1, 2, 1], "BBACA"),
    ]
    for tape, text in cases:
        index = audit.EqualityIndex(text, deadline)
        got = audit.find_windows(tape, index, deadline, cap=100)
        want = expected_matches(tape, text, naive)
        assert got["status"] == "COMPLETE"
        assert got["matches"] == want
        tested += 1
    final = audit.find_windows([1, 2, 1], audit.EqualityIndex("BBACA", deadline), deadline, cap=100)
    assert [m["offset"] for m in final["matches"]] == [2]
    many_to_one = audit.find_windows([0, 1, 0], audit.EqualityIndex("AAA", deadline), deadline, cap=100)
    assert many_to_one["matches"] == [{"offset": 0, "mapping": {"0": "A", "1": "A"}}]

    for _ in range(300):
        width = rng.randint(1, 18)
        tape = [rng.randrange(9) for _ in range(width)]
        text = "".join(rng.choice("ABCD") for _ in range(rng.randint(0, 45)))
        got = audit.find_windows(tape, audit.EqualityIndex(text, deadline), deadline, cap=5000)
        want = expected_matches(tape, text, naive)
        assert got["status"] == "COMPLETE"
        assert got["matches"] == want
        tested += 1

    cap_result = audit.find_windows([0], audit.EqualityIndex("A" * 5002, deadline), deadline, cap=5000)
    assert cap_result["status"] == "UNKNOWN_MATCH_CAP"
    assert cap_result["match_count_at_least"] == 5001
    assert len(cap_result["matches"]) == 5000
    return {
        "status": "PASS_POST_AUDIT_SYNTHETIC",
        "seed": SEED,
        "differential_cases": tested,
        "named_edge_cases": 7,
        "randomized_cases": 300,
        "final_legal_offset": 2,
        "many_to_one_window_passed": True,
        "cap_status": cap_result["status"],
        "frozen_audit_source_sha256": AUDIT_SHA,
        "frozen_naive_source_sha256": NAIVE_SHA,
        "scope": "Synthetic differential validation run after actual audit completion; no input, corpus text, or root actual result is read."
    }

if __name__ == "__main__":
    print(json.dumps(main(), indent=2, sort_keys=True))
