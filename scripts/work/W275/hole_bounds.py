"""Certify unavoidable characters when any local hole repair is permitted."""

import random
import time
from collections import Counter, defaultdict
from itertools import permutations, product

import copy_windows
import model
import torus_oracle as oracle
import recheck as trial


SEED = 2026120327503
PROSE = frozenset(range(30))
EXTENDED = PROSE | frozenset(model.ALPHABET.index(letter) for letter in "0123456789.,!?'-:;")
DISPLACEMENTS = tuple(product(range(9), range(10)))


def shift_rank(rank, order, dr, dc):
    row, col = (divmod(rank, 10) if order == "row" else divmod(rank, 9)[::-1])
    row, col = (row + dr) % 9, (col + dc) % 10
    return row * 10 + col if order == "row" else col * 9 + row


def maps(order, dr, dc):
    joint = oracle.occupied_successors(order, dr, dc)
    row = oracle.occupied_successors(order, dr, 0)
    col = oracle.occupied_successors(order, 0, dc)
    row_first = tuple(col[intermediate] for intermediate in row)
    col_first = tuple(row[intermediate] for intermediate in col)
    forced = {}
    for source in range(83):
        steps = [shift_rank(source, order, a, b) for a, b in ((dr, 0), (0, dc), (dr, dc))]
        if max(steps) < 83:
            forced[source] = steps[-1]
            assert joint[source] == row_first[source] == col_first[source] == steps[-1]
    return forced, (joint, row_first, col_first)


def inverse_forced(target, order, dr, dc):
    if order == "row":
        row, col = target // 10, target % 10
    else:
        row, col = target % 9, target // 9
    prev_row = (row - dr) % 9
    prev_col = (col - dc) % 10
    points = ((row, prev_col), (prev_row, col), (prev_row, prev_col))
    ranks = tuple(r * 10 + c if order == "row" else c * 9 + r for r, c in points)
    return None if any(rank >= 83 for rank in ranks) else ranks[-1]


def inverse_maps(target, order, dr, dc):
    joint = model.walk(target, order, -dr, -dc)[0]
    column_undo = model.walk(target, order, 0, -dc)[0]
    row_undo = model.walk(target, order, -dr, 0)[0]
    return (joint, model.walk(column_undo, order, -dr, 0)[0], model.walk(row_undo, order, 0, -dc)[0])


def qualify_maps():
    seen = {}
    for order in ("row", "column"):
        for dr, dc in DISPLACEMENTS:
            forced, paths = maps(order, dr, dc)
            inverse = {target: source for source, target in forced.items()}
            for cipher in range(83):
                assert inverse.get(cipher) == inverse_forced(cipher, order, dr, dc)
                recovered = inverse_maps(cipher, order, dr, dc)
                assert all(perm[source] == cipher for perm, source in zip(paths, recovered))
            seen[(order, dr, dc)] = (forced, paths)
    return seen


def largest_sum(weights, count):
    top = sum(sorted(weights, reverse=True)[:count])
    layers = sum(min(count, sum(value >= level for value in weights)) for level in range(1, max(weights, default=0) + 1))
    assert top == layers
    return top


def minimum_outside(size, forced, counts, palette):
    assigned = set(forced.values())
    fixed_cost = sum(counts[dest] for source, dest in forced.items() if source not in palette)
    unresolved = [counts[dest] for dest in range(size) if dest not in assigned]
    allowance = len(palette.difference(forced))
    return fixed_cost + sum(unresolved) - largest_sum(unresolved, allowance)


def qualify_optimum(rng):
    for size in range(1, 7):
        for _ in range(40):
            targets = list(range(size))
            rng.shuffle(targets)
            fixed_size = rng.randrange(size + 1)
            forced = dict(enumerate(targets[:fixed_size]))
            counts = [rng.randrange(6) for _ in targets]
            palette = frozenset(range(rng.randrange(size + 1)))
            brute = min(
                sum(counts[target] for rank, target in enumerate(targets[:fixed_size] + list(tail)) if rank not in palette)
                for tail in permutations(targets[fixed_size:])
            )
            assert brute == minimum_outside(size, forced, counts, palette)
    assert minimum_outside(4, {0: 0}, [0, 9, 8, 3], {0, 1}) == 11


def residues(setting, name, clock):
    dr, dc = setting.shift(name.startswith("west"), clock)
    return dr % 9, dc % 10


def certify_packet(bodies, setting, known_maps, components):
    grouped = defaultdict(Counter)
    differences = [0, 0]
    stable = []
    by_body = {}
    for name, body in bodies.items():
        known = []
        for clock, cipher in enumerate(body):
            dr, dc = residues(setting, name, clock)
            grouped[dr, dc][cipher] += 1
            known.append(inverse_forced(cipher, setting.order, dr, dc))
            a, b, c = inverse_maps(cipher, setting.order, dr, dc)
            differences[0] += a != b
            differences[1] += a != c
        by_body[name] = sum(rank is not None for rank in known)
        stable.extend(known)

    rank_counts = Counter(rank for rank in stable if rank is not None)
    fixed_bounds = [
        sum(
            minimum_outside(83, known_maps[(setting.order, *shift)][0], counts, palette)
            for shift, counts in grouped.items()
        )
        for palette in (PROSE, EXTENDED)
    ]
    free_naming_bounds = [
        sum(rank_counts.values()) - largest_sum(tuple(rank_counts.values()), size)
        for size in (30, 48)
    ]

    copy_costs = [[], [], []]
    for omitted, groups in components:
        settled = tuple(tuple(node for node in group if stable[node] is not None) for group in groups)
        cost = copy_windows.min_substitutions(stable, tuple(group for group in settled if group))
        copy_costs[len(omitted)].append((cost, omitted))
    return {
        "known_palette_costs": fixed_bounds,
        "unknown_naming_costs": free_naming_bounds,
        "forced_rank_count": len(rank_counts),
        "forced_by_body": by_body,
        "sequential_axis_changes": differences,
        "forced_copy_cost_by_omissions": [min(arm) for arm in copy_costs] if components else [],
    }


