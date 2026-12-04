"""Use edge occurrence coordinates to lower-bound releases at any cost."""

import argparse
import bisect
import json
import sys
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
from time import perf_counter, process_time

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from work.W250.screen import bigrams
from work.W308.framing import OUT, WIDTHS, dump, load_eye, timestamp
from work.W308.native import packed_positions, total_cpu
from work.W308.release import (CELL_CAP, MENUS, WindowRun, allowed_blocks, has_allowed_release, minimum,
                              replay_global_minimum, rules_for, validate_plan, verify_variant)
from work.W308.screen import rng
from work.W308.support import Capped, graph_paths


def indexed_edges(body):
    table = defaultdict(list)
    for pos, edge in enumerate(zip(body, body[1:])):
        table[edge].append(pos)
    return table


def smallest_options(length, mask, slots, edge_positions, order):
    frozen = tuple(sorted(mask))
    edges = [edge_positions[e] for e in zip(order, order[1:])]
    groups = {menu: {} for menu in MENUS}
    best = {menu: length + 1 for menu in MENUS}
    for occurrences in product(*edges):
        earliest = min(occurrences)
        latest = max(occurrences) + 2
        if latest > length:
            raise AssertionError("an edge runs past the panel")
        for pos in slots:
            left = min(earliest, pos)
            right = max(latest, pos + len(order))
            a, b = bisect.bisect_left(frozen, left), bisect.bisect_left(frozen, right)
            released = frozen[a:b]
            lo = frozen[a - 1] + 1 if a else 0
            hi = frozen[b] if b < len(frozen) else length
            assert lo <= pos and pos + len(order) <= hi
            for menu in MENUS:
                if len(released) <= best[menu] and has_allowed_release(released, menu):
                    if len(released) < best[menu]:
                        groups[menu].clear()
                        best[menu] = len(released)
                    groups[menu].setdefault((lo, hi, released), set()).add(pos)
    return {menu: tuple(WindowRun(lo, hi, released, tuple(sorted(positions)))
                        for (lo, hi, released), positions in sorted(group.items()))
            for menu, group in groups.items()}


def tiny():
    stream = rng("release-bound-tiny")
    total = Counter()
    for _ in range(24):
        body = [stream.randrange(5)]
        for _ in range(10):
            body.append(stream.choice([v for v in range(5) if v != body[-1]]))
        blocked = set(stream.sample(range(len(body)), 5))
        source = tuple(body)
        edge_positions = indexed_edges(source)
        for width in WIDTHS:
            phase = stream.randrange(width)
            slots = tuple(range(phase, len(body) - width + 1, width))
            spans = [(lo, hi, bigrams(source[lo:hi]), len(blocked.intersection(range(lo, hi))))
                     for lo in range(len(body)) for hi in range(lo + width, len(body) + 1)]
            for order in graph_paths(bigrams(source), width):
                result = smallest_options(len(body), blocked, slots, edge_positions, order)
                expected = min((n for lo, hi, table, n in spans if all(table[e] for e in zip(order, order[1:]))
                                and any(lo <= pos and pos + width <= hi for pos in slots)), default=None)
                got = result["either"][0].cost if result["either"] else None
                assert got == expected
                assert result["opening"] == result["either"] and not any(opt.cost for opt in result["atlas"])
                total["path_lower_bound_checks"] += 1
    return {"types": 24, **total}


def plans_at_bound(rules, costs, lower):
    legal = []
    for (key, a, b), alternatives in rules.items():
        for x, y in alternatives:
            x_leg, y_leg = (a, x), (b, y)
            if x_leg in costs and y_leg in costs:
                cost = costs[x_leg] + costs[y_leg]
                if cost <= lower:
                    legal.append((cost, key, x_leg, y_leg))
    for x, y in combinations(legal, 2):
        if x[0] + y[0] == lower and len({x[2][0], x[3][0], y[2][0], y[3][0]}) == 4:
            yield lower, x, y


def realize_at_bound(bodies, masks, slots, width, rules, options, lower, deadline, cache):
    costs = {leg: choices[0].cost for leg, choices in options.items()}
    for plan in plans_at_bound(rules, costs, lower):
        if process_time() > deadline:
            break
        evidence = {}
        for _, _, p, q in plan[1:]:
            for leg in (p, q):
                panel, order = leg
                for choice in options[leg]:
                    if (leg, choice) not in cache and process_time() <= deadline:
                        cache[leg, choice] = verify_variant(bodies[panel], order, choice, deadline)
                    verified = cache.get((leg, choice))
                    if verified:
                        evidence[leg] = verified
                        break
        if len(evidence) == 4:
            return validate_plan(bodies, masks, slots, width, plan, evidence)
    return None


