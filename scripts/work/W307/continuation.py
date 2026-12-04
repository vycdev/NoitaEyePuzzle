"""Bound the longest in-inventory continuation jointly with two complete panels."""

import json
import random
import time
from dataclasses import dataclass
from itertools import combinations, groupby, product
from pathlib import Path

import alphabet_bound as ab
import replay
import trial


THRESHOLDS = (12, 24, 36)


@dataclass(frozen=True)
class Cell:
    index: int
    phase: int
    allowed: int


def canonical_wire(panels, chart, frame):
    start = 2 if frame == "clear" else 1
    primary = [[(panel.rails[i], chart.index(panel.values[i])) for i in range(start, len(panel.values))]
               for panel in panels.values()]
    reconstructed = []
    for panel in panels.values():
        triangles = replay.physical_triangles(panel.rows)
        reconstructed.append([(t.rail, chart.index(t.value)) for t in triangles[start:]])
    assert primary == reconstructed
    return primary, start


def track_layout(wire):
    return [[(i, rank) for i, (kind, rank) in enumerate(wire) if kind == rail] for rail in ab.RAILS]


def first_after_both(track, lags, end):
    if any(len(rail) <= lag for rail, lag in zip(track, lags)):
        return end
    return max(rail[lag][0] for rail, lag in zip(track, lags))


def allowed_mask(packed_counts, modulus):
    return sum(bool(packed_counts & (1 << (ab.FIELD_BITS * k))) << k for k in range(modulus))


def register(support, modulus):
    masks = {(u, sign): sum(1 << k for k in range(modulus) if (u + sign * k) % modulus in support)
             for u, sign in product(range(modulus), (1, 0, -1))}
    packed = ab.PackedCounts(modulus, support)
    for (u, coefficient), mask in masks.items():
        assert mask == allowed_mask(packed.allowed_rotated(u, coefficient), modulus)
    return masks


