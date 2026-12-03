"""Measure consensus copy cells and test an explicit public-source boundary reference."""

from collections import defaultdict
import sys
import time

from common import CASES, GENERATED, dump, load, sha
from generate import book_runes, no_doubles
from offset import ARM_NAMES, candidate_windows, generate_projection, process_fit, projected, signature


EXPERIMENT = "boundary"
RUNES = (4, 14, 24, 34)
BASE = GENERATED / EXPERIMENT
TRAINING = BASE / "boundary_learned.json"
REFERENCE = BASE / "boundary_reference.json"
PREDICTIONS = BASE / "boundary_predicted.json"


def load_panel(split, case, arm):
    return load(projected(split, case, arm, EXPERIMENT))


def make_reference():
    bank = defaultdict(list)
    for rune, text in enumerate(book_runes(), start=1):
        for start in range(len(text) - 33):
            window = text[start:start + 34]
            if no_doubles(window):
                bank[signature(window).hex()].append([rune, start])
    return bank


def collect_matches(panel, pool):
    if pool is None:
        return []
    windows = [candidate_windows(body, set(pool), "linked") for body in panel]
    if None in windows:
        return []
    (left, left_keep), (right, right_keep) = windows
    width = panel[0]["width"]
    return sorted([left_keep[i:i + width], right_keep[j:j + width]]
                  for sig in left.keys() & right.keys() for i in left[sig] for j in right[sig])


def consensus(matches):
    if not matches:
        return []
    aligned = [set(zip(*pair)) for pair in matches]
    return sorted(set.intersection(*aligned))


def reference_matches(panel, matches, bank, excluded_rune=None):
    marked = []
    left = panel[0]["glyphs"]
    for row in matches:
        key = signature([left[pos] for pos in row[0]]).hex()
        locations = bank.get(key, [])
        if any(rune != excluded_rune for rune, _ in locations):
            marked.append(row)
    return marked


def predict():
    fits = load(TRAINING)
    bank = load(REFERENCE)
    rows = []
    for case in range(CASES):
        row = {}
        for arm in ARM_NAMES:
            panel = load_panel("withheld", case, arm)
            pool = fits[case][arm]["copy_winner"]
            matches = collect_matches(panel, pool)
            row[arm] = {"pool": pool, "matches": matches, "consensus": consensus(matches),
                        "with_reference": reference_matches(panel, matches, bank),
                        "rune_excluded": reference_matches(panel, matches, bank, RUNES[-1])}
        rows.append(row)
    return {"training_sha256": sha(TRAINING), "reference_sha256": sha(REFERENCE), "cases": rows}


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("generate", "learn", "reference", "predict"):
        raise SystemExit("usage: boundary.py generate|learn|reference|predict")
    action = sys.argv[1]
    t0 = time.monotonic()
    if action == "generate":
        generate_projection(EXPERIMENT, RUNES)
        artifact = BASE / "projection_manifest.json"
    elif action == "learn":
        dump(TRAINING, [{arm: process_fit(load_panel("training", case, arm)) for arm in ARM_NAMES}
                        for case in range(CASES)])
        artifact = TRAINING
    elif action == "reference":
        dump(REFERENCE, make_reference())
        artifact = REFERENCE
    else:
        dump(PREDICTIONS, predict())
        artifact = PREDICTIONS
    print(f"boundary {action}: {time.monotonic() - t0:.3f}s, SHA-256 {sha(artifact)}")


if __name__ == "__main__":
    main()
