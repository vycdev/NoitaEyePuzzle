"""Bound exact crib feasibility when injective charts may reset by row."""

import random
from collections import Counter
from functools import lru_cache
from itertools import product

from inventory import ARMS, STATE_CAP, cases, row_indices
from inventory_replay import choices
from replay import physical_panels
from safety import TRAVERSALS, chart
from safety_replay import matches, physical_row_paths, tracks
from screen import MODELS, SPANS, build_menu, load_csv, plants, write_receipt

TINY_SEED = 28406


def smallest_fit(bins, demand):
    if demand == 0:
        return bins
    for index, count in enumerate(bins):
        if count >= demand:
            return bins[:index] + bins[index + 1:]
    return None


def optimal_allocation(demands, upper, lower):
    """Spend the smallest qualifying glyph bin on each chosen split."""
    remaining = [sum(demands[index:]) for index in range(len(demands) + 1)]
    calls = 0

    @lru_cache(maxsize=None)
    def search(index, up, down):
        nonlocal calls
        calls += 1
        if calls > STATE_CAP:
            raise TimeoutError("remaining-capacity allocation state cap")
        if index == len(demands):
            return 0, ()
        best, choice = -1, ()
        for kept in range(demands[index], -1, -1):
            for first in range(kept, -1, -1):
                second = kept - first
                new_up, new_down = smallest_fit(up, first), smallest_fit(down, second)
                if new_up is None or new_down is None:
                    continue
                continuation, route = search(index + 1, new_up, new_down)
                if kept + continuation > best:
                    best, choice = kept + continuation, ((first, second),) + route
                if best == remaining[index]:
                    return best, choice
        return best, choice

    try:
        return (*search(0, tuple(sorted(upper)), tuple(sorted(lower))), calls)
    finally:
        search.cache_clear()


def fits(profile, capacities):
    return len(profile) <= len(capacities) and all(need <= have for need, have in zip(profile, capacities))


def need_add(uses, amount):
    return tuple(sorted(uses + (amount,), reverse=True)) if amount else uses


def replay_allocation(demands, upper, lower, selected):
    """Enumerate used demand profiles and compare to sorted actual capacities."""
    left, right = tuple(sorted(upper, reverse=True)), tuple(sorted(lower, reverse=True))
    states = {((), ())}
    largest = 1
    for demand in demands:
        after = set()
        for first, second in states:
            for up in range(demand + 1):
                new_up = need_add(first, up)
                if not fits(new_up, left):
                    continue
                for down in range(demand - up + 1):
                    new_down = need_add(second, down)
                    if fits(new_down, right):
                        after.add((new_up, new_down))
                        if len(after) > STATE_CAP:
                            raise TimeoutError("used-demand profile allocation state cap")
        states = after
        largest = max(largest, len(states))
    result = max(sum(first) + sum(second) for first, second in states)
    selected_up = tuple(sorted((a for a, _ in selected if a), reverse=True))
    selected_down = tuple(sorted((b for _, b in selected if b), reverse=True))
    assert len(selected) == len(demands)
    assert all(a + b <= needed for (a, b), needed in zip(selected, demands))
    assert fits(selected_up, left) and fits(selected_down, right)
    assert result == sum(selected_up) + sum(selected_down)
    return result, largest


def oracle_allocation(demands, upper, lower):
    """Tiny oracle enumerating distinct glyph-bin identities directly."""
    @lru_cache(maxsize=None)
    def enumerate_choices(index, used_up, used_down):
        if index == len(demands):
            return 0
        wanted = demands[index]
        best = 0
        for a, b in product(range(-1, len(upper)), range(-1, len(lower))):
            if (a >= 0 and used_up & (1 << a)) or (b >= 0 and used_down & (1 << b)):
                continue
            supply = (0 if a == -1 else upper[a]) + (0 if b == -1 else lower[b])
            next_up = used_up if a == -1 else used_up | (1 << a)
            next_down = used_down if b == -1 else used_down | (1 << b)
            best = max(best, min(wanted, supply) + enumerate_choices(index + 1, next_up, next_down))
        return best
    return enumerate_choices(0, 0, 0)


def capacities(indices, cells, body, model):
    if model == "single":
        return tuple(sorted(Counter(body[index] for index in indices).values())), ()
    by_lane = [Counter(body[index] for index in indices if cells[index][1] == lane)
               for lane in ("up", "down")]
    return tuple(tuple(sorted(counts.values())) for counts in by_lane)


def starts(path, cells, body, span, model):
    compatible = []
    for offset in range(len(path) - len(span) + 1):
        indices = path[offset:offset + len(span)]
        slots = tuple(cells[index][1] if model == "orientation" else "one" for index in indices)
        glyphs = tuple(body[index] for index in indices)
        complete = chart(slots, span, glyphs)
        if complete is not None:
            assert tuple(complete[0][slot, letter] for slot, letter in zip(slots, span)) == glyphs
            compatible.append(offset)
    return compatible


def physical_starts(path, cells, body, span, model):
    allowable = []
    for start in range(len(path)):
        ordered = tuple(path[start:start + len(span)])
        if len(ordered) != len(span):
            break
        orientation = tuple(cells[index][1] for index in ordered) if model == "orientation" else (
            "all",) * len(span)
        inventory = tuple(body[index] for index in ordered)
        if matches(inventory, tracks(span, orientation)):
            allowable.append(start)
    return allowable


