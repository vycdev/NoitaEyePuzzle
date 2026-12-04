"""Verify whether any two panels can share a repertoire-compatible lap clock."""

import itertools
import json
import time
from collections import Counter
from functools import reduce
from operator import and_

from work.W304 import palette_bound as bound, replay, trial

RESULT = trial.ROOT / "results/work/W304/pair_bound.json"


def mask_laps(body, phase, masks):
    return tuple(
        reduce(and_, (masks[glyph] for glyph in body[left:right]), bound.ALL_SHIFTS)
        for left, right in bound.intervals(len(body), phase)
    )


def oracle_laps(body, phase, allowed):
    laps = {}
    for clock, glyph in enumerate(body, phase):
        laps.setdefault(clock // bound.STAGES, []).append(allowed[glyph])
    return tuple(set.intersection(*cell_sets) for cell_sets in laps.values())


def verify_witness(names, raw, ranks, frame_offset, lap, masks, allowed):
    cells = []
    views = []
    for name in names:
        start = frame_offset + lap * bound.STAGES
        view = raw[name][start:start + bound.STAGES]
        views.extend(view)
        cells.extend([name, start + index, glyph] for index, glyph in enumerate(view))
    assert reduce(and_, (masks[ranks[glyph]] for glyph in views), bound.ALL_SHIFTS) == 0
    assert not set.intersection(*(allowed[ranks[glyph]] for glyph in views))
    return {"lap": lap, "raw_csv_indices_and_glyphs": cells}


def main():
    start = time.perf_counter()
    _, alphabet, _ = replay.source_rings(trial.SOURCE)
    palette = bound.PALETTES["expanded"]
    masks = bound.possible_shifts(alphabet, palette)
    allowed = bound.rotate_oracle(alphabet, palette)
    all_steps = set(range(bound.SIZE))
    for p1, p2 in itertools.product(range(bound.STAGES), repeat=2):
        first = bound.plant_stream(trial.PLANT_PASSAGES[0][:112], p1, True, alphabet)
        second = bound.plant_stream(trial.PLANT_PASSAGES[8][:120], p2, True, alphabet)
        assert all(
            a & b for a, b in itertools.zip_longest(
                mask_laps(first, p1, masks), mask_laps(second, p2, masks),
                fillvalue=bound.ALL_SHIFTS,
            )
        )
        assert all(
            not a.isdisjoint(b)
            for a, b in itertools.zip_longest(
                oracle_laps(first, p1, allowed), oracle_laps(second, p2, allowed),
                fillvalue=all_steps,
            )
        )

    raw = replay.physical_bodies(trial.JSON, trial.CSV, trial.NAMES)
    chart = sorted({glyph for name in trial.NAMES for glyph in raw[name][1:]})
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    frames = ("data", "indicator")
    views = {name: {} for name in trial.NAMES}
    for name in trial.NAMES:
        assert raw[name][1] == 66
        for offset, frame in enumerate(frames, 1):
            body = [ranks[glyph] for glyph in raw[name][offset:]]
            for phase in range(bound.STAGES):
                masks_for_laps = mask_laps(body, phase, masks)
                oracle = oracle_laps(body, phase, allowed)
                assert masks_for_laps == tuple(sum(1 << step for step in shifts) for shifts in oracle)
                views[name][(frame, phase)] = (masks_for_laps, oracle)

    comparisons = 0
    pairs = []
    for first, second in itertools.combinations(trial.NAMES, 2):
        blocked_counts = Counter()
        witnesses = {}
        for (frame1, phase1), (frame2, phase2) in itertools.product(views[first], views[second]):
            masks1, oracle1 = views[first][(frame1, phase1)]
            masks2, oracle2 = views[second][(frame2, phase2)]
            failed = [
                lap for lap, (a, b) in enumerate(itertools.zip_longest(
                    masks1, masks2, fillvalue=bound.ALL_SHIFTS
                )) if not a & b
            ]
            assert failed == [
                lap for lap, (a, b) in enumerate(itertools.zip_longest(
                    oracle1, oracle2, fillvalue=all_steps
                )) if a.isdisjoint(b)
            ]
            blocked_counts[len(failed)] += 1
            comparisons += 1
            if frame1 == frame2 and phase1 == phase2 == 0:
                witnesses[frame1] = None
                if failed:
                    witnesses[frame1] = verify_witness(
                        (first, second), raw, ranks, 1 + frames.index(frame1),
                        failed[0], masks, allowed,
                    )
        pairs.append({
            "pair": [first, second], "blocked_lap_histogram": dict(sorted(blocked_counts.items())),
            "failing_views": sum(blocked_counts.values()) - blocked_counts[0],
            "surviving_views": blocked_counts[0], "minimum_blocked_laps": min(blocked_counts),
            "shared_frame_phase_zero_witnesses": witnesses,
        })

    receipt = {
        "command": "PYTHONPATH=scripts python3 -B -m work.W304.pair_bound",
        "paired_plant_replays": bound.STAGES ** 2,
        "eye_view_pairs_independently_replayed": comparisons, "pairs": pairs,
        "seconds": time.perf_counter() - start,
    }
    RESULT.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "comparisons": comparisons, "panel_pairs": len(pairs),
        "failed_comparisons": sum(pair["failing_views"] for pair in pairs),
        "panels_pairs_with_surviving_view": [
            pair["pair"] for pair in pairs if pair["surviving_views"]
        ],
        "minimum_blocked_laps": min(pair["minimum_blocked_laps"] for pair in pairs),
        "seconds": receipt["seconds"],
    }))


if __name__ == "__main__":
    main()
