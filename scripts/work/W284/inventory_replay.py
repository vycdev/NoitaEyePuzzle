"""Replay inventory obstructions by glyph-pair enumeration and grouped covers."""

import json
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations

from inventory import ARMS, STATE_CAP, tiny_cases
from replay import physical_panels
from screen import RESULTS, SPANS, build_menu, plants, write_receipt


class Capped(Exception):
    """The grouped covering search has reached its declared state cap."""


def two_value_deficit(vectors, demand):
    def missing(left, right):
        return sum(max(0, length - a - b) for length, a, b in zip(demand, left, right))

    zero = (0,) * len(demand)
    all_pairs = combinations([zero, *vectors.values()], 2)
    return min((missing(left, right) for left, right in all_pairs), default=sum(demand))


def grouped_minimum(vectors, demand):
    groups = defaultdict(list)
    for glyph, profile in vectors.items():
        clipped = tuple(min(need, available) for need, available in zip(demand, profile))
        if any(clipped):
            groups[clipped].append(glyph)
    shapes = sorted(groups, key=lambda profile: (-sum(profile), profile))
    max_slots = sum(demand)
    bounds = []
    for index in range(len(shapes) + 1):
        suffix = shapes[index:]
        per_row = [sorted((profile[row] for profile in suffix for _ in groups[profile]),
                          reverse=True) for row in range(len(demand))]
        bounds.append([tuple(sum(available[:budget]) for available in per_row)
                       for budget in range(max_slots + 1)])
    states = 0

    @lru_cache(maxsize=None)
    def visit(index, remaining, budget):
        nonlocal states
        states += 1
        if states > STATE_CAP:
            raise Capped
        if not any(remaining):
            return ()
        if any(need > available for need, available in zip(remaining, bounds[index][budget])):
            return None
        shape = shapes[index]
        group = groups[shape]
        for count in range(min(budget, len(group)), -1, -1):
            next_demand = tuple(max(0, need - count * use) for need, use in zip(remaining, shape))
            found = visit(index + 1, next_demand, budget - count)
            if found is not None:
                return tuple(group[:count]) + found
        return None

    try:
        for budget in range(1, max_slots + 1):
            witness = visit(0, demand, budget)
            if witness is not None:
                answer = witness
                break
        else:
            raise AssertionError("all available cells cannot cover the target")
    except Capped:
        answer = None
    finally:
        visit.cache_clear()
    return answer, states


def missing_for(vectors, target, chosen):
    assert len(set(chosen)) == len(chosen)
    return sum(max(0, count - sum(vectors[glyph][row] for glyph in chosen))
               for row, count in enumerate(target))


def replay_cover(vectors, target, result):
    pair_deficit = two_value_deficit(vectors, target)
    assert result["deficit"] == pair_deficit
    assert len(result["best_two"]) <= 2
    assert missing_for(vectors, target, result["best_two"]) == pair_deficit
    assert missing_for(vectors, target, result["minimum"]) == 0
    collated, states = grouped_minimum(vectors, target)
    if collated is not None:
        assert missing_for(vectors, target, collated) == 0
        assert len(collated) == len(result["minimum"])
    return collated, states


def choices(length, width):
    for pattern in range(1 << length):
        if bin(pattern).count("1") == width:
            yield tuple(index for index in range(length) if pattern & (1 << index))


def check_inventory(inventories, spans, expected):
    all_glyphs = sorted({glyph for inventory in inventories for glyph in inventory})
    vectors = {glyph: tuple(inventory.count(glyph) for inventory in inventories)
               for glyph in all_glyphs}
    glyph_pairs = list(combinations([None, *all_glyphs], 2))
    local_ceiling = [max(sum(inventory.count(glyph) for glyph in pair) for pair in glyph_pairs)
                     for inventory in inventories]
    unique = {}
    witnesses = {}
    row_reset_deficit = 0
    for letter, result in expected["letters"].items():
        target = tuple(span.count(letter) for span in spans)
        if target not in unique:
            unique[target] = replay_cover(vectors, target, result)
        else:
            assert missing_for(vectors, target, result["minimum"]) == 0
            assert missing_for(vectors, target, result["best_two"]) == result["deficit"]
            other, _ = unique[target]
            if other is not None:
                assert len(result["minimum"]) == len(other)
        witnesses[letter] = unique[target][0]
        row_reset_deficit += sum(max(0, need - available)
                                 for need, available in zip(target, local_ceiling))
    assert set(expected["letters"]) == set("".join(spans))
    assert row_reset_deficit == expected["row_reset_deficit"]
    assert sum(record["deficit"] for record in expected["letters"].values()) == expected["sum_deficit"]
    assert max(map(len, (record["minimum"] for record in expected["letters"].values()))) == expected[
        "minimum_worst"]
    state_counts = [states for _, states in unique.values()]
    return witnesses, state_counts


