"""Local copy contradictions for arbitrary period-20 torus displacements."""

import random
import time
from collections import defaultdict
from itertools import combinations, product

import copy_windows as copies
import hole_bounds as holes
import model
import recheck as trial


SEED = 2026120327504
FILLS = ("row", "column")
ARMS = ("first-return", "free-holes")
SHARING = ("global", "side", "panel")
DISPLACEMENTS = holes.DISPLACEMENTS
SHIFTS = len(DISPLACEMENTS)


def variable(slot, sharing):
    name, clock = copies.SLOTS[slot]
    stream = {"global": "all", "side": name[:-1], "panel": name}[sharing]
    return stream, clock % 20


def row_masks(windows):
    masks = defaultdict(int)
    for i, row in enumerate(windows.values()):
        for edge in row:
            masks[edge] |= 1 << i
    return masks


def grouped_edges(masks, sharing):
    groups = defaultdict(list)
    for (a, b), rows in sorted(masks.items()):
        left, right = variable(a, sharing), variable(b, sharing)
        if right < left:
            a, b = b, a
            left, right = right, left
        groups[left, right].append((a, b, rows))
    return dict(sorted(groups.items()))


def source_tables(order, arm, known_maps):
    inverse_sets = [[] for _ in range(83)]
    independent_sets = [[] for _ in range(83)]
    shifts_reaching_source = [[0] * 83 for _ in range(83)]
    for i, (dr, dc) in enumerate(DISPLACEMENTS):
        forced, paths = known_maps[order, dr, dc]
        forward = dict(enumerate(paths[0])) if arm == "first-return" else forced
        inverse = {q: p for p, q in forward.items()}
        remaining = set(range(83)) - forward.keys()
        possible_elsewhere = {
            rank for rank in range(83) if not (
                holes.shift_rank(rank, order, dr, 0) < 83
                and holes.shift_rank(rank, order, 0, dc) < 83
                and holes.shift_rank(rank, order, dr, dc) < 83
            )
        }
        for cipher in range(83):
            possible = {inverse[cipher]} if cipher in inverse else remaining
            for rank in possible:
                shifts_reaching_source[cipher][rank] |= 1 << i
            inverse_sets[cipher].append(tuple(sorted(possible)))
            if arm == "first-return":
                independent = {model.walk(cipher, order, -dr, -dc)[0]}
            else:
                forced_plain = holes.inverse_forced(cipher, order, dr, dc)
                independent = possible_elsewhere if forced_plain is None else {forced_plain}
            assert possible == independent and independent
            independent_sets[cipher].append(frozenset(independent))
    return inverse_sets, shifts_reaching_source, independent_sets


