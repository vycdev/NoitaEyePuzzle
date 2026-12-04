"""Transfer an independent-reset quotient to arbitrary reset decks and count sites."""

import argparse
import json
import resource
from collections import Counter
from itertools import product
from time import monotonic

from reset_graph import RECIPES, RESULTS, catalogue_inputs, eye_inputs, reset_groups
from graph import RESULTS as ARCHIVE, eye_graph, replay_eye
from lift import compare_to_original_paths, complete, inverse
from run import total_cpu
from screen import save
from control_reset import DECKS


def bits(numbers):
    result = 0
    for number in numbers:
        result |= 1 << number
    return result


def members(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def size(mask):
    return bin(mask).count("1")


def absorb(before, after, first):
    new_positions = inverse(after)
    return tuple(new_positions[before[old_site]] for old_site in first)


def relabel(operations, resets, old_to_new):
    new_to_old = inverse(old_to_new)
    moves = {g: tuple(old_to_new[p[new_to_old[i]]] for i in range(len(p))) for g, p in operations.items()}
    decks = [tuple(reset[x] for x in new_to_old) for reset in resets]
    return moves, decks


def replay_panel(word, expected, operations, before, reset, old_sites=None):
    """Check full first-deck equality and every later read, then rebuild reverse paths."""
    first = absorb(before, reset, operations[word[0]])
    active = set(range(len(reset)))
    assert set(first) == active
    move_first = inverse(first)
    positions = [move_first[i] for i in inverse(reset)]
    old_first = inverse(operations[word[0]])
    assert positions == [old_first[i] for i in inverse(before)]

    push = {g: inverse(operations[g]) for g in set(word[1:])}
    assert positions[expected[0]] == 0
    for g, glyph in zip(word[1:], expected[1:]):
        positions = [push[g][place] for place in positions]
        assert positions[glyph] == 0

    footprint = {0}
    edge_count = 0
    for t, glyph in enumerate(expected):
        node = 0
        for g in word[t:0:-1]:
            node = operations[g][node]
            footprint.add(node)
            if old_sites is not None:
                assert node in old_sites
            edge_count += 1
        # Reconstruct the changed first edge from the known original glyph and the new
        # reset, without using the deck-composition route that made the first table.
        edge_target = reset.index(glyph)
        assert before[operations[word[0]][node]] == glyph
        assert first[node] == edge_target
        footprint.add(edge_target)
        edge_count += 2
    return bits(footprint), len(expected), edge_count


def partitions_by_panel(count):
    groups = []

    def extend(panel):
        if panel == count:
            yield tuple(groups)
            return
        bit = 1 << panel
        for i in range(len(groups)):
            groups[i] |= bit
            yield from extend(panel + 1)
            groups[i] ^= bit
        groups.append(bit)
        yield from extend(panel + 1)
        groups.pop()

    yield from extend(0)


def partitions_by_block(remaining):
    if not remaining:
        yield ()
        return
    first = remaining & -remaining
    rest = remaining ^ first
    subset = rest
    while True:
        for tail in partitions_by_block(rest ^ subset):
            yield (first | subset, *tail)
        if not subset:
            break
        subset = (subset - 1) & rest


def union(masks):
    result = 0
    for mask in masks:
        result |= mask
    return result


def free_resets(words, rows, operations, before, active):
    all_panels = (1 << len(rows)) - 1
    individual = tuple(bits(row) for row in rows)
    needed, realized = {}, {}
    validation = Counter()
    for mask in range(1, all_panels + 1):
        panels = tuple(members(mask))
        cover = union(individual[p] for p in panels)
        wanted = tuple(members(cover))
        assert set(wanted) == {glyph for p in panels for glyph in rows[p]}
        reset = (*wanted, *(i for i in range(83) if not cover & (1 << i)))
        needed[mask] = len(wanted)
        assert set(reset) == set(range(83))
        group_footprint = 0
        for p in panels:
            sites, outputs, edges = replay_panel(words[p], rows[p], operations, before[p], reset, active)
            group_footprint |= sites
            validation.update(panel_group_pairs=1, observations=outputs, original_edges=edges)
        assert size(group_footprint) <= max(len(active), needed[mask])
        realized[mask] = group_footprint

    tally = Counter()
    partition_count = 0
    for partition in partitions_by_panel(len(rows)):
        lower = max(needed[mask] for mask in partition)
        assert lower >= len(active)
        assert size(union(realized[mask] for mask in partition)) == lower
        tally[len(partition), lower] += 1
        partition_count += 1
    alternate = Counter((len(blocks), max(needed[mask] for mask in blocks))
                        for blocks in partitions_by_block(all_panels))
    assert tally == alternate and partition_count == 21147

    named = {}
    for law in ("common", "side", "independent"):
        assignment = reset_groups(law, len(rows))
        masks = [bits(p for p, label in enumerate(assignment) if label == group)
                 for group in sorted(set(assignment))]
        named[law] = {"glyphs_per_reset": [needed[m] for m in masks],
                      "minimum": size(union(realized[m] for m in masks))}
    return {"nonempty_panel_groups": len(needed), "validation": validation,
            "partitions": partition_count, "named_arms": named,
            "histogram_by_group_count_and_minimum": [(k, bound, n) for (k, bound), n in sorted(tally.items())],
            "histogram_by_minimum": sorted(Counter({bound: sum(n for (k, b), n in tally.items() if b == bound)
                                                    for _, bound in tally}).items())}


def rotate(offset):
    return tuple((site + offset) % 83 for site in range(83))


def pinned_resets(words, rows, operations, before, active):
    identity, reversal = rotate(0), tuple(reversed(range(83)))
    menu = {"common_identity": (identity,), "common_reversal": (reversal,),
            "common_rotation17": (rotate(17),), "side_identity_reversal": (identity, reversal),
            "side_rotations17_31": (rotate(17), rotate(31))}
    results = {}
    for label, decks in menu.items():
        law = label.split("_", 1)[0]
        groups = reset_groups(law, len(rows))
        required = {0}
        for p, glyphs in enumerate(rows):
            places = inverse(decks[groups[p]])
            required.update(places[glyph] for glyph in glyphs)
        assert 0 in active and len(active) <= len(required)
        old_order = (*sorted(active), *sorted(set(range(83)) - active))
        new_order = (*sorted(required), *sorted(set(range(83)) - required))
        placement = dict(zip(old_order, new_order))
        relabelled, old_resets = relabel(operations, before, placement)
        sites_now = {placement[old] for old in active}
        assert placement[0] == 0 and sites_now <= required
        actual = reads = incidences = 0
        for p, (word, glyphs) in enumerate(zip(words, rows)):
            visited, n, edges = replay_panel(word, glyphs, relabelled, old_resets[p], decks[groups[p]], sites_now)
            actual |= visited
            reads += n
            incidences += edges
        assert actual == bits(required)
        results[label] = {"minimum": len(required), "observations": reads, "original_edges": incidences}
    return results


def tiny_trace(deck, first, tail):
    observed = []
    for move in (first, tail, tail):
        deck = tuple(deck[i] for i in move)
        observed.append(deck[0])
    return tuple(observed)


def tiny_paths(first, tail):
    return bits((0, tail[0], tail[tail[0]], first[0], first[tail[0]], first[tail[tail[0]]]))


def pinned_controls():
    targets = (((1, 2, 3), (1, 3, 0)), ((1, 2, 1), (3, 0, 3)))
    evidence = []
    for left, right in targets:
        choices = [{(tail, reset): {tiny_paths(first, tail) for first in DECKS
                                   if tiny_trace(reset, first, tail) == row}
                    for tail, reset in product(DECKS, repeat=2)} for row in (left, right)]
        histogram = Counter()
        for a, b in product(DECKS, repeat=2):
            minimum = min(size(x | y) for tail in DECKS
                          for x in choices[0][tail, a] for y in choices[1][tail, b])
            lower = {0, *(a.index(g) for g in left), *(b.index(g) for g in right)}
            assert minimum == len(lower)
            histogram[minimum] += 1
        evidence.append({"outputs": (left, right), "minimum_histogram": histogram})

    identity, swapped = DECKS[0], (1, 0, 2, 3)
    left = absorb(identity, identity, identity)
    right = absorb(swapped, identity, identity)
    assert left != right and left[0] != right[0]
    assert all((identity[move[0]], identity[move[0]]) != (0, 1) for move in DECKS)
    return {"pinned_reset_pairs_per_target": len(DECKS) ** 2, "target_cases": evidence,
            "shared_first_contrast": "all 24 common permutations fail the two different first outputs"}


def archive_witness(name, framed, csv):
    graph, words, rows, _, trie, back, info = eye_graph(framed, csv, RECIPES[name])
    archived = json.loads((ARCHIVE / f"{name}_minimum.json").read_text())
    assert archived["status"] == "SAT" and len(archived["witness"]) == len(graph.vertices)
    colors = dict(zip(graph.vertices, archived["witness"]))
    original_replay = replay_eye(graph, colors, trie, back)
    assert compare_to_original_paths(graph, colors, trie, back, words, rows) == info["original_edges"]
    glyph_nodes = set(graph.glyphs)
    active = {colors[v] for v in graph.vertices if v not in glyph_nodes}
    assert active == set(range(68)) and colors[graph.top] == 0
    maps = complete(graph, colors, 83)
    base = max(map(max, words)) + 1
    operations = {g: table for g, table in maps.items() if g < base}
    before = tuple(maps[base + p] for p in range(len(rows)))
    name_by_card = {glyph: i for i, glyph in enumerate(sorted(set().union(*rows)))}
    coded = tuple(tuple(name_by_card[cell] for cell in row) for row in rows)
    assert max(len(set(row)) for row in coded) == len(active)
    return words, coded, operations, before, active, original_replay


def run(name):
    wall, cpu = monotonic(), total_cpu()
    qualification = json.loads((RESULTS / "footprint_controls.json").read_text())
    assert qualification["pinned_reset_pairs_per_target"] == 576
    prior = json.loads((RESULTS / f"{name}.json").read_text())
    framed, csv = eye_inputs()
    words, alternate, _, _, _ = catalogue_inputs(framed, csv, name)
    count = Counter(g for word in words for g in word)
    alt_count = Counter(g for word in alternate for g in word)
    assert count == alt_count
    frequencies = [count[word[0]] for word in words]
    result = {"catalogue": name, "first_action_frequencies": frequencies}
    if all(n == 1 for n in frequencies):
        archive_words, coded, operations, before, active, original_replay = archive_witness(name, framed, csv)
        assert words == archive_words
        result.update(status="LIFTED", base_original_replay=original_replay,
                      free_resets=free_resets(words, coded, operations, before, active),
                      prescribed_resets=pinned_resets(words, coded, operations, before, active))
    else:
        result["status"] = "INAPPLICABLE"
    result.update(seconds=monotonic() - wall, cpu_seconds=total_cpu() - cpu)
    assert result["cpu_seconds"] < 120 and result["cpu_seconds"] + prior["cpu_seconds"] < 600
    save(f"{name}_footprint.json", result)
    print(name, result["status"], frequencies, result.get("free_resets", {}).get("named_arms"), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", *RECIPES))
    stage = parser.parse_args().stage
    resource.setrlimit(resource.RLIMIT_CPU, (119, 120))
    if stage == "controls":
        wall, cpu = monotonic(), total_cpu()
        result = pinned_controls()
        result.update(seconds=monotonic() - wall, cpu_seconds=total_cpu() - cpu)
        save("footprint_controls.json", result)
        print(result, flush=True)
    else:
        run(stage)


if __name__ == "__main__":
    main()
