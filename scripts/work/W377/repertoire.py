"""Certify repertoire limits without selecting a disk order or revealing a new decode."""

import itertools
import json
import math
import random
from collections import Counter
from pathlib import Path
from time import perf_counter, process_time

from . import replay, run


HEAD_SIZE = 26
PALETTES = {
    "ordinary": frozenset(run.PALETTE),
    "expanded": frozenset(run.PALETTE + "()" + "".join(
        char for char in run.ALPHABET if char.islower() or char.isdigit()
    )),
}


def eligible_positions(alphabet, palette, displacement):
    return tuple(alphabet[(i - displacement) % len(alphabet)] in palette
                 for i in range(len(alphabet)))


def bad_minimum(body, positions, head):
    allowed_head = sum(positions[:head])
    groups = {}
    bad = 0
    for slot, glyph in body:
        if glyph < head:
            groups.setdefault(slot, Counter())[glyph] += 1
        elif not positions[glyph]:
            bad += 1
    for glyph_counts in groups.values():
        good = sum(sorted(glyph_counts.values(), reverse=True)[:allowed_head])
        bad += sum(glyph_counts.values()) - good
    return bad


def assignment_minimum(body, alphabet, palette, displacement, head):
    # Rotate back from the emitted wheel position to its source character.
    literal = replay.turned(alphabet, -displacement)
    good_slots = sum(char in palette for char in literal[:head])
    bad_slots = head - good_slots
    result = sum(c >= head and literal[c] not in palette for _, c in body)
    groups = {}
    for slot, glyph in body:
        if glyph < head:
            groups.setdefault(slot, [0] * head)[glyph] += 1
    for counts in groups.values():
        # State is the number of eligible positions already assigned.
        costs = {0: 0}
        for assigned, count in enumerate(counts):
            following = {}
            for good, cost in costs.items():
                if good < good_slots:
                    following[good + 1] = min(following.get(good + 1, cost), cost)
                if assigned - good < bad_slots:
                    off_palette = cost + count
                    following[good] = min(following.get(good, off_palette), off_palette)
            costs = following
        assert set(costs) == {good_slots}
        result += costs[good_slots]
    return result


def longest_window(body, positions, head):
    allowed_head = sum(positions[:head])
    left = longest = bad = 0
    counts = Counter()
    distinct = Counter()
    for right, (slot, glyph) in enumerate(body):
        if glyph < head:
            if not counts[slot, glyph]:
                distinct[slot] += 1
            counts[slot, glyph] += 1
        elif not positions[glyph]:
            bad += 1
        while bad or distinct[slot] > allowed_head:
            old_slot, old_glyph = body[left]
            left += 1
            if old_glyph < head:
                counts[old_slot, old_glyph] -= 1
                if not counts[old_slot, old_glyph]:
                    distinct[old_slot] -= 1
            elif not positions[old_glyph]:
                bad -= 1
        longest = max(longest, right - left + 1)
    return longest


def tally_windows(body, positions, head, length):
    """Verify a window length on its own by walking all possible starts."""
    allowed_head = sum(positions[:head])
    matches = 0
    for start in range(len(body) - length + 1):
        seen = {}
        for slot, glyph in body[start:start + length]:
            if glyph < head:
                word = seen.get(slot, 0) | 1 << glyph
                if bin(word).count("1") > allowed_head:
                    break
                seen[slot] = word
            elif not positions[glyph]:
                break
        else:
            matches += 1
    return matches


def check_small():
    rng = random.Random(377876)
    size, head = 7, 4
    alphabet = "ABCDEFG"
    orders = tuple(itertools.permutations(range(head)))
    combinations = tuple(itertools.product(orders, repeat=2))
    for _ in range(64):
        body = tuple((rng.randrange(2), rng.randrange(size)) for _ in range(rng.randrange(5, 15)))
        palette = set(rng.sample(list(alphabet), rng.randrange(1, size)))
        displacement = rng.randrange(size)
        formula = eligible_positions(alphabet, palette, displacement)
        minimum, longest = len(body), 0
        for order in combinations:
            bad = 0
            current = 0
            for slot, glyph in body:
                position = order[slot][glyph] if glyph < head else glyph
                decoded_char = alphabet[(position - displacement) % size]
                if decoded_char in palette:
                    current += 1
                    longest = max(longest, current)
                else:
                    bad += 1
                    current = 0
            minimum = min(minimum, bad)
        assert minimum == bad_minimum(body, formula, head)
        assert minimum == assignment_minimum(body, alphabet, palette, displacement, head)
        assert longest == longest_window(body, formula, head)
        assert tally_windows(body, formula, head, longest)
        assert not tally_windows(body, formula, head, longest + 1)
    return 64 * len(combinations)


