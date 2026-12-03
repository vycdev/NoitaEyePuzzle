"""Generate and score matched collision, ordinary insertion and erasure controls."""

import json
from random import Random
from time import perf_counter

from screen import PANELS, ROOT, TRAIN, digest, learn, no_double, score, write_receipt


CASES = 24
GEN_SEED = 196213700
NULL_SEED = 196213702
ARMS = ("collision", "ordinary", "predecessor")
LABELS = tuple(range(83))
LENGTHS = dict(zip(PANELS, (98, 102, 117, 101, 136, 123, 118, 119, 113)))
ROWS = (
    ("S01", (("E4", 29, 57), ("W4", 30, 58))),
    ("S02", (("W4", 76, 103), ("E5", 71, 98))),
    ("S03", (("E4", 81, 107), ("E5", 26, 52))),
)
TAGS = ((0, "right"), (0, "left"), (1, "right"))
BULK = ROOT / "generated/work_W196"


def insert(seq, position, glyph):
    return (*seq[:position], glyph, *seq[position:])


def fill(rng, length, locks, allowed, initial=None):
    output = []
    previous = initial
    for pos in range(length):
        if pos in locks:
            glyph = locks[pos]
        else:
            following = locks.get(pos + 1)
            glyph = rng.choice([g for g in allowed if g not in (previous, following)])
        assert glyph != previous
        output.append(glyph)
        previous = glyph
    return tuple(output)


def lock(locks, start, seq):
    for pos, glyph in enumerate(seq, start):
        assert pos not in locks
        locks[pos] = glyph


def chart_block(rng, marker, pair, width, direction, gap):
    support = rng.sample([g for g in LABELS if g not in (marker, *pair)], 13)
    support.extend((marker, *pair))
    clean_labels = sorted(g for g in support if g != marker)
    target_labels = rng.sample([g for g in LABELS if g != marker], len(support))
    chart = dict(zip(sorted(support), target_labels))
    while True:
        rng.shuffle(support)
        core = fill(rng, width, dict(enumerate(support)), clean_labels)
        if direction == "right" and gap == 0 and core[-1] == pair[0]:
            continue
        if direction == "left" and gap == 2 and core[0] == pair[1]:
            continue
        break
    if direction == "right":
        pair_locks = {gap: pair[0], gap + 1: pair[1]}
    else:
        pair_locks = {gap - 1: pair[0], gap - 2: pair[1]}
    assert set(core) == set(support) and no_double(core)
    left = fill(rng, 8, pair_locks if direction == "left" else {}, clean_labels, core[0])
    right = fill(rng, 8, pair_locks if direction == "right" else {}, clean_labels, core[-1])
    filler = rng.choice([g for g in LABELS if g not in support])
    return core, left, right, chart, filler


def register_arm(registered, arm, marker):
    (name, bounds), (tag_side, direction), gap, ordinary_gap, block = registered
    core, left, right, chart, filler = block
    flank = left if direction == "left" else right
    if arm == "predecessor":
        clean = insert(flank, gap, marker)
        edit = gap + (direction == "left")
        observed = insert(clean, edit, filler)
        marker_offset = gap + (direction == "right")
    else:
        clean = flank
        edit = gap if arm == "collision" else ordinary_gap
        observed = insert(clean, edit, marker)
        marker_offset = edit
    assert no_double(clean) and no_double(observed)

    def flanks(edited):
        if direction == "left":
            return (edited[:8], right)
        return (left, edited[:8])

    tagged_left, tagged_right = flanks(observed)
    clean_left, clean_right = flanks(clean)
    tagged = (*reversed(tagged_left), *core, *tagged_right)
    reference = tuple(chart[g] for g in (*reversed(clean_left), *core, *clean_right))
    tag_panel, start, end = bounds[tag_side]
    reference_panel, ref_start, _ = bounds[1 - tag_side]
    edge = end if direction == "right" else start - 1
    sign = 1 if direction == "right" else -1
    metadata = {
        "row": name, "tagged_panel": tag_panel, "direction": direction,
        "edit_index": edge + sign * edit, "marker_index": edge + sign * marker_offset,
        "chart": sorted(chart.items()), "clean_flank": clean,
        "carrier_inserted": observed[edit], "tag_side": tag_side,
    }
    return [(tag_panel, start - 8, tagged), (reference_panel, ref_start - 8, reference)], metadata


