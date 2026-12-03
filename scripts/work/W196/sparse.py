"""Price the single-edit repair test with the true trigger supplied."""

from collections import Counter
import hashlib
import json
from random import Random
from time import perf_counter

from geometry import compatibility, geometry
from plants import ARMS, LABELS, LENGTHS, ROWS, TAGS, fill, lock, register_arm
from screen import HOLD, ROOT, halos, summarize_extensions, write_receipt


CASES = 384
SEED = 196214400
LAWS = ("dense", "sparse", "pair_covered")
CORE_SIZES = (22, 25, 26)
BULK = ROOT / "generated/work_W196"


def build_block(rng, index, mode, marker, pair, gap, ordinary_gap):
    row, tag = ROWS[index], TAGS[index]
    side, direction = tag
    _, start, end = row[1][side]
    ordinary = [g for g in LABELS if g != marker]
    forced = [] if mode == "sparse" else list(pair)
    sample_from = [g for g in ordinary if g not in forced]
    retained = [marker, *forced, *rng.sample(sample_from, CORE_SIZES[index] - len(forced) - 1)]
    visible = sorted(g for g in retained if g != marker)
    choices = visible if mode == "dense" else ordinary
    chart = dict(zip(LABELS, rng.sample(LABELS, len(LABELS))))
    if direction == "right":
        pair_locks = {gap: pair[0], gap + 1: pair[1]}
    else:
        pair_locks = {gap - 1: pair[0], gap - 2: pair[1]}
    while True:
        rng.shuffle(retained)
        core = fill(rng, end - start, dict(enumerate(retained)), visible)
        if direction == "right" and min(gap, ordinary_gap) == 0 and core[-1] == marker:
            continue
        if direction == "right" and gap == 0 and core[-1] == pair[0]:
            continue
        if direction == "left" and gap == 2 and core[0] == pair[1]:
            continue
        break
    left = fill(rng, 8, pair_locks if direction == "left" else {}, choices, core[0])
    right = fill(rng, 8, pair_locks if direction == "right" else {}, choices, core[-1])
    if direction == "right":
        neighbor = right[gap - 1] if gap else core[-1]
    else:
        neighbor = left[gap]
    filler = rng.choice([g for g in ordinary if g not in retained and g != neighbor])
    return core, left, right, chart, filler


def generate(case, mode):
    rng = Random(SEED + case)
    marker, a, b = rng.sample(LABELS, 3)
    pair = a, b
    place = []
    for _, direction in TAGS:
        limits = (0, 4) if direction == "right" else (2, 5)
        place.append(tuple(rng.randint(*limits) for _ in range(2)))
    carrier_seed = rng.getrandbits(64)
    cases = []
    for index, (gap, ordinary_gap) in enumerate(place):
        source = build_block(rng, index, mode, marker, pair, gap, ordinary_gap)
        cases.append((ROWS[index], TAGS[index], gap, ordinary_gap, source))
    result = {}
    allowed = tuple(g for g in LABELS if g != marker)
    for arm in ARMS:
        locked = {p: {} for p in HOLD}
        edits = []
        for supplied in cases:
            parts, witnesses = register_arm(supplied, arm, marker)
            edits.append(witnesses)
            for panel, start, segment in parts:
                lock(locked[panel], start, segment)
        carrier = Random(carrier_seed)
        bodies = {p: fill(carrier, LENGTHS[p], locked[p], allowed) for p in HOLD}
        result[arm] = {"bodies": bodies, "edits": edits}
    return {"case": case, "law": mode, "marker": marker, "pair": pair, "arms": result}


