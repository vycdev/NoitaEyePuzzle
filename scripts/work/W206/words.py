"""Preserve normalized word slots and inventories while shuffling order."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import gzip
import json
from itertools import combinations
from math import factorial, log2, prod
import random
from time import perf_counter

import clock_control as clock
import literal
import prose
import replay
import screen
import transitions

WIDTHS = (6, 7, 8, 9, 10)
SIZE = 32


def stream(language, role):
    return random.Random(f"W206:words:{language}:{role}")


def word_plans(rank_rows, layouts, spaces):
    result = []
    for row, layout, space in zip(rank_rows, layouts, spaces):
        groups = defaultdict(list)
        for span in transitions.runs(layout):
            cuts = [i for i in span if row[i] == space]
            for a, b in zip(cuts, cuts[1:]):
                if b - a > 1:
                    groups[b - a - 1].append((a + 1, row[a + 1:b]))
        result.append(dict(groups))
    return result


def draw(parent, plans, rng):
    for attempt in range(1, screen.CAP + 1):
        output = []
        for body, groups in zip(parent, plans):
            trial = bytearray(body)
            for width, words in groups.items():
                changed = [word for _, word in words]
                rng.shuffle(changed)
                for (start, _), replacement in zip(words, changed):
                    trial[start:start + width] = bytes((value + start + j) % 83
                                                       for j, value in enumerate(replacement))
            assert screen.no_doubles(trial)
            output.append(bytes(trial))
        if set().union(*output) == screen.GLYPH_SET:
            return output, attempt
    return None, screen.CAP


def score(packet, positions, spaces):
    counts = [0] * len(WIDTHS)
    for row, address_lists, space in zip(packet, positions, spaces):
        for j, (width, starts) in enumerate(zip(WIDTHS, address_lists)):
            groups = defaultdict(list)
            for a in starts:
                word = row[a:a + width]
                if not any(x != space and y == space and z != space for x, y, z in zip(word, word[1:], word[2:])):
                    continue
                counts[j] += sum(a - b >= width for b in groups[word])
                groups[word].append(a)
    return counts


def case(language, index, spec, text, layouts, positions):
    row = clock.parent_record(language, index, spec, text, layouts, seed_fn=stream)
    if row["status"] != "ok":
        return row
    parent = tuple(bytes(body) for body in row.pop("edited"))
    ranks = clock.inverse(parent)
    spaces = [bank[-1] for bank in row["rank_images"]]
    groups = word_plans(ranks, layouts, spaces)
    size = 1
    movable_slots = 0
    for group in groups:
        for words in group.values():
            multiplicities = Counter(word for _, word in words)
            size *= factorial(len(words)) // prod(factorial(n) for n in multiplicities.values())
            if len(multiplicities) > 1:
                movable_slots += len(words)
    rng = stream(language, f"packet:{index}:shuffle")
    vector_base = score(ranks, positions, spaces)
    samples, vectors, attempts = [], [], 0
    for _ in range(literal.DRAWS):
        sample, count = draw(parent, groups, rng)
        attempts += count
        if sample is None:
            row["status"] = "fiber_cap"
            break
        samples.append(literal.pack(sample))
        vectors.append(score(clock.inverse(sample), positions, spaces))
    row.update(parent=literal.pack(parent), samples=samples, sample_vectors=vectors, attempts=attempts,
               spaces=spaces, unfilt_fiber_log2=log2(size), unfilt_fiber_size=size, movable_slots=movable_slots,
               plant_vector=vector_base)
    if row["status"] == "ok":
        bank = [sum(v) for v in vectors[1:]]
        pseudo = literal.unpack(samples[0])
        row["result"] = {
            "authentic_tail": 1 + sum(n >= sum(vector_base) for n in bank),
            "pseudo_parent_tail": 1 + sum(n >= sum(vectors[0]) for n in bank),
            "moved_sites": sum(a != b for p, q in zip(parent, pseudo) for a, b in zip(p, q)),
        }
    return row


def run():
    start = screen.utc()
    tick = perf_counter()
    layouts = screen.make_layout(screen.read_canonical())
    positions = literal.opportunities(layouts, WIDTHS)
    compact = {"started_utc": start, "editions": {}}
    bulk = {}
    for language in screen.ALPHABETS:
        chapters, source = prose.chapters(language)
        alphabet = screen.ALPHABETS[language]
        text = [bytes(alphabet.index(c) for c in chapter) for chapter in chapters]
        specs, available = screen.tile_windows(language, text, "tile", range(len(text)), count=2 * SIZE,
                                               seed_fn=prose.stream)
        rows = [case(language, j, spec, text, layouts, positions) for j, spec in enumerate(specs[SIZE:])]
        valid = [row for row in rows if row["status"] == "ok"]
        movement = [row["result"]["moved_sites"] for row in valid]
        hits = sum(row["result"]["authentic_tail"] <= 10 for row in valid)
        controls = sum(row["result"]["pseudo_parent_tail"] <= 10 for row in valid)
        compact["editions"][language] = {
            "source": source, "available_tiles": available,
            "scores": {"authentic": hits, "pseudo_parent": controls, "total": len(valid),
                       "mobile": sum(n >= 112 for n in movement),
                       "movement_range": [min(movement, default=None), max(movement, default=None)],
                       "pass": len(valid) == SIZE and hits >= 24 and controls <= 3},
            "rows": [{key: value for key, value in row.items()
                      if key not in ("parent", "samples", "sample_vectors", "rank_images", "edits")} for row in rows],
        }
        bulk[language] = rows
    compact["bulk"] = screen.seal_packets("words", bulk)
    compact["runtime_seconds"] = perf_counter() - tick
    compact["ended_utc"] = screen.utc()
    screen.save_json(screen.RESULT / "words.json", compact)
    print(json.dumps({language: data["scores"] for language, data in compact["editions"].items()}, indent=2))


def direct_slots(row, mask, space):
    fixed_ports = [i for i, blocked in enumerate(mask) if blocked or row[i] == space]
    ranges = []
    for a, b in zip(fixed_ports, fixed_ports[1:]):
        if b > a + 1 and not mask[a] and not mask[b]:
            ranges.append((a + 1, b))
    return ranges


def direct_geometry(packet, masks, spaces):
    geometry = []
    for body, mask, space in zip(packet, masks, spaces):
        free = "".join("0" if blocked else "1" for blocked in mask)
        boundaries = [i for i in range(1, len(body) - 1)
                      if body[i] == space and body[i - 1] != space and body[i + 1] != space]
        by_width = []
        for width in WIDTHS:
            signature = "1" * width
            starts = set()
            a = free.find(signature)
            while a >= 0:
                if any(a < i < a + width - 1 for i in boundaries):
                    starts.add(a)
                a = free.find(signature, a + 1)
            by_width.append(starts)
        geometry.append(by_width)
    return geometry


def direct_scores(packet, geometry):
    counts = [0] * len(WIDTHS)
    for body, by_width in zip(packet, geometry):
        for j, (width, starts) in enumerate(zip(WIDTHS, by_width)):
            for a in starts:
                word = body[a:a + width]
                b = body.find(word, a + width)
                while b >= 0:
                    counts[j] += b in starts
                    b = body.find(word, b + 1)
    return counts


def audit():
    start = screen.utc()
    tick = perf_counter()
    compact = json.loads((screen.RESULT / "words.json").read_text())
    source_prose = json.loads((screen.RESULT / "prose.json").read_text())
    spec = compact["bulk"]
    encoded = (screen.ROOT / spec["path"]).read_bytes()
    assert replay.checksum(encoded) == {key: spec[key] for key in ("bytes", "sha256")}
    cohort = json.loads(gzip.decompress(encoded))
    canonical, masks, _ = replay.load_frame()
    summary = {"started_utc": start, "editions": {}}
    for language, rows in cohort.items():
        chapters, source = prose.chapters(language, independent=True)
        assert compact["editions"][language]["source"] == source
        tiles = {(r, start // 136) for row in source_prose["editions"][language]["rows"]
                 for r, start, _ in row["specs"]}
        counts = Counter()
        for row, saved in zip(rows, compact["editions"][language]["rows"]):
            assert row["status"] == saved["status"]
            for chapter, address, _ in row["specs"]:
                tile = chapter, address // 136
                assert tile not in tiles
                tiles.add(tile)
            if row["status"] != "ok":
                continue
            parent = literal.unpack(row["parent"])
            replay.paired_audit({**row, "edited": parent, "template": parent}, canonical, masks,
                                language, chapters, split_at=None)
            raw = literal.direct_ranks(parent)
            spaces = row["spaces"]
            assert spaces == [image[screen.ALPHABETS[language].index(" ")] for image in row["rank_images"]]
            windows = [direct_slots(body, mask, space) for body, mask, space in zip(raw, masks, spaces)]
            totals = [Counter(body[a:b] for a, b in spans) for body, spans in zip(raw, windows)]
            plan_size = 1
            for words in totals:
                for width in set(map(len, words)):
                    multiplicities = [n for word, n in words.items() if len(word) == width]
                    plan_size *= factorial(sum(multiplicities)) // prod(factorial(n) for n in multiplicities)
            assert plan_size == saved["unfilt_fiber_size"]
            geometry = direct_geometry(raw, masks, spaces)
            authentic = direct_scores(raw, geometry)
            assert authentic == saved["plant_vector"]
            fixed = [[i for i in range(len(body)) if not any(a <= i < b for a, b in spans)]
                     for body, spans in zip(raw, windows)]
            original_spaces = [[i for i, value in enumerate(body) if value == space]
                               for body, space in zip(raw, spaces)]
            free = [[i for i, blocked in enumerate(mask) if not blocked] for mask in masks]
            free_edges = [[i for i in sites if i + 1 < len(mask) and not mask[i + 1]]
                          for sites, mask in zip(free, masks)]
            original_counts = [Counter(body[i] for i in sites) for body, sites in zip(raw, free)]
            original_edges = [Counter((body[i], body[i + 1]) for i in edges)
                              for body, edges in zip(raw, free_edges)]
            refs = []
            for index, (encoded, predicted) in enumerate(zip(row["samples"], row["sample_vectors"])):
                match = literal.unpack(encoded)
                assert {g for body in match for g in body} == set(range(83))
                assert not any(a == b for body in match for a, b in zip(body, body[1:]))
                rank = literal.direct_ranks(match)
                for j, (original, new, spans, old_words, space) in enumerate(zip(raw, rank, windows, totals, spaces)):
                    assert Counter(new[a:b] for a, b in spans) == old_words
                    assert all(original[i] == new[i] for i in fixed[j])
                    assert original_spaces[j] == [i for i, value in enumerate(new) if value == space]
                    assert original_counts[j] == Counter(new[i] for i in free[j])
                    assert original_edges[j] == Counter((new[i], new[i + 1]) for i in free_edges[j])
                vector = direct_scores(rank, geometry)
                assert vector == predicted
                refs.append(vector)
                counts["nulls"] += 1
                if index == 0:
                    movement = sum(a != b for p, q in zip(parent, match) for a, b in zip(p, q))
                    assert movement == saved["result"]["moved_sites"]
                    counts["mobile"] += movement >= 112
            assert len(refs) == 200
            for label, candidate in (("authentic", authentic), ("pseudo_parent", refs[0])):
                values = sorted(sum(v) for v in [candidate, *refs[1:]])
                tail = len(values) - values.index(sum(candidate))
                assert tail == saved["result"][f"{label}_tail"]
                counts[label] += tail <= 10
        assert all(compact["editions"][language]["scores"][key] == counts[key]
                   for key in ("authentic", "pseudo_parent", "mobile"))
        summary["editions"][language] = counts
    summary["status"] = "pass"
    summary["runtime_seconds"] = perf_counter() - tick
    summary["ended_utc"] = screen.utc()
    screen.save_json(screen.RESULT / "words_replay.json", summary)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("run", "replay"))
    options = parser.parse_args()
    if options.phase == "run":
        run()
    else:
        audit()
