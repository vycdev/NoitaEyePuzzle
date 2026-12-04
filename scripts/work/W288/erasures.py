#!/usr/bin/env python3
"""Exhaust two erased cell constraints on the fixed expanded-clause pair."""

import json
import time
from collections import Counter
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path

from clauses import (
    ALPHABET, LITERALS, MODES, NOTE, ROOT, make_clause, make_control,
    read_eyes, relations_match, sha256, window_dict,
)
from direction_charts import directions, flush, typed_cells, windows

CAP = 2
RESULT = ROOT / "results/work/W288/erasures.json"


def conflicts(tokens, glyphs):
    return tuple(
        (a, b)
        for a, b in combinations(range(len(tokens)), 2)
        if (tokens[a] == tokens[b]) != (glyphs[a] == glyphs[b])
    )


def cover(edges, limit):
    if not edges:
        return ()
    if limit == 0:
        return None
    for cell in edges[0]:
        residual = cover(tuple(edge for edge in edges if cell not in edge), limit - 1)
        if residual is not None:
            return (cell,) + residual
    return None


def assignment_cost(tokens, glyphs):
    from_token, from_glyph = {}, {}
    for (token, glyph), multiplicity in Counter(zip(tokens, glyphs)).items():
        from_token.setdefault(token, {})[glyph] = multiplicity
        from_glyph.setdefault(glyph, set()).add(token)
    remaining = set(from_token)
    retained = 0
    while remaining:
        frontier = {min(remaining)}
        symbols, labels = set(), set()
        while frontier:
            symbols.update(frontier)
            reachable = {glyph for token in frontier for glyph in from_token[token]} - labels
            labels.update(reachable)
            frontier = {token for glyph in reachable for token in from_glyph[glyph]} - symbols
        remaining.difference_update(symbols)
        glyph_bits = {glyph: 1 << i for i, glyph in enumerate(sorted(labels))}
        options = [
            tuple((glyph_bits[glyph], mass) for glyph, mass in from_token[token].items())
            for token in sorted(symbols)
        ]

        @lru_cache(maxsize=None)
        def best(row, used):
            if row == len(options):
                return 0
            result = best(row + 1, used)
            for bit, weight in options[row]:
                if not used & bit:
                    result = max(result, weight + best(row + 1, used | bit))
            return result

        retained += best(0, 0)
    return len(tokens) - retained


def edges_minimum(tokens, glyphs, cap):
    edges = conflicts(tokens, glyphs)
    for budget in range(cap + 1):
        repaired = cover(edges, budget)
        if repaired is not None:
            retained = [i for i in range(len(tokens)) if i not in repaired]
            assert relations_match(tuple(tokens[i] for i in retained), tuple(glyphs[i] for i in retained))
            return repaired
    return None


def checked_minimum(tokens, glyphs, cap=CAP):
    removed = edges_minimum(tokens, glyphs, cap)
    cost = assignment_cost(tokens, glyphs)
    assert (len(removed) if removed is not None else cap + 1) == min(cost, cap + 1)
    return removed


