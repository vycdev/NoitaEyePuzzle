"""Find the minimum mask release needed for two longer, disjoint matches."""

import argparse
import sys
from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations
from pathlib import Path
from time import perf_counter, process_time

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from work.W250.oracle import unlabelled_trails
from work.W250.screen import bigrams
from work.W308.framing import WIDTHS, direct_witnesses, dump, load_eye, matching, timestamp
from work.W308.phase import graph_walk
from work.W308.screen import edge_signature, rng
from work.W308.support import Capped, completion_count, emit, graph_paths, pair_support


MENUS = ("atlas", "opening", "either")
CELL_CAP = 6


@dataclass(frozen=True)
class WindowRun:
    lo: int
    hi: int
    released: tuple
    starts: tuple

    @property
    def cost(self):
        return len(self.released)


def has_allowed_release(released, menu):
    return menu == "either" or all((p < 24) == (menu == "opening") for p in released)


def variants(length, blocked, slots, width, cap):
    dividers = (-1, *sorted(blocked), length)
    for left in range(len(dividers) - 1):
        lo = dividers[left] + 1
        for right in range(left + 1, min(len(dividers), left + cap + 2)):
            hi = dividers[right]
            starts = tuple(pos for pos in slots if lo <= pos and pos + width <= hi)
            if starts:
                yield WindowRun(lo, hi, dividers[left + 1:right], starts)


def allowed_blocks(bounds, width):
    return tuple(tuple(i for a, b in spans for i in range(a, b - width + 1, width) if i >= 0)
                 for spans in bounds)


def rules_for(bodies, width):
    keys = defaultdict(lambda: defaultdict(set))
    for panel, body in enumerate(bodies):
        for path in graph_paths(bigrams(body), width):
            keys[tuple(sorted(path))][panel].add(path)
    return pair_support(keys)


def minimum(rules, options):
    """Reduce per edge, then solve the disjoint two-edge problem exactly."""
    best_edge = {}
    for (key, a, b), alternatives in rules.items():
        for x, y in alternatives:
            left, right = (a, x), (b, y)
            if left in options and right in options:
                choice = (options[left] + options[right], key, left, right)
                if (a, b) not in best_edge or choice < best_edge[a, b]:
                    best_edge[a, b] = choice
    return min(((x[0] + y[0], x, y) for (a, x), (b, y) in combinations(sorted(best_edge.items()), 2)
                if set(a).isdisjoint(b)), default=None)


def replay_global_minimum(rules, options):
    records = []
    for (key, a, b), alternatives in rules.items():
        for x, y in alternatives:
            left, right = (a, x), (b, y)
            if left in options and right in options:
                records.append((options[left] + options[right], (a, b)))
    return min((a + b for (a, first), (b, second) in combinations(records, 2)
                if len({*first, *second}) == 4), default=None)


