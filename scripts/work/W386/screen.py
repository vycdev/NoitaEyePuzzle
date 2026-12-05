#!/usr/bin/env python3
"""Seal the title version spaces, then score the music hint under the same chart."""

import argparse
from collections import Counter, defaultdict
import csv
from functools import lru_cache
import gzip
import hashlib
from itertools import product
import json
from pathlib import Path
import random
import subprocess
import time

from join import SharedChartJoin


ROOT = Path(__file__).resolve().parents[3]
GEN = ROOT / "generated/work_W386"
RESULTS = ROOT / "results/work/W386"
PANELS = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
TITLE = ("A", "CUNNING", "CONTRAPTION")
HINT = ("THE", "SECRET", "LIES", "IN", "MUSIC")
MODELS = ("letter", "bounded")
TRACKS = ("immediate", "row")
STARTS = (0, 1)


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def compact(value):
    return json.dumps(value, separators=(",", ":"), sort_keys=True)


def digest(path):
    with path.open("rb") as handle:
        checksum = hashlib.sha256()
        for block in iter(lambda: handle.read(1 << 20), b""):
            checksum.update(block)
    return checksum.hexdigest()


def write(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def load_csv():
    cells = defaultdict(list)
    row_pairs = defaultdict(list)
    with (ROOT / "data/derived/trigrams.csv").open(newline="") as handle:
        for row in csv.DictReader(handle):
            name, idx, pair = row["message"], int(row["index"]), int(row["row_pair"])
            assert idx == len(cells[name])
            cells[name].append(int(row["value"]))
            row_pairs[name].append(pair)
    assert set(cells) == set(PANELS)
    assert all(cells[name][1] == 66 and row_pairs[name][0] == 0 for name in PANELS)
    bodies = [cells[name][1:] for name in PANELS]
    assert sum(map(len, bodies)) == 1027
    starts = [[i - 1 for i in range(1, len(cells[name]))
               if row_pairs[name][i] != row_pairs[name][i - 1]] for name in PANELS]
    return bodies, starts


def word_cuts(word):
    if not word:
        yield ()
    for width in range(1, min(3, len(word)) + 1):
        for rest in word_cuts(word[width:]):
            yield (word[:width],) + rest


def shape(values):
    ranks = {}
    return tuple(ranks.setdefault(value, len(ranks)) for value in values)


def width_range(words):
    return range(sum((len(word) + 2) // 3 for word in words), sum(map(len, words)) + 1)


def spans(body, start, words):
    return (tuple(body[start:start + width]) for width in width_range(words)
            if start + width <= len(body))


def catalogue(words, requested):
    """Keep only cut sequences that can be read under an injective chart."""
    cuts = defaultdict(list)
    if not requested:
        return cuts
    for by_word in product(*(tuple(word_cuts(word)) for word in words)):
        units = sum(by_word, ())
        signature = shape(units)
        if signature in requested:
            cuts[signature].append(units)
    return cuts


def seal_case(case):
    title = case["title"]
    bodies = case["bodies"]
    requested = {shape(glyphs) for body in bodies for start in STARTS
                 for glyphs in spans(body, start, title)}
    by_shape = catalogue(title, requested)
    rows = []
    for panel, body in enumerate(bodies):
        for start in STARTS:
            space = sorted(cut for glyphs in spans(body, start, title)
                           for cut in by_shape.get(shape(glyphs), ()))
            for model in MODELS:
                cuts = space if model == "bounded" else [
                    cut for cut in space if len(cut) == sum(map(len, title))]
                common = None
                for cut in cuts:
                    bindings = set(zip(cut, body[start:start + len(cut)]))
                    common = bindings if common is None else common & bindings
                    if not common:
                        break
                rows.append(dict(panel=panel, start=start, model=model, forced=sorted(common or ()),
                                 cuts=cuts))
    return dict(id=case["id"], rows=rows)


def next_starts(row_starts, end):
    yield "immediate", end
    target = next((value for value in row_starts if value >= end), None)
    if target is not None and target < 32:
        yield "row", target


def transfer_views(bodies, starts=STARTS):
    return [(panel, start, tuple(body[start:])) for panel, body in enumerate(bodies) for start in starts]


def common_length(first, second, limit):
    for index, (a, b) in enumerate(zip(first[:limit], second[:limit])):
        if a != b:
            return index
    return min(len(first), len(second), limit)


def build_hint_views(case, sealed, transfers_only):
    hint = case["hint"]
    minimum, maximum = min(width_range(hint)), max(width_range(hint))
    bodies = case["bodies"]
    targets = transfer_views(bodies)
    starts_by_row = {}
    views = {}
    for row in sealed["rows"]:
        panel, start = row["panel"], row["start"]
        keys = set()
        for width in {len(cut) for cut in row["cuts"]}:
            for track, offset in next_starts(case["row_starts"][panel], start + width):
                keys.add((width, track, offset))
                if (panel, offset) not in views:
                    basis = tuple(bodies[panel][offset:])
                    terms = [(target, shift, common_length(basis, view, maximum))
                             for target, shift, view in targets if panel != target]
                    terms = [(target, shift, count) for target, shift, count in terms
                             if count >= minimum]
                    views[panel, offset] = (terms, min(maximum, len(basis)))
        starts_by_row[panel, start, row["model"]] = sorted(keys)
    requested = set()
    for (panel, offset), (terms, longest) in views.items():
        if transfers_only:
            longest = max((count for _, _, count in terms), default=0)
        for width in range(minimum, longest + 1):
            requested.add(shape(bodies[panel][offset:offset + width]))
    return starts_by_row, views, catalogue(hint, requested)


@lru_cache(maxsize=16384)
def source_words(hint, cut):
    words = []
    cell = 0
    for word_index, word in enumerate(hint):
        length = 0
        while length < len(word):
            length += len(cut[cell])
            words.append(word_index)
            cell += 1
        assert length == len(word)
    return tuple(words)


def extensions(hint, body, offset, model, maximum, available, forced):
    for width in range(min(width_range(hint)), maximum + 1):
        glyphs = body[offset:offset + width]
        for cut in available.get(shape(glyphs), ()):
            if model == "letter" and len(cut) != sum(map(len, hint)):
                continue
            chart = dict(zip(glyphs, cut))
            positions = [i for i, pair in enumerate(zip(cut, glyphs)) if pair in forced]
            hosted = defaultdict(set)
            words = source_words(hint, cut)
            for i in positions:
                hosted[cut[i]].add(words[i])
            reuse = any(len(word_set) > 1 for word_set in hosted.values())
            yield cut, chart, positions, reuse


def row_stats():
    return dict(title_placements=0, title_cuts=0, title_forced_shared_max=0,
                local=0, local_rows=0, transfer=0, transfer_rows=0,
                local_peak=0, transfer_peak=0, qualified=0, score=0)


def evaluate(case, sealed, transfers_only=False):
    bodies, hint = case["bodies"], tuple(case["hint"])
    starts_by_row, views, available = build_hint_views(case, sealed, transfers_only)
    hint_units = {word[pos:pos + width] for word in hint for pos in range(len(word))
                  for width in range(1, min(3, len(word) - pos) + 1)}
    totals = {model: row_stats() for model in MODELS}
    best = {}
    locations = []
    for row in sealed["rows"]:
        if not row["cuts"]:
            continue
        panel, start, model = row["panel"], row["start"], row["model"]
        counts = totals[model]
        counts["title_placements"] += 1
        counts["title_cuts"] += len(row["cuts"])
        forced = {tuple(pair) for pair in row["forced"]}
        shared = len({unit for unit, _ in forced} & hint_units)
        counts["title_forced_shared_max"] = max(counts["title_forced_shared_max"], shared)
        by_width = defaultdict(list)
        for cut in row["cuts"]:
            by_width[len(cut)].append(tuple(cut))
        joins = {}
        observations = {}
        for width, track, offset in starts_by_row[panel, start, model]:
            terms, maximum = views[panel, offset]
            if transfers_only:
                maximum = max((count for _, _, count in terms), default=0)
                if maximum < min(width_range(hint)):
                    continue
            local_count = transfer_count = qualifying = 0
            for hc, chart, positions, reuse in extensions(
                    hint, bodies[panel], offset, model, maximum, available, forced):
                receivers = [(target, shift) for target, shift, count in terms if count >= len(hc)]
                if transfers_only and not receivers:
                    continue
                if width not in joins:
                    joins[width] = SharedChartJoin(bodies[panel][start:start + width],
                                                   by_width[width], hint_units)
                compatible, tc = joins[width].match(chart)
                if not compatible:
                    continue
                local_count += compatible
                transfer_count += compatible * len(receivers)
                qualifying += compatible * len(receivers) * (reuse and len(positions) >= 4)
                counts["local_peak"] = max(counts["local_peak"], len(positions))
                events = [("local", None)]
                if receivers:
                    counts["score"] = max(counts["score"], len(positions) if reuse else 0)
                    counts["transfer_peak"] = max(counts["transfer_peak"], len(positions))
                    events.append(("transfer", min(receivers)))
                for kind, receiver in events:
                    value = (len(positions) if reuse else 0, len(positions),
                             len({hc[i] for i in positions}))
                    name = f"{model}_{kind}"
                    location = (panel, start, track, offset, tc, hc, receiver)
                    rank = tuple(-n for n in value), location
                    if name in best and rank >= best[name][0]:
                        continue
                    tpairs = set(zip(tc, bodies[panel][start:start + width]))
                    hpairs = {(unit, glyph) for glyph, unit in chart.items()}
                    best[name] = (rank, dict(
                        panel=panel, title_start=start, track=track, hint_start=offset,
                        title_cut=tc, hint_cut=hc, receiver=receiver, word_reuse=reuse,
                        forecast_cells=positions, forced=row["forced"], distinct=value[2],
                        chart=sorted(tpairs | hpairs)))
            counts["local"] += local_count
            counts["transfer"] += transfer_count
            counts["qualified"] += qualifying
            counts["local_rows"] += bool(local_count)
            counts["transfer_rows"] += bool(transfer_count)
            if local_count:
                observations[width, track, offset] = (local_count, transfer_count, qualifying)
        if observations and not transfers_only:
            locations.append(dict(panel=panel, start=start, model=model,
                                  counts=[(*key, *row) for key, row in observations.items()]))
    return dict(id=case["id"], totals=totals, best={name: row for name, (_, row) in best.items()},
                locations=locations, score=max(value["score"] for value in totals.values()))


def case_record(tag, bodies, row_starts, title=TITLE, hint=HINT):
    return dict(id=tag, title=title, hint=hint, bodies=bodies, row_starts=row_starts)


def qualify_plants():
    ss = tuple("".join(TITLE))
    hs = tuple("".join(HINT))
    cuts = (
        ("letter", ss, hs),
        ("narrow", ("A", "C", "U", "N", "NI", "N", "G") + tuple(TITLE[2]), hs),
        ("mixed", ("A", "C", "U", "NN", "I", "N", "G", "C", "O", "N", "T", "R",
                   "AP", "T", "I", "O", "N"), tuple("THESECRETLIES") + ("IN",) + tuple("MUSIC")),
    )
    rng = random.Random(386024)
    for scheme, title, hint in cuts:
        assert "".join(title) == "".join(TITLE) and "".join(hint) == "".join(HINT)
        for no, (start, track, target_start) in enumerate(product(STARTS, TRACKS, STARTS)):
            panel, target = no, (no + 3) % 9
            packet = [[rng.randrange(83) for _ in range(64)] for _ in PANELS]
            row_starts = [[22, 44] for _ in PANELS]
            locations = dict(next_starts(row_starts[panel], start + len(title)))
            offset = locations[track]
            units = sorted(set(title) | set(hint))
            chart = dict(zip(units, rng.sample(range(83), len(units))))
            title_glyphs, hint_glyphs = ([chart[unit] for unit in cut] for cut in (title, hint))
            packet[panel][start:start + len(title)] = title_glyphs
            packet[panel][offset:offset + len(hint)] = hint_glyphs
            packet[target][target_start:target_start + len(hint)] = hint_glyphs
            for kind in ("positive", "split", "merge"):
                tag = f"{scheme}:{no}:{kind}"
                bodies = [body.copy() for body in packet]
                if kind == "split":
                    index = next(i for i, unit in enumerate(hint) if hint.count(unit) > 1)
                    bodies[target][target_start + index] = min(set(range(83)) - set(chart.values()))
                elif kind == "merge":
                    index = next(i for i, unit in enumerate(hint) if unit != hint[0])
                    bodies[target][target_start + index] = hint_glyphs[0]
                yield dict(case_record(tag, bodies, row_starts), truth=dict(
                    title=title, hint=hint, chart=chart, panel=panel, start=start, track=track,
                    local=offset, target=target, target_start=target_start, kind=kind))


def shuffle_text(words, rng):
    shuffled = []
    for word in words:
        letters = list(word)
        rng.shuffle(letters)
        shuffled.append("".join(letters))
    return shuffled


def stage_cases(stage):
    if stage == "plants":
        yield from qualify_plants()
        return
    bodies, rows = load_csv()
    rng = random.Random(386399)
    yield case_record("eye", bodies, rows)
    for i in range(399):
        yield case_record(f"shuffle:{i}", bodies, rows,
                          shuffle_text(TITLE, rng), shuffle_text(HINT, rng))


def run(stage, resume, budget):
    started, before = utc(), time.process_time()
    cohort = list(stage_cases(stage))
    seal_path = GEN / f"{stage}_title_seal.jsonl.gz"
    if resume:
        receipt = json.loads((RESULTS / f"{stage}_seal.json").read_text())
        assert receipt["cases"] == len(cohort) and digest(seal_path) == receipt["sha256"]
    else:
        with gzip.open(seal_path, "wt", encoding="utf-8") as handle:
            for case in cohort:
                if time.process_time() - before > budget:
                    raise TimeoutError("title stage CPU cap")
                handle.write(compact(seal_case(case)) + "\n")
        receipt = dict(stage=stage, started=started, sealed=utc(), cases=len(cohort),
                       title_cpu=time.process_time() - before, bytes=seal_path.stat().st_size,
                       sha256=digest(seal_path))
        write(RESULTS / f"{stage}_seal.json", receipt)
    rows = []
    with gzip.open(seal_path, "rt", encoding="utf-8") as handle:
        for case, line in zip(cohort, handle):
            if time.process_time() - before > budget:
                raise TimeoutError("hint stage CPU cap")
            title = json.loads(line)
            assert title["id"] == case["id"]
            null = case["id"].startswith("shuffle:")
            row = evaluate(case, title, transfers_only=case["id"] != "eye")
            if null:
                row = {key: row[key] for key in ("id", "score", "totals")}
            if stage == "plants":
                truth = case["truth"]
                title_glyphs = [truth["chart"][unit] for unit in truth["title"]]
                hint_glyphs = [truth["chart"][unit] for unit in truth["hint"]]
                body = case["bodies"][truth["panel"]]
                receiver = case["bodies"][truth["target"]]
                assert body[truth["start"]:truth["start"] + len(title_glyphs)] == title_glyphs
                assert body[truth["local"]:truth["local"] + len(hint_glyphs)] == hint_glyphs
                copied = receiver[truth["target_start"]:truth["target_start"] + len(hint_glyphs)]
                assert (copied == hint_glyphs) == (truth["kind"] == "positive")
                row["truth"] = truth
            rows.append(row)
    assert len(rows) == len(cohort) and digest(seal_path) == receipt["sha256"]
    result = dict(receipt, grade_started=started if resume else receipt["sealed"], finished=utc(),
                  cpu=time.process_time() - before + (receipt["title_cpu"] if resume else 0),
                  grade_resumed=resume, rows=rows)
    if stage == "main":
        result["null_scores"] = dict(Counter(row["score"] for row in rows[1:]))
        result["inclusive_numerator"] = 1 + sum(row["score"] >= rows[0]["score"] for row in rows[1:])
        result["inclusive_denominator"] = len(rows)
    write(RESULTS / f"{stage}.json", result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("plants", "main"))
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--budget", type=int, default=1200)
    args = parser.parse_args()
    run(args.stage, args.resume, args.budget)
