"""Exact small edit-distance prerequisites for two shared deterministic rails."""

import argparse
import itertools
import json
import random
from time import perf_counter

from controls import PALETTE, fill_matched_background
from copy_bound import WIDTHS
from layout import ROOT, chartless_row_render, physical_visits, read_eyes, short_name
from separate import RAILS, is_legal, rail_indices

OUT = ROOT / "results/work/W430"
SEED = 20261203435
PER_PANEL = 4
LIMIT = 2 * PER_PANEL
WIDTH_GROUPS = tuple(tuple(range(width - PER_PANEL, width + PER_PANEL + 1)) for width in WIDTHS)
LENGTH_OPTIONS = tuple((a, b) for a, b in itertools.product(*WIDTH_GROUPS)
                       if abs(a - WIDTHS[0]) + abs(b - WIDTHS[1]) <= PER_PANEL)


def scalar_distance(a, b):
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, start=1):
        next_row = [i]
        for j, y in enumerate(b, start=1):
            next_row.append(min(row[j] + 1, next_row[-1] + 1, row[j - 1] + (x != y)))
        row = next_row
    return row[-1]


def positions_by_offset(rail, n_starts, stride, max_width):
    masks = []
    for i in range(max_width):
        by_glyph = {}
        for start in range(min(n_starts, len(rail) - i)):
            glyph = rail[start + i]
            by_glyph[glyph] = by_glyph.get(glyph, 0) | 1 << (stride * start)
        masks.append(by_glyph)
    return masks


def all_start_distances(a, b, groups=WIDTH_GROUPS, limit=LIMIT):
    """Track all start pairs together by exact end lengths and edit budget."""
    shortest = min(map(min, groups))
    longest = max(map(max, groups))
    cols = len(b) - shortest + 1
    rows = len(a) - shortest + 1
    row_marks = [1 << (i * cols) for i in range(rows)]
    row_prefix = list(itertools.accumulate([0, *row_marks]))
    left = positions_by_offset(a, rows, cols, longest)
    right = positions_by_offset(b, cols, 1, longest)
    valid_left = [row_prefix[max(0, min(rows, len(a) - n + 1))] for n in range(longest + 1)]
    valid_right = [(1 << max(0, min(cols, len(b) - n + 1))) - 1 for n in range(longest + 1)]
    valid = [[x * y for y in valid_right] for x in valid_left]
    matches = [
        [sum(mark * lookup.get(glyph, 0) for glyph, mark in groups_left.items()) for lookup in right]
        for groups_left in left
    ]
    extents = set(itertools.chain.from_iterable(itertools.product(group, repeat=2) for group in groups))
    unseen = set(extents)
    distances = dict.fromkeys(extents, limit + 1)
    evidence = {}
    previous = [[0] * (longest + 1) for _ in range(longest + 1)]
    for e in range(limit + 1):
        row_zero = [valid[0][j] if j <= e else 0 for j in range(longest + 1)]
        current = [row_zero]
        for i in range(1, longest + 1):
            row = [valid[i][0] if i <= e else 0]
            for j in range(1, longest + 1):
                reachable = current[-1][j - 1] & matches[i - 1][j - 1]
                reachable |= previous[i - 1][j - 1] | previous[i - 1][j] | previous[i][j - 1]
                row.append(reachable & valid[i][j])
            current.append(row)
        for i, j in list(unseen):
            mask = current[i][j]
            if mask:
                distances[i, j] = e
                first = (mask & -mask).bit_length() - 1
                evidence[i, j] = divmod(first, cols)
                unseen.remove((i, j))
        if not unseen:
            break
        previous = current
    for (i, j), (x, y) in evidence.items():
        assert len(a[x:x + i]) == i and len(b[y:y + j]) == j
        assert scalar_distance(a[x:x + i], b[y:y + j]) == distances[i, j]
    return distances, evidence


def scalar_matrices(a, b, groups, limit):
    result = {}
    for group in groups:
        for i, j in itertools.product(group, repeat=2):
            result[i, j] = min([limit + 1, *(
                scalar_distance(a[s:s + i], b[t:t + j])
                for s in range(len(a) - i + 1) for t in range(len(b) - j + 1)
            )])
    return result