def certify_pos(sequence, order, offset, deadline):
    """Find a witness by exact prefix search and an independent suffix re-emission."""
    reverse = 2 * offset > len(sequence) - len(order)
    if reverse:
        sequence, order = sequence[::-1], order[::-1]
        offset = len(sequence) - len(order) - offset
    table = bigrams(sequence)
    table.subtract(bigrams(order))
    assert min(table.values()) >= 0
    edges = tuple(sorted(+table))
    outgoing, incoming, neighbors = defaultdict(list), defaultdict(list), defaultdict(list)
    for i, (a, b) in enumerate(edges):
        outgoing[a].append((b, i))
        incoming[b].append(a)
        neighbors[a].append((b, i))
        neighbors[b].append((a, i))
    target = order[0]
    distance, agenda = {target: 0}, deque([target])
    while agenda:
        node = agenda.popleft()
        for prev in incoming[node]:
            if prev not in distance:
                distance[prev] = distance[node] + 1
                agenda.append(prev)
    steps = 0

    @lru_cache(maxsize=32_768)
    def walk(v, left, stock):
        nonlocal steps
        steps += 1
        if steps % 256 == 0 and (steps > 200_000 or process_time() > deadline):
            raise Capped("protected-release prefix cap")
        if distance.get(v, left + 1) > left:
            return None
        if left == 0:
            residual = Counter(dict(zip(edges, stock)))
            if not completion_count(residual, order[-1], sequence[-1]):
                return None
            return (*order, *emit(residual, order[-1], sequence[-1])[1:])
        if len(outgoing[v]) > 1:
            unused = {i for i, n in enumerate(stock) if n}
            agenda = [v]
            macro = True
            while agenda:
                a = agenda.pop()
                if macro and a in (order[0], order[-1]):
                    macro = False
                    agenda.append(order[-1] if a == order[0] else order[0])
                for b, i in neighbors[a]:
                    if i in unused:
                        unused.remove(i)
                        agenda.append(b)
            if unused or macro:
                return None
        for other, i in sorted(outgoing[v], key=lambda item: distance.get(item[0], left + 1)):
            if stock[i]:
                suffix = walk(other, left - 1, stock[:i] + (stock[i] - 1,) + stock[i + 1:])
                if suffix is not None:
                    return (v, *suffix)
        return None

    try:
        witness = walk(sequence[0], offset, tuple(table[e] for e in edges))
    finally:
        walk.cache_clear()
    if witness is None:
        return None
    assert witness[offset:offset + len(order)] == order
    assert (witness[0], witness[-1]) == (sequence[0], sequence[-1])
    assert edge_signature(witness) == edge_signature(sequence)
    return witness[::-1] if reverse else witness


def verify_variant(body, order, option, deadline):
    run = body[option.lo:option.hi]
    unconstrained = graph_walk(run, order)
    if unconstrained is None:
        return False
    width = len(order)
    known = [pos for pos in option.starts if unconstrained[pos - option.lo:pos - option.lo + width] == order]
    if known:
        return option, known[0], unconstrained
    capped = False
    positions = sorted(option.starts, key=lambda x: min(x - option.lo, option.hi - x - width))
    for pos in positions:
        if process_time() > deadline:
            return None
        try:
            trial = certify_pos(run, order, pos - option.lo, deadline)
        except Capped:
            capped = True
            continue
        if trial is not None:
            return option, pos, trial
    return None if capped else False


def collect(bodies, masks, slots, rules, width, cell_cap):
    relevant = defaultdict(set)
    for (_, a, b), alternatives in rules.items():
        for x, y in alternatives:
            relevant[a].add(x)
            relevant[b].add(y)
    candidate = defaultdict(list)
    literal = defaultdict(list)
    explored = 0
    for panel, (body, blocked, selected) in enumerate(zip(bodies, masks, slots)):
        for pos in selected:
            order = body[pos:pos + width]
            if order in relevant[panel]:
                released = tuple(sorted(blocked.intersection(range(pos, pos + width))))
                kept = blocked - set(released)
                lo = max((i for i in kept if i < pos), default=-1) + 1
                hi = min((i for i in kept if i >= pos + width), default=len(body))
                option = WindowRun(lo, hi, released, (pos,))
                literal[panel, order].append((option, pos, body[lo:hi]))
        for window in variants(len(body), blocked, selected, width, cell_cap):
            table = bigrams(body[window.lo:window.hi])
            explored += 1
            for order in relevant[panel]:
                if all(table[e] for e in zip(order, order[1:])):
                    candidate[panel, order].append(window)
    return candidate, literal, explored