def unrestricted(bodies, marker, pair):
    tables = []
    for row, panels, bounds, direction, forward, inverse, flanks, _ in geometry(bodies, ROWS, 8):
        base = len(compatibility(*flanks, forward, inverse)[0])
        for side, (panel, _, _) in enumerate(bounds):
            body = bodies[panel]
            own = flanks[side]
            maximum = min(len(own) - 1, len(flanks[1 - side]))
            eligible = set()
            gains = {}
            for offset, (i, _) in enumerate(own):
                if maximum < max(offset + 1, base + 2):
                    continue
                eligible.add(i)
                edited = list(flanks)
                edited[side] = own[:offset] + own[offset + 1:]
                steps, _ = compatibility(*edited, forward, inverse)
                if len(steps) >= max(offset + 1, base + 2) and steps[-1][-2] >= 2:
                    gains[i] = len(steps) - base
            hits = [
                {"index": i, "marker_gain": gains.get(i, 0),
                 "predecessor_gain": gains.get(i - 1, 0) if i - 1 in eligible else None}
                for i in sorted(eligible)
                if i >= 24 and body[i] == marker and tuple(body[i + 1:i + 3]) == pair
            ]
            tables.append({"row": row, "panels": panels, "direction": direction,
                           "endpoint": panel, "eligible": len(eligible), "gains": sorted(gains.items()),
                           "hits": hits})
    return tables


def trace(tables, expected):
    summary = summarize_extensions(tables)
    hits = {
        (row["endpoint"], hit["index"])
        for row in tables for hit in row["hits"]
        if hit["marker_gain"] > 0
    }
    true_sites = expected & hits
    unique_correct = len(true_sites)
    return {
        "marker_calls": len(hits), "correct_sites": unique_correct,
        "two_distinct_pairs": summary["two_distinct_pair_and_site"],
        "passes_arbitrary": summary["marker_calls"] * summary["arbitrary_trials"]
        > summary["arbitrary_calls"] * summary["marker_trials"],
        "passes_predecessor": bool(not summary["predecessor_trials"]
                                  or summary["paired_marker_calls"] > summary["predecessor_calls"]),
        "call": summary["passes"],
        "exact": bool(summary["passes"] and unique_correct >= 2),
    }


def evaluate(packet):
    marker, pair = packet["marker"], tuple(packet["pair"])
    result = {}
    for arm, view in packet["arms"].items():
        bodies, edits = view["bodies"], view["edits"]
        truth = {(edit["tagged_panel"], edit["edit_index"]) for edit in edits}
        result[arm] = {
            "strict": trace(halos(bodies, ROWS, marker, {pair}), truth),
            "relaxed": trace(unrestricted(bodies, marker, pair), truth),
        }
    return result


def enrollment(packet):
    marker = packet["marker"]
    pair = set(packet["pair"])
    hit = []
    pre = packet["arms"]["collision"]
    for (_, bounds), (side, _), edit in zip(ROWS, TAGS, pre["edits"]):
        panel, start, end = bounds[side]
        visible = set(pre["bodies"][panel][start:end])
        assert marker in visible and edit["tagged_panel"] == panel
        hit.append(pair <= visible)
    return hit


def main():
    begun = perf_counter()
    BULK.mkdir(parents=True, exist_ok=True)
    path = BULK / "coverage_controls.jsonl"
    aggregate = {}
    raw_hash = hashlib.sha256()
    with path.open("wb") as stream:
        for mode in LAWS:
            summary = {arm: {kind: Counter() for kind in ("strict", "relaxed")} for arm in ARMS}
            covers = Counter()
            for case in range(CASES):
                packet = generate(case, mode)
                result = evaluate(packet)
                coverage = enrollment(packet)
                covers[sum(coverage)] += 1
                for arm, modes in result.items():
                    for kind, metrics in modes.items():
                        summary[arm][kind].update(metrics)
                written = json.dumps({**packet, "scores": result, "covered": coverage},
                                     separators=(",", ":"), sort_keys=True).encode() + b"\n"
                raw_hash.update(written)
                stream.write(written)
            aggregate[mode] = {"summary": summary, "covered_pair_by_count": sorted(covers.items())}
    results = {
        "cases_per_law": CASES, "laws": aggregate,
        "bulk": {"path": str(path.relative_to(ROOT)), "bytes": path.stat().st_size,
                 "sha256": raw_hash.hexdigest()},
    }
    write_receipt("sparse.json", results)
    print(json.dumps({key: value for key, value in results.items() if key != "laws"}))
    for mode, totals in aggregate.items():
        print(json.dumps({"law": mode, **totals}))
    print(f"{perf_counter() - begun:.3f} seconds")


if __name__ == "__main__":
    main()
