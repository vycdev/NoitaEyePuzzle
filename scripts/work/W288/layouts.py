#!/usr/bin/env python3
"""Screen exact mixed spacing after indexing the fixed CETERA suffix."""

import json
import random
import re
import time
from dataclasses import dataclass
from itertools import groupby, product
from pathlib import Path

from clauses import (
    ALPHABET, CUTOFF, FORECAST_FLOOR, NOTE, NULL_DRAWS, PANELS, RAW_LENGTHS,
    ROOT, Packet, physical_plant, read_eyes, relations_match, sha256, spell,
)
from direction_charts import directions

HEADS = (
    "SUB PENA DUPLI",
    "SUB PENA DUPLI TIBI CUM STIPULATIONE PROMISSA",
    "SUB PENA DUPLI TIBI CUM STIPULACIONE PROMISSA",
)
OTHER = "INTRARE"
CORE = "CETERA"
ABBREVIATION = ("ET", CORE)
LAYERS = tuple(product((False, True), repeat=2))
CONTROL_SEED = 288226860
NULL_SEED = 2026120428822670
RESULT = ROOT / "results/work/W288/layouts.json"


@dataclass(frozen=True)
class View:
    labels: tuple
    track: tuple
    indices: tuple


@dataclass(frozen=True)
class Layout:
    head_length: int
    plain: str
    tokens: str


def traversal(packet, mirror, oriented, audit=False):
    indices = []
    for rows in packet.row_pairs:
        if not mirror:
            indices.append(tuple(range(len(rows))))
            continue
        if audit:
            starts = {}
            ends = {}
            for index in range(1, len(rows)):
                starts.setdefault(rows[index], index)
                ends[rows[index]] = index
            indices.append((0,) + tuple(starts[rows[i]] + ends[rows[i]] - i for i in range(1, len(rows))))
        else:
            row_lists = [
                list(group) for _, group in groupby(range(1, len(rows)), key=rows.__getitem__)
            ]
            indices.append((0,) + tuple(i for row in row_lists for i in reversed(row)))
    raw_track = directions(packet)
    return View(
        tuple(tuple(panel[index] for index in order) for panel, order in zip(packet.values, indices)),
        tuple(tuple(track[index] if oriented else 0 for index in order) for track, order in zip(raw_track, indices)),
        tuple(indices),
    )


def assignments(tokens, glyphs):
    forward, inverse = {}, {}
    for token, glyph in zip(tokens, glyphs):
        if forward.setdefault(token, glyph) != glyph or inverse.setdefault(glyph, token) != token:
            return None
    return forward


def span(view, coord, text):
    panel, last = coord
    start = last - len(text) + 1
    track = view.track[panel][start:last + 1]
    return tuple(zip(track, text)), tuple(zip(track, view.labels[panel][start:last + 1]))


def index_cores(view, independent):
    local = {}
    for panel, labels in enumerate(view.labels):
        for last in range(CUTOFF + 1, len(labels)):
            end = panel, last
            symbols, glyphs = span(view, end, CORE)
            direct = relations_match(*span(independent, end, CORE))
            fit = assignments(symbols, glyphs)
            assert (fit is not None) == direct
            if fit is not None:
                local[end] = symbols, glyphs
    pairs = []
    for (a, (sa, ga)), (b, (sb, gb)) in product(local.items(), repeat=2):
        if a[0] == b[0]:
            continue
        fit = assignments(sa + sb, ga + gb)
        assert (fit is not None) == relations_match(sa + sb, ga + gb)
        if fit is not None:
            pairs.append((a, b))
    return local, pairs