def generate(case):
    rng = Random(GEN_SEED + case)
    marker, a, b = rng.sample(LABELS, 3)
    pair = a, b
    carrier = tuple(g for g in LABELS if g != marker)
    training = {}
    for i, panel in enumerate(TRAIN):
        block = (marker, *pair) if i < 4 else pair
        start = 36 if i < 4 else 52
        locks = dict(enumerate(block, start))
        training[panel] = fill(rng, LENGTHS[panel], locks, carrier)
    registered = []
    for row, tag in zip(ROWS, TAGS):
        direction = tag[1]
        lo, hi = (0, 4) if direction == "right" else (2, 5)
        gap = rng.randint(lo, hi)
        ordinary_gap = rng.randint(lo, hi)
        _, start, end = row[1][tag[0]]
        block = chart_block(rng, marker, pair, end - start, direction, gap)
        registered.append((row, tag, gap, ordinary_gap, block))

    # Apply the same random carrier stream to each arm at the same physical spans.
    carrier_seed = rng.getrandbits(64)
    arms = {}
    for arm in ARMS:
        locks = {panel: {} for panel in PANELS if panel not in TRAIN}
        edits = []
        for setup in registered:
            segments, details = register_arm(setup, arm, marker)
            edits.append(details)
            for panel, start, segment in segments:
                lock(locks[panel], start, segment)
        arm_rng = Random(carrier_seed)
        holdout = {panel: fill(arm_rng, LENGTHS[panel], slots, carrier) for panel, slots in locks.items()}
        arms[arm] = {"holdout": holdout, "expected_edits": edits}
    return {"case": case, "marker": marker, "pair": pair, "training": training, "arms": arms}


def main():
    started = perf_counter()
    BULK.mkdir(parents=True, exist_ok=True)
    packet_path = BULK / "controls.jsonl"
    receipts = []
    with packet_path.open("w") as stream:
        for case in range(CASES):
            packet = generate(case)
            stream.write(json.dumps(packet, separators=(",", ":"), sort_keys=True) + "\n")
            training = learn(packet["training"])
            selected = (
                training["marker"] == packet["marker"] and list(training["pairs"]) == [packet["pair"]]
            )
            arm_scores = {}
            for arm, view in packet["arms"].items():
                bodies = {**packet["training"], **view["holdout"]}
                result = score(bodies, ROWS, training, NULL_SEED + case)
                expected = {(edit["tagged_panel"], edit["edit_index"]) for edit in view["expected_edits"]}
                result["true_extension_sites"] = sorted({
                    (row["endpoint"], hit["index"])
                    for row in result["halos"] for hit in row["hits"]
                    if hit["marker_gain"] and (row["endpoint"], hit["index"]) in expected
                })
                context = result["enrichment"]
                arm_scores[arm] = {
                    "call": result["call"],
                    "extension": result["extension"],
                    "true_extension_sites": result["true_extension_sites"],
                    "pooled": context["pooled"] if context else None,
                    "hypergeom_tail": context["hypergeom_tail"] if context else None,
                    "shuffle_tail": context["shuffle_tail"] if context else None,
                    "shuffle_attempts": context["null_attempts"] if context else None,
                }
            receipts.append({
                "case": case, "correct_selection": selected,
                "collision_correct_call": selected and arm_scores["collision"]["call"]
                and len(arm_scores["collision"]["true_extension_sites"]) >= 2,
                "arms": arm_scores,
            })
    counts = {arm: sum(r["arms"][arm]["call"] for r in receipts) for arm in ARMS}
    correct = sum(row["collision_correct_call"] for row in receipts)
    qualified = correct >= 18 and all(counts[arm] <= 2 for arm in ARMS[1:])
    summary = {"calls": counts, "correct_collision_calls": correct, "qualified": qualified}
    write_receipt("controls.json", {
        **summary, "cases": receipts,
        "packet": {"path": str(packet_path.relative_to(ROOT)), "sha256": digest(packet_path),
                   "bytes": packet_path.stat().st_size},
    })
    print(json.dumps({**summary, "seconds": perf_counter() - started}))


if __name__ == "__main__":
    main()
