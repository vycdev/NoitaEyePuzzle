"""W416's fixed six-line tagged substitution screen and paired controls."""

from __future__ import annotations

import csv
import json
import random
from collections import Counter
from itertools import combinations, product
from pathlib import Path
from time import perf_counter
from typing import NamedTuple

from scripts.work.W399.screen import ALPHABET, ATLAS, CSV, PANELS, RANKS
from scripts.work.W399.screen import SOURCE, digest, disjoint, extend_chart, read_atlas, write_json

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W416"
GENERATED = ROOT / "generated/work_W416"
MESSAGES = ROOT / "data/derived/messages.json"
SOURCE_SEED = 416225322
CONTROL_SEED = 41620261205
MIN_FORECAST = 4
MODES = ("contiguous", "native")


class Placement(NamedTuple):
    key: tuple
    spans: tuple
    geometry_error: tuple


def tags(line):
    return tuple((letter, int(i > 0 and letter == line[i - 1])) for i, letter in enumerate(line))


def read_verse():
    import unicodedata

    printed = SOURCE.read_text(encoding="utf-8").splitlines()
    headings = [(12530, "Kuudeskolmatta runo"), (21763, "Kahdeksasviidettä runo")]
    if any(printed[i - 1].strip() != heading for i, heading in headings):
        raise ValueError("Unexpected runo headings")
    literals = tuple(tuple(printed[i - 1].strip() for i in indices)
                     for indices in (range(13154, 13157), range(21777, 21780)))
    if literals[0][0] != "Sata silmeä maolla," or literals[1][0] != "satasilmä saa'akseni":
        raise ValueError("Unexpected first lines")
    letters = tuple(tuple("".join(c for c in unicodedata.normalize("NFC", line).upper() if c in ALPHABET)
                          for line in verse) for verse in literals)
    return literals, tuple(tuple(tags(line) for line in verse) for verse in letters)


def read_carrier():
    ranks = {panel: [] for panel in PANELS.values()}
    starts = {panel: [] for panel in PANELS.values()}
    seen = {}
    with CSV.open(encoding="utf-8", newline="") as stream:
        for record in csv.DictReader(stream):
            panel = PANELS[record["message"]]
            index, pair, rank = (int(record[field]) for field in ("index", "row_pair", "value"))
            if index != len(ranks[panel]) or not 0 <= rank < RANKS:
                raise ValueError(f"Bad trigram entry at {panel}:{index}")
            if seen.get(panel, -1) != pair:
                if pair != seen.get(panel, -1) + 1:
                    raise ValueError(f"Nonconsecutive row pair at {panel}:{index}")
                if index > 0:
                    starts[panel].append(index - 1)
                seen[panel] = pair
            ranks[panel].append(rank)
    if sum(map(len, ranks.values())) != 1036 or any(values[1] != 66 for values in ranks.values()):
        raise ValueError("Unexpected carrier framing")
    return {panel: values[1:] for panel, values in ranks.items()}, starts


def line_geometry(panel, start, lengths, seams, body_length, mode):
    if mode == "contiguous":
        starts = (start, start + lengths[0], start + lengths[0] + lengths[1])
    else:
        following = [seam for seam in seams if seam > start]
        if len(following) < 2:
            return (), "missing_boundaries"
        starts = (start, *following[:2])
    spans = tuple((panel, begin, begin + width) for begin, width in zip(starts, lengths))
    if any(begin < 0 or end > body_length for _, begin, end in spans):
        return spans, "out_of_bounds"
    if any(end > next_begin for (_, _, end), (_, next_begin, _) in zip(spans, spans[1:])):
        return spans, "line_overlap"
    return spans, ""


def placements(verses, atlas, bodies, seams):
    widths = [tuple(map(len, verse)) for verse in verses]
    for passage, legs in atlas.items():
        for reverse in (0, 1):
            order = legs[::-1] if reverse else legs
            for modes in product(MODES, repeat=2):
                geometries = [line_geometry(panel, start, lengths, seams[panel], len(bodies[panel]), mode)
                              for (panel, start, _), lengths, mode in zip(order, widths, modes)]
                spans, errors = map(tuple, zip(*geometries))
                yield Placement((passage, reverse, *modes), spans, errors)


def teacher_tokens(verses):
    return tuple(set(verse[0] + verse[1]) for verse in verses)


def opportunity_counts(verses):
    learned = set.union(*teacher_tokens(verses))
    return [sum(token in learned for token in verse[2]) for verse in verses]


