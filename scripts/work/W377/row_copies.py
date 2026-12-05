"""Conditional copy bounds when every physical row pair may have its own wheel offset."""

import itertools
import json
import random
from collections import Counter, defaultdict
from pathlib import Path
from time import perf_counter, process_time

from . import copy_check, repertoire, replay, row_resets, run


SEED = 377281


def possible_shifts(body, palette):
    domain = set()
    for d in range(run.MODULUS):
        allowed = repertoire.eligible_positions(run.ALPHABET, palette, d)
        minimum = repertoire.bad_minimum(body, allowed, 26)
        if not minimum:
            domain.add(d)
    return domain


def edge_stats(pairs, row_differences=None):
    votes = Counter(d for a, b in pairs for d in copy_check.support(a, b, False))
    count = len(pairs)
    common = {d for d, votes_for_d in votes.items() if votes_for_d == count}
    reference = set.intersection(*(copy_check.enumerated_support(a, b, False) for a, b in pairs))
    assert common == reference
    best = max(votes.values(), default=0)
    check = max(sum(d in copy_check.enumerated_support(a, b, False) for a, b in pairs)
                for d in range(run.MODULUS))
    assert best == check
    result = {"total_alignments": count, "max_consistent_alignments": best,
              "copy_only_relative_shifts": len(common)}
    if row_differences is not None:
        result["repertoire_only_relative_shifts"] = len(row_differences)
        result["joint_relative_shifts"] = len(common & row_differences)
    return result