def check_supplied(source):
    heldout = {language: run.halves(language)[1] for language in ("EN", "FI")}
    glyph_ranks = {glyph: rank for rank, glyph in enumerate(run.PLANT_CHART)}
    checked = Counter()
    for language, case, panel, _, text, frame in run.plant_cases(heldout):
        widths = run.plot_widths(len(text) + 1, case + panel)
        columns = [3 * (i // 2) + i % 2 for width in widths for i in range(width)]
        for palette in PALETTES.values():
            plain = "".join(char if char in palette else " " for char in text)
            for _, reverse, sign in run.MASKS:
                order = run.CANONICAL[::-1] if reverse else run.CANONICAL
                wire = replay.encode(plain, columns[1:], frame, sign, order,
                                     source[2], source[1], run.PLANT_CHART)
                rows, csv_cols, raw = replay.unpack(replay.pack(wire, widths))
                assert csv_cols == columns and raw == wire and rows
                body = tuple((col % 9, glyph_ranks[glyph]) for col, glyph in zip(csv_cols[1:], raw[1:]))
                allowed = eligible_positions(run.ALPHABET, palette, sign * frame)
                assert bad_minimum(body, allowed, HEAD_SIZE) == 0
                assert assignment_minimum(body, run.ALPHABET, palette, sign * frame, HEAD_SIZE) == 0
                assert longest_window(body, allowed, HEAD_SIZE) == len(body)
                assert tally_windows(body, allowed, HEAD_SIZE, len(body)) == 1
                checked[language] += 1
    for palette in PALETTES.values():
        body = ((0, run.ALPHABET.index("#")),)
        allowed = eligible_positions(run.ALPHABET, palette, 0)
        assert bad_minimum(body, allowed, HEAD_SIZE) == 1
        assert assignment_minimum(body, run.ALPHABET, palette, 0, HEAD_SIZE) == 1
        assert longest_window(body, allowed, HEAD_SIZE) == 0
    return dict(checked)


def panel_bounds(body, palette):
    shifts = []
    for displacement in range(run.MODULUS):
        allowed = eligible_positions(run.ALPHABET, palette, displacement)
        bad = bad_minimum(body, allowed, HEAD_SIZE)
        reference = assignment_minimum(body, run.ALPHABET, palette, displacement, HEAD_SIZE)
        assert bad == reference
        longest = longest_window(body, allowed, HEAD_SIZE)
        assert tally_windows(body, allowed, HEAD_SIZE, longest)
        assert not tally_windows(body, allowed, HEAD_SIZE, longest + 1)
        shifts.append((bad, longest))
    return {"minimum_bad": min(bad for bad, _ in shifts),
            "longest_possible_window": max(longest for _, longest in shifts),
            "complete_compatible_shifts": sum(bad == 0 for bad, _ in shifts)}


def influence(geometry, chart, source):
    _, alphabet, wheels = source
    slots = {}
    rank = {glyph: i for i, glyph in enumerate(chart)}
    for columns, values, _, wire in geometry.values():
        _, csv_cols, csv_values = replay.unpack(wire)
        assert columns == csv_cols and values == csv_values
        for col, value in zip(csv_cols[1:], csv_values[1:]):
            slots.setdefault(col % 9, set()).add(rank[value])
    active = sorted(slots)
    assert active == [0, 1, 3, 4, 6, 7]
    reference = {}
    for d in range(run.MODULUS):
        reference[d] = tuple(
            tuple(replay.turned(wheel, d).index(c) for c in alphabet) for wheel in wheels
        )
        assert all(row == run.inverse(wheel, d) for row, wheel in zip(reference[d], wheels))
    codes = [
        tuple(tuple(reference[0][wheel][c] for c in sorted(slots[slot])) for wheel in run.CANONICAL)
        for slot in active
    ]
    assignments = set()
    for order in itertools.permutations(run.CANONICAL, len(active)):
        assignments.add(tuple(codes[i][wheel] for i, wheel in enumerate(order)))
    by_sign = {}
    for sign in (1, -1):
        panels = {}
        for name, (_, values, _, _) in geometry.items():
            d = sign * values[0] % run.MODULUS
            singleton = sum(len({row[rank[c]] for row in reference[d]}) == 1 for c in values[1:])
            suffix = sum(rank[value] >= HEAD_SIZE for value in values[1:])
            direct = sum(len({wheel.index(alphabet[rank[c]]) for wheel in wheels}) == 1
                         for c in values[1:])
            assert direct == singleton and suffix <= singleton
            panels[name] = {"all_title_singleton": singleton, "shared_suffix": suffix}
        by_sign[str(sign)] = panels
    return {"active_slots": active, "observed_ranks_per_slot": {k: len(v) for k, v in slots.items()},
            "wheel_signatures_per_slot": dict(zip(active, (len(set(rows)) for rows in codes))),
            "visible_injections": math.perm(len(run.CANONICAL), len(active)),
            "distinct_output_signatures": len(assignments), "panel_invariance": by_sign}


def main():
    utc, t0, c0 = run.utc(), perf_counter(), process_time()
    source = replay.source(run.SOURCE)
    assert source == (run.TITLES, run.ALPHABET, run.wheel_bank())
    tiny = check_small()
    supplied = check_supplied(source)
    geometry, chart = run.supplied_eye()
    rank = {glyph: i for i, glyph in enumerate(chart)}
    bounds = {}
    for mode, start in (("canonical", 1), ("clear66", 2)):
        bounds[mode] = {}
        for name, (columns, values, _, _) in geometry.items():
            body = tuple((col % 9, rank[c]) for col, c in zip(columns[start:], values[start:]))
            bounds[mode][name] = {key: panel_bounds(body, palette) for key, palette in PALETTES.items()}
    result = {
        "start_utc": utc, "end_utc": run.utc(),
        "wall_seconds": perf_counter() - t0, "cpu_seconds": process_time() - c0,
        "code": run.pin(Path(__file__).resolve()),
        "palettes": {name: "".join(c for c in run.ALPHABET if c in palette)
                     for name, palette in PALETTES.items()},
        "tiny_seed": 377876, "tiny_exhaustive_assignments": tiny,
        "supplied_bodies": supplied, "suffix_negative_controls": len(PALETTES),
        "panel_shift_palette_views": 2 * len(geometry) * len(PALETTES) * run.MODULUS,
        "bounds": bounds, "influence": influence(geometry, chart, source),
    }
    run.write_json(run.RESULTS / "repertoire.json", result)
    print(json.dumps({key: result[key] for key in ("start_utc", "end_utc", "wall_seconds",
                                                   "panel_shift_palette_views", "bounds")}))


if __name__ == "__main__":
    main()
