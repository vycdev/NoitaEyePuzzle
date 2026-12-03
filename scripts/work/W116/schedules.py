#!/usr/bin/env python3
"""Give each inner setting its own outer wheel and vary the balanced clock word."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations, permutations
from random import Random
from time import process_time

import graph
import main
import replay


N = main.N
PERIOD = 15
ALL = (1 << PERIOD) - 1


def mask(residues):
    return sum(1 << r for r in residues)


def active_row_clocks(row, offset=0):
    return tuple(tuple(row[(t + offset) % len(row)] for t in range(length)) for length in main.LENGTHS)


def equation_split(pairs, bodies, physical, regmap, clocks, replica, budget):
    original = main.edge_table(pairs, bodies, clocks)
    witness = replay.equation_inputs(pairs, physical, replica, regmap)
    assert {i: (e.source, e.target, e.delta) for i, e in original.items()} == witness
    groups = [[] for _ in range(max(max(x) for x in clocks) + 1)]
    for i, edge in original.items():
        a, b, _ = pairs[i]
        stage = clocks[a[0]][a[1]]
        assert stage == replica[b[0]][b[1]]
        groups[stage].append(edge)
    return [main.grading(edges, {e.index: witness[e.index] for e in edges}, budget, attempt_placement=True)
            for edges in groups]


def tangible(status):
    if status in {"CYCLE", "COLLISION", "UNSAT"}:
        return "IMPOSSIBLE"
    if status == "SPARSE":
        return "SAT"
    return status


def split_status(groups):
    states = {tangible(group["status"]) for group in groups}
    if "IMPOSSIBLE" in states:
        return "IMPOSSIBLE"
    if "CAP" in states:
        return "CAP"
    assert states == {"SAT"}
    return "SAT" if sum(group["physical_pairs"] for group in groups) >= 2 else "SPARSE"


def independent_wheels(pairs, regmap, groups):
    budget = [120.0]
    cards = []
    for offset in main.PHASES:
        plant, control = main.synthetic(pairs, offset)
        card = {"true_offset": offset}
        for name, packet in (("shared", plant), ("split", control)):
            card[name] = [split_status(equation_split(pairs, packet, packet, regmap, main.clock_for(s),
                                                     main.stepped_for(s), budget)) for s in main.PHASES]
            assert card[name][offset] == "SAT"
        cards.append(card)
    raw, bodies, physical = main.load_eye()
    results = []
    for offset in main.PHASES:
        clocks, replica = main.clock_for(offset), main.stepped_for(offset)
        detailed = equation_split(pairs, bodies, physical, regmap, clocks, replica, budget)
        for stage, short in enumerate(detailed):
            by_atlas = []
            for component in groups:
                independent = replay.equation_inputs(pairs, physical, replica, regmap, component)
                eq = [graph.Edge(i, *row) for i, row in independent.items()
                      if replica[pairs[i][0][0]][pairs[i][0][1]] == stage]
                by_atlas.append(main.grading(eq, {e.index: independent[e.index] for e in eq},
                                             budget, attempt_placement=False))
            short["atlas_components"] = by_atlas
        results.append({"offset": offset, "groups": detailed, "status": split_status(detailed)})
    return {"input_sha256": {path: main.digest(data) for path, data in raw.items()},
            "phases": results, "controls": cards, "placement_cpu_s": 120 - budget[0]}


def balanced_partitions(period, width):
    residues = set(range(period))
    for tail in combinations(range(1, period), width - 1):
        first = {0, *tail}
        rest = sorted(residues - first)
        for suffix in combinations(rest[1:], width - 1):
            second = {rest[0], *suffix}
            third = residues - first - second
            yield (mask(first), mask(second), mask(third)) if third else (mask(first), mask(second))


def canonical_words(period, width):
    """Independent enumeration by a restricted-growth word of setting names."""
    word, counts = [0] * period, [0] * (period // width)

    def generate(at, max_used):
        if at == period:
            yield tuple(word)
            return
        for label in range(min(max_used + 2, len(counts))):
            if counts[label] >= width:
                continue
            word[at] = label
            counts[label] += 1
            yield from generate(at + 1, max(max_used, label))
            counts[label] -= 1

    yield from generate(0, -1)


def word_from(partition, period):
    word = [None] * period
    for setting, block in enumerate(partition):
        for r in range(period):
            if block & (1 << r):
                assert word[r] is None
                word[r] = setting
    assert None not in word
    return tuple(word)


def partition_from(word):
    return tuple(mask(r for r, label in enumerate(word) if label == s) for s in range(max(word) + 1))


def make_plant(pairs, clocks, seed):
    """Generate paired packets with shared text and both output arms free of doubles."""
    rng = Random(seed)
    stages = max(max(row) for row in clocks) + 1
    plugs = [rng.sample(range(N), N) for _ in range(stages)]
    common = rng.sample(range(N), N)
    wheels = [common] + [rng.sample(range(N), N) for _ in range(stages - 1)]
    cells = tuple((b, t) for b, length in enumerate(main.LENGTHS) for t in range(length))
    classes = main.components(cells, ((p[0], p[1]) for p in pairs))
    by_cell = {cell: i for i, same in enumerate(classes) for cell in same}
    adjacencies = defaultdict(list)
    for a, b in zip(cells, cells[1:]):
        if a[0] == b[0]:
            ia, ib = by_cell[a], by_cell[b]
            if ia <= ib:
                adjacencies[ib].append((b, a))
            else:
                adjacencies[ia].append((a, b))
    letters = []

    def glyph(point, token):
        b, t = point
        stage = clocks[b][t]
        slot = (plugs[stage][token] + t) % N
        return common[slot], wheels[stage][slot]

    for i, _ in enumerate(classes):
        legal = []
        for token in range(N):
            if all(all(x != y for x, y in zip(glyph(a, token),
                                              glyph(b, token if by_cell[b] == i else letters[by_cell[b]])))
                   for a, b in adjacencies[i]):
                legal.append(token)
        assert legal
        letters.append(rng.choice(legal))
    text = [tuple(letters[by_cell[b, t]] for t in range(length)) for b, length in enumerate(main.LENGTHS)]
    emitted = [tuple(tuple(glyph((b, t), token)[arm] for t, token in enumerate(body))
                     for b, body in enumerate(text)) for arm in (0, 1)]
    for arm, charts in zip(emitted, ([common] * stages, wheels)):
        for body, cipher, schedule in zip(text, arm, clocks):
            rotation = [list(row) for row in charts]
            restored = []
            for glyph_value, s in zip(cipher, schedule):
                restored.append(plugs[s].index(rotation[s].index(glyph_value)))
                rotation = [row[1:] + row[:1] for row in rotation]
            assert tuple(restored) == body and all(a != b for a, b in zip(cipher, cipher[1:]))
    assert all(text[a[0]][a[1]] == text[b[0]][b[1]] for a, b, _ in pairs)
    return emitted


def check_balanced_plants(pairs, groups, regmap, budget):
    output = []
    for i in range(12):
        residues = Random(f"W116/B/schedule/{i}").sample(range(PERIOD), PERIOD)
        partition = tuple(mask(residues[k:k + 5]) for k in range(0, PERIOD, 5))
        word = word_from(partition, PERIOD)
        consecutive = {mask((s + j) % PERIOD for j in range(5)) for s in range(PERIOD)}
        assert any(part not in consecutive for part in partition)
        clocks = active_row_clocks(word)
        shared, split = make_plant(pairs, clocks, f"W116/B/packet/{i}")
        row = {"word": word}
        for name, packet in (("shared", shared), ("split", split)):
            separate = equation_split(pairs, packet, packet, regmap, clocks, clocks, budget)
            eq = main.edge_table(pairs, packet, clocks)
            independent = replay.equation_inputs(pairs, packet, clocks, regmap)
            joined = main.grading(list(eq.values()), independent, budget, attempt_placement=True)
            row[name] = {"split": split_status(separate), "common": joined["status"],
                         "physical_pairs": joined["physical_pairs"]}
            assert row[name]["split"] == "SAT"
        assert row["shared"]["common"] == "SAT"
        output.append(row)
    return output


def tiny_balanced():
    rng = Random("W116/B/tiny")
    literal_charts = tuple(permutations(range(5), 4))
    partitions = tuple(balanced_partitions(4, 2))
    assert len(partitions) == 3
    assert set(partitions) == {partition_from(word) for word in canonical_words(4, 2)}
    tally = Counter()
    for i in range(256):
        cells = [(rng.randrange(4), rng.randrange(4), rng.randrange(4), rng.randrange(4), rng.randrange(5))
                 for _ in range(i % 13)]
        for partition in partitions:
            word = word_from(partition, 4)
            groups = [[] for _ in partition]
            for j, (sa, sb, a, b, delta) in enumerate(cells):
                if word[sa] == word[sb]:
                    groups[word[sa]].append(graph.Edge(j, a, b, delta))
            joined = [edge for group in groups for edge in group]
            for label, eq in (("common", [joined]), ("split", groups)):
                real, expected = [], []
                for edges in eq:
                    cert, components = graph.traverse(edges, 5)
                    solution = None if cert else graph.pack(components, 5, float("inf"))
                    real.append(solution is not None and solution["status"] == "SAT")
                    expected.append(any(all((chart[e.target] - chart[e.source]) % 5 == e.delta for e in edges)
                                        for chart in literal_charts))
                assert real == expected
                tally[f"{label}:{'SAT' if all(real) else 'IMPOSSIBLE'}"] += 1
    return dict(tally)


def table_for_block(block, pairs, all_equations):
    return {i: all_equations[i] for i, (a, b, _) in enumerate(pairs)
            if block & (1 << (a[1] % PERIOD)) and block & (1 << (b[1] % PERIOD))}


def independent_block(block, pairs, physical, regmap):
    schedule = tuple(0 if block & (1 << r) else r + 1 for r in range(PERIOD))
    # Distinct states for the complement suppress all distinct-residue pairings there.
    assert all((b[1] - a[1]) % PERIOD != 0 for a, b, _ in pairs)
    return replay.equation_inputs(pairs, physical, active_row_clocks(schedule), regmap)


def balanced_eyes(pairs, groups, regmap, deadline):
    budget = [max(0, deadline - process_time())]
    tiny = tiny_balanced()
    plants = check_balanced_plants(pairs, groups, regmap, budget)
    raw, bodies, physical = main.load_eye()
    all_edges = main.edge_table(pairs, bodies, active_row_clocks([0] * PERIOD))
    answers, tables, evidence, block_status = {}, {}, {}, Counter()
    for part in combinations(range(PERIOD), 5):
        block = mask(part)
        table = table_for_block(block, pairs, all_edges)
        independent = independent_block(block, pairs, physical, regmap)
        budget[0] = max(0, deadline - process_time())
        row = main.grading(list(table.values()), independent, budget, attempt_placement=True)
        tables[block] = table
        answers[block] = row
        block_status[row["status"]] += 1
        evidence[block] = [row["status"], row["physical_pairs"], row.get("proof")]
        if process_time() >= deadline:
            return {"status": "CAP", "single_setting_counts": dict(block_status)}
    assert len(answers) == 3003

    counts = Counter()
    split_survivors, joined_results = {}, {}
    for partition in balanced_partitions(PERIOD, 5):
        members = [answers[block] for block in partition]
        split = split_status(members)
        counts[split] += 1
        if split == "SAT" or split == "SPARSE":
            original = {i: edge for block in partition for i, edge in tables[block].items()}
            assert len(original) == sum(row["physical_pairs"] for row in members)
            independent = replay.equation_inputs(pairs, physical, active_row_clocks(word_from(partition, PERIOD)),
                                                  regmap)
            budget[0] = max(0, deadline - process_time())
            common = main.grading(list(original.values()), independent, budget, attempt_placement=True)
            split_survivors[partition] = [{"status": row["status"], "physical_pairs": row["physical_pairs"],
                                           "coordinates": row["coordinates"]} for row in members]
            joined_results[partition] = common
        if process_time() >= deadline:
            return {"status": "CAP", "counted_partitions": sum(counts.values()), "split_counts": dict(counts)}
    replay_counts = Counter()
    replay_survived = set()
    for word in canonical_words(PERIOD, 5):
        masks = partition_from(word)
        states = [tangible(answers[block]["status"]) for block in masks]
        if "IMPOSSIBLE" in states:
            status = "IMPOSSIBLE"
        elif "CAP" in states:
            status = "CAP"
        else:
            assert set(states) == {"SAT"}
            status = "SAT" if sum(len(tables[block]) for block in masks) >= 2 else "SPARSE"
            replay_survived.add(masks)
        replay_counts[status] += 1
        if process_time() >= deadline:
            return {"status": "CAP", "counted_partitions": sum(counts.values()), "split_counts": dict(counts)}
    assert counts == replay_counts and sum(counts.values()) == 126126
    assert replay_survived == split_survivors.keys()
    return {"status": "CAP" if counts["CAP"] else "COMPLETE", "small_ring": tiny, "plants": plants,
            "input_sha256": {path: main.digest(data) for path, data in raw.items()},
            "single_setting_counts": dict(block_status), "single_settings": evidence,
            "split_counts": dict(counts), "common_conditional_counts": dict(Counter(
                row["status"] for row in joined_results.values())),
            "survivors": [{"partition": part, "split": split_survivors[part], "common": joined_results[part]}
                          for part in joined_results]}


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("split", "balanced"))
    stage = parser.parse_args().stage
    start = process_time()
    atlas, pairs, groups, regmap, _ = main.load_geometry()
    result = (independent_wheels(pairs, regmap, groups) if stage == "split" else
              balanced_eyes(pairs, groups, regmap, start + 600.0))
    result.update(atlas_sha256=main.digest(atlas), main_code_sha256=main.hashes(),
                  own_code_sha256=main.digest(main.Path(__file__).read_bytes()), cpu_s=process_time() - start)
    main.dump(stage + ".json", result)
    print(f"{stage}: {result.get('status', 'complete')}; {result['cpu_s']:.3f} CPU s")


if __name__ == "__main__":
    run()