def render_layout(head, boundaries, tagged):
    head_words = head.split()
    words = head_words + list(ABBREVIATION)
    parts = [words[0]]
    for include_space, word in zip(boundaries, words[1:]):
        parts.append((" " if include_space else "") + word)
    plain = "".join(parts)
    tokens = plain
    if tagged:
        tokens = re.sub(
            r"([A-Z])\1+",
            lambda run: (run[1] + "#") * (len(run[0]) // 2) + run[1] * (len(run[0]) % 2),
            plain,
        )
    assert spell(tokens) == plain and tokens.endswith(CORE)
    return Layout(sum(map(len, parts[:len(head_words)])), plain, tokens)


def render_variants(head, tagged):
    slot_count = len(head.split()) + len(ABBREVIATION) - 1
    return tuple(
        render_layout(head, mask, tagged) for mask in product((False, True), repeat=slot_count)
    )


def local_layouts(view, independent, end, layouts):
    fits = []
    for layout in layouts:
        if end[1] < len(layout.tokens):
            continue
        tokens, glyphs = span(view, end, layout.tokens)
        chart = assignments(tokens, glyphs)
        assert (chart is not None) == relations_match(*span(independent, end, layout.tokens))
        if chart is not None:
            fits.append((layout, tokens, glyphs, chart))
    return fits


def read_pair(view, ends, components, full_chart):
    decoder = {glyph: token for token, glyph in full_chart.items()}
    witness = []
    for (panel, last), (layout, tokens, glyphs, _) in zip(ends, components):
        assert tuple(full_chart[token] for token in tokens) == glyphs
        decoded = spell(decoder[glyph][1] for glyph in glyphs)
        assert decoded == layout.plain
        start = last - len(tokens) + 1
        witness.append({
            "panel": PANELS[panel],
            "start": start,
            "end": last,
            "physical_indices": view.indices[panel][start:last + 1],
            "text": decoded,
            "glyphs": tuple(glyph for _, glyph in glyphs),
        })
    return witness


def support(trained, target):
    layout, tokens, glyphs, _ = target
    return sum(
        plain != " " and trained.get(token) == glyph
        for plain, token, glyph in zip(layout.plain[:layout.head_length], tokens, glyphs)
    )


def screen(view, independent, pairs, head, right_head):
    count = 0
    exact, qualified = {}, set()
    if not pairs:
        return count, exact, qualified
    for tagged in (False, True):
        left_layouts = render_variants(head, tagged)
        right_layouts = render_variants(right_head, tagged)
        left_cache = {
            end: local_layouts(view, independent, end, left_layouts) for end in dict.fromkeys(a for a, _ in pairs)
        }
        right_cache = {
            end: local_layouts(view, independent, end, right_layouts) for end in dict.fromkeys(b for _, b in pairs)
        }
        for a, b in pairs:
            count += len(left_cache[a]) * len(right_cache[b])
            for left, right in product(left_cache[a], right_cache[b]):
                lp, lt, lg, lf = left
                rp, rt, rg, rf = right
                chart = assignments(lt + rt, lg + rg)
                assert (chart is not None) == relations_match(lt + rt, lg + rg)
                if chart is None:
                    continue
                counts = support(lf, right), support(rf, left)
                key = a, b, lp.plain, rp.plain
                entry = exact.setdefault(key, {"replay": read_pair(view, (a, b), (left, right), chart), "modes": []})
                entry["modes"].append({"tagged": tagged, "forecasts_by_role": counts})
                if max(counts) >= FORECAST_FLOOR:
                    qualified.add(key)
    return count, exact, qualified


def make_control(case, head, mirror, oriented):
    rng = random.Random(CONTROL_SEED + case)
    chart = {
        (direction, token): glyph
        for direction in range(1 + oriented)
        for token, glyph in zip(ALPHABET, rng.sample(range(83), len(ALPHABET)))
    }
    pool = sorted(set(range(83)) - set(chart.values()))
    panels = []
    for length in RAW_LENGTHS:
        panel = []
        for _ in range(length):
            panel.append(rng.choice([glyph for glyph in pool if glyph not in panel[-1:]]))
        panels.append(panel)
    rows = tuple(tuple(index // 26 for index in range(length)) for length in RAW_LENGTHS)
    original = Packet(tuple(tuple(value) for value in panels), rows)
    view = traversal(original, mirror, oriented)
    ends = ((case % 9, 65 + case), ((case + 4) % 9, 75 + case))
    words = []
    for text, (panel, last) in zip((head, OTHER), ends):
        boundary_count = len(text.split()) + len(ABBREVIATION) - 1
        spacing = tuple((index + case) % 3 == 0 for index in range(boundary_count))
        layout = render_layout(text, spacing, tagged=True)
        words.append(layout.plain)
        start = last - len(layout.tokens) + 1
        typed, _ = span(view, (panel, last), layout.tokens)
        for raw, token in zip(view.indices[panel][start:last + 1], typed):
            panels[panel][raw] = chart[token]
    positive = Packet(tuple(tuple(value) for value in panels), rows)
    right_panel, right_last = ends[1]
    first_e = view.indices[right_panel][right_last - len(CORE) + 2]
    panels[right_panel][first_e] = min(pool)
    negative = Packet(tuple(tuple(value) for value in panels), rows)
    return positive, negative, ends, words


def controls():
    rows = []
    for case, (head, (mirror, oriented)) in enumerate(product(HEADS[:2], LAYERS)):
        positive, negative, intended, words = make_control(case, head, mirror, oriented)
        view = traversal(positive, mirror, oriented)
        direct = traversal(physical_plant(positive), mirror, oriented, audit=True)
        assert view == direct
        local, matches = index_cores(view, direct)
        assert intended in matches
        _, exact, _ = screen(view, direct, matches, head, OTHER)
        assert (*intended, *words) in exact

        view_neg = traversal(negative, mirror, oriented)
        direct_neg = traversal(physical_plant(negative), mirror, oriented, audit=True)
        assert view_neg == direct_neg
        local_neg, _ = index_cores(view_neg, direct_neg)
        assert intended[0] in local_neg and intended[1] not in local_neg
        rows.append({
            "case": case,
            "mirror": mirror,
            "oriented": oriented,
            "seed": CONTROL_SEED + case,
            "selected": exact[(*intended, *words)],
            "local_counts": [len(local), len(local_neg)],
            "changed_suffix_rejected": True,
        })
    return rows


def shuffle_head(head, rng):
    result = []
    words = head.split()
    for index, word in enumerate(words):
        fixed = word[-1] if index == len(words) - 1 else ""
        movable = list(word[:-1] if fixed else word)
        rng.shuffle(movable)
        result.append("".join(movable) + fixed)
    return " ".join(result)


def compare_layers(prepared, heads, other, detail=False):
    rows = []
    qualified_paths = set()
    for (mirror, oriented), (view, direct, pairs) in prepared.items():
        for spelling, head in enumerate(heads):
            tested, exact, qualified = screen(view, direct, pairs, head, other)
            qualified_paths.update((mirror, spelling, *key) for key in qualified)
            if detail:
                rows.append({
                    "mirrored": mirror,
                    "oriented": oriented,
                    "head": head,
                    "full_union_checks": tested,
                    "exact_pairs": len(exact),
                    "qualified_pairs": len(qualified),
                    "replays": list(exact.values()),
                })
    return len(qualified_paths), rows


def main():
    start = time.perf_counter()
    positives = controls()
    packet, physical, hashes = read_eyes()
    prepared = {}
    layers = []
    for mirror, oriented in LAYERS:
        view = traversal(packet, mirror, oriented)
        direct = traversal(physical, mirror, oriented, audit=True)
        assert view == direct
        local, cores = index_cores(view, direct)
        prepared[mirror, oriented] = view, direct, cores
        layers.append({
            "mirror": mirror,
            "oriented": oriented,
            "local_cores": [{"panel": PANELS[a], "end": b} for a, b in local],
            "ordered_core_pairs": len(cores),
            "witnesses": [
                [{"panel": PANELS[a], "end": b} for a, b in pair]
                for pair in cores
            ],
        })
    observed, layouts = compare_layers(prepared, HEADS, OTHER, detail=True)
    rng = random.Random(NULL_SEED)
    nulls = []
    for _ in range(NULL_DRAWS):
        heads = tuple(shuffle_head(text, rng) for text in HEADS)
        other = shuffle_head(OTHER, rng)
        score, _ = compare_layers(prepared, heads, other)
        nulls.append({"heads": heads, "other": other, "score": score})
    tail = 1 + sum(draw["score"] >= observed for draw in nulls)
    result = {
        "input_sha256": hashes,
        "script_sha256": sha256(Path(__file__).read_bytes()),
        "run_note_sha256": sha256(NOTE.read_bytes()),
        "controls": positives,
        "core_layers": layers,
        "layouts": layouts,
        "null_seed": NULL_SEED,
        "nulls": nulls,
        "eye_score": observed,
        "inclusive_tail": [tail, 1 + NULL_DRAWS],
        "seconds": time.perf_counter() - start,
    }
    RESULT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps({
        "cores": [(len(layer["local_cores"]), layer["ordered_core_pairs"]) for layer in layers],
        "full_union_checks": sum(row["full_union_checks"] for row in layouts),
        "eye": observed, "tail": [tail, 1 + NULL_DRAWS], "seconds": result["seconds"],
    }))


if __name__ == "__main__":
    main()