def eye():
    bodies, _, masks, _, bounds, _ = load_eye()
    old = json.loads((OUT / "release_eye.json").read_text(encoding="utf-8"))
    result = {}
    for width in WIDTHS:
        started = process_time()
        deadline = started + 180
        slots = allowed_blocks(bounds, width)
        rules = rules_for(bodies, width)
        wanted = {leg for (_, a, b), alternatives in rules.items()
                  for first, second in alternatives for leg in ((a, first), (b, second))}
        indexed = tuple(map(indexed_edges, bodies))
        options = {menu: {} for menu in MENUS}
        for panel, order in sorted(wanted):
            groups = smallest_options(len(bodies[panel]), masks[panel], slots[panel], indexed[panel], order)
            for menu, found in groups.items():
                if found:
                    options[menu][panel, order] = found
        data = {}
        cache = {}
        for menu in MENUS:
            costs = {leg: choices[0].cost for leg, choices in options[menu].items()}
            lower = minimum(rules, costs)
            lower_cost = lower[0] if lower else None
            assert lower_cost == replay_global_minimum(rules, costs)
            in_old_range = lower_cost if lower_cost is not None and lower_cost <= CELL_CAP else None
            assert in_old_range == old[str(width)]["menus"][menu]["graph_lower_in_menu"]
            verified = None
            if lower_cost is not None:
                verified = realize_at_bound(bodies, masks, slots, width, rules, options[menu], lower_cost,
                                            deadline, cache)
            data[menu] = {"unrestricted_graph_lower": lower_cost, "attained": bool(verified),
                          "graph_never_allows_two": lower is None, "evidence": verified,
                          "graph_leg_options": sum(map(len, options[menu].values()))}
        result[width] = {"menus": data, "distinct_cross_panel_leg_orders": len(wanted),
                         "tested_options": len(cache), "capped_options": sum(x is None for x in cache.values()),
                         "cpu_seconds": process_time() - started}
        print(width, [(menu, row["unrestricted_graph_lower"], row["attained"]) for menu, row in data.items()],
              result[width]["cpu_seconds"], flush=True)
    return result


def around_slots(length, blocked, slots, width, cap):
    """Generate mutable runs by expanding the required footprint one boundary at a time."""
    frozen = tuple(sorted(blocked))
    runs = defaultdict(set)
    for pos in slots:
        before = bisect.bisect_left(frozen, pos)
        after = bisect.bisect_left(frozen, pos + width)
        extra = cap - (after - before)
        for left in range(min(before, extra) + 1):
            for right in range(min(len(frozen) - after, extra - left) + 1):
                a, b = before - left, after + right
                lo = frozen[a - 1] + 1 if a else 0
                hi = frozen[b] if b < len(frozen) else length
                runs[lo, hi, frozen[a:b]].add(pos)
    return tuple(WindowRun(lo, hi, frees, tuple(sorted(positions)))
                 for (lo, hi, frees), positions in sorted(runs.items()))


def compatible_legs(rules, costs, max_cost):
    edges = []
    for (_, a, b), alternatives in rules.items():
        for x, y in alternatives:
            p, q = (a, x), (b, y)
            if p in costs and q in costs and costs[p] + costs[q] <= max_cost:
                edges.append((p, q))
    ceilings = defaultdict(lambda: -1)
    for left, right in combinations(edges, 2):
        legs = (*left, *right)
        if len({panel for panel, _ in legs}) == 4:
            total = sum(costs[leg] for leg in legs)
            if total <= max_cost:
                for leg in legs:
                    ceilings[leg] = max(ceilings[leg], max_cost - total + costs[leg])
    return ceilings


