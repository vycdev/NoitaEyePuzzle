#!/usr/bin/env python3
"""Verify the exact combined distance for one alignment slip and arbitrary aliases."""

from collections import Counter
from itertools import groupby
import json
from time import perf_counter

import inputs
import replay
from homophones import tiny_controls
from repairs import Alignment, EDITS, aligned_length, carrier_lengths, coordinate_replay, positions
from screen import SOURCE, SPACES, encoding, utc


OUT = inputs.ROOT / "results/work/W281/slip_homophones.json"


def distance(tags, glyphs):
    pairs = Counter(zip(glyphs, tags))
    best = {}
    for (glyph, _), n in pairs.items():
        best[glyph] = max(best.get(glyph, 0), n)
    return len(tags) - sum(best.values())


def independent(tags, glyphs):
    pairs = sorted((glyph, i) for i, glyph in enumerate(glyphs))
    total = 0
    for _, group in groupby(pairs, key=lambda x: x[0]):
        occurrences = [tags[i] for _, i in group]
        total += len(occurrences) - max(occurrences.count(tag) for tag in occurrences)
    return total


def run(frames, forms, edit):
    minimum = None
    ties = []
    histogram = Counter()
    for p, cells in frames.items():
        for spaces, (tags, cut, _) in forms.items():
            width, slips = carrier_lengths(len(tags), edit)
            for gap in (0, 1):
                span = width + gap
                for start in range(inputs.MASK, len(cells) - span + 1):
                    for slip in slips:
                        frame = Alignment(p, spaces, start, gap, edit, slip)
                        layout = positions(frame, cut, len(tags), span)
                        checked, omitted = coordinate_replay(frame, cut, len(tags), span)
                        assert len(layout) == aligned_length(len(tags), edit) and layout == checked
                        chars = [tags[token] for token, _ in layout]
                        glyphs = [cells[i]["value"] for _, i in layout]
                        moves = distance(chars, glyphs)
                        assert moves == independent(chars, glyphs)
                        histogram[moves] += 1
                        if minimum is None or moves < minimum:
                            minimum, ties = moves, []
                        if moves == minimum:
                            ties.append(dict(vars(frame), omitted_body_cells=omitted))
    return {"minimum_replacements": minimum, "ties": ties, "histogram": histogram}


def main():
    begun = utc()
    timer = perf_counter()
    controls = tiny_controls()
    receipts, messages, atlas, physical = inputs.load()
    _, checked, _ = replay.coordinates(messages, atlas)
    assert physical == checked
    forms = {s: encoding(SOURCE, s, "tagged") for s in SPACES}
    results = {}
    for edit in EDITS:
        results[edit] = run(checked, forms, edit)
        print(edit, results[edit]["minimum_replacements"], utc(), flush=True)
    report = {
        "started_utc": begun, "ended_utc": utc(), "wall_seconds": perf_counter() - timer,
        "inputs": receipts, "tiny_checks": controls, "results": results,
    }
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
