"""Check prescribed resets at the shared prefix and lift through private cuts."""

import argparse
import json
import resource
from collections import Counter
from itertools import product
from math import factorial, floor
from time import monotonic

from reset_graph import RESULTS, TARGET, catalogue_inputs, eye_inputs, reset_groups
from reset_footprint import archive_witness, bits, members, partitions_by_panel, rotate, size, union
from replay_reset import replay_decks
from control_reset import DECKS
from lift import inverse, path_colors
from audit import link_routes
from verify import verify_eye_links
from run import total_cpu
from screen import save


def cuts_and_overlap(words):
    counts = Counter(g for word in words for g in word)
    cuts = tuple(next(i for i, g in enumerate(word) if counts[g] == 1) for word in words)
    prefix = {g for word, cut in zip(words, cuts) for g in word[:cut]}
    suffix = {g for word, cut in zip(words, cuts) for g in word[cut + 1:]}
    return cuts, prefix & suffix


def swap(deck, a, b):
    result = list(deck)
    result[a], result[b] = result[b], result[a]
    return tuple(result)


def construct_prefix(word, row, reset):
    deck = reset
    operations = {}
    for action, glyph in zip(word, row):
        align = deck.index(glyph)
        pullback = swap(range(len(deck)), 0, align)
        deck = tuple(deck[site] for site in pullback)
        assert deck[0] == glyph and action not in operations
        operations[action] = pullback
    return operations


def tiny_controls():
    def trace(deck, moves):
        first, second = moves
        return (deck[first[0]], deck[first[second[0]]])

    count = Counter()
    target = (1, 2)
    moves = tuple(product(DECKS, repeat=2))
    for a, b in product(DECKS, repeat=2):
        brute = any(trace(a, choice) == target and trace(b, choice) == target for choice in moves)
        expected = all(a.index(glyph) == b.index(glyph) for glyph in target)
        constructed = construct_prefix((1, 2), target, a)
        assert (trace(b, tuple(constructed.values())) == target) == expected == brute
        count["legal" if expected else "impossible"] += 1
    cuts, overlap = cuts_and_overlap(((1, 2, 1), (1, 3, 4)))
    assert cuts == (1, 1) and overlap == {1}
    return {"deck_pairs": dict(count), "two_action_permutation_pairs": len(moves), "overlap_control": True}


def prefix_conflict(participants, early, decks, groups):
    p = participants[0]
    inverse_decks = {group: inverse(deck) for group, deck in decks.items()}
    for time, glyph in enumerate(early, 1):
        left = inverse_decks[groups[p]][glyph]
        for q in participants[1:]:
            right = inverse_decks[groups[q]][glyph]
            if left != right:
                return p, q, time, left, right
    return None


def verify_conflict(reason, framed, alt_words, patterns, action_edges, decks, groups, coded):
    p, q, time, left, right = reason
    assert alt_words[p][:time] == alt_words[q][:time]
    assert framed[p][1:time + 1] == framed[q][1:time + 1]
    links = [tuple(sorted(((p, i), (q, i)))) for i in range(1, time + 1)]
    routes = link_routes(action_edges, links)
    assert set(links) == verify_eye_links(framed, patterns, "all", TARGET, False, routes)
    glyph = coded[p][time - 1]
    assert glyph == coded[q][time - 1]
    assert decks[groups[p]].index(glyph) == left and decks[groups[q]].index(glyph) == right and left != right
    return {"panels": (p, q), "framed_position": time, "glyph": framed[p][time],
            "forced_sites": (left, right), "operation_routes": routes}