def complete(forced, rng):
    free = sorted(set(range(83)) - set(forced.values()))
    rng.shuffle(free)
    mapping = [forced.get(rank) for rank in range(83)]
    for rank, target in zip((i for i in range(83) if i not in forced), free):
        mapping[rank] = target
    assert sorted(mapping) == list(range(83))
    return tuple(mapping)


def pack_planted(plain, paths, setting, chart, packet):
    cipher = {}
    index = {glyph: rank for rank, glyph in enumerate(chart)}
    for i, (name, body) in enumerate(plain.items()):
        maps_by_clock = [paths[residues(setting, name, clock)] for clock in range(len(body))]
        values = [chart[perm[rank]] for rank, perm in zip(body, maps_by_clock)]
        frame = (91 + 7 * i + packet) % 125
        rows = trial.synthetic_rows([frame] + values)
        slots = trial.triangles(rows)
        physical = [slot["value"] for slot in slots]
        assert physical == [frame] + values
        cipher[name] = [index[glyph] for glyph in physical[1:]]
        recovered = [perm.index(target) for perm, target in zip(maps_by_clock, cipher[name])]
        assert recovered == body and trial.restore(physical, rows, slots) == rows
    return cipher


def qualify_packets(rng, known_maps):
    receipts = []
    chart = [glyph for glyph in range(125) if glyph % 3 != 1][:83]
    for number, setting in enumerate(model.menu(("both",))):
        shifts = {
            residues(setting, name, clock)
            for name in trial.NAMES for clock in range(20)
        }
        maps_for_setting = {shift: known_maps[(setting.order, *shift)] for shift in sorted(shifts)}
        for arm in (0, 1):
            packet = 2 * number + arm
            plain = {}
            for i, (name, length) in enumerate(zip(trial.NAMES, trial.LENGTHS)):
                source = trial.SOURCES[(i + packet) % len(trial.SOURCES)]
                normalized = " ".join("".join(letter if letter in model.PALETTE else " " for letter in source).split())
                start = rng.randrange(len(normalized) - length + 1)
                plain[name] = [model.ALPHABET.index(letter) for letter in normalized[start:start + length]]
            routes = (
                [{"repair": {shift: complete(forced, rng) for shift, (forced, _) in maps_for_setting.items()}}]
                if arm == 0 else
                [{label: {shift: perms[k] for shift, (_, perms) in maps_for_setting.items()}}
                 for label, k in (("row-first", 1), ("column-first", 2))]
            )
            for route in routes:
                [(label, paths)] = route.items()
                cipher = pack_planted(plain, paths, setting, chart, packet)
                clean = certify_packet(cipher, setting, known_maps, ())
                assert clean["known_palette_costs"] == [0, 0]
                assert clean["unknown_naming_costs"] == [0, 0]
                # Insert one unsupported rank where the chosen mapping is forced.
                name = trial.NAMES[0]
                clock, forbidden = next(
                    (clock, rank)
                    for clock in range(len(plain[name]))
                    for rank in maps_for_setting[residues(setting, name, clock)][0]
                    if rank not in EXTENDED
                )
                perturbed = {name: body.copy() for name, body in plain.items()}
                perturbed[name][clock] = forbidden
                altered = pack_planted(perturbed, paths, setting, chart, packet)
                violation = certify_packet(altered, setting, known_maps, ())
                assert violation["known_palette_costs"] == [1, 1]
                receipts.append({"packet": packet + 1, "setting": setting.label, "route": label,
                                 "clean_count": clean["known_palette_costs"],
                                 "injected_count": violation["known_palette_costs"]})
    return receipts


def run():
    started = trial.utc_now()
    start = time.monotonic()
    rng = random.Random(SEED)
    assert len(EXTENDED) == 48
    known_maps = qualify_maps()
    qualify_optimum(rng)
    plants = qualify_packets(rng, known_maps)
    graphs = tuple(copy_windows.omission_graphs(copy_windows.atlas_edges()))
    framed, _, chart = trial.read_eye(trial.CSV.read_bytes(), trial.JSON.read_bytes())
    chart_index = {glyph: rank for rank, glyph in enumerate(chart)}
    bodies = {name: [chart_index[glyph] for glyph in body[1:]] for name, body in framed.items()}
    outcomes = {
        setting.label: certify_packet(bodies, setting, known_maps, graphs)
        for setting in model.menu(("both",))
    }
    trial.finish_json(trial.RESULTS / "hole_bounds.json", {
        "started_utc": started,
        "finished_utc": trial.utc_now(),
        "elapsed_seconds": time.monotonic() - start,
        "seed": SEED,
        "tiny_fixtures": 240,
        "palette_widths": [30, 48],
        "extended_palette": "".join(model.ALPHABET[rank] for rank in sorted(EXTENDED)),
        "forced_edges_histograms": {
            order: dict(sorted(Counter(
                len(partial) for (fill, _, _), (partial, _) in known_maps.items() if fill == order
            ).items()))
            for order in ("row", "column")
        },
        "plants": plants,
        "outcomes": outcomes,
    })


if __name__ == "__main__":
    run()
