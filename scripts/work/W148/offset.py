"""Fit the linked pool without physical copy intervals, on fresh synthetic packets."""

from bisect import bisect_left
from collections import defaultdict
from itertools import combinations
import sys
import time

from common import (
    CASES, GENERATED, LABELS, case_directory, dump, load, rng_for, sha,
)
from fit import removed_blocks


ARM_NAMES = ("linked", "permuted", "scrambled")
EXPERIMENT = "offset"
BASE = GENERATED / EXPERIMENT
TRAINING_SEAL = BASE / "offset_learned.json"
PREDICTION_SEAL = BASE / "offset_predicted.json"


def signature(values):
    symbols = {}
    return bytes(symbols.setdefault(value, len(symbols)) for value in values)


def scramble(body, truth, case, index, experiment=EXPERIMENT):
    glyphs = body["glyphs"][:]
    positions = truth["linked"]["copy_positions"]
    original = [glyphs[pos] for pos in positions]
    fixed = {0, len(positions) - 1} | {event["gap"] for event in truth["bursts"]}
    movable = [i for i in range(len(positions)) if i not in fixed]
    rng = rng_for(experiment, "scrambled", case, index)
    for attempt in range(1, 1001):
        order = movable[:]
        rng.shuffle(order)
        moved = original[:]
        for target, source in zip(movable, order):
            moved[target] = original[source]
        if (all(a != b for a, b in zip(moved, moved[1:]))
                and signature(moved) != signature(original)):
            for pos, glyph in zip(positions, moved):
                glyphs[pos] = glyph
            assert all(a != b for a, b in zip(glyphs, glyphs[1:]))
            return glyphs, {"movable": movable, "order": order, "attempt": attempt}
    raise RuntimeError(f"case {case}, body {index}: scramble capped")


def projected(split, case, arm, experiment=EXPERIMENT):
    return GENERATED / experiment / "projected" / split / f"{case:02d}" / f"{arm}.json"


def generate_projection(experiment=EXPERIMENT, fragment_runes=(3, 13, 23, 33)):
    from generate import generate

    base = GENERATED / experiment
    generate(experiment, fragment_runes, 2)
    manifest = {}
    for case in range(CASES):
        truth = load(case_directory(experiment, "truth", case) / "key.json")
        scramble_log = {}
        for arm in ARM_NAMES:
            for split, first in (("training", 0), ("withheld", 7)):
                paired_arm = "linked" if arm == "scrambled" else arm
                panel = load(case_directory(experiment, split, case) / f"{paired_arm}.json")
                result = []
                for i, body in enumerate(panel, start=first):
                    if arm == "scrambled" and i in (1, 3, 5, 8):
                        glyphs, scramble_log[i] = scramble(body, truth["bodies"][i], case, i, experiment)
                    else:
                        glyphs = body["glyphs"]
                    result.append({"glyphs": glyphs, "width": body["width"]})
                path = projected(split, case, arm, experiment)
                dump(path, result)
                manifest[str(path.relative_to(base))] = sha(path)
        path = case_directory(experiment, "truth", case) / "scramble.json"
        dump(path, scramble_log)
        manifest[str(path.relative_to(base))] = sha(path)
    dump(base / "projection_manifest.json", manifest)


def marker_hulls(body):
    size = len(body["glyphs"])
    first, last, count = [size] * len(LABELS), [-1] * len(LABELS), [0] * len(LABELS)
    for i, glyph in enumerate(body["glyphs"]):
        if count[glyph] == 0:
            first[glyph] = i
        last[glyph] = i
        count[glyph] += 1
    return first, last, count, body["width"], size


def inside_width(a, b, c, profile):
    first, last, count, width, size = profile
    start = min(first[a], first[b], first[c])
    end = max(last[a], last[b], last[c])
    marker_count = count[a] + count[b] + count[c]
    # The hull contains the markers, at least one filler after the last
    # marker, and a retained anchor outside each end. Exactly 2m cells go.
    return (marker_count > 0 and start > 0 and end + 2 < size
            and end - start + 4 - 2 * marker_count <= width)


def shortlist(panel):
    profiles = [marker_hulls(body) for body in panel[:6]]
    return [pool for pool in combinations(LABELS, 3)
            if all(inside_width(*pool, profile) for profile in profiles)]


