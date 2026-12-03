"""Check phase robustness and rank-free copy constraints in the W097 atlas."""

import json
import random
import time
from collections import Counter, defaultdict
from itertools import cycle, permutations, product
from pathlib import Path

import physical
import trial


FIELD = trial.MODULUS
PHASES = tuple(range(32)) + (None,)
MASK_MENU = tuple(product(trial.KEYWORDS, PHASES))
PHASE_SEED = 20261203098
CERTIFICATE_SEED = 20261203099
NULL_DRAWS = 399


def setting_label(setting):
    word, phase = setting
    return f"{word}/{'straight' if phase is None else phase}"


def literal_masks(setting, length):
    keyword, phase = setting
    return tuple(
        (trial.key_rank(keyword, t) + 11 * t + (0 if phase is None else 8 * ((t + phase) // 32))) % FIELD
        for t in range(length)
    )


def stepped_masks(setting, length):
    keyword, phase = setting
    upcoming = iter(()) if phase is None else iter(range(32 - phase, length, 32))
    next_jump = next(upcoming, None)
    distance = 0
    values = []
    for t, letter in enumerate(cycle(keyword)):
        if t == length:
            break
        if t:
            distance += 11
        if t == next_jump:
            distance += 8
            next_jump = next(upcoming, None)
        values.append((distance + trial.REPLAY_ALPHABET.index(letter)) % FIELD)
    return tuple(values)


def inputs():
    receipt = json.loads((trial.RESULT / "trial.json").read_text())
    source = {
        path: path.read_bytes()
        for path in (trial.CSV_PATH, trial.JSON_PATH, trial.ATLAS)
    }
    assert {
        str(path.relative_to(trial.ROOT)): trial.digest(content) for path, content in source.items()
    } == receipt["input_sha256"]
    panels = trial.load_panels(source[trial.CSV_PATH])
    physical_panels = physical.physical_panels(json.loads(source[trial.JSON_PATH])["messages"], trial.NAMES)
    chart = tuple(receipt["sorted_chart"])
    assert chart == tuple(range(FIELD)) and panels == physical_panels
    bodies = tuple(panel[1:] for panel in panels.values())
    parents = tuple(panel[1:] for panel in physical_panels.values())
    atlas = trial.parse_atlas(source[trial.ATLAS].decode())
    return bodies, parents, atlas, receipt


def physical_edges(atlas):
    rows = {}
    for passage, left, right in atlas:
        rows[passage] = tuple(
            ((left.body, left.start + j), (right.body, right.start + j))
            for j in range(left.width)
        )
    return rows


def union_components(edges):
    parent = {node: node for edge in edges for node in edge}

    def root(node):
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    for left, right in edges:
        parent[root(right)] = root(left)
    groups = defaultdict(list)
    for node in sorted(parent):
        groups[root(node)].append(node)
    return tuple(sorted(map(tuple, groups.values())))


def flood_components(atlas):
    """Rebuild the physical partition directly from the registered spans."""
    neighbors = defaultdict(set)
    for _, left, right in atlas:
        left_cells = ((left.body, t) for t in range(left.start, left.start + left.width))
        right_cells = ((right.body, t) for t in range(right.start, right.start + right.width))
        for a, b in zip(left_cells, right_cells):
            neighbors[a].add(b)
            neighbors[b].add(a)
    groups = []
    while neighbors:
        stack = [min(neighbors)]
        group = []
        while stack:
            node = stack.pop()
            if node in neighbors:
                group.append(node)
                stack.extend(neighbors.pop(node))
        groups.append(tuple(sorted(group)))
    return tuple(sorted(groups))


def repair_cost(values, groups):
    return sum(
        len(group) - Counter(values[index] for index in group).most_common(1)[0][1]
        for group in groups
    )


def enumerated_cost(values, groups):
    cost = 0
    for group in groups:
        letters = tuple(values[index] for index in group)
        # A rank absent from the component would change every cell.
        cost += min(sum(letter != target for letter in letters) for target in set(letters))
    return cost


def correct(glyphs, masks):
    return tuple((glyph - mask) % FIELD for glyph, mask in zip(glyphs, masks))


def check_repair_plants(mask_vectors, independent_vectors, groups, edges):
    rng = random.Random(PHASE_SEED)
    calibration = []
    for setting in product(trial.KEYWORDS, (0, 7, 16, 31)):
        mask_vector = mask_vectors[setting]
        independent_vector = independent_vectors[setting]
        plaintext = [None] * len(mask_vector)
        for group in groups:
            rank = rng.randrange(FIELD)
            for index in group:
                plaintext[index] = rank
        glyphs = [(rank + mask) % FIELD for rank, mask in zip(plaintext, independent_vector)]
        selected = [group[0] for group in groups[:8]]
        violated_edges = sum(a in selected or b in selected for a, b in edges)
        counts = []
        for expected_cost, expected_exact in ((0, len(edges)), (8, len(edges) - violated_edges)):
            recovered = correct(glyphs, mask_vector)
            assert repair_cost(recovered, groups) == expected_cost
            independent = tuple((glyph - mask) % FIELD for glyph, mask in zip(glyphs, independent_vector))
            assert recovered == independent
            assert enumerated_cost(independent, groups) == expected_cost
            assert sum(recovered[a] == recovered[b] for a, b in edges) == expected_exact
            counts.append(expected_exact)
            for index in selected:
                glyphs[index] = (glyphs[index] + 1) % FIELD
        calibration.append({"setting": setting_label(setting), "exact_edges_before_after": counts})
    return calibration


def phase_audit(bodies, parents, atlas, rows, offsets, independent_offsets):
    edges = tuple(sorted({tuple(sorted(edge)) for row in rows.values() for edge in row}))
    groups = union_components(edges)
    assert flood_components(atlas) == groups
    coordinates = sorted(node for group in groups for node in group)
    indices = {node: index for index, node in enumerate(coordinates)}
    grouped_indices = tuple(tuple(indices[node] for node in group) for group in groups)
    edge_indices = tuple((indices[a], indices[b]) for a, b in edges)
    glyphs = tuple(bodies[body][t] for body, t in coordinates)
    replay_glyphs = tuple(parents[body][t] for body, t in coordinates)
    mask_vectors = {s: tuple(values[t] for _, t in coordinates) for s, values in offsets.items()}
    replay_vectors = {s: tuple(values[t] for _, t in coordinates) for s, values in independent_offsets.items()}
    controls = check_repair_plants(mask_vectors, replay_vectors, grouped_indices, edge_indices)

    def sweep(mapping, keep_edges=False):
        labels = tuple(mapping[glyph] for glyph in glyphs)
        replay_labels = tuple(mapping[glyph] for glyph in replay_glyphs)
        results = []
        for setting in MASK_MENU:
            corrected = correct(labels, mask_vectors[setting])
            cost = repair_cost(corrected, grouped_indices)
            replayed = tuple((glyph - mask) % FIELD for glyph, mask in zip(replay_labels, replay_vectors[setting]))
            assert cost == enumerated_cost(replayed, grouped_indices)
            if keep_edges:
                exact = sum(corrected[a] == corrected[b] for a, b in edge_indices)
                exact_replay = sum(replayed[a] == replayed[b] for a, b in edge_indices)
                assert exact == exact_replay
                results.append({"setting": setting_label(setting), "edits": cost, "exact_edges": exact})
            else:
                results.append(cost)
        return results if keep_edges else min(results)

    eyes = sweep(tuple(range(FIELD)), keep_edges=True)
    minimum = min(row["edits"] for row in eyes)
    movable = [rank for rank in range(FIELD) if rank != 66]
    null_rng = random.Random(PHASE_SEED)
    null_costs = []
    for _ in range(NULL_DRAWS):
        shuffled = movable.copy()
        null_rng.shuffle(shuffled)
        mapping = list(range(FIELD))
        for rank, assigned in zip(movable, shuffled):
            mapping[rank] = assigned
        null_costs.append(sweep(mapping))
    at_or_below = sum(cost <= minimum for cost in null_costs)
    return {
        "physical_cells": len(coordinates),
        "unique_edges": len(edges),
        "components": dict(sorted(Counter(map(len, groups)).items())),
        "plants": controls,
        "eyes": eyes,
        "eye_minimum": minimum,
        "null_seed": PHASE_SEED,
        "null_minima": null_costs,
        "null_at_or_below_eye": at_or_below,
        "inclusive_lower_tail": (1 + at_or_below) / (1 + NULL_DRAWS),
        "independent_cost_replays": (1 + NULL_DRAWS) * len(MASK_MENU),
    }


def contradiction(edges, modulus):
    """Return original row indices proving a contradiction, if present."""
    successor = {}
    for index, (left, right, gap) in enumerate(edges):
        previous = successor.setdefault(left, (right, gap, index))
        assert previous[0] == right  # All diagnostic rows are partial bijections.
        if previous[1] != gap:
            return "parallel_gap", (previous[2], index)

    for start in sorted(successor):
        node = start
        path = []
        distance = 0
        while node in successor and len(path) <= len(successor):
            node, gap, index = successor[node]
            distance = (distance + gap) % modulus
            path.append(index)
            if start == node:
                if distance != 0:
                    return "nonzero_cycle", tuple(path)
                break
            if distance == 0:
                return "zero_path", tuple(path)
        else:
            assert node not in successor
    return None


def component_conflict(edges, modulus):
    """Check consistency of differences by propagation on an undirected component."""
    neighbors = defaultdict(list)
    for left, right, gap in edges:
        neighbors[left].append((right, gap))
        neighbors[right].append((left, -gap))
    visited = set()
    for start in neighbors:
        if start in visited:
            continue
        distances = {start: 0}
        stack = [start]
        while stack:
            node = stack.pop()
            visited.add(node)
            for other, gap in neighbors[node]:
                required = (distances[node] + gap) % modulus
                if other not in distances:
                    distances[other] = required
                    stack.append(other)
                elif distances[other] != required:
                    return True
        if len(set(distances.values())) != len(distances):
            return True
    return False


def verify_witness(edges, witness, modulus):
    kind, indices = witness
    walk = [edges[index] for index in indices]
    if kind == "parallel_gap":
        before, after = walk
        assert before[:2] == after[:2] and before[2] != after[2]
        return
    assert all(right == left for (_, right, _), (left, _, _) in zip(walk, walk[1:]))
    start, end = walk[0][0], walk[-1][1]
    total = sum(gap for _, _, gap in walk) % modulus
    if kind == "nonzero_cycle":
        assert start == end and total != 0
    else:
        assert kind == "zero_path" and start != end and total == 0


def edge_data(row, bodies, offsets):
    return tuple(
        (bodies[i][a], bodies[j][b], (offsets[b] - offsets[a]) % FIELD)
        for (i, a), (j, b) in row
    )


def check_chart_relabeling(edges, witness, mapping, modulus):
    """A chart-neutral witness must hold when the glyph names are changed."""
    renamed = tuple((mapping[left], mapping[right], gap) for left, right, gap in edges)
    assert component_conflict(renamed, modulus) == (witness is not None)
    if witness is not None:
        verify_witness(renamed, witness, modulus)


def certificate_plants():
    rng = random.Random(CERTIFICATE_SEED)
    controls = Counter()
    for setting in MASK_MENU:
        word, phase = setting
        spacing = 32 * len(word)
        start = 9
        other = start + spacing
        masks = stepped_masks(setting, other + 10)
        labels = list(range(FIELD))
        rng.shuffle(labels)
        left_ranks = (1, 5, 1, 31, 5, 78, 4, 78, 45, 70)
        plain = [(rank - masks[start + j]) % FIELD for j, rank in enumerate(left_ranks)]
        edges = tuple(
            (
                labels[left_ranks[j]],
                labels[(rank + masks[other + j]) % FIELD],
                (masks[other + j] - masks[start + j]) % FIELD,
            )
            for j, rank in enumerate(plain)
        )
        assert contradiction(edges, FIELD) is None and not component_conflict(edges, FIELD)
        controls["exact_copies_with_repeated_pairs"] += 1

        before = literal_masks(setting, 80)
        gaps = [(before[t + 1] - before[t]) % FIELD for t in range(24, 72)]
        positions = [0, next(j for j, gap in enumerate(gaps) if gap != gaps[0])]
        false_edges = tuple((labels[0], labels[1], gaps[j]) for j in positions)
        witness = contradiction(false_edges, FIELD)
        assert witness is not None and witness[0] == "parallel_gap"
        verify_witness(false_edges, witness, FIELD)
        controls["repeated_pair_false_copies"] += 1

        # Force unequal gaps in a real copy without creating repeat conflicts.
        chosen = []
        used_left, used_right = set(), set()
        for j in range(12):
            t = 24 + j
            gap = (before[t + 1] - before[t]) % FIELD
            x = next(x for x in range(FIELD) if x not in used_left and (x + gap) % FIELD not in used_right)
            y = (x + gap) % FIELD
            assert (x - before[t]) % FIELD == (y - before[t + 1]) % FIELD
            used_left.add(x)
            used_right.add(y)
            chosen.append((labels[x], labels[y], gap))
        assert len({edge[2] for edge in chosen}) > 1
        assert contradiction(chosen, FIELD) is None and not component_conflict(chosen, FIELD)
        controls["exact_copies_with_varied_gaps"] += 1

    for expected, edges in (
        ("nonzero_cycle", ((0, 1, 2), (1, 2, 3), (2, 0, 4))),
        ("zero_path", ((0, 1, 5), (1, 2, 78))),
        ("nonzero_cycle", ((0, 0, 1),)),
    ):
        witness = contradiction(edges, FIELD)
        assert witness is not None and witness[0] == expected
        verify_witness(edges, witness, FIELD)
        controls["hand_built_contradictions"] += 1

    for n in (3, 5, 7):
        for case in range(64):
            chart = list(range(n))
            rng.shuffle(chart)
            width = rng.randrange(1, n + 1)
            distinct_left = rng.sample(range(n), width)
            distinct_right = rng.sample(range(n), width)
            edges = tuple(
                (left, right, (chart[right] - chart[left]) % n if case % 2 == 0 else rng.randrange(n))
                for left, right in zip(distinct_left, distinct_right)
            )
            witness = contradiction(edges, n)
            possible = any(
                all((assign[right] - assign[left]) % n == gap for left, right, gap in edges)
                for assign in permutations(range(n))
            )
            assert (witness is not None) == component_conflict(edges, n)
            assert not (witness is not None and possible)
            if witness is not None:
                verify_witness(edges, witness, n)
            elif not possible:
                controls["tiny_locally_consistent_but_unplaceable"] += 1
            controls["tiny_exhaustive_charts"] += 1
    return dict(controls)


def certificate_audit(bodies, parents, rows, offsets, independent_offsets):
    controls = certificate_plants()
    rng = random.Random(CERTIFICATE_SEED)
    mapping = rng.sample(range(FIELD), FIELD)
    settings = {}
    witness_types = Counter()
    for setting in MASK_MENU:
        window_results = {}
        for passage, window in rows.items():
            edges = edge_data(window, bodies, offsets[setting])
            assert len({(left, right) for left, right, _ in edges}) == len({edge[0] for edge in edges})
            assert len({edge[0] for edge in edges}) == len({edge[1] for edge in edges})
            witness = contradiction(edges, FIELD)
            replay = edge_data(window, parents, independent_offsets[setting])
            assert component_conflict(replay, FIELD) == (witness is not None)
            check_chart_relabeling(replay, witness, mapping, FIELD)
            if witness is not None:
                name, indices = witness
                witness_types[name] += 1
                verify_witness(replay, witness, FIELD)
                window_results[passage] = {"kind": name, "indices": indices}
            else:
                window_results[passage] = None
        settings[setting_label(setting)] = window_results
    return {
        "plant_seed": CERTIFICATE_SEED,
        "controls": controls,
        "witness_counts": dict(witness_types),
        "settings": settings,
    }


def main():
    start = trial.utc_now()
    start_clock = time.perf_counter()
    protocol = trial.NOTE.read_text().split("### Follow-up 1", 1)[1].split("### Follow-up 3", 1)[0]
    bodies, parents, atlas, main_receipt = inputs()
    rows = physical_edges(atlas)
    length = max(map(len, bodies))
    offsets = {setting: literal_masks(setting, length) for setting in MASK_MENU}
    independent_offsets = {setting: stepped_masks(setting, length) for setting in MASK_MENU}
    assert offsets == independent_offsets
    for row in main_receipt["packets"]["eyes"]:
        phase = {"jump": 0, "late": 31, "straight": None}[row["schedule"]]
        mask = offsets[(row["keyword"], phase)]
        for passage in row["atlas"]:
            edges = edge_data(rows[passage["passage"]], bodies, mask)
            assert sum((right - left) % FIELD == gap for left, right, gap in edges) == passage["exact"]
    phase = phase_audit(bodies, parents, atlas, rows, offsets, independent_offsets)
    certificate = certificate_audit(bodies, parents, rows, offsets, independent_offsets)
    audit = {
        "started_utc": start,
        "finished_utc": trial.utc_now(),
        "elapsed_seconds": time.perf_counter() - start_clock,
        "protocol_sha256": trial.digest(protocol.encode()),
        "script_sha256": trial.digest(Path(__file__).read_bytes()),
        "menu_size": len(MASK_MENU),
        "phase": phase,
        "certificate": certificate,
    }
    trial.dump(trial.RESULT / "atlas_followup.json", audit)
    print(json.dumps({
        "elapsed_seconds": audit["elapsed_seconds"],
        "phase_minimum": phase["eye_minimum"],
        "phase_inclusive_tail": phase["inclusive_lower_tail"],
        "witness_counts": certificate["witness_counts"],
    }, indent=2))


if __name__ == "__main__":
    main()