def main():
    receipt = json.loads((RESULTS / "inventory.json").read_text())
    panels, members = physical_panels()
    rows_by_panel = defaultdict(list)
    for panel, cells in panels.items():
        physical_rows = range(max(triangle[0][0] for triangle in members[panel]) // 2 + 1)
        for pair in physical_rows:
            indices = [index for index, triangle in enumerate(members[panel])
                       if all(row // 2 == pair for row, _ in triangle)]
            rows_by_panel[panel].append(indices)
    result = {}
    effort = []
    caps = []
    for arm, spans in ARMS.items():
        reported = receipt["arms"][arm]["cases"]
        replayed = set()
        witnesses = {}
        for panel, rows in rows_by_panel.items():
            for selection in choices(len(rows), len(spans)):
                for skip in range(2 if selection[0] == 0 else 1):
                    label = f"{panel}/" + ",".join(map(str, selection)) + f"/{skip}"
                    case = reported[label]
                    replayed.add(label)
                    lists = [rows[pair][:] for pair in selection]
                    if skip:
                        assert lists[0].pop(0) == 0
                    widths = list(map(len, lists))
                    fit = all(width >= len(span) for width, span in zip(widths, spans))
                    assert widths == case["widths"] and fit == case["fit"]
                    if fit:
                        inventories = [[panels[panel][index][3] for index in sites] for sites in lists]
                        witness, states = check_inventory(inventories, spans, case["count_test"])
                        effort.extend(states)
                        if any(values is None for values in witness.values()):
                            caps.append(f"{arm}/{label}")
                        if witness["E"] is not None:
                            witnesses[label] = witness["E"]
        assert replayed == set(reported)
        result[arm] = {"cases": len(replayed), "independent_e_cover": witnesses}
    _, menu = build_menu(panels)
    for number, layout, model, positive, negative, _ in plants(panels, menu):
        expected = receipt["controls"][number]
        assert f"{layout.label}/{model}" == expected["key"]
        rows = rows_by_panel[layout.panel][layout.pair:layout.pair + 3]
        rows[0] = rows[0][layout.skip:]
        for packet in (positive, negative):
            inventories = [[packet[layout.panel][index] for index in row] for row in rows]
            witness, states = check_inventory(inventories, SPANS, expected["test"])
            assert all(value is not None for value in witness.values())
            effort.extend(states)
    tiny_count = 0
    for (vectors, target), grades in zip(tiny_cases(), receipt["tiny"]):
        oracle = [
            (len(picked), missing_for(vectors, target, picked))
            for size in range(len(vectors) + 1) for picked in combinations(vectors, size)
        ]
        assert len(grades["minimum"]) == min(size for size, miss in oracle if miss == 0)
        assert grades["deficit"] == min(miss for size, miss in oracle if size <= 2)
        witness, states = replay_cover(vectors, target, grades)
        assert witness is not None
        effort.append(states)
        tiny_count += 1
    assert tiny_count == 258
    write_receipt("inventory_replay.json", {
        "arms": result, "tiny_oracles": tiny_count, "plant_packets": 32, "caps": caps,
        "grouped_search_calls": len(effort), "maximum_grouped_states": max(effort),
    })
    print({"tiny_oracles": tiny_count, "caps": caps, "maximum_grouped_states": max(effort)})


if __name__ == "__main__":
    main()