def validate_plan(bodies, masks, slots, width, plan, options):
    if plan is None:
        return None
    changed = list(bodies)
    released = [set() for _ in bodies]
    records = []
    for _, key, first, second in plan[1:]:
        for panel, order in (first, second):
            option, pos, trial = options[panel, order]
            assert order == trial[pos - option.lo:pos - option.lo + width]
            original = bodies[panel][option.lo:option.hi]
            assert edge_signature(original) == edge_signature(trial)
            assert (trial[0], trial[-1]) == (original[0], original[-1])
            changed[panel] = bodies[panel][:option.lo] + trial + bodies[panel][option.hi:]
            released[panel].update(option.released)
            records.append({"panel": panel, "key": key, "order": order, "pos": pos,
                            "released": option.released, "run": [option.lo, option.hi], "trail": trial})
    assert sum(map(len, released)) == plan[0]
    new_starts = []
    for panel, (old, new, blocked, frees, selected) in enumerate(zip(bodies, changed, masks, released, slots)):
        assert frees <= blocked
        kept = blocked - frees
        assert all(old[i] == new[i] for i in kept)
        assert edge_signature(old) == edge_signature(new)
        new_starts.append(tuple(pos for pos in selected if kept.isdisjoint(range(pos, pos + width))))
    replay, _ = direct_witnesses(changed, new_starts, width)
    graph = tuple(sorted({(a, b) for _, a, b in replay}))
    assert matching(graph) >= 2
    return records


def solve_menu(bodies, masks, slots, candidates, literal, rules, width, menu, tested, deadline, cell_cap):
    certified = {}
    for leg, choices in literal.items():
        keep = [choice for choice in choices if has_allowed_release(choice[0].released, menu)]
        if keep:
            certified[leg] = min(keep, key=lambda row: (row[0].cost, row[1]))
    literal_plan = minimum(rules, {leg: row[0].cost for leg, row in certified.items()})
    assert (literal_plan[0] if literal_plan else None) == replay_global_minimum(
        rules, {leg: row[0].cost for leg, row in certified.items()})
    literal_evidence = validate_plan(bodies, masks, slots, width, literal_plan, certified)
    for (leg, variant), result in tested.items():
        if result and has_allowed_release(variant.released, menu):
            if leg not in certified or variant.cost < certified[leg][0].cost:
                certified[leg] = result
    choices = {leg: sorted((v for v in group if has_allowed_release(v.released, menu)),
                           key=lambda v: (v.cost, v.lo, v.hi)) for leg, group in candidates.items()}
    graph_plan = minimum(rules, {leg: group[0].cost for leg, group in choices.items() if group})
    evaluations = 0
    while True:
        current = minimum(rules, {leg: record[0].cost for leg, record in certified.items()})
        lower_options = {leg: group[0].cost for leg, group in choices.items() if group}
        for leg, group in choices.items():
            good = next((v for v in group if tested.get((leg, v)) is not False), None)
            if good is not None:
                lower_options[leg] = good.cost
            else:
                lower_options.pop(leg, None)
        lower = minimum(rules, lower_options)
        if lower is None or lower[0] > cell_cap or (current and lower[0] == current[0]) or process_time() > deadline:
            break
        searchable = {}
        for leg, group in choices.items():
            next_candidate = next((v for v in group if (leg, v) not in tested), None)
            costs = []
            if leg in certified:
                costs.append(certified[leg][0].cost)
            if next_candidate is not None:
                costs.append(next_candidate.cost)
            if costs:
                searchable[leg] = min(costs)
        target = minimum(rules, searchable)
        if target is None or target[0] > cell_cap or (current and target[0] >= current[0]):
            break
        updated = False
        for _, _, first, second in target[1:]:
            for leg in (first, second):
                if leg in certified and certified[leg][0].cost == searchable[leg]:
                    continue
                candidate = next(v for v in choices[leg] if (leg, v) not in tested)
                panel, order = leg
                result = verify_variant(bodies[panel], order, candidate, deadline)
                tested[leg, candidate] = result
                evaluations += 1
                updated = True
                if result and (leg not in certified or result[0].cost < certified[leg][0].cost):
                    certified[leg] = result
        assert updated
    exact = current is not None and lower is not None and lower[0] == current[0]
    evidence = validate_plan(bodies, masks, slots, width, current, certified)
    below_cap = lower is not None and lower[0] <= cell_cap
    if current and current[0] <= cell_cap:
        assert below_cap and lower[0] <= current[0]
    return {"literal_minimum": literal_plan[0] if literal_plan else None, "literal_witness": literal_evidence,
            "graph_lower_in_menu": graph_plan[0] if graph_plan and graph_plan[0] <= cell_cap else None,
            "lower_in_menu": lower[0] if below_cap else None,
            "upper": current[0] if current else None, "upper_witness": evidence,
            "resolved_through_cap": exact or not below_cap,
            "min_if_exact": current[0] if exact else None,
            "new_variant_evaluations": evaluations}