def score(placement, verses, bodies):
    item = {"key": placement.key, "spans": placement.spans, "geometry_error": placement.geometry_error}
    if any(placement.geometry_error):
        return dict(item, stage="geometry")
    physical = [[bodies[panel][begin:end] for panel, begin, end in spans] for spans in placement.spans]
    delta = (physical[1][0][0] - physical[0][0][0]) % RANKS
    aligned = [physical[0], [[(rank - delta) % RANKS for rank in line] for line in physical[1]]]
    item["delta"] = delta
    training = [(token, rank) for verse, tape in zip(verses, aligned)
                for line, observed in zip(verse[:2], tape[:2]) for token, rank in zip(line, observed)]
    learned, inverse = {}, {}
    conflict = extend_chart(training, learned, inverse)
    if conflict is not None:
        return dict(item, stage="teacher", conflict=conflict)
    holdout = [list(zip(verse[2], tape[2])) for verse, tape in zip(verses, aligned)]
    item["opportunities"] = [sum(token in learned for token, _ in leg) for leg in holdout]
    item["correct"] = [sum(learned.get(token) == rank for token, rank in leg) for leg in holdout]
    conflict = extend_chart(holdout[0] + holdout[1], learned, inverse)
    if conflict is not None:
        return dict(item, stage="continuation", conflict=conflict)
    encoded = [[[(learned[token] + shift) % RANKS for token in line] for line in verse]
               for verse, shift in zip(verses, (0, delta))]
    if encoded != physical:
        raise ValueError("Full chart did not re-encode")
    stage = "hit" if min(item["correct"]) >= MIN_FORECAST else "fit_below_threshold"
    return dict(item, stage=stage, chart=sorted(learned.items()))


def summary(rows):
    hits = [row for row in rows if row["stage"] == "hit"]
    pair = next(([left["key"], right["key"]] for left, right in combinations(hits, 2)
                 if disjoint(sum(left["spans"], ()), sum(right["spans"], ()))), None)
    return {"stages": dict(Counter(row["stage"] for row in rows)), "hits": [row["key"] for row in hits],
            "disjoint_pair": pair, "score": int(bool(hits)) + int(pair is not None)}


def shuffled_line(line, rng, *, pin_s=False, exposure=()):
    repeaters = {letter for letter, repeat in line if repeat}
    groups = {}
    for letter in sorted({letter for letter, _ in line}):
        if pin_s and letter == "S":
            continue
        key = (letter in repeaters, *(tuple((letter, tag) in teacher for tag in (0, 1)) for teacher in exposure))
        groups.setdefault(key, []).append(letter)
    mapping = {}
    for originals in groups.values():
        shuffled = originals.copy()
        rng.shuffle(shuffled)
        mapping.update(zip(originals, shuffled))
    return tuple((mapping.get(letter, letter), repeat) for letter, repeat in line)


def null_source(verses, rng):
    exposure = teacher_tokens(verses)
    return tuple((shuffled_line(first, rng, pin_s=True), shuffled_line(second, rng),
                  shuffled_line(third, rng, exposure=exposure)) for first, second, third in verses)


def wrong_source(verses, rng):
    exposure = teacher_tokens(verses)
    taught = set.union(*exposure)
    wrong = []
    for first, second, third in verses:
        for _ in range(1000):
            candidate = shuffled_line(third, rng, exposure=exposure)
            if any(a != b and a in taught for a, b in zip(third, candidate)):
                wrong.append((first, second, candidate))
                break
        else:
            raise ValueError("Wrong-third calibration could not change a taught token")
    return tuple(wrong)


def plant_group(group, verses, lengths, rng):
    types = sorted({token for verse in verses for line in verse for token in line})
    for _ in range(1000):
        pinned = {(panel, 0): 66 for panel in lengths}
        forced_repeats = set()
        truth = []
        for placement in group:
            chart = dict(zip(types, rng.sample(range(RANKS), len(types))))
            delta = rng.randrange(RANKS)
            for verse, spans, shift in zip(verses, placement.spans, (0, delta)):
                for line, (panel, begin, end) in zip(verse, spans):
                    forced_repeats.update((panel, begin + i) for i in range(len(line) - 1)
                                          if line[i] == line[i + 1])
                    for position, token in zip(range(begin, end), line):
                        address = (panel, position)
                        rank = (chart[token] + shift) % RANKS
                        if address in pinned and pinned[address] != rank:
                            break
                        pinned[address] = rank
                    else:
                        continue
                    break
                else:
                    continue
                break
            else:
                truth.append({"key": placement.key, "chart": sorted(chart.items()), "delta": delta})
        actual_repeats = {(p, i) for (p, i), rank in pinned.items() if pinned.get((p, i + 1)) == rank}
        if len(truth) == len(group) and actual_repeats == forced_repeats:
            break
    else:
        raise ValueError("Cannot construct a repeat-matched synthetic packet for the chosen geometry")
    bodies = {}
    for panel, length in lengths.items():
        ranks = []
        for position in range(length):
            if (panel, position) in pinned:
                ranks.append(pinned[panel, position])
            else:
                forbidden = {ranks[-1], pinned.get((panel, position + 1))}
                ranks.append(rng.choice([rank for rank in range(RANKS) if rank not in forbidden]))
        bodies[panel] = ranks
    return bodies, truth