def candidate_windows(body, pool, mode):
    glyphs = body["glyphs"]
    width = body["width"]
    blocks = removed_blocks(glyphs, pool, mode)
    if blocks is None or (width and not blocks):
        return None
    if not width:
        return {}, []
    removed = {pos for lo, hi in blocks for pos in range(lo, hi)}
    keep = [pos for pos in range(len(glyphs)) if pos not in removed]
    first_anchor = bisect_left(keep, blocks[0][0]) - 1
    last_anchor = bisect_left(keep, blocks[-1][1])
    if first_anchor < 0 or last_anchor >= len(keep):
        return None
    lowest = max(0, last_anchor - width + 1)
    highest = min(first_anchor, len(keep) - width)
    if lowest > highest:
        return None
    signatures = defaultdict(list)
    for i in range(lowest, highest + 1):
        values = [glyphs[pos] for pos in keep[i:i + width]]
        signatures[signature(values)].append(i)
    return signatures, keep


def training_points(panel, pool):
    windows = [candidate_windows(body, pool, "linked") for body in panel]
    if None in windows:
        return None
    score = []
    for i in (0, 2, 4):
        left, right = windows[i][0], windows[i + 1][0]
        score.append(max((len(set(key)) for key in left.keys() & right.keys()), default=0))
    return sum(value > 0 for value in score), sum(score)


def process_fit(panel):
    candidates = shortlist(panel)
    geometry_feasible = []
    scored = []
    for pool in candidates:
        points = training_points(panel, set(pool))
        if points is None:
            continue
        geometry_feasible.append(pool)
        if points[0]:
            scored.append((pool, points))
    best = max((points for _, points in scored), default=(0, 0))
    top = [pool for pool, points in scored if points == best]
    return {"shortlist": len(candidates),
            "geometry_feasible": geometry_feasible, "scores": scored,
            "geometry_winner": geometry_feasible[0] if len(geometry_feasible) == 1 else None,
            "copy_winner": top[0] if len(top) == 1 else None,
            "copy_top_count": len(top), "copy_best": best}


def learn():
    return [{arm: process_fit(load(projected("training", i, arm))) for arm in ARM_NAMES}
            for i in range(CASES)]


def predict_pair(panel, pool, mode):
    if pool is None:
        return {"pool": None, "matches": 0, "chosen": None}
    windows = [candidate_windows(body, set(pool), mode) for body in panel]
    if None in windows:
        return {"pool": pool, "matches": 0, "chosen": None}
    (left, left_keep), (right, right_keep) = windows
    matches = [(a, b) for key in left.keys() & right.keys() for a in left[key] for b in right[key]]
    width = panel[0]["width"]
    chosen = None
    if len(matches) == 1:
        a, b = matches[0]
        chosen = [left_keep[a:a + width], right_keep[b:b + width]]
    return {"pool": pool, "matches": len(matches), "chosen": chosen}


def predict():
    chosen = load(TRAINING_SEAL)
    result = []
    for case in range(CASES):
        predictions = {}
        for arm in ARM_NAMES:
            panel = load(projected("withheld", case, arm))
            copy_pool = chosen[case][arm]["copy_winner"]
            geometry_pool = chosen[case][arm]["geometry_winner"]
            predictions[arm] = {"copies": predict_pair(panel, copy_pool, "linked"),
                                "geometry": predict_pair(panel, geometry_pool, "linked"),
                                "constant": predict_pair(panel, copy_pool, "constant")}
        result.append(predictions)
    return {"learned_sha256": sha(TRAINING_SEAL), "cases": result}


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("generate", "learn", "predict"):
        raise SystemExit("usage: offset.py generate|learn|predict")
    start = time.monotonic()
    action = sys.argv[1]
    if action == "generate":
        generate_projection()
        path = BASE / "projection_manifest.json"
    elif action == "learn":
        dump(TRAINING_SEAL, learn())
        path = TRAINING_SEAL
    else:
        dump(PREDICTION_SEAL, predict())
        path = PREDICTION_SEAL
    print(f"offset {action}: {time.monotonic() - start:.3f}s, SHA-256 {sha(path)}")


if __name__ == "__main__":
    main()
