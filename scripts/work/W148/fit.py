"""Fit pools on registered training copy spans and seal withheld predictions."""

from collections import Counter
import hashlib
from itertools import combinations
import json
import sys
import time

from common import CASES, GENERATED, case_directory, dump, load, sha


ARMS = ("linked", "permuted")
MODES = ("linked", "constant")
RARE_LIMIT = 16


def maximal_runs(glyphs, pool):
    runs = []
    pos = 0
    while pos < len(glyphs):
        if glyphs[pos] not in pool:
            pos += 1
            continue
        start = pos
        pos += 1
        while pos < len(glyphs) and glyphs[pos] in pool:
            pos += 1
        runs.append((start, pos))
    return runs


def filler_widths(runs, mode):
    widths = [stop - start for start, stop in runs]
    if mode == "linked" or not widths:
        return widths
    q, remainder = divmod(sum(widths), len(widths))
    return [q] * (len(widths) - remainder) + [q + 1] * remainder


def removed_blocks(glyphs, pool, mode, span=None):
    runs = maximal_runs(glyphs, pool)
    if any(stop - start > 4 for start, stop in runs):
        return None
    skips = filler_widths(runs, mode)
    blocks = []
    for i, ((start, stop), skip) in enumerate(zip(runs, skips)):
        end = stop + skip
        next_start = runs[i + 1][0] if i + 1 < len(runs) else len(glyphs)
        if end > next_start:
            return None
        if span is not None and any(start < boundary < end for boundary in span):
            return None
        blocks.append((start, end))
    return blocks


def copy_reduction(body, pool, mode):
    glyphs = body["glyphs"]
    span = body["span"]
    blocks = removed_blocks(glyphs, pool, mode, span)
    if blocks is None:
        return None
    if span is None:
        return {"positions": [], "glyphs": []}
    start, stop = span
    cursor = start
    positions = []
    for lo, hi in blocks:
        if start <= lo < stop:
            positions.extend(range(cursor, lo))
            cursor = hi
    positions.extend(range(cursor, stop))
    return {"positions": positions, "glyphs": [glyphs[i] for i in positions]}


def verified_arrows(left, right, width):
    if left is None or right is None:
        return 0
    a, b = left["glyphs"], right["glyphs"]
    if len(a) != width or len(b) != width:
        return 0
    forward = {}
    reverse = {}
    for x, y in zip(a, b):
        if forward.get(x, y) != y or reverse.get(y, x) != x:
            return 0
        forward[x] = y
        reverse[y] = x
    return len(forward)


def rare_labels(panel):
    counts = Counter(glyph for body in panel for glyph in body["glyphs"])
    return sorted(counts, key=lambda glyph: (counts[glyph], glyph))[:RARE_LIMIT]


def candidate_score(panel, pool, mode):
    reductions = [copy_reduction(body, pool, mode) for body in panel]
    if any(reduction is None for reduction in reductions):
        return False, 0, 0
    arrows = [verified_arrows(reductions[i], reductions[i + 1], panel[i]["width"])
              for i in range(0, 6, 2)]
    return True, sum(count > 0 for count in arrows), sum(arrows)


def fit(panel, mode, menu=None):
    menu = rare_labels(panel) if menu is None else menu
    digest = hashlib.sha256()
    legal = rows = 0
    best, tops = (0, 0), []
    for pool in combinations(sorted(menu), 3):
        valid, copies, arrows = candidate_score(panel, frozenset(pool), mode)
        rows += 1
        legal += valid
        digest.update((f"{pool[0]},{pool[1]},{pool[2]},{int(valid)},{copies},{arrows}\n").encode())
        score = (copies, arrows)
        if score > best:
            best, tops = score, [pool]
        elif score == best and copies:
            tops.append(pool)
    return {"winner": tops[0] if len(tops) == 1 else None, "ties": len(tops),
            "best": best, "menu": menu, "rows": rows, "legal": legal,
            "score_sha256": digest.hexdigest()}


def learn(experiment, cases=CASES):
    results = []
    for case in range(cases):
        path = case_directory(experiment, "training", case)
        results.append({arm: {mode: fit(load(path / f"{arm}.json"), mode) for mode in MODES}
                        for arm in ARMS})
    return {"cases": results, "rare_limit": RARE_LIMIT}


def trial(panel, pool, mode):
    reductions = [copy_reduction(body, frozenset(pool), mode) if pool is not None else None
                  for body in panel]
    arrows = verified_arrows(*reductions, panel[0]["width"])
    return {"pool": pool, "arrows": arrows, "reductions": reductions}


def predict(experiment, training_seal, cases=CASES):
    trained = load(training_seal)
    results = []
    for case in range(cases):
        arms = {}
        for arm in ARMS:
            path = case_directory(experiment, "withheld", case) / f"{arm}.json"
            panel = load(path)
            fits = trained["cases"][case][arm]
            linked = fits["linked"]["winner"]
            constant = fits["constant"]["winner"]
            arms[arm] = {"linked": trial(panel, linked, "linked"),
                         "constant": trial(panel, constant, "constant"),
                         "constant_linked_pool": trial(panel, linked, "constant")}
        results.append(arms)
    return {"training_seal_sha256": sha(training_seal), "cases": results}


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ("learn", "predict"):
        raise SystemExit("usage: fit.py learn|predict experiment")
    phase, experiment = sys.argv[1:]
    destination = GENERATED / experiment
    training_seal = destination / "learned.json"
    t0 = time.monotonic()
    if phase == "learn":
        result = learn(experiment)
        path = training_seal
    else:
        result = predict(experiment, training_seal)
        path = destination / "predicted.json"
    dump(path, result)
    print(f"{experiment} {phase}: {len(result['cases'])} pairs, "
          f"{time.monotonic() - t0:.3f}s, SHA-256 {sha(path)}")


if __name__ == "__main__":
    main()