def run_controls(verses, menu, lengths):
    rng = random.Random(CONTROL_SEED)
    legal = [entry for entry in menu if not any(entry.geometry_error)
             and disjoint(entry.spans[0], entry.spans[1])]
    groups = [pair for pair in combinations(legal, 2)
              if disjoint(sum(pair[0].spans, ()), sum(pair[1].spans, ()))]
    groups = groups or [(entry,) for entry in legal]
    rng.shuffle(groups)
    controls = []
    for i in range(24):
        bodies, truth = plant_group(groups[i % len(groups)], verses, lengths, rng)
        wrong = wrong_source(verses, rng)
        positive = [score(entry, verses, bodies) for entry in menu]
        negative = [score(entry, wrong, bodies) for entry in menu]
        positive_summary, negative_summary = summary(positive), summary(negative)
        all_plants_hit = set(t["key"] for t in truth) <= set(positive_summary["hits"])
        controls.append({"id": i + 1, "bodies": bodies, "truth": truth, "wrong_source": wrong,
                         "positive_summary": positive_summary, "negative_summary": negative_summary,
                         "positive": positive, "negative": negative,
                         "passed": all_plants_hit and positive_summary["score"] >= len(truth)})
    return len(groups), controls


def main():
    start = perf_counter()
    literals, verses = read_verse()
    bodies, seams = read_carrier()
    atlas = read_atlas()
    menu = list(placements(verses, atlas, bodies, seams))
    eye = [score(entry, verses, bodies) for entry in menu]
    observed = summary(eye)
    group_count, controls = run_controls(verses, menu, {p: len(tape) for p, tape in bodies.items()})
    positive_count = sum(packet["passed"] for packet in controls)
    negative_count = sum(bool(packet["negative_summary"]["score"]) for packet in controls)
    rng = random.Random(SOURCE_SEED)
    nulls = []
    for _ in range(399):
        decoy = null_source(verses, rng)
        nulls.append({"source": decoy, "summary": summary([score(entry, decoy, bodies) for entry in menu])})
    tail_hits = 1 + sum(menu["summary"]["score"] >= observed["score"] for menu in nulls)
    strict_feasible = all(a != b for verse in verses for line in verse for a, b in zip(line, line[1:]))
    candidate = (strict_feasible and observed["score"] == 2 and positive_count >= 18
                 and negative_count <= 2 and tail_hits <= 20)
    control_file = GENERATED / "controls.json"
    null_file = GENERATED / "nulls.json"
    write_json(control_file, controls)
    write_json(null_file, nulls)
    result = {
        "input_sha256": {str(path.relative_to(ROOT)): digest(path) for path in (SOURCE, ATLAS, CSV, MESSAGES)},
        "bulk": {path.name: {"sha256": digest(path), "bytes": path.stat().st_size} for path in (control_file, null_file)},
        "seams": seams, "literals": literals, "tokens": verses, "opportunities": opportunity_counts(verses),
        "rows": eye, "observed": observed, "menu_size": len(menu),
        "eligible_control_groups": group_count, "positive_hits": positive_count, "negative_hits": negative_count,
        "null_scores": dict(Counter(menu["summary"]["score"] for menu in nulls)), "p_inclusive": tail_hits / 400,
        "strict_no_double_controls_feasible": strict_feasible, "candidate_before_replay": candidate, "runtime_seconds": perf_counter() - start,
    }
    write_json(RESULTS / "PRIMARY.json", result)
    print(json.dumps({key: result[key] for key in ("opportunities", "observed", "positive_hits", "negative_hits",
                                                  "null_scores", "p_inclusive", "runtime_seconds")}, indent=2))


if __name__ == "__main__":
    main()