def myers_rows(a, b, groups=WIDTH_GROUPS, limit=LIMIT):
    """Independent bit-vector row update, restarted on each pair of substrings."""
    best = {}
    for group in groups:
        low, high_width = min(group), max(group)
        target_prefixes = [b[i:i + high_width] for i in range(len(b) - low + 1)]
        for length in group:
            best_for_length = [limit + 1] * (high_width + 1)
            valid_bits = (1 << length) - 1
            top = 1 << (length - 1)
            for start in range(len(a) - length + 1):
                equal = {}
                for i, token in enumerate(a[start:start + length]):
                    equal[token] = equal.get(token, 0) | 1 << i
                for target in target_prefixes:
                    positive, negative, dist = valid_bits, 0, length
                    for j, token in enumerate(target, start=1):
                        same = equal.get(token, 0)
                        vertical = same | negative
                        horizontal = (((same & positive) + positive) ^ positive) | same
                        plus = negative | ~(horizontal | positive)
                        minus = positive & horizontal
                        dist += bool(plus & top) - bool(minus & top)
                        plus = (plus << 1) | 1
                        minus <<= 1
                        positive = (minus | ~(vertical | plus)) & valid_bits
                        negative = plus & vertical
                        if j >= low and dist < best_for_length[j]:
                            best_for_length[j] = dist
            best.update({(length, j): best_for_length[j] for j in group})
    return best


def validate_tiny(rng):
    checked = 0
    for _ in range(128):
        a = tuple(rng.randrange(4) for _ in range(rng.randint(3, 8)))
        b = tuple(rng.randrange(4) for _ in range(rng.randint(3, 8)))
        groups = ((1, 2, 3), tuple(range(4, min(len(a), len(b), 6) + 1)))
        nonempty = tuple(group for group in groups if group)
        bitsets, _ = all_start_distances(a, b, nonempty, 4)
        expected = scalar_matrices(a, b, nonempty, 4)
        assert bitsets == expected == myers_rows(a, b, nonempty, 4)
        checked += len(expected)
    return checked


def lower_distance(lengths_a, lengths_b, distances):
    return sum(max(by_rail[a, b], abs(a - clean) + abs(b - clean))
               for a, b, clean, by_rail in zip(lengths_a, lengths_b, WIDTHS, distances))


def transcripts(panels):
    return {
        name: {rail: tuple((v.raw, v.glyph) for v in visits if v.rail == rail and v.raw > 1)
               for rail in RAILS}
        for name, visits in panels.items()
    }


def audit_panel_pair(a, b, verify):
    matrices = {}
    for rail in RAILS:
        left, right = tuple(g for _, g in a[rail]), tuple(g for _, g in b[rail])
        matrices[rail] = all_start_distances(left, right)
        if verify:
            assert matrices[rail][0] == myers_rows(left, right)
    results = {}
    for assignment in (RAILS, RAILS[::-1]):
        maps = [matrices[rail][0] for rail in assignment]
        least, first, second = min(
            (lower_distance(a_lengths, b_lengths, maps), a_lengths, b_lengths)
            for a_lengths, b_lengths in itertools.product(LENGTH_OPTIONS, repeat=2)
        )
        witness = []
        if least <= LIMIT:
            for rail, i, j in zip(assignment, first, second):
                x, y = matrices[rail][1][i, j]
                witness.append((i, j, a[rail][x][0], b[rail][y][0]))
        key = "A-up" if assignment[0] == "up" else "B-up"
        results[key] = {"lower_bound": least, "lengths_first": first, "lengths_second": second, "witness": witness}
    return results


def mutate(seq, operations, palette, rng):
    working = list(seq)
    log = []
    for kind in operations:
        i = rng.randrange(len(working) + (kind == "insert"))
        if kind == "insert":
            label = rng.choice(palette)
            working.insert(i, label)
        elif kind == "delete":
            label = working.pop(i)
        else:
            label = rng.choice([glyph for glyph in palette if glyph != working[i]])
            working[i] = label
        log.append((kind, i, label))
    replay = list(seq)
    for kind, i, label in log:
        if kind == "insert":
            replay[i:i] = [label]
        elif kind == "delete":
            assert replay[i] == label
            del replay[i:i + 1]
        else:
            replay[i:i + 1] = [label]
    assert replay == working
    return tuple(working), log