def plant_packet(plain, phase, frame, order, rng, source):
    widths = run.plot_widths(len(plain) + 1, phase)
    shifts = rng.sample(range(run.MODULUS), len(widths))
    ciphertext = [frame]
    decoded_positions = 0
    for pair, (width, d) in enumerate(zip(widths, shifts)):
        columns = [3 * (i // 2) + i % 2 for i in range(width)]
        if pair == 0:
            columns = columns[1:]
        stop = decoded_positions + len(columns)
        ciphertext.extend(replay.encode(plain[decoded_positions:stop], columns, d, 1, order,
                                        source[2], source[1], run.PLANT_CHART)[1:])
        decoded_positions = stop
    wire = replay.pack(ciphertext, widths)
    rows, columns, values = replay.unpack(wire)
    assert values == ciphertext and decoded_positions == len(plain)
    groups = row_resets.csv_groups((columns, values, rows, wire), run.PLANT_CHART, False)
    by_cell = [(pair, c) for pair, group in enumerate(groups) for _, c in group]
    return by_cell, groups, shifts


def controls(windows, source, palette):
    rng = random.Random(SEED)
    positives = 0
    checked = 0
    cross_row = 0
    for language in ("EN", "FI"):
        text = "".join(run.ALPHABET[rank] for rank in run.halves(language)[1])
        text = "".join(c if c in palette else " " for c in text)
        for window in windows:
            length_a, length_b = [run.LENGTHS[panel] for panel in window["bodies"]]
            i, j = window["starts"]
            n = window["width"]
            a, b = [rng.randrange(len(text) - length + 1) for length in (length_a, length_b)]
            left = text[a:a + length_a]
            right = text[b:b + j] + left[i:i + n] + text[b + j + n:b + length_b]
            order = list(run.CANONICAL)
            rng.shuffle(order)
            a_cells, a_groups, a_shifts = plant_packet(left, 1, 84, order, rng, source)
            b_cells, b_groups, b_shifts = plant_packet(right, 4, 33, order, rng, source)
            grouped = defaultdict(list)
            for (p, ca), (q, cb) in zip(a_cells[i:i + n], b_cells[j:j + n]):
                grouped[p, q].append((ca, cb))
            cross_row += len(grouped) > 1
            for (p, q), cells in grouped.items():
                d = (a_shifts[p] - b_shifts[q]) % run.MODULUS
                assert d in set.intersection(*(copy_check.support(a, b, False) for a, b in cells))
                a_domain = possible_shifts(a_groups[p], palette)
                b_domain = possible_shifts(b_groups[q], palette)
                assert a_shifts[p] in a_domain and b_shifts[q] in b_domain
                differences = {(a - b) % run.MODULUS for a in a_domain for b in b_domain}
                data = edge_stats(cells, differences)
                assert data["max_consistent_alignments"] == len(cells)
                assert data["joint_relative_shifts"] >= 1
                checked += 1
            positives += 1
    negative = edge_stats([(31, 32), (33, 35)])
    assert negative["max_consistent_alignments"] == 1 and negative["copy_only_relative_shifts"] == 0
    assert cross_row > 0
    return {"seed": SEED, "positive_windows": positives, "windows_crossing_row_edges": cross_row,
            "positive_row_edges": checked, "contradiction_controls": 1}


def analyze(geometry, chart, windows, palette):
    raw_json = json.loads(run.MESSAGES.read_text(encoding="utf-8"))["messages"]
    ranks = {glyph: index for index, glyph in enumerate(chart)}
    placed = {}
    domains = {}
    for name, panel in geometry.items():
        _, _, _, wire = panel
        _, _, raw = replay.unpack(wire)
        positioned = [(pair, ranks[glyph]) for (pair, _, _), glyph in zip(wire[1:], raw[1:])]
        independent = [
            (min(row for row, _ in cell["coordinates"]) // 2, ranks[cell["value"]])
            for cell in raw_json[name]["trigrams"][1:]
        ]
        assert positioned == independent
        placed[name] = positioned
        groups = row_resets.csv_groups(panel, chart, False)
        domains.update({(name, pair): possible_shifts(row, palette) for pair, row in enumerate(groups)})

    def grouped_edges(coordinates):
        edges = defaultdict(list)
        for a, i, b, j in coordinates:
            row_a, rank_a = placed[a][i]
            row_b, rank_b = placed[b][j]
            edges[(a, row_a), (b, row_b)].append((rank_a, rank_b))
        proof = []
        for (u, v), comparisons in edges.items():
            differences = {(a - b) % run.MODULUS for a in domains[u] for b in domains[v]}
            proof.append({"from": u, "to": v, **edge_stats(comparisons, differences)})
        return proof

    unique = sorted(set(itertools.chain.from_iterable(windows)))
    edges = grouped_edges(unique)
    assert sum(row["total_alignments"] for row in edges) == 246
    copy_incompatible = [row for row in edges if not row["copy_only_relative_shifts"]]
    window_copy_failure = [
        window_id for window_id, window in enumerate(windows, 1)
        if any(not edge["copy_only_relative_shifts"] for edge in grouped_edges(window))
    ]
    return {
        "edges": edges, "copy_incompatible_edges": len(copy_incompatible),
        "copy_incompatible_windows": window_copy_failure,
        "edges_touching_palette_incompatible_rows": sum(
            not row["repertoire_only_relative_shifts"] for row in edges
        ),
        "joint_only_incompatible_edges": sum(
            row["copy_only_relative_shifts"] > 0 and row["repertoire_only_relative_shifts"] > 0
            and row["joint_relative_shifts"] == 0 for row in edges
        ),
        "minimum_copy_mismatches": sum(row["total_alignments"] - row["max_consistent_alignments"]
                                       for row in edges),
    }


def main():
    utc, t0, c0 = run.utc(), perf_counter(), process_time()
    metadata = json.loads(copy_check.REGISTERED.read_text(encoding="utf-8"))
    windows = copy_check.registered_coordinates(metadata)
    palette = repertoire.PALETTES["expanded"]
    supplied = controls(metadata["windows"], replay.source(run.SOURCE), palette)
    geometry, chart = run.supplied_eye()
    result = analyze(geometry, chart, windows, palette)
    result.update(start_utc=utc, end_utc=run.utc(), wall_seconds=perf_counter() - t0,
                  cpu_seconds=process_time() - c0,
                  input=run.pin(copy_check.REGISTERED), code=run.pin(Path(__file__).resolve()),
                  controls=supplied)
    run.write_json(run.RESULTS / "row_copies.json", result)
    print(json.dumps({key: value for key, value in result.items() if key != "edges"}))


if __name__ == "__main__":
    main()