def lift_and_replay(words, rows, cuts, old_moves, old_resets, new_resets, prefix):
    moves = {**old_moves, **prefix}
    for word, cut, old, new in zip(words, cuts, old_resets, new_resets):
        for g in word[:cut + 1]:
            old = [old[i] for i in old_moves[g]]
        for g in word[:cut]:
            new = [new[i] for i in moves[g]]
        positions = inverse(new)
        move = tuple(positions[glyph] for glyph in old)
        assert tuple(new[i] for i in move) == tuple(old)
        moves[word[cut]] = move

    slots = set(range(83))
    assert all(set(table) == slots for table in moves.values())
    base = max(moves) + 1
    tables = {**moves, **{base + p: r for p, r in enumerate(new_resets)}}
    read = replay_decks(words, rows, tuple(range(len(rows))), tables, {g: g for g in slots}, 0, base)
    visits = path_colors(words, rows, range(83), moves, new_resets)
    footprint = {0, *(site for (_, _, position), site in visits.items() if position)}
    assert read == 1027 and len(visits) == 60729
    return {"observations": read, "original_edges": len(visits), "active_sites": len(footprint)}


def supplied_reset_cases(words, rows, cuts, old_moves, old_resets, participants, framed, alt_words,
                         patterns, action_edges):
    p = participants[0]
    lead, early = words[p][:cuts[p]], rows[p][:cuts[p]]
    identity, reversal = rotate(0), tuple(reversed(range(83)))
    just_west = sorted(set(range(83)) - set(early))[:2]
    menu = {"common_identity": (identity,), "common_reversal": (reversal,),
            "common_rotation17": (rotate(17),), "side_identity_reversal": (identity, reversal),
            "side_rotations17_31": (rotate(17), rotate(31)),
            "side_transpose_two_unread_prefix_glyphs": (identity, swap(identity, *just_west))}
    outputs = {}
    for label, sequence in menu.items():
        law = label.split("_", 1)[0]
        groups = reset_groups(law, len(words))
        decks = dict(enumerate(sequence))
        conflict = prefix_conflict(participants, early, decks, groups)
        if conflict:
            outputs[label] = {"status": "CONFLICT", "proof": verify_conflict(conflict, framed, alt_words,
                                                                              patterns, action_edges, decks,
                                                                              groups, rows)}
        else:
            prefix = construct_prefix(lead, early, decks[groups[p]])
            replay = lift_and_replay(words, rows, cuts, old_moves, old_resets,
                                     [decks[group] for group in groups], prefix)
            outputs[label] = {"status": "SAT", **replay}

    for glyph in range(83):
        deck = swap(identity, 0, glyph)
        prefix = construct_prefix(lead, early, deck)
        assert deck[0] == glyph
        lift_and_replay(words, rows, cuts, old_moves, old_resets, (deck,) * len(words), prefix)
    observed = len(set(early))
    return {"named_presets": outputs, "all_possible_common_top_glyphs": 83,
            "shared_prefix_glyphs": observed,
            "valid_west_presets_per_fixed_east": str(factorial(83 - observed)),
            "all_west_presets": str(factorial(83)),
            "positive_control_changed_glyph_indices": just_west}