def calibrate(rng):
    widths = (26, 26, 26, 26, 26, 7)
    length = sum(widths)
    blank = physical_visits(chartless_row_render(widths, [0] * length))
    axes = rail_indices({"east1": blank, "west1": blank})
    controls = []
    operations = ("insert", "delete", "substitute")
    for n in range(24):
        seed = rng.getrandbits(64)
        local = random.Random(seed)
        assignment = RAILS if n % 2 == 0 else RAILS[::-1]
        labels = local.sample(PALETTE, len(PALETTE))
        palette = (labels[:41], labels[41:])
        sources = [tuple(local.choice(pool) for _ in range(width)) for pool, width in zip(palette, WIDTHS)]
        panels, null = {}, {}
        realized, edits = [], []
        starts = [tuple(local.sample(range(3, 17), 2)) for _ in axes]
        while starts[0] == starts[1]:
            starts[1] = tuple(local.sample(range(3, 17), 2))
        for side, (name, rails) in enumerate(axes.items()):
            filled = [None] * length
            filled[1] = 66
            cut = starts[side]
            copies, logs = [], []
            for lane, (source, pool, rail, gap) in enumerate(zip(sources, palette, assignment, cut)):
                ops = [operations[(n + side + lane + k) % len(operations)] for k in range(2)]
                changed, edit_log = mutate(source, ops, pool, local)
                copies.append(changed)
                logs.append(edit_log)
                for raw, glyph in zip(rails[rail][gap:], changed):
                    filled[raw] = glyph
            fill_matched_background((filled,), local)
            panels[name] = physical_visits(chartless_row_render(widths, filled))
            realized.append(copies)
            edits.append(logs)
            path = [local.choice(palette[side]), 66]
            for _ in range(length - 2):
                path.append(local.choice([glyph for glyph in palette[side] if glyph != path[-1]]))
            assert is_legal(path)
            null[name] = physical_visits(chartless_row_render(widths, path))
        known = sum(max(scalar_distance(a, b), abs(len(a) - width) + abs(len(b) - width))
                    for a, b, width in zip(*realized, WIDTHS))
        assert known <= LIMIT
        true_result = audit_panel_pair(*transcripts(panels).values(), verify=False)
        false_result = audit_panel_pair(*transcripts(null).values(), verify=False)
        key = "A-up" if assignment[0] == "up" else "B-up"
        assert true_result[key]["lower_bound"] <= known
        assert all(row["lower_bound"] > LIMIT for row in false_result.values())
        controls.append({"seed": seed, "known_bound": known, "cuts": starts, "mutation_log": edits,
                         "true_bound": true_result[key]["lower_bound"],
                         "wrong": {k: v["lower_bound"] for k, v in false_result.items()}})
    return controls


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True, help="start timestamp reported by date -u")
    args = parser.parse_args()
    started = perf_counter()
    rng = random.Random(SEED)
    tiny = validate_tiny(rng)
    checks = calibrate(rng)
    print(f"tiny {tiny} exact width cells, plants 24/24, wrong 0/24", flush=True)
    panels = transcripts(read_eyes())
    results = {}
    for a, b in itertools.combinations(panels, 2):
        results[f"{short_name(a)}-{short_name(b)}"] = audit_panel_pair(panels[a], panels[b], verify=True)
    strengths = [v["lower_bound"] for row in results.values() for v in row.values()]
    receipt = {
        "utc_start": args.utc, "seed": SEED, "small_exact_width_cells": tiny, "controls": checks,
        "menu_pairs": len(results), "length_options_per_panel": len(LENGTH_OPTIONS),
        "admitted": sum(score <= LIMIT for score in strengths), "best_clipped_lower_bound": min(strengths),
        "panels": results, "seconds": perf_counter() - started,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "edit_bound.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({key: receipt[key] for key in ("admitted", "best_clipped_lower_bound", "seconds")}))


if __name__ == "__main__":
    main()