def eye(expanded=False):
    bodies, _, masks, _, bounds, _ = load_eye()
    output = {}
    for width in WIDTHS:
        clock = process_time()
        cell_cap = (16 if width == 4 else 32) if expanded else CELL_CAP
        slots, rules = allowed_blocks(bounds, width), rules_for(bodies, width)
        candidates, literal, explored = collect(bodies, masks, slots, rules, width, cell_cap)
        tested = {}
        by_menu = {menu: solve_menu(bodies, masks, slots, candidates, literal, rules, width, menu,
                                   tested, clock + 480, cell_cap) for menu in MENUS}
        output[width] = {"menus": by_menu, "run_variants": explored,
                         "graph_candidates": sum(map(len, candidates.values())),
                         "candidate_leg_types": len(candidates), "caps": sum(x is None for x in tested.values()),
                         "cpu_seconds": process_time() - clock, "cell_cap": cell_cap}
        print(width, {menu: [r["literal_minimum"], r["lower_in_menu"], r["upper"], r["min_if_exact"]]
                      for menu, r in by_menu.items()}, output[width]["cpu_seconds"], flush=True)
    return output


def tiny():
    stream = rng("release-tiny")
    total = Counter()
    for _ in range(32):
        body = [stream.randrange(5)]
        for _ in range(9):
            body.append(stream.choice([v for v in range(5) if v != body[-1]]))
        body = tuple(body)
        mask = set(stream.sample(range(len(body)), 4))
        for width in WIDTHS:
            slots = tuple(range(stream.randrange(2), len(body) - width + 1, width))
            oracle, reduced = {}, {}

            def record(lo, hi, cost, destination):
                for trail in unlabelled_trails(body[lo:hi]):
                    for start in slots:
                        if lo <= start and start + width <= hi:
                            order = trail[start - lo:start - lo + width]
                            if len(set(order)) == width:
                                key = (start, order)
                                destination[key] = min(destination.get(key, cost), cost)

            for count in range(4):
                for release in combinations(sorted(mask), count):
                    dividers = (-1, *sorted(mask - set(release)), len(body))
                    for a, b in zip(dividers, dividers[1:]):
                        if b - a - 1 >= width:
                            record(a + 1, b, count, oracle)
            for variant in variants(len(body), mask, slots, width, 3):
                record(variant.lo, variant.hi, variant.cost, reduced)
                run = body[variant.lo:variant.hi]
                trails = tuple(unlabelled_trails(run))
                for order in graph_paths(bigrams(run), width):
                    for start in variant.starts:
                        pos = start - variant.lo
                        actual = certify_pos(run, order, pos, float("inf"))
                        assert bool(actual) == any(trail[pos:pos + width] == order for trail in trails)
                        total["fixed_position_checks"] += 1
            assert oracle == reduced
            total["resolved_positions"] += len(oracle)
    return {"types": 32, **total}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("audit", "eye", "expanded"))
    stage = parser.parse_args().stage
    started, clock = timestamp(), perf_counter()
    receipt = {"audit": tiny, "eye": eye, "expanded": lambda: eye(expanded=True)}[stage]()
    receipt.update(start_utc=started, end_utc=timestamp(), elapsed_seconds=perf_counter() - clock)
    dump(f"release_{stage}", receipt)
    print(stage, receipt["elapsed_seconds"])