def selected_partitions(words, rows, cuts, old_moves, old_resets, participants, january):
    p = participants[0]
    common = tuple(sorted(set(rows[p][:cuts[p]])))
    template = (*common, *(glyph for glyph in range(83) if glyph not in common))
    prefix = construct_prefix(words[p][:cuts[p]], rows[p][:cuts[p]], template)
    assert all(table[:68] == tuple(i for i in table if i < 68) for table in prefix.values())
    early_sites = {g: i for i, g in enumerate(common)}
    observed = tuple(bits(row) for row in rows)
    group_sets = {mask: union(observed[i] for i in members(mask)) for mask in range(1, 1 << len(words))}
    histogram = Counter()
    first_at_minimum = {}
    for partition in partitions_by_panel(len(words)):
        minimum = max(size(group_sets[mask]) for mask in partition)
        histogram[minimum] += 1
        first_at_minimum[minimum] = min(partition, first_at_minimum.get(minimum, partition))
    assert sorted(histogram.items()) == [tuple(pair) for pair in january["free_resets"]["histogram_by_minimum"]]
    assert sum(histogram.values()) == 21147
    panels_with_prefix = bits(participants)
    chosen = {}
    for law in ("common", "side", "independent"):
        groups = reset_groups(law, len(words))
        chosen[law] = tuple(bits(p for p, g in enumerate(groups) if g == group) for group in sorted(set(groups)))
    for minimum, grouping in sorted(first_at_minimum.items()):
        if grouping not in chosen.values():
            chosen[f"minimum_{minimum}"] = grouping

    witnesses = {}
    for label, partition in chosen.items():
        bound = max(size(group_sets[mask]) for mask in partition)
        assert bound >= 68
        deck_by_panel = {}
        for mask in partition:
            glyphs = set(members(group_sets[mask]))
            placed = {place: g for g, place in early_sites.items()} if mask & panels_with_prefix else {}
            assert set(placed.values()) <= glyphs
            to_place = sorted(glyphs - set(placed.values()))
            available = sorted(set(range(bound)) - placed.keys())
            assert len(to_place) <= len(available)
            placed.update(zip(available, to_place))
            placed.update(zip(sorted(set(range(83)) - placed.keys()), sorted(set(range(83)) - set(placed.values()))))
            deck = tuple(placed[i] for i in range(83))
            assert set(deck) == set(range(83)) and glyphs <= set(deck[:bound])
            for panel in members(mask):
                deck_by_panel[panel] = deck
        result = lift_and_replay(words, rows, cuts, old_moves, old_resets,
                                 [deck_by_panel[i] for i in range(len(words))], prefix)
        assert result["active_sites"] == bound
        witnesses[label] = {"partition_masks": partition, **result}
    return {"histogram": sorted(histogram.items()), "selected_minima": witnesses}


def run(stage):
    wall, cpu = monotonic(), total_cpu()
    footprint = json.loads((RESULTS / f"{stage}_footprint.json").read_text())
    january = json.loads((RESULTS / "january_50_5_footprint.json").read_text())
    assert footprint["status"] == "INAPPLICABLE" and january["status"] == "LIFTED"
    cap = min(118, floor(119 - footprint["cpu_seconds"]))
    resource.setrlimit(resource.RLIMIT_CPU, (cap, cap + 1))
    framed, csv = eye_inputs()
    words, alternate, origins, patterns, _ = catalogue_inputs(framed, csv, stage)
    cuts, overlap = cuts_and_overlap(words)
    assert (cuts, overlap) == cuts_and_overlap(alternate)
    participants = tuple(p for p, cut in enumerate(cuts) if cut)
    assert participants == (0, 1, 2) and all(cuts[p] == 22 for p in participants)
    assert len(set(words[0][:22])) == 22
    assert all(words[p][:22] == words[0][:22] and csv[p][1:23] == csv[0][1:23] for p in participants)
    assert not overlap
    checked_words, rows, moves, before, _, _ = archive_witness(stage, framed, csv)
    assert checked_words == words
    presets = supplied_reset_cases(words, rows, cuts, moves, before, participants, framed, alternate, patterns, origins)
    free = selected_partitions(words, rows, cuts, moves, before, participants, january)
    data = {"catalogue": stage, "framed_bridge_positions": [cut + 1 for cut in cuts],
            "prefix_action_classes": len(set(words[0][:22])), "prefix_suffix_class_overlap": len(overlap),
            "prescribed": presets, "free": free, "seconds": monotonic() - wall, "cpu_seconds": total_cpu() - cpu}
    assert data["cpu_seconds"] + footprint["cpu_seconds"] < 120
    save(f"{stage}_prefix_cut.json", data)
    print(stage, {name: result["status"] for name, result in presets["named_presets"].items()}, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "september_100_3", "constructive_100_2"))
    stage = parser.parse_args().stage
    if stage == "controls":
        wall, cpu = monotonic(), total_cpu()
        checks = tiny_controls()
        checks.update(seconds=monotonic() - wall, cpu_seconds=total_cpu() - cpu)
        save("prefix_cut_controls.json", checks)
        print(checks, flush=True)
    else:
        qualified = json.loads((RESULTS / "prefix_cut_controls.json").read_text())
        assert qualified["overlap_control"] and qualified["deck_pairs"] == {"legal": 48, "impossible": 528}
        run(stage)


if __name__ == "__main__":
    main()
