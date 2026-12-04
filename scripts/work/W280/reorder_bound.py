"""Certify page-tag feasibility under arbitrary within-row trigram rearrangement."""

from __future__ import annotations

import argparse
import hashlib
import json
import random
from collections import Counter, defaultdict, deque
from functools import lru_cache
from itertools import accumulate, chain, groupby, permutations, product
from math import prod
from pathlib import Path
from time import perf_counter

from extensions import EXTENDED_LAYOUTS
from fixtures import panel_geometry, plant_panel
from physical import PANEL_LABELS, Panel, load_eyes, paint, triangles
from run import RESULTS, write_receipt

PAGES = tuple(product(range(5), repeat=2))
FREE = (-1, -1, -1)


def retained_requirements(size, phase, layout):
    order, slots = layout
    native_to_stream = tuple(order.index(slot) for slot in range(3))
    end = phase + 5 * ((3 * size - phase) // 5)
    required = []
    for trigram in range(size):
        marks = []
        for offset in native_to_stream:
            coordinate = 3 * trigram + offset
            slot = (coordinate - phase) % 5
            marks.append(slots.index(slot) if phase <= coordinate < end and slot in slots else -1)
        required.append(tuple(marks))
    return tuple(required)


def physical_requirements(physical_triangles, phase, layout):
    order, slots = layout
    coordinates = tuple(tuple(map(tuple, trigram["coordinates"])) for trigram in physical_triangles)
    path = [cells[slot] for cells in coordinates for slot in order]
    requirements = dict.fromkeys(path, -1)
    assert len(requirements) == len(path)
    for group in range(phase, len(path) - 4, 5):
        for page_slot, field_site in enumerate(slots):
            requirements[path[group + field_site]] = page_slot
    return tuple(tuple(requirements[coordinate] for coordinate in cells) for cells in coordinates)


def row_requirements(patterns, page):
    requirements = Counter()
    for key, count in patterns:
        if key != FREE:
            requirements[tuple(page[part] if part >= 0 else -1 for part in key)] += count
    return tuple(sorted(requirements.items()))


def matches(pattern, value):
    return all(wanted == -1 or actual == wanted for wanted, actual in zip(pattern, value))


def hall_limit(wanted, available):
    """Return a violated Hall inequality, or None if every type subset fits."""
    types = []
    for requirement, needed in wanted:
        select = sum(1 << index for index, (trigram, _) in enumerate(available)
                     if matches(requirement, trigram))
        types.append((select, needed))
    subsets = [(0, 0, ())]
    for index, (eligible, needed) in enumerate(types):
        more = []
        for mask, count, members in subsets:
            combined = mask | eligible
            demand = count + needed
            supply = sum(amount for position, (_, amount) in enumerate(available) if combined >> position & 1)
            included = members + (index,)
            if supply < demand:
                return tuple(wanted[site] for site in included), demand, supply
            more.append((combined, demand, included))
        subsets.extend(more)
    return None


def enough_flow(wanted, available):
    """Handle only aggregate type counts. No permutation or pupil stream is returned."""
    source, sink = 0, 1
    graph = defaultdict(dict)

    def edge(origin, target, capacity):
        graph[origin][target] = capacity
        graph[target][origin] = 0

    for index, (pattern, demand) in enumerate(wanted, 2):
        edge(index, sink, demand)
        supply = 0
        for value_id, (trigram, amount) in enumerate(available, 2 + len(wanted)):
            if all(wanted_digit in (-1, observed) for observed, wanted_digit in zip(trigram, pattern)):
                edge(value_id, index, amount)
                supply += amount
        if supply < demand:
            return False
    for node, (_, amount) in enumerate(available, 2 + len(wanted)):
        edge(source, node, amount)

    target_flow = sum(demand for _, demand in wanted)
    completed = 0
    while completed < target_flow:
        queue = deque([source])
        visited = {source: None}
        while queue and sink not in visited:
            node = queue.popleft()
            for other, capacity in graph[node].items():
                if capacity > 0 and other not in visited:
                    visited[other] = node
                    queue.append(other)
        if sink not in visited:
            return False
        path = []
        node = sink
        while node != source:
            previous = visited[node]
            path.append((previous, node))
            node = previous
        gain = min(graph[origin][end] for origin, end in path)
        for origin, end in path:
            graph[origin][end] -= gain
            graph[end][origin] += gain
        completed += gain
    return True


@lru_cache(maxsize=16384)
def row_domain(primary_patterns, replay_patterns, inventory, replay_inventory):
    assert primary_patterns == replay_patterns and inventory == replay_inventory
    good = set()
    first_limit = None
    for page in PAGES:
        requirements = row_requirements(primary_patterns, page)
        independent_requirements = row_requirements(replay_patterns, page)
        contradiction = hall_limit(requirements, inventory)
        assert (contradiction is None) == enough_flow(independent_requirements, replay_inventory)
        if contradiction is None:
            good.add(page)
        elif first_limit is None:
            first_limit = (page, contradiction)
    return frozenset(good), first_limit


def analyze_panel(panel, layouts):
    physical = triangles(panel.rows)[1:]
    rebuilt_rows = tuple(tuple(tri for tri in group) for _, group in groupby(physical, key=lambda tri: tri["row_pair"]))
    rebuild_counts = tuple(tuple(sorted(Counter(tuple(tri["digits"]) for tri in group).items()))
                           for group in rebuilt_rows)
    inventory = tuple(tuple(sorted(Counter(pair).items())) for pair in panel.pairs)
    trigrams_per_row = tuple(map(len, panel.pairs))
    assert trigrams_per_row == tuple(map(len, rebuilt_rows))
    starts = (0,) + tuple(accumulate(trigrams_per_row))
    report = {}
    for layout in layouts:
        settings = []
        for phase in range(5):
            groups = (3 * starts[-1] - phase) // 5
            demand = retained_requirements(starts[-1], phase, layout)
            replay = physical_requirements(physical, phase, layout)
            domains, rejected = [], []
            for row, (start, end) in enumerate(zip(starts, starts[1:])):
                wanted = tuple(sorted(Counter(demand[start:end]).items()))
                independently_wanted = tuple(sorted(Counter(replay[start:end]).items()))
                accepted, limit = row_domain(wanted, independently_wanted, inventory[row], rebuild_counts[row])
                domains.append(accepted)
                rejected.append(limit)
            common = frozenset.intersection(*domains)
            changed = 0
            cut_counts = []
            for row_cut, boundary in enumerate(starts[1:-1], 1):
                group_count, remainder = divmod(3 * boundary - phase, 5)
                if remainder != 0 or not 2 <= group_count <= groups - 2:
                    continue
                left = frozenset.intersection(*domains[:row_cut])
                right = frozenset.intersection(*domains[row_cut:])
                count = len(left) * len(right) - len(left & right)
                changed += count
                cut_counts.append((row_cut, len(left), len(right), count))
            impossible = next((index for index, domain in enumerate(domains) if not domain), None)
            settings.append({"phase": phase, "groups": groups, "constant_count": len(common),
                             "changed_count": changed, "row_domain_sizes": list(map(len, domains)),
                             "cut_counts": cut_counts,
                             "a_rejected_code_on_an_empty_row": None if impossible is None else
                             (impossible, rejected[impossible])})
        report[layout] = settings
    return report


def qualify():
    rng = random.Random(280226017)
    bad_marginals = (((1, -1, -1), 1), ((-1, 1, -1), 1))
    available = (((1, 1, 0), 1), ((0, 0, 0), 1))
    assert all(sum(count for trigram, count in available if matches(need, trigram)) >= demand
               for need, demand in bad_marginals)
    assert hall_limit(bad_marginals, available)[1:] == (2, 1)
    assert not enough_flow(bad_marginals, available)
    tiny = Counter()
    for _ in range(255):
        size = rng.randint(1, 6)
        trigrams = tuple(tuple(rng.randrange(3) for _ in range(3)) for _ in range(size))
        forced = [tuple(value if rng.randrange(3) else -1 for value in trigram) for trigram in trigrams]
        if rng.randrange(2):
            position, slot = rng.randrange(size), rng.randrange(3)
            word = list(forced[position])
            word[slot] = (word[slot] + 1) % 3
            forced[position] = tuple(word)
        available = tuple(sorted(Counter(trigrams).items()))
        wanted = tuple(sorted((tag, count) for tag, count in Counter(forced).items() if tag != FREE))
        brute = any(all(matches(requirement, trigram) for requirement, trigram in zip(forced, arrangement))
                    for arrangement in permutations(trigrams))
        assert brute == (hall_limit(wanted, available) is None) == enough_flow(wanted, available)
        tiny["compatible" if brute else "contradiction"] += 1

    qualified, changed_invariant = 0, 0
    geometry = panel_geometry((25, 26, 26, 26, 26, 21))
    for index, (phase, changed) in enumerate(product(range(5), (False, True))):
        layout = EXTENDED_LAYOUTS[(index * 7) % len(EXTENDED_LAYOUTS)]
        order, slots = layout
        group_count, remainder = divmod(3 * sum(geometry.pair_sizes) - phase, 5)
        seam = next(seam for seam in geometry.seams if seam % 5 == phase)
        cut = (seam - phase) // 5 if changed else group_count
        group_stream = [rng.randrange(5) for _ in range(phase + 5 * group_count + remainder)]
        for group in range(group_count):
            page = (1, 2) if group < cut else (4, 0)
            for digit, slot in zip(page, slots):
                group_stream[phase + 5 * group + slot] = digit
        inverse = tuple(order.index(slot) for slot in range(3))
        canonical = tuple(group_stream[index + slot] for index in range(0, len(group_stream), 3) for slot in inverse)
        panel = plant_panel(geometry, False, canonical)
        shuffled_pairs = []
        for pair in panel.pairs:
            shuffled_pair = list(pair)
            rng.shuffle(shuffled_pair)
            shuffled_pairs.append(tuple(shuffled_pair))
        shuffled_pairs = tuple(shuffled_pairs)
        shuffled = Panel(geometry, shuffled_pairs, paint(geometry, shuffled_pairs, panel.frame_digits))
        before = analyze_panel(panel, (layout,))
        after = analyze_panel(shuffled, (layout,))
        assert before == after
        expected_key = "changed_count" if changed else "constant_count"
        assert after[layout][phase][expected_key] > 0
        changed_invariant += sum(left != right for left, right in zip(panel.pairs, shuffled_pairs))
        qualified += 1
    assert changed_invariant >= 16
    return {"tiny_cases": sum(tiny.values()) + 1, "tiny_compatible": tiny["compatible"],
            "tiny_contradiction": tiny["contradiction"] + 1, "marginal_pass_hall_failure": True,
            "constant_and_changed_staged_placements": qualified, "reordered_rows_replayed": changed_invariant}


def run():
    panels, input_hashes = load_eyes()
    row_domain.cache_clear()
    reports = tuple(analyze_panel(panel, EXTENDED_LAYOUTS) for panel in panels)
    summaries = []
    row_checks = 0
    for layout in EXTENDED_LAYOUTS:
        by_panel = tuple(report[layout] for report in reports)
        counts = tuple((sum(row["constant_count"] for row in settings), sum(row["changed_count"] for row in settings))
                       for settings in by_panel)
        row_checks += sum(len(setting["row_domain_sizes"]) * len(PAGES)
                          for settings in by_panel for setting in settings)
        summaries.append({"layout": layout, "counts_by_panel": dict(zip(PANEL_LABELS, counts)),
                          "constant_policies": prod(one for one, _ in counts),
                          "one_change_policies": prod(two for _, two in counts),
                          "either_policies": prod(one + two for one, two in counts),
                          "details": by_panel})
    return {"input_sha256": input_hashes, "row_checks_with_multiplicity": row_checks,
            "unique_rows_evaluated_both_ways": row_domain.cache_info().misses,
            "global_policies_either": sum(row["either_policies"] for row in summaries),
            "max_panels_one_common_layout": max(sum(one + two > 0 for one, two in row["counts_by_panel"].values())
                                               for row in summaries),
            "layouts": summaries}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--qualification-only", action="store_true")
    parser.add_argument("--output", type=Path, default=RESULTS)
    args = parser.parse_args()
    start = perf_counter()
    qualification = qualify()
    print(json.dumps(qualification), flush=True)
    if args.qualification_only:
        return
    result = run()
    result["qualification"] = qualification
    result["script_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    write_receipt("reorder.json", result, args.output)
    print(json.dumps({key: value for key, value in result.items() if key != "layouts"}, indent=2))
    print(f"Reordering certificates completed in {perf_counter() - start:.3f}s.")


if __name__ == "__main__":
    main()