def main():
    panels = load_csv()
    physical, members = physical_panels()
    assert panels == physical
    physically_ordered = physical_row_paths(members)
    worst_steps = [0, 0]
    allocation_caps = []

    @lru_cache(maxsize=None)
    def allocate(demands, upper, lower):
        try:
            best, allocation, steps = optimal_allocation(demands, upper, lower)
            check, profile_size = replay_allocation(demands, upper, lower, allocation)
        except TimeoutError as error:
            allocation_caps.append(str(error))
            return None
        assert best == check
        worst_steps[0] = max(worst_steps[0], steps)
        worst_steps[1] = max(worst_steps[1], profile_size)
        return best, allocation

    def row_grade(panel, sites, row, span, source):
        cells, body = panels[panel], source[panel]
        paths = {
            "canonical": sites,
            "W190": [index for index in sites if cells[index][1] == "up"] +
                    [index for index in reversed(sites) if cells[index][1] == "down"],
        }
        selected = set(sites)
        demand = tuple(sorted(Counter(span).values(), reverse=True))
        grades = {}
        for model in MODELS:
            up, down = capacities(sites, cells, body, model)
            allocation = allocate(demand, up, down)
            grade = {"retained": None if allocation is None else allocation[0],
                     "allocation": None if allocation is None else allocation[1], "offsets": {}}
            for order, route in paths.items():
                other = [index for index in physically_ordered[panel][order][row] if index in selected]
                assert route == other
                offsets = starts(route, cells, body, span, model)
                assert offsets == physical_starts(other, physical[panel], body, span, model)
                grade["offsets"][order] = offsets
                if offsets and allocation is not None:
                    assert allocation[0] == len(span)
            grades[model] = grade
        return grades

    real = {panel: tuple(cell[3] for cell in cells) for panel, cells in panels.items()}

    @lru_cache(maxsize=None)
    def eye_grade(panel, sites, row, span):
        return row_grade(panel, list(sites), row, span, real)

    arms = {}
    for arm, spans in ARMS.items():
        replay_valid = set()
        for panel, orders in physically_ordered.items():
            native = orders["canonical"]
            for rows in choices(len(native), len(spans)):
                for skip in range(2 if rows[0] == 0 else 1):
                    room = [len(native[row]) - (skip if row == rows[0] else 0) for row in rows]
                    if all(width >= len(span) for width, span in zip(room, spans)):
                        replay_valid.add(f"{panel}/" + ",".join(map(str, rows)) + f"/{skip}")
        records = {}
        for label, panel, paths in cases(panels, spans):
            if any(len(path) < len(span) for path, span in zip(paths, spans)):
                continue
            rows = tuple(panels[panel][path[0]][0] for path in paths)
            records[label] = [eye_grade(panel, tuple(path), row, span)
                              for path, row, span in zip(paths, rows, spans)]
        assert set(records) == replay_valid
        summaries = {}
        for model in MODELS:
            omission = []
            exact = {order: 0 for order in TRAVERSALS}
            for grades in records.values():
                if all(grade[model]["retained"] is not None for grade in grades):
                    omission.append(sum(len(span) - grade[model]["retained"]
                                        for span, grade in zip(spans, grades)))
                for order in TRAVERSALS:
                    exact[order] += all(grade[model]["offsets"][order] for grade in grades)
            summaries[model] = {
                "layouts": len(records), "inventory_feasible": omission.count(0),
                "minimum_omissions_histogram": dict(sorted(Counter(omission).items())),
                "unknown_optima": len(records) - len(omission), "exact_ordered": exact,
            }
        arms[arm] = {"layouts": records, "summary": summaries}

    _, menu = build_menu(panels)
    controls = []
    for _, layout, model, positive, negative, _ in plants(panels, menu):
        panel = layout.panel
        rows = row_indices(panels[panel])
        checked = []
        for index, span in enumerate(SPANS):
            row = layout.pair + index
            path = rows[row][layout.skip if index == 0 else 0:]
            good = row_grade(panel, path, row, span, positive)
            shifted = row_grade(panel, path, row, span, negative)
            assert good[model]["retained"] == shifted[model]["retained"] == len(span)
            assert 0 in good[model]["offsets"]["canonical"]
            chosen = 1 if index == len(SPANS) - 1 else 0
            assert chosen in shifted[model]["offsets"]["canonical"]
            assert capacities(path, panels[panel], positive[panel], "single") == capacities(
                path, panels[panel], negative[panel], "single")
            checked.append([good[model]["offsets"]["canonical"], shifted[model]["offsets"]["canonical"]])
        controls.append({"layout": layout.label, "model": model, "canonical_offsets": checked})
    assert len(controls) == 16

    rng = random.Random(TINY_SEED)
    tiny = [((3, 3), (2,), (2, 1, 1)), ((3, 3), (2, 1), (2, 1))]
    assert oracle_allocation(*tiny[0]) == 5 and oracle_allocation(*tiny[1]) == 6
    for _ in range(256):
        left = tuple(rng.randint(1, 3) for _ in range(rng.randint(1, 4)))
        right = tuple(rng.randint(1, 3) for _ in range(rng.randint(1, 4)))
        need = tuple(sorted((rng.randint(1, 4) for _ in range(rng.randint(1, 5))), reverse=True))
        tiny.append((need, left, right))
    for demand, up, down in tiny:
        assert allocate(demand, up, down)[0] == oracle_allocation(demand, up, down)
    write_receipt("row_reset.json", {
        "arms": arms, "ctrls": controls, "tiny_checks": len(tiny), "caps": allocation_caps,
        "max_remaining_capacity_states": worst_steps[0], "max_used_demand_profiles": worst_steps[1],
        "unique_eye_row_checks": eye_grade.cache_info().currsize,
    })
    print({"arms": {arm: item["summary"] for arm, item in arms.items()},
           "tiny": len(tiny), "caps": allocation_caps, "max_states": worst_steps})


if __name__ == "__main__":
    main()