def qualify():
    cases = 0
    words = tuple(product(((0, 0), (0, 1), (0, 2)), repeat=4))
    for tokens, glyphs in product(words, repeat=2):
        expected = 0
        for size in range(5):
            if any(
                relations_match(
                    tuple(tokens[i] for i in range(4) if i not in removed),
                    tuple(glyphs[i] for i in range(4) if i not in removed),
                )
                for removed in combinations(range(4), size)
            ):
                expected = size
                break
        assert assignment_cost(tokens, glyphs) == expected
        assert len(edges_minimum(tokens, glyphs, 4)) == expected
        cases += 1

    edits = []
    heads, abbreviation = LITERALS["expanded"]
    for case, mode in enumerate(MODES):
        packet, _, pair, chart, _ = make_control(case, heads, abbreviation, mode)
        spaces, tagged, reverse = mode
        order = heads[::-1] if reverse else heads
        track = directions(packet)
        cells = tuple(
            cell for head, window in zip(order, pair)
            for cell in typed_cells(packet, track, window, make_clause(head, abbreviation, spaces, tagged).tokens)
        )
        tokens, glyphs = zip(*(cell[2:] for cell in cells))
        sizes = Counter(tokens)
        selected = [tokens.index(token) for token, n in sorted(sizes.items()) if n > 1][:3]
        assert len(selected) == 3 and set(ALPHABET) == chart.keys()
        unused = sorted(set(range(83)) - set(chart.values()))
        for n in range(4):
            wrong = list(glyphs)
            for idx, replacement in zip(selected[:n], unused):
                wrong[idx] = tokens[idx][0], replacement
            minimum = checked_minimum(tokens, tuple(wrong), cap=3)
            assert minimum is not None and len(minimum) == n
            edits.append({"case": case, "changed_cells": selected[:n], "minimum": len(minimum)})
    return cases, edits


def local_options(packet, track, clause):
    windows_to_score = windows(packet, len(clause.tokens))
    assert windows_to_score == windows(packet, len(clause.tokens), independent=True)
    rows = []
    for window in windows_to_score:
        cells = typed_cells(packet, track, window, clause.tokens)
        tokens, glyphs = zip(*(cell[2:] for cell in cells))
        removed = checked_minimum(tokens, glyphs)
        rows.append((window, tokens, glyphs, len(removed) if removed is not None else CAP + 1))
    return rows


def screen(packet):
    heads, abbreviation = LITERALS["expanded"]
    zero_track = tuple((0,) * len(panel) for panel in packet.values)
    rows = []
    for oriented, spaces, tagged in product((False, True), repeat=3):
        track = directions(packet) if oriented else zero_track
        left, right = [
            local_options(packet, track, make_clause(head, abbreviation, spaces, tagged)) for head in heads
        ]
        comparisons, flush_comparisons, audited = 0, 0, 0
        survivors = []
        for (a, at, ag, ac), (b, bt, bg, bc) in product(left, right):
            if a.panel == b.panel:
                continue
            comparisons += 1
            is_flush = flush(packet, a) and flush(packet, b)
            flush_comparisons += is_flush
            if ac + bc > CAP:
                continue
            audited += 1
            removed = checked_minimum(at + bt, ag + bg)
            if removed is not None:
                erased = [
                    (a.panel, a.start + i) if i < len(at) else (b.panel, b.start + i - len(at))
                    for i in removed
                ]
                survivors.append({
                    "windows": [window_dict(window, packet) for window in (a, b)],
                    "erasures": erased,
                    "minimum": len(removed),
                    "flush": is_flush,
                })
        rows.append({
            "oriented": oriented,
            "spaces": spaces,
            "tagged": tagged,
            "comparisons": comparisons,
            "flush_comparisons": flush_comparisons,
            "local_counts": [dict(Counter(row[3] for row in option)) for option in (left, right)],
            "pair_checks_after_local_bound": audited,
            "survivors": survivors,
        })
    return rows


def main():
    start = time.perf_counter()
    tiny_cases, controls = qualify()
    packet, physical, hashes = read_eyes()
    assert packet == physical
    rows = screen(physical)
    result = {
        "input_sha256": hashes,
        "script_sha256": sha256(Path(__file__).read_bytes()),
        "run_note_sha256": sha256(NOTE.read_bytes()),
        "tiny_cases": tiny_cases,
        "fault_controls": controls,
        "eye": rows,
        "seconds": time.perf_counter() - start,
    }
    RESULT.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps({
        "tiny": tiny_cases,
        "comparisons": sum(row["comparisons"] for row in rows),
        "full_pair_checks": sum(row["pair_checks_after_local_bound"] for row in rows),
        "survivors": sum(len(row["survivors"]) for row in rows),
        "seconds": result["seconds"],
    }))


if __name__ == "__main__":
    main()