def panel_constraints(wire, lags, law, sign, support, modulus, masks):
    tracks = track_layout(wire)
    cells = [None] * len(wire)
    independent = [None] * len(wire)
    for rail_index, (track, lag) in enumerate(zip(tracks, lags)):
        residues = []
        ranks = [rank for _, rank in track]
        phase_start = 0 if rail_index == 0 else lags[0]
        for t, (index, c) in enumerate(track):
            phase = phase_start + (t % lag)
            if law == "ciphertext":
                u = c if t < lag else c - sign * ranks[t - lag]
                coefficient = -sign if t < lag else 0
            else:
                u = c if t < lag else c - sign * residues[t - lag]
                residues.append(u % modulus)
                coefficient = (-sign) ** (t // lag + 1)
            cells[index] = Cell(index, phase, masks[(u % modulus, coefficient)])

        for r in range(lag):
            chain = track[r::lag]
            for j, (index, c) in enumerate(chain):
                if law == "ciphertext":
                    if j == 0:
                        shifts = [(c - p) * sign for p in support]
                    else:
                        decoded = (c - chain[j - 1][1] * sign) % modulus
                        shifts = range(modulus) if decoded in support else ()
                else:
                    axis = sum(rank * (-sign) ** distance for distance, (_, rank) in enumerate(reversed(chain[:j + 1])))
                    shifts = [(p - axis) * (-sign) ** (j + 1) for p in support]
                allowed = sum(1 << (value % modulus) for value in shifts)
                independent[index] = Cell(index, phase_start + r, allowed)
    assert cells == independent
    return cells, independent, first_after_both(tracks, lags, len(wire))


def intersection(cells, phases, modulus):
    feasible = [(1 << modulus) - 1] * phases
    for cell in cells:
        feasible[cell.phase] &= cell.allowed
    return feasible


def longest_window(cells, base):
    best_start, best_width = None, 0
    for lo in range(len(cells)):
        if len(cells) - lo <= best_width:
            break
        feasible = base.copy()
        for hi in range(lo, len(cells)):
            cell = cells[hi]
            feasible[cell.phase] &= cell.allowed
            if not feasible[cell.phase]:
                break
            if hi - lo + 1 > best_width:
                best_start, best_width = cells[lo].index, hi - lo + 1
    return best_start, best_width


def independent_width(cells, base):
    def possible(width):
        for start in range(len(cells) - width + 1):
            masks = base.copy()
            for cell in cells[start:start + width]:
                masks[cell.phase] &= cell.allowed
            if all(masks):
                return True
        return False

    low, high = 0, len(cells) + 1
    while high - low > 1:
        middle = (low + high) // 2
        if possible(middle):
            low = middle
        else:
            high = middle
    return low


def record(stats, pair, third, start, width, frame, lags):
    stats["pair_third_cases"] += 1
    for threshold in THRESHOLDS:
        stats["at_least"][str(threshold)] += width >= threshold
    if width > stats["longest"]:
        body_cell = start + (frame == "clear")
        stats["longest"] = width
        stats["coordinate_witness"] = {"pair": pair, "third": third, "lags": lags,
                                       "body_cells": [body_cell, body_cell + width]}


def summary():
    return {"complete_pair_cases": 0, "pair_third_cases": 0, "longest": 0,
            "at_least": {str(width): 0 for width in THRESHOLDS}, "coordinate_witness": None}


def fixed_menu(panels, chart, verify_menu, masks_by_support):
    results = {}
    names = list(panels)
    pairs = list(combinations(range(len(names)), 2))
    for law, frame, sign in ab.CONFIGURATIONS:
        wires, _ = canonical_wire(panels, chart, frame)
        config = f"{law}/{frame}/{sign:+d}"
        results[config] = {}
        for support_name, support in ab.INVENTORIES.items():
            results[config][support_name] = {}
            for label, lags in ab.CHECKPOINTS.items():
                constraints = [panel_constraints(wire, lags, law, sign, support, 83, masks_by_support[support_name])
                               for wire in wires]
                phases = sum(lags)
                individual = [intersection(cells, phases, 83) for cells, _, _ in constraints]
                stats = summary()
                for pair_id, (i, j) in enumerate(pairs):
                    base = [a & b for a, b in zip(individual[i], individual[j])]
                    if verify_menu:
                        assert all(base) == (verify_menu[config][support_name][label]["pairs"][pair_id] == 0)
                    if not all(base):
                        continue
                    stats["complete_pair_cases"] += 1
                    for k, (cells, other, boundary) in enumerate(constraints):
                        if k in (i, j) or boundary >= len(cells):
                            continue
                        start, width = longest_window(cells[boundary:], base)
                        assert width == independent_width(other[boundary:], base)
                        if law == "ciphertext":
                            assert width == longest_constant_run(cells[boundary:])
                        record(stats, [names[i], names[j]], names[k], start, width, frame, lags)
                results[config][support_name][label] = stats
    return results


def longest_constant_run(cells):
    return max((sum(1 for _ in run) for ok, run in groupby(bool(cell.allowed) for cell in cells) if ok), default=0)


def rail_options(tracks, support, sign):
    """For each lag, separate initial phase restrictions and fixed tail alphabets."""
    rail_ranks = [[rank for _, rank in track] for track in tracks]
    options = []
    for lag in range(1, max(map(len, tracks)) + 1):
        phases = [[sum(1 << ((sign * (rank - p)) % 83) for p in support) for rank in ranks[:lag]]
                  for ranks in rail_ranks]
        tail_ok = [all((c - sign * prior) % 83 in support for prior, c in zip(ranks, ranks[lag:]))
                   for ranks in rail_ranks]
        options.append((phases, tail_ok))
    return options


def active_ciphertext(panels, chart, expected, masks_by_support):
    results = {}
    names = list(panels)
    for frame, sign in product(ab.FRAMES, ab.SIGNS):
        wires, _ = canonical_wire(panels, chart, frame)
        tracks = [track_layout(wire) for wire in wires]
        config = f"ciphertext/{frame}/{sign:+d}"
        results[config] = {}
        for support_name, support in ab.INVENTORIES.items():
            rail_rules = [rail_options([panel[r] for panel in tracks], support, sign) for r in range(2)]
            stats = summary()
            for i, j in combinations(range(len(panels)), 2):
                candidate = [[length for length, (prefix, tail_ok) in enumerate(laws, 1)
                              if length < min(len(tracks[i][r]), len(tracks[j][r])) and tail_ok[i] and tail_ok[j]
                              and all(a & b for a, b in zip(prefix[i], prefix[j]))]
                             for r, laws in enumerate(rail_rules)]
                for lags in product(*candidate):
                    thirds = [(k, first_after_both(track, lags, len(wires[k]))) for k, track in enumerate(tracks)
                              if k not in (i, j)]
                    valid = [(k, boundary) for k, boundary in thirds if boundary < len(wires[k])]
                    if not valid:
                        continue
                    stats["complete_pair_cases"] += 1
                    for k, boundary in valid:
                        if support_name == "full":
                            start, width = boundary, len(wires[k]) - boundary
                        else:
                            cells, independent, independently_located = panel_constraints(
                                wires[k], lags, "ciphertext", sign, support, 83, masks_by_support[support_name]
                            )
                            assert boundary == independently_located
                            base = [(1 << 83) - 1] * sum(lags)
                            start, width = longest_window(cells[boundary:], base)
                            assert width == longest_constant_run(independent[boundary:])
                        record(stats, [names[i], names[j]], names[k], start, width, frame, lags)
            assert stats["complete_pair_cases"] == expected[config][support_name]["length_menu"]["active_panel_pair_length_survivors"]
            results[config][support_name] = stats
    return results


def tiny_encrypt(wire, primers, law, sign, modulus):
    c, p = {rail: [] for rail in ab.RAILS}, {rail: [] for rail in ab.RAILS}
    stream = []
    for rail, plain in wire:
        t, lag = len(p[rail]), len(primers[rail])
        history = c[rail] if law == "ciphertext" else p[rail]
        tap = primers[rail][t] if t < lag else history[t - lag]
        cipher = (plain + sign * tap) % modulus
        c[rail].append(cipher)
        p[rail].append(plain)
        stream.append((rail, cipher))
    return stream


def exhaustive_case(wires, law, sign, lags, support, modulus):
    def plaintext(wire, primers):
        lanes = track_layout(wire)
        answer = [None] * len(wire)
        for cells, primer in zip(lanes, primers):
            decoded = ab.direct_decrypt([c for _, c in cells], primer, law, sign, modulus)
            for (index, _), rank in zip(cells, decoded):
                answer[index] = rank
        return answer

    pairs = list(combinations(range(3), 2))
    maxima = {pair: -1 for pair in pairs}
    boundaries = [first_after_both(track_layout(wire), lags, len(wire)) for wire in wires]
    for flat in product(range(modulus), repeat=sum(lags)):
        primers = (flat[:lags[0]], flat[lags[0]:])
        plain = [plaintext(wire, primers) for wire in wires]
        clean = [all(rank in support for rank in row) for row in plain]
        for i, j in pairs:
            if clean[i] and clean[j]:
                k = 3 - i - j
                longest = max((sum(1 for _ in run) for ok, run in groupby(x in support for x in plain[k][boundaries[k]:])
                               if ok), default=0)
                maxima[(i, j)] = max(maxima[(i, j)], longest)
    return maxima


def tiny_controls():
    rng = random.Random(trial.MASTER_SEED)
    count = 0
    legal = {True: 0, False: 0}
    for modulus, law, sign, plant in product((3, 5, 7), ab.LAWS, ab.SIGNS, (True, False)):
        support = {0, 1}
        masks = register(support, modulus)
        lags = (1, 2)
        primes = {rail: [rng.randrange(modulus) for _ in range(lag)] for rail, lag in zip(ab.RAILS, lags)}
        wires = []
        for length in (8, 9, 10):
            if plant:
                plain = [(ab.RAILS[i % 2], rng.choice(sorted(support))) for i in range(length)]
                wires.append(tiny_encrypt(plain, primes, law, sign, modulus))
            else:
                wires.append([(ab.RAILS[i % 2], rng.randrange(modulus)) for i in range(length)])
        expected = exhaustive_case(wires, law, sign, lags, support, modulus)
        constraints = [panel_constraints(wire, lags, law, sign, support, modulus, masks) for wire in wires]
        for (i, j), width in expected.items():
            k = 3 - i - j
            b = constraints[k][2]
            base = intersection(constraints[i][0] + constraints[j][0], sum(lags), modulus)
            if all(base):
                assert width == longest_window(constraints[k][0][b:], base)[1]
                assert width == independent_width(constraints[k][1][b:], base)
            else:
                assert width == -1
            legal[width >= 0] += 1
            count += 1
    assert all(legal.values())
    return {"tiny_packets": count // 3, "pair_checks": count, "legal_pairs": legal[True], "impossible_pairs": legal[False]}


def main():
    start = time.perf_counter()
    note = trial.NOTE.read_text(encoding="utf-8")
    protocol = note.split("### Follow-up 4 —", 1)[1].split("\n### Follow-up", 1)[0].strip()
    tiny = tiny_controls()
    masks = {name: register(support, 83) for name, support in ab.INVENTORIES.items()}
    eyes = trial.read_eye()
    chart = sorted({glyph for panel in eyes.values() for glyph in panel.values[1:]})
    previous_path = trial.RESULTS / "alphabet_bound.json"
    previous = json.loads(previous_path.read_text(encoding="utf-8"))
    assert chart == previous["chart"]
    expected = previous["eye_scores"]
    fixed = fixed_menu(eyes, chart, expected, masks)
    all_cfb = active_ciphertext(eyes, chart, expected, masks)
    controls = []
    for row in [row for row in previous["coupled_nulls"] if row["status"] == "complete"][:12]:
        packet, info = ab.coupled_null(eyes, row["seed"])
        assert info == {k: v for k, v in row.items() if k not in ("id", "scores")}
        scores = fixed_menu(packet, chart, None, masks)
        for config, shapes in scores.items():
            for support, settings in shapes.items():
                for tag, outcome in settings.items():
                    assert outcome["complete_pair_cases"] == row["scores"][config][support][tag]["zero_pairs"]
        controls.append({"id": row["id"], "fixed_scores": scores})
    path = trial.RESULTS / "continuation.json"
    receipt = {"command": "python3 -B scripts/work/W307/continuation.py", "protocol_sha256": trial.sha256(protocol.encode()),
               "inputs": [trial.pin(p) for p in (trial.CSV_PATH, trial.JSON_PATH, previous_path)],
               "code": [trial.pin(p) for p in (Path(__file__).resolve(), Path(ab.__file__).resolve(), trial.SCRIPT)],
               "tiny": tiny, "fixed_length_eyes": fixed, "active_ciphertext_eyes": all_cfb,
               "fixed_length_nulls": controls, "elapsed_seconds": time.perf_counter() - start}
    trial.write_json(path, receipt, indent=2)
    print(f"{path.relative_to(trial.ROOT)}: {len(controls)} common-column nulls, {receipt['elapsed_seconds']:.2f} seconds")


if __name__ == "__main__":
    main()
