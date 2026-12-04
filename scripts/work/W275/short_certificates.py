"""Extract and independently replay single-window periodic contradictions."""

import time
from itertools import combinations, product

import copy_windows as copies
import hole_bounds as holes
import periodic_bounds as periods
import recheck as trial


def intersection(masks):
    head, *tail = masks
    for mask in tail:
        head &= mask
    return head


def raw_possibilities(order):
    grid = tuple(product(range(9), range(10)))
    if order == "column":
        grid = tuple(sorted(grid, key=lambda cell: (cell[1], cell[0])))
    rank = {coord: label for label, coord in enumerate(grid[:83])}
    for a, b in periods.DISPLACEMENTS:
        safe = {}
        free = set()
        for source, (r, c) in enumerate(grid[:83]):
            row = (r + a) % 9
            col = (c + b) % 10
            if (r, col) in rank and (row, c) in rank and (row, col) in rank:
                safe[rank[row, col]] = frozenset((source,))
            else:
                free.add(source)
        remaining = frozenset(free)
        yield tuple(safe.get(label, remaining) for label in range(83))


def literal_replay(cipher, coordinates, possibilities):
    alive = list(product(range(90), repeat=2))
    counts = [len(alive)]
    for first, last in coordinates:
        alive = [
            (a, b) for a, b in alive
            if not possibilities[a][cipher[first]].isdisjoint(possibilities[b][cipher[last]])
        ]
        counts.append(len(alive))
    return counts


def find_window(cipher, pairs, order, fast, raw):
    grouped = periods.grouped_edges(dict.fromkeys(pairs, 1), "panel")
    choices = []
    for variables, edges in grouped.items():
        assert variables[0] != variables[1]
        coordinates = [(a, b) for a, b, _ in edges]
        masks = [periods.equality(fast, cipher[a], cipher[b], False)[0] for a, b in coordinates]
        if intersection(masks):
            continue
        for width in range(1, len(edges) + 1):
            candidates = [
                tuple(coordinates[i] for i in indices) for indices in combinations(range(len(edges)), width)
                if not intersection([masks[i] for i in indices])
            ]
            if candidates:
                choices.append((width, min(candidates), variables))
                break
    if not choices:
        return None
    width, witness, variables = min(choices)
    remaining = literal_replay(cipher, witness, raw)
    assert remaining[-1] == 0 and all(remaining[:-1])
    assert all(
        literal_replay(cipher, subset, raw)[-1]
        for subset in combinations(witness, width - 1)
    )
    return {
        "layout": order,
        "phase_variables": variables,
        "eligible_displacement_pairs_after_each_edge": remaining,
        "pairs": [
            {"left": copies.SLOTS[a], "right": copies.SLOTS[b], "cipher_ranks": (cipher[a], cipher[b])}
            for a, b in witness
        ],
    }


def audit_plants(known_maps, windows, fast, raw):
    audits = []

    def audit(order, arm, sharing, cipher):
        if (arm, sharing) != ("free-holes", "panel"):
            return
        for window in windows.values():
            groups = periods.grouped_edges(dict.fromkeys(window, 1), "panel")
            for _, edges in groups.items():
                coordinates = [(a, b) for a, b, _ in edges]
                masks = [periods.equality(fast[order], cipher[a], cipher[b], False)[0] for a, b in coordinates]
                joint = intersection(masks)
                assert joint
                assert literal_replay(cipher, coordinates, raw[order])[-1] == bin(joint).count("1")
        audits.append(order)

    masks = periods.row_masks(windows)
    conditions = tuple(product(periods.FILLS, periods.ARMS, periods.SHARING))
    groupings = {sharing: periods.grouped_edges(masks, sharing) for sharing in periods.SHARING}
    transports = {
        (order, arm): fast[order] if arm == "free-holes" else periods.source_tables(order, arm, known_maps)
        for order, arm in product(periods.FILLS, periods.ARMS)
    }
    periods.qualify(conditions, known_maps, masks, groupings, transports, audit)
    assert audits == list(periods.FILLS)
    return audits


def run():
    started = trial.utc_now()
    begin = time.monotonic()
    assert intersection([0b01]) and intersection([0b10]) and intersection([0b01, 0b10]) == 0
    windows = copies.atlas_edges()
    known_maps = holes.qualify_maps()
    fast = {order: periods.source_tables(order, "free-holes", known_maps) for order in periods.FILLS}
    raw = {order: tuple(raw_possibilities(order)) for order in periods.FILLS}
    controls = audit_plants(known_maps, windows, fast, raw)
    bodies, _, chart = trial.read_eye(trial.CSV.read_bytes(), trial.JSON.read_bytes())
    cipher = copies.ranks(bodies, chart)
    outcomes = {
        label: {
            order: find_window(cipher, window, order, fast[order], raw[order])
            for order in periods.FILLS
        }
        for label, window in windows.items()
    }
    qualifying = [label for label, variants in outcomes.items() if all(variants.values())]
    trial.finish_json(trial.RESULTS / "short_certificates.json", {
        "started_utc": started,
        "finished_utc": trial.utc_now(),
        "elapsed_seconds": time.monotonic() - begin,
        "simultaneous_qualifying_windows": qualifying,
        "three_window_certificate": qualifying[:3] if len(qualifying) >= 3 else [],
        "plant_controls": controls,
        "witnesses": outcomes,
    })


if __name__ == "__main__":
    run()