def position_replay():
    bodies, _, masks, _, bounds, _ = load_eye()
    original = json.loads((OUT / "release_expanded.json").read_text(encoding="utf-8"))
    phase = json.loads((OUT / "phase_complete.json").read_text(encoding="utf-8"))["widths"]
    prior = {(row["panel"], *row["run"], tuple(row["order"])): dict(row["positions"])
             for width in phase.values() for row in width["position_counts"] if "positions" in row}
    result = {}
    for width in WIDTHS:
        started = total_cpu()
        deadline = started + 240
        cap = 7 if width == 4 else 32
        slots = allowed_blocks(bounds, width)
        rules = rules_for(bodies, width)
        wanted = defaultdict(set)
        for (_, a, b), alternatives in rules.items():
            for x, y in alternatives:
                wanted[a].add(x)
                wanted[b].add(y)
        ordered = defaultdict(list)
        for panel, (body, blocked, positions) in enumerate(zip(bodies, masks, slots)):
            for option in around_slots(len(body), blocked, positions, width, cap):
                table = bigrams(body[option.lo:option.hi])
                for order in wanted[panel]:
                    if all(table[e] for e in zip(order, order[1:])):
                        ordered[panel, order].append(option)
        cache = {}
        reports = {}
        for menu in MENUS:
            available = {leg: sorted((v for v in group if has_allowed_release(v.released, menu)),
                                     key=lambda v: (v.cost, v.lo, v.hi)) for leg, group in ordered.items()}
            raw_costs = {leg: group[0].cost for leg, group in available.items() if group}
            ceilings = compatible_legs(rules, raw_costs, cap)
            lower_costs, upper_costs = {}, {}
            for leg, ceiling in sorted(ceilings.items()):
                panel, order = leg
                for option in available[leg]:
                    if option.cost > ceiling or leg in upper_costs:
                        break
                    if (leg, option) not in cache:
                        lookup = (panel, option.lo, option.hi, order)
                        if lookup in prior:
                            cache[leg, option] = any(prior[lookup].get(pos, 0) for pos in option.starts)
                        else:
                            try:
                                counts, _ = packed_positions(bodies[panel][option.lo:option.hi], order,
                                                             {x - option.lo for x in option.starts}, deadline, prune=True)
                            except Capped:
                                cache[leg, option] = None
                            else:
                                cache[leg, option] = any(counts.values())
                    verified = cache[leg, option]
                    if verified is not False:
                        lower_costs.setdefault(leg, option.cost)
                    if verified:
                        upper_costs.setdefault(leg, option.cost)
            rough = minimum(rules, raw_costs)
            lower = minimum(rules, lower_costs)
            upper = minimum(rules, upper_costs)
            reported = original[str(width)]["menus"][menu]
            original_rough = reported["graph_lower_in_menu"]
            if original_rough is not None and original_rough > cap:
                original_rough = None
            assert (None if rough is None or rough[0] > cap else rough[0]) == original_rough
            if not any(x is None for x in cache.values()):
                assert (upper[0] if upper else None) == reported["min_if_exact"]
                assert lower == upper
            reports[menu] = {"graph_lower": rough[0] if rough else None,
                             "counted_lower": lower[0] if lower else None,
                             "counted_upper": upper[0] if upper else None, "needed_legs": len(ceilings)}
        if width == 4:
            for leg in original["4"]["menus"]["atlas"]["upper_witness"]:
                panel, order, pos = leg["panel"], tuple(leg["order"]), leg["pos"]
                lo, hi = leg["run"]
                trail = tuple(leg["trail"])
                assert trail[pos - lo:pos + width - lo] == order
                assert bigrams(trail) == bigrams(bodies[panel][lo:hi])
                projection = (panel, lo, hi, order)
                if projection in prior:
                    assert prior[projection][pos] > 0
                else:
                    n, _ = packed_positions(bodies[panel][lo:hi], order, {pos - lo}, deadline, prune=True)
                    assert n[pos - lo] > 0
        result[width] = {"menus": reports, "exact_counts_called": len(cache),
                         "capped": sum(x is None for x in cache.values()), "cell_cap": cap,
                         "cpu_seconds": total_cpu() - started}
        print(width, {m: (row["counted_lower"], row["counted_upper"]) for m, row in reports.items()},
              result[width]["cpu_seconds"], flush=True)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("audit", "eye", "positions"))
    stage = parser.parse_args().stage
    started, clock = timestamp(), perf_counter()
    receipt = {"audit": tiny, "eye": eye, "positions": position_replay}[stage]()
    receipt.update(start_utc=started, end_utc=timestamp(), elapsed_seconds=perf_counter() - clock)
    dump(f"release_bound_{stage}", receipt)
    print(stage, receipt["elapsed_seconds"])
