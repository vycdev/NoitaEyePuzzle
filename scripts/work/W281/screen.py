#!/usr/bin/env python3
"""Screen the two fixed Volume II clauses with a held-out continuation."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
import json
import random
import subprocess
from time import perf_counter
import unicodedata

import inputs
import replay


HEAD = "SEITSEMÄN PÄIVÄÄ JA SEITSEMÄN YÖTÄ"
TAIL = "VERESTÄ MUODOSTUI ELÄMÄ JA KUOLEMA"
SPACES = (False, True)
LAWS = ("tagged", "stationary")
N_SHUFFLES = 199
DECOY_SEED = 20261204281
PLANT_SEED = 281901
OUT = inputs.ROOT / "results/work/W281/primary.json"


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def normalize(text):
    return unicodedata.normalize("NFC", unicodedata.normalize("NFC", text).upper())


SOURCE = tuple(map(normalize, (HEAD, TAIL)))


def encoding(source, spaces, law):
    head, tail = source
    if not spaces:
        head, tail = head.replace(" ", ""), tail.replace(" ", "")
    text = head + tail
    previous = None
    tags = []
    for char in text:
        tags.append((char, int(law == "tagged" and char == previous)))
        previous = char
    assert tuple(tags) == replay.tags(text, law == "tagged")
    return tuple(tags), len(head), len(tail)


@dataclass(frozen=True)
class Frame:
    panel: str
    spaces: bool
    start: int
    gap: int
    cut: int
    tail_length: int

    @property
    def seam(self):
        return self.start + self.cut

    @property
    def tail_start(self):
        return self.seam + self.gap

    def positions(self):
        return tuple(range(self.start, self.seam)) + tuple(range(self.tail_start, self.tail_start + self.tail_length))


@dataclass(frozen=True)
class Fit:
    head_exact: bool
    conflict: tuple
    forecast: tuple = ()
    forecast_tags: int = 0
    forecast_hits: int = 0

    @property
    def qualifies(self):
        return self.conflict is None and len(self.forecast) >= 6 and self.forecast_tags >= 3


def bind(equations, forward, inverse, first, last):
    for i in range(first, last):
        tag, glyph = equations[i]
        if tag in forward:
            previous_glyph, j = forward[tag]
            if previous_glyph != glyph:
                return j, i, "tag"
        if glyph in inverse:
            previous_tag, j = inverse[glyph]
            if previous_tag != tag:
                return j, i, "glyph"
        forward.setdefault(tag, (glyph, i))
        inverse.setdefault(glyph, (tag, i))
    return None


def compare(tags, observed, cut):
    assert len(tags) == len(observed)
    equations = tuple(zip(tags, observed))
    forward, inverse = {}, {}
    conflict = bind(equations, forward, inverse, 0, cut)
    if conflict:
        return Fit(False, conflict)
    forecast = tuple(i for i in range(cut, len(tags)) if tags[i][0] != " " and tags[i] in forward)
    forecast_tags = len({tags[i] for i in forecast})
    forecast_hits = sum(forward[tags[i]][0] == observed[i] for i in forecast)
    # Extend copies only after evaluating the precommitted forecast.
    conflict = bind(equations, forward.copy(), inverse.copy(), cut, len(tags))
    return Fit(True, conflict, forecast, forecast_tags, forecast_hits)


def frames_for(physical, starts, seams):
    frames, counts = [], Counter()
    for panel, offsets in starts.items():
        for start in offsets:
            for spaces in SPACES:
                _, cut, tail = encoding(SOURCE, spaces, "tagged")
                for gap in (0, 1):
                    frame = Frame(panel, spaces, start, gap, cut, tail)
                    if frame.tail_start + tail > len(physical[panel]):
                        counts["out_of_bounds"] += 1
                    elif gap and not {frame.seam, frame.tail_start}.intersection(seams[panel]):
                        counts["seam_ineligible"] += 1
                    else:
                        counts["legal"] += 1
                        frames.append(frame)
    return frames, counts


def preflight():
    tags = tuple((char, 0) for char in "ABA")
    observed = (7, 7, 9)
    result = compare(tags, observed, 2)
    assert result.conflict == (0, 1, "glyph")
    replay.check(tags, observed, 2, result)

    tags, cut, _ = encoding(SOURCE, False, "tagged")
    glyphs = dict(zip(dict.fromkeys(tags), range(83)))
    observed = tuple(glyphs[tag] for tag in tags)
    result = compare(tags, observed, cut)
    assert result.qualifies
    replay.check(tags, observed, cut, result)
    stationary, _, _ = encoding(SOURCE, False, "stationary")
    control = compare(stationary, observed, cut)
    assert control.conflict[2] == "tag"
    replay.check(stationary, observed, cut, control)


def exercise(frames, lengths):
    rng = random.Random(PLANT_SEED)
    counts = Counter()
    for frame in frames:
        for law in LAWS:
            tags, _, _ = encoding(SOURCE, frame.spaces, law)
            alphabet = list(dict.fromkeys(tags))
            draw = rng.sample(range(83), len(alphabet) + 1)
            chart, unused = dict(zip(alphabet, draw)), draw[-1]
            positions = frame.positions()
            body = [rng.randrange(83) for _ in range(lengths[frame.panel])]
            for pos, tag in zip(positions, tags):
                body[pos] = chart[tag]
            observed = tuple(body[pos] for pos in positions)
            if law == "tagged":
                assert all(a != b for a, b in zip(observed, observed[1:]))
            clean = compare(tags, observed, frame.cut)
            assert clean.qualifies
            replay.check(tags, observed, frame.cut, clean)
            k = clean.forecast[0]
            body[positions[k]] = unused
            broken = tuple(body[pos] for pos in positions)
            negative = compare(tags, broken, frame.cut)
            assert negative.head_exact and negative.conflict[1:] == (k, "tag")
            replay.check(tags, broken, frame.cut, negative)
            counts[law] += 1
    return counts


def adjacent(text):
    return tuple(i for i in range(1, len(text)) if text[i] == text[i - 1])


def decoys(rng):
    words = " ".join(SOURCE).split()
    split = len(SOURCE[0].split())
    fixed = {i for i, word in enumerate(words) if word == "SEITSEMÄN"}
    by_length = defaultdict(list)
    for i, word in enumerate(words):
        if i not in fixed:
            by_length[len(word)].append(i)
    joined_adjacent = adjacent("".join(words))
    stats = Counter()
    for _ in range(N_SHUFFLES):
        while True:
            stats["word_order_proposals"] += 1
            draw = list(words)
            for slots in by_length.values():
                donors = list(slots)
                rng.shuffle(donors)
                for slot, i in zip(slots, donors):
                    original = words[i]
                    letters = list(original)
                    while True:
                        stats["letter_order_proposals"] += 1
                        rng.shuffle(letters)
                        permuted = "".join(letters)
                        if adjacent(permuted) == adjacent(original):
                            break
                    assert Counter(permuted) == Counter(original)
                    draw[slot] = permuted
            if adjacent("".join(draw)) == joined_adjacent:
                break
        assert [len(word) for word in draw] == [len(word) for word in words]
        assert all(draw[i] == words[i] for i in fixed)
        yield (" ".join(draw[:split]), " ".join(draw[split:])), dict(stats)


def run_menu(source, frames, observed, retain=False):
    forms = {(spaces, law): encoding(source, spaces, law)[0]
             for spaces in SPACES for law in LAWS}
    counts = {law: Counter() for law in LAWS}
    records = []
    for frame in frames:
        for law in LAWS:
            tags = forms[frame.spaces, law]
            fit = compare(tags, observed[frame], frame.cut)
            replay.check(tags, observed[frame], frame.cut, fit)
            count = counts[law]
            count["evaluated"] += 1
            count["head_exact"] += fit.head_exact
            count["full_exact"] += fit.conflict is None
            count["qualified"] += fit.qualifies
            if retain:
                records.append((frame, law, tags, fit))
    return counts, records


def record_trial(frame, law, tags, fit, physical, origin):
    positions = frame.positions()
    cells = physical[frame.panel]
    witness = None
    if fit.conflict:
        j, i, relation = fit.conflict
        witness = {
            "relation": relation,
            "aligned_indices": [j, i],
            "body_positions": [positions[j], positions[i]],
            "tags": [tags[j], tags[i]],
            "glyphs": [cells[positions[j]]["value"], cells[positions[i]]["value"]],
            "physical_pupils": [cells[positions[j]]["coordinates"], cells[positions[i]]["coordinates"]],
        }
    return {
        "panel": frame.panel,
        "spaces": frame.spaces,
        "gap": frame.gap,
        "source_membership": origin,
        "start_pupils": cells[frame.start]["coordinates"],
        "law": law,
        "head": [frame.start, frame.seam],
        "tail": [frame.tail_start, positions[-1] + 1],
        "skipped": cells[frame.seam] if frame.gap else None,
        "head_exact": fit.head_exact,
        "qualified": fit.qualifies,
        "forecast_cells": len(fit.forecast),
        "forecast_hits": fit.forecast_hits,
        "forecast_tags": fit.forecast_tags,
        "first_conflict": witness,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preflight", action="store_true", help="run only target-free sanity checks")
    args = parser.parse_args()
    begin = utc()
    clock = perf_counter()
    preflight()
    if args.preflight:
        print("W281 preflight passed", utc())
        return
    receipts, messages, atlas, physical = inputs.load()
    seams = inputs.row_starts(physical)
    starts = inputs.start_sources(seams, atlas)
    other_seams, other_physical, other_starts = replay.coordinates(messages, atlas)
    assert (seams, physical, starts) == (other_seams, other_physical, other_starts)
    frames, geometry_counts = frames_for(physical, starts, seams)
    lengths = {space: encoding(SOURCE, space, "tagged")[1:] for space in SPACES}
    assert {(f.panel, f.spaces, f.start, f.gap) for f in frames} == replay.placements(
        other_physical, other_starts, lengths)
    plant_counts = exercise(frames, {panel: len(cells) for panel, cells in physical.items()})

    observed = {frame: tuple(other_physical[frame.panel][i]["value"] for i in frame.positions())
                for frame in frames}
    eye_counts, eye_records = run_menu(SOURCE, frames, observed, retain=True)
    eye_trials = [record_trial(frame, law, tags, fit, other_physical, starts[frame.panel][frame.start])
                  for frame, law, tags, fit in eye_records]
    decoy_trials = []
    for source, decoy_rng_counts in decoys(random.Random(DECOY_SEED)):
        counts, _ = run_menu(source, frames, observed)
        decoy_trials.append({"clauses": source, "counts": counts})
    tails = {law: (1 + sum(draw["counts"][law]["qualified"] >= eye_counts[law]["qualified"]
                           for draw in decoy_trials)) / (1 + len(decoy_trials)) for law in LAWS}
    report = {
        "started_utc": begin,
        "ended_utc": utc(),
        "wall_seconds": perf_counter() - clock,
        "inputs": receipts,
        "lengths": {"spaced" if k else "joined": v for k, v in lengths.items()},
        "post_mask_start_sources": starts,
        "row_pair_seams": {p: sorted(s) for p, s in seams.items()},
        "geometry_counts": geometry_counts,
        "plants_and_mutants_per_law": plant_counts,
        "eye_counts": eye_counts,
        "eye_trials": eye_trials,
        "decoy_seed": DECOY_SEED,
        "plant_seed": PLANT_SEED,
        "decoy_rng_counts": decoy_rng_counts,
        "decoy_trials": decoy_trials,
        "inclusive_tails": tails,
    }
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in ("geometry_counts", "plants_and_mutants_per_law",
                                                   "eye_counts", "inclusive_tails", "wall_seconds")}, indent=2))


if __name__ == "__main__":
    main()
