"""Minimize first-move support under fixed suffix or private-bridge assumptions."""

import argparse
import json
import random
import resource
from collections import Counter
from itertools import combinations, permutations, product
from math import floor
from time import monotonic

from reset_graph import LAWS, RECIPES, RESULTS, eye_inputs, reset_groups
from reset_footprint import archive_witness
from replay_reset import replay_decks
from control_reset import DECKS
from compose import assignment
from lift import inverse, path_colors
from run import total_cpu
from screen import save


def group_objective(demands, width):
    weights = [[0] * width for _ in range(width)]
    for wanted in demands:
        for i, glyph in wanted.items():
            weights[i][glyph] += 1
        for i in range(width):
            if i not in wanted:
                for glyph in wanted.values():
                    weights[i][glyph] -= 1
    return weights, sum(map(len, demands))


def minimum_first_action(wanted, deck):
    locations = inverse(deck)
    pull = {source: locations[glyph] for source, glyph in wanted.items()}
    available = set(range(len(deck)))
    for slot in sorted(available - pull.keys() - set(pull.values())):
        pull[slot] = slot
    pull.update(zip(sorted(available - pull.keys()), sorted(available - set(pull.values()))))
    result = tuple(pull[i] for i in range(len(deck)))
    assert set(result) == available and all(deck[result[i]] == glyph for i, glyph in wanted.items())
    return result


def support(move):
    return sum(i != j for i, j in enumerate(move))


def minimize(demands, groups, width):
    decks, total, certificates = {}, 0, {}
    for group in sorted(set(groups)):
        group_demands = [d for d, g in zip(demands, groups) if g == group]
        weights, constant = group_objective(group_demands, width)
        positions, value, dual = assignment(weights)
        deck = tuple(glyph for _, glyph in positions)
        row, col = dual["row"], dual["column"]
        assert all(row[i] + col[j] <= dual["cost_offset"] - weights[i][j]
                   for i, j in product(range(width), repeat=2))
        assert sum(row) + sum(col) == sum(dual["cost_offset"] - weights[i][j] for i, j in positions)
        total += constant - value
        decks[group] = deck
        certificates[group] = {"minimum": constant - value, "dual": dual, "reset": deck}
    first = tuple(minimum_first_action(d, decks[g]) for d, g in zip(demands, groups))
    assert sum(map(support, first)) == total
    return decks, first, total, certificates


def exhaustive_controls():
    partials = [dict(zip(site, glyph)) for n in range(1, 5)
                for site in combinations(range(4), n) for glyph in permutations(range(4), n)]
    assert len(partials) == 208
    oracle = []
    for demand in partials:
        counts = {}
        for deck in DECKS:
            best = min(support(move) for move in DECKS if all(deck[move[i]] == g for i, g in demand.items()))
            assert support(minimum_first_action(demand, deck)) == best
            counts[deck] = best
        oracle.append(counts)
    rng = random.Random(28603)
    for _ in range(48):
        indices = [rng.randrange(len(partials)) for _ in range(3)]
        for law in ("common", "side"):
            groups = reset_groups(law, 3)
            best = min(sum(oracle[i][decks[g]] for i, g in zip(indices, groups))
                       for decks in product(DECKS, repeat=len(set(groups))))
            _, _, optimum, _ = minimize([partials[i] for i in indices], groups, 4)
            assert optimum == best
    return {"fixed_reset_first_move_optima": 208 * 24, "grouped_menus": 96,
            "grouped_deck_tuples": 48 * (24 + 24 ** 2), "seed": 28603}


def reading_requirements(word, row, moves, reset, bridge):
    postfirst = [reset[i] for i in moves[word[0]]]
    last = len(word) if bridge is None else bridge - 1
    demands = {}
    for index in range(last):
        place = 0
        for g in word[index:0:-1]:
            place = moves[g][place]
        assert postfirst[place] == row[index]
        assert demands.setdefault(place, row[index]) == row[index]
    assert len(demands) == len(set(demands.values()))
    return demands


def compile_moves(words, original, old_resets, new_resets, first, bridges):
    adjusted = dict(original)
    for word, move in zip(words, first):
        adjusted[word[0]] = move
    for word, old, new, bridge in zip(words, old_resets, new_resets, bridges):
        if bridge is None:
            continue
        for time, g in enumerate(word[:bridge], 1):
            old = [old[i] for i in original[g]]
            if time < bridge:
                new = [new[i] for i in adjusted[g]]
        places = inverse(new)
        adjusted[word[bridge - 1]] = tuple(places[glyph] for glyph in old)
        assert [new[i] for i in adjusted[word[bridge - 1]]] == old
    return adjusted


def sensitivity(words, rows, operations, before):
    frequency = Counter(g for word in words for g in word)
    assert all(frequency[word[0]] == 1 for word in words)
    cuts = tuple(next((i for i, g in enumerate(word[1:], 2) if frequency[g] == 1), None)
                 for word in words)
    reports = {}
    for arm, bridges in (("fixed_all_later", (None,) * len(words)), ("private_bridge", cuts)):
        demands = [reading_requirements(word, row, operations, start, bridge)
                   for word, row, start, bridge in zip(words, rows, before, bridges)]
        scopes = {}
        for law in LAWS:
            groups = reset_groups(law, len(words))
            decks, first, minimum, certificates = minimize(demands, groups, 83)
            per_panel = [decks[group] for group in groups]
            changed = compile_moves(words, operations, before, per_panel, first, bridges)
            assert all(tuple(changed[g]) == tuple(original) for g, original in operations.items() if frequency[g] > 1)
            named = {glyph: glyph for glyph in range(83)}
            base = max(operations) + 1
            observations = replay_decks(words, rows, groups, {**changed, **{base + g: r for g, r in decks.items()}},
                                        named, 0, base)
            arcs = path_colors(words, rows, range(83), changed, per_panel)
            assert observations == 1027 and len(arcs) == 60729
            scopes[law] = {"minimum_first_moves": minimum, "per_panel_support": tuple(map(support, first)),
                           "original_edges": len(arcs), "observations": observations, "certificates": certificates}
        reports[arm] = {"bridges_at_framed_index": bridges, "required_per_panel": tuple(map(len, demands)),
                        "arms": scopes}
    return reports


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", *RECIPES))
    stage = parser.parse_args().stage
    wall, cpu = monotonic(), total_cpu()
    if stage == "controls":
        data = exhaustive_controls()
        data.update(seconds=monotonic() - wall, cpu_seconds=total_cpu() - cpu)
        save("first_move_controls.json", data)
        print(data, flush=True)
        return
    controls = json.loads((RESULTS / "first_move_controls.json").read_text())
    assert controls["fixed_reset_first_move_optima"] == 4992
    footprint = json.loads((RESULTS / f"{stage}_footprint.json").read_text())
    cap = min(118, floor(119 - footprint["cpu_seconds"]))
    assert cap > 0
    resource.setrlimit(resource.RLIMIT_CPU, (cap, cap + 1))
    data = {"catalogue": stage, "status": "INAPPLICABLE"}
    if footprint["status"] == "LIFTED":
        words, rows, operations, before, _, _ = archive_witness(stage, *eye_inputs())
        data.update(status="VERIFIED", results=sensitivity(words, rows, operations, before))
    data.update(seconds=monotonic() - wall, cpu_seconds=total_cpu() - cpu)
    assert data["cpu_seconds"] + footprint["cpu_seconds"] < 120
    save(f"{stage}_first_move.json", data)
    print(stage, data["status"], flush=True)


if __name__ == "__main__":
    main()