def equality(transport, a, b, same_variable):
    if same_variable:
        return ((1 << SHIFTS) - 1 if a == b else 0), SHIFTS
    inverse_sets, right_shifts, independent = transport
    agrees = 0
    for i, sources in enumerate(inverse_sets[a]):
        mask = 0
        for rank in sources:
            mask |= right_shifts[b][rank]
        agrees |= mask << (i * SHIFTS)

    width = SHIFTS * SHIFTS
    alternate = bytearray((width + 7) // 8)
    for i, left in enumerate(independent[a]):
        for j, right in enumerate(independent[b]):
            if not left.isdisjoint(right):
                position = i * SHIFTS + j
                alternate[position // 8] |= 1 << (position % 8)
    assert agrees == int.from_bytes(alternate, "little")
    return agrees, width


def nonbijection(pairs):
    left, right = {}, {}
    for a, b in pairs:
        left.setdefault(a, b)
        right.setdefault(b, a)
    conflict = any(left[a] != b or right[b] != a for a, b in pairs)
    assert conflict == any((a == c) != (b == d) for (a, b), (c, d) in combinations(pairs, 2))
    return conflict


def minimum_bad(rows):
    width = rows[0][1]
    at_least = [(1 << width) - 1]
    by_setting = [len(rows)] * width
    for mask, space in rows:
        assert space == width
        at_least.append(0)
        for k in range(len(at_least) - 1, 0, -1):
            at_least[k] |= at_least[k - 1] & mask
        while mask:
            lowest = mask & -mask
            by_setting[lowest.bit_length() - 1] -= 1
            mask ^= lowest
    primary = len(rows) - max(k for k, mask in enumerate(at_least) if mask)
    assert primary == min(by_setting)
    return primary


def assess(cipher, groups, transport, omissions):
    totals = [[0, 0, 0] for _ in omissions]
    examples = [None] * len(omissions)
    cached = {}
    for labels, edges in groups.items():
        same_variable = labels[0] == labels[1]
        cipher_pairs = [(cipher[a], cipher[b]) for a, b, _ in edges]
        candidates = []
        for a, b in cipher_pairs:
            key = a, b, same_variable
            if key not in cached:
                cached[key] = equality(transport, a, b, same_variable)
            candidates.append(cached[key])
        retained = [
            tuple(i for i, (_, _, membership) in enumerate(edges) if membership & ~removed)
            for _, removed in omissions
        ]
        for keep in set(retained):
            if not keep:
                continue
            bad = minimum_bad([candidates[i] for i in keep])
            conflict = nonbijection([cipher_pairs[i] for i in keep])
            for omit_index, kept in enumerate(retained):
                if keep != kept:
                    continue
                total = totals[omit_index]
                total[0] += bad
                total[1] += conflict
                total[2] += bad > 0 or conflict
                if (bad or conflict) and examples[omit_index] is None:
                    examples[omit_index] = {
                        "variables": labels,
                        "minimum_bad_pairs": bad,
                        "nonbijection": conflict,
                    }
    return totals, examples


def validate_tiny():
    pairs = tuple(product(range(2), repeat=2))
    forward = ((0, 1), (1, 0))
    cases = 0
    for width in (1, 2):
        for observations in product(pairs, repeat=width):
            for shared in (False, True):
                trials = [(a, b) for a, b in product(forward, repeat=2) if not shared or a == b]
                scores = [
                    (sum(1 << i for i, (a, b) in enumerate(trials) if a.index(left) == b.index(right)), len(trials))
                    for left, right in observations
                ]
                minimum = min(
                    sum(a[left] != b[right] for left, right in observations)
                    for a, b in trials
                )
                assert minimum == minimum_bad(scores)
                impossible = nonbijection(observations) or (shared and any(a != b for a, b in observations))
                assert impossible == (minimum > 0)
                cases += 1
    assert nonbijection(((0, 1), (0, 0)))
    assert equality(None, 0, 1, True)[0] == 0
    return cases


def qualify(conditions, known_maps, masks, groupings, transports, audit=None):
    rng = random.Random(SEED)
    graph = copies.by_union(len(copies.SLOTS), masks)
    chart = [glyph for glyph in range(125) if glyph % 3 != 1][:83]
    chart_index = {glyph: rank for rank, glyph in enumerate(chart)}
    checked = []
    for packet, (order, arm, sharing) in enumerate(conditions):
        plaintext = [None] * len(copies.SLOTS)
        for component in graph:
            rank = rng.randrange(83)
            for node in component:
                plaintext[node] = rank
        variables = [variable(node, sharing) for node in range(len(copies.SLOTS))]
        candidates = {key: DISPLACEMENTS[rng.randrange(SHIFTS)] for key in sorted(set(variables))}
        forwards = {}
        for key, (dr, dc) in candidates.items():
            forced, paths = known_maps[order, dr, dc]
            forwards[key] = paths[0] if arm == "first-return" else holes.complete(forced, rng)

        cipher = []
        for i, (name, length) in enumerate(zip(trial.NAMES, trial.LENGTHS)):
            nodes = [copies.INDEX[name, clock] for clock in range(length)]
            frame = (91 + 7 * i + packet) % 125
            ranks = [forwards[variables[node]][plaintext[node]] for node in nodes]
            values = [frame] + [chart[rank] for rank in ranks]
            rows = trial.synthetic_rows(values)
            slots = trial.triangles(rows)
            unpacked = [slot["value"] for slot in slots]
            assert unpacked == values and trial.restore(unpacked, rows, slots) == rows
            panel = [chart_index[glyph] for glyph in unpacked[1:]]
            assert [forwards[variables[node]].index(rank) for node, rank in zip(nodes, panel)] == [
                plaintext[node] for node in nodes
            ]
            cipher.extend(panel)
        totals, witnesses = assess(cipher, groupings[sharing], transports[order, arm], [((), 0)])
        assert totals == [[0, 0, 0]] and witnesses == [None]
        if audit is not None:
            audit(order, arm, sharing, cipher)
        checked.append([order, arm, sharing])
    return checked


def run():
    started = trial.utc_now()
    begin = time.monotonic()
    known_maps = holes.qualify_maps()
    windows = copies.atlas_edges()
    masks = row_masks(windows)
    names = tuple(windows)
    omissions = [
        (tuple(names[i] for i in indices), sum(1 << i for i in indices))
        for count in (0, 1, 2)
        for indices in combinations(range(len(names)), count)
    ]
    conditions = tuple(product(FILLS, ARMS, SHARING))
    groupings = {sharing: grouped_edges(masks, sharing) for sharing in SHARING}
    transports = {
        (order, arm): source_tables(order, arm, known_maps)
        for order, arm in product(FILLS, ARMS)
    }
    tiny = validate_tiny()
    plants = qualify(conditions, known_maps, masks, groupings, transports)
    framed, _, chart = trial.read_eye(trial.CSV.read_bytes(), trial.JSON.read_bytes())
    cipher = copies.ranks(framed, chart)
    results = {}
    for order, arm, sharing in conditions:
        totals, examples = assess(cipher, groupings[sharing], transports[order, arm], omissions)
        results[f"{order}/{arm}/{sharing}"] = [
            {"omitted": labels, "min_violated_edges": bad, "nonbijection_groups": conflicts,
             "impossible_groups": impossible, "first_contradiction": example}
            for (labels, _), (bad, conflicts, impossible), example in zip(omissions, totals, examples)
        ]
    trial.finish_json(trial.RESULTS / "periodic_bounds.json", {
        "started_utc": started,
        "finished_utc": trial.utc_now(),
        "elapsed_seconds": time.monotonic() - begin,
        "seed": SEED,
        "tiny_cases": tiny,
        "plants": plants,
        "phase_groups": {sharing: len(groups) for sharing, groups in groupings.items()},
        "unique_pairs": len(masks),
        "result": results,
    })


if __name__ == "__main__":
    run()
