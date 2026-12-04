"""Find the smallest change to the original mask that permits two disjoint hits."""

import argparse
import itertools
import sys
from collections import defaultdict
from pathlib import Path
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))

from work.W056.replay import EYE_INTERVALS, physical_bodies
from work.W250.exact import choose_flags, event_count, paths
from work.W250.oracle import unlabelled_trails
from work.W250.replay import literal_windows, pairwise_matches
from work.W250.screen import bigrams, dump, rng, timestamp


MENUS = ("atlas", "opening", "both")
CELL_CAP = 12


def unmasked_runs(length, blocked):
    dividers = (-1, *sorted(blocked), length)
    return tuple((left + 1, right) for left, right in zip(dividers, dividers[1:])
                 if right - left > 1)


def complete_menus(positions, threshold):
    allowed = ["both"]
    if all(pos >= threshold for pos in positions):
        allowed.append("atlas")
    if all(pos < threshold for pos in positions):
        allowed.append("opening")
    return allowed


def variants(length, blocked):
    dividers = (-1, *sorted(blocked), length)
    for lower, upper in unmasked_runs(length, blocked):
        yield lower, upper, ()
    for width in range(1, min(len(blocked), CELL_CAP) + 1):
        for i in range(1, len(dividers) - width):
            yield dividers[i - 1] + 1, dividers[i + width], dividers[i:i + width]


def literal_options(bodies, masks, relevant, threshold):
    output = {menu: {} for menu in MENUS}
    for panel, body in enumerate(bodies):
        for i in range(len(body) - 2):
            order = body[i:i + 3]
            which = (panel, order)
            if which not in relevant:
                continue
            release = tuple(pos for pos in (i, i + 1, i + 2) if pos in masks[panel])
            candidate = (len(release), release, i, i + 3)
            for menu in complete_menus(release, threshold):
                if which not in output[menu] or candidate < output[menu][which]:
                    output[menu][which] = candidate
    return output


def euler_options(bodies, masks, relevant, threshold, deadline):
    output = {menu: {} for menu in MENUS}
    calls = variants_tested = 0
    for panel, (body, blocked) in enumerate(zip(bodies, masks)):
        orders = sorted(order for i, order in relevant if i == panel)
        if not orders:
            continue
        for low, high, release in variants(len(body), blocked):
            if perf_counter() > deadline:
                return output, variants_tested, calls, False
            if high - low < 3:
                continue
            eligible = complete_menus(release, threshold)
            edges = bigrams(body[low:high])
            variants_tested += 1
            candidate = (len(release), release, low, high)
            for order in orders:
                a, b, c = order
                if not edges[a, b] or not edges[b, c]:
                    continue
                which = (panel, order)
                improving = [menu for menu in eligible if which not in output[menu] or
                             candidate < output[menu][which]]
                if improving:
                    calls += 1
                    if event_count(edges, order, body[low], body[high - 1]):
                        for menu in improving:
                            output[menu][which] = candidate
    return output, variants_tested, calls, True


def minimum_pairing(options, witness_rules):
    # At most one key from any given panel pair is used in a disjoint pairing.
    pair_min = {}
    for key, possibilities in witness_rules.items():
        panel_edge = key[1:]
        for left, right in possibilities:
            if left in options and right in options:
                first, second = options[left], options[right]
                candidate = (first[0] + second[0], key, left, right)
                if panel_edge not in pair_min or candidate < pair_min[panel_edge]:
                    pair_min[panel_edge] = candidate
    feasible = [(a[0] + b[0], a, b)
                for (first, a), (second, b) in itertools.combinations(sorted(pair_min.items()), 2)
                if not set(first) & set(second)]
    return min(feasible, default=None)


def forced_trail(run, order):
    """Construct an independent literal witness by Euler-walking a contracted path."""
    a, b, c = order
    original_edges = list(zip(run, run[1:]))
    incoming = [i for i, edge in enumerate(original_edges) if edge == (a, b)]
    outgoing = [j for j, edge in enumerate(original_edges) if edge == (b, c)]
    for i, j in itertools.product(incoming, outgoing):
        successors = defaultdict(list)
        for k, (u, v) in enumerate(original_edges):
            if k not in (i, j):
                successors[u].append((v, (v,)))
        successors[a].append((c, (b, c)))
        cursor = [(run[0], ())]
        committed = []
        while cursor:
            vertex, suffix = cursor[-1]
            if successors[vertex]:
                cursor.append(successors[vertex].pop())
            else:
                committed.append(suffix)
                cursor.pop()
        rebuilt = (run[0], *itertools.chain.from_iterable(reversed(committed)))
        if len(rebuilt) == len(run) and rebuilt[-1] == run[-1] and bigrams(rebuilt) == bigrams(run):
            assert order in set(zip(rebuilt, rebuilt[1:], rebuilt[2:]))
            return rebuilt
    raise AssertionError(f"Exact feasible order failed literal replay: {order}")


def replay_minimum(best, options, bodies, masks, rearrange):
    if best is None:
        return None
    total, *pairings = best
    changed = list(bodies)
    released = [set() for _ in bodies]
    witness_rows = []
    for _, key, left, right in pairings:
        legs = []
        for panel, order in (left, right):
            cost, release, low, high = options[panel, order]
            origin = bodies[panel][low:high]
            trail = forced_trail(origin, order) if rearrange else origin
            changed[panel] = bodies[panel][:low] + trail + bodies[panel][high:]
            released[panel].update(release)
            assert cost == len(release)
            assert bigrams(changed[panel]) == bigrams(bodies[panel])
            assert all(changed[panel][i] == bodies[panel][i] for i in masks[panel] - released[panel])
            leg = {"panel": panel, "order": order, "releases": release, "run": [low, high],
                   "replayed_starts": [low + i for i in range(len(trail) - 2) if trail[i:i + 3] == order]}
            if rearrange:
                leg["original"] = origin
                leg["trail"] = trail
            legs.append(leg)
        witness_rows.append({"key": key, "legs": legs})
    assert sum(map(len, released)) == total
    starts = [tuple(i for i in range(len(body) - 2)
                    if (masks[j] - released[j]).isdisjoint((i, i + 1, i + 2)))
              for j, body in enumerate(changed)]
    found = pairwise_matches(literal_windows(tuple(changed), starts))
    assert all(row["key"] in found for row in witness_rows)
    return {"cell_cost": total, "witnesses": witness_rows}


def solve(bodies, masks, threshold, time_cap):
    started = perf_counter()
    full_orders = tuple((paths(bigrams(body)),) for body in bodies)
    relevant, witnesses = choose_flags(full_orders)
    literal = literal_options(bodies, masks, relevant, threshold)
    euler, variants_tested, calls, complete = euler_options(
        bodies, masks, relevant, threshold, started + time_cap
    )
    results = {}
    for menu in MENUS:
        literal_min = replay_minimum(minimum_pairing(literal[menu], witnesses), literal[menu],
                                     bodies, masks, rearrange=False)
        euler_min = replay_minimum(minimum_pairing(euler[menu], witnesses), euler[menu],
                                   bodies, masks, rearrange=True)
        if literal_min and euler_min:
            assert euler_min["cell_cost"] <= literal_min["cell_cost"]
        results[menu] = {"literal": literal_min, "euler": euler_min,
                         "euler_optimal": bool(complete and euler_min and
                                               euler_min["cell_cost"] <= CELL_CAP)}
    return {
        "complete": complete, "cell_cap_per_panel": CELL_CAP, "full_body_orders": len(relevant),
        "full_body_candidate_keys": len(witnesses), "variants_tested": variants_tested,
        "event_count_calls": calls, "menus": results,
    }


def brute_tiny(bodies, masks, menu, threshold):
    per_panel = []
    for body, blocked in zip(bodies, masks):
        allowed = [i for i in blocked if menu in complete_menus((i,), threshold)]
        scores = {}
        for width in range(len(allowed) + 1):
            for release in itertools.combinations(allowed, width):
                still = blocked - set(release)
                free_triples = set()
                for low, high in unmasked_runs(len(body), still):
                    for trail in unlabelled_trails(body[low:high]):
                        free_triples.update(order for order in zip(trail, trail[1:], trail[2:])
                                            if len(set(order)) == 3)
                for order in free_triples:
                    scores.setdefault(order, width)
        per_panel.append(scores)
    pair_options = {}
    for left, right in itertools.combinations(range(len(bodies)), 2):
        totals = [m + n for (a, m), (b, n) in itertools.product(per_panel[left].items(),
                                                               per_panel[right].items())
                  if a != b and set(a) == set(b)]
        if totals:
            pair_options[left, right] = min(totals)
    return min((a + b for (first, a), (second, b) in itertools.combinations(pair_options.items(), 2)
                if len(set(first + second)) == 4), default=None)


def audit():
    cases, found = [], set()
    for case in range(24):
        stream = rng("release-tiny", case)
        if case < 12:
            panels = [
                (6, 7, 0, 1, 2, 8, 9), (10, 11, 2, 1, 0, 12, 13),
                (14, 15, 3, 4, 5, 16, 17), (18, 19, 5, 4, 3, 20, 21),
            ]
            blocked = [{0, 1} for _ in panels]
            if case % 3 == 1:
                blocked[0] = {0, 3}
                blocked[2] = {0, 4}
            if case % 3 == 2:
                panels[3] = (18, 19, 3, 4, 5, 20, 21)
            order = stream.sample(range(4), 4)
            bodies = tuple(panels[i] for i in order)
            masks = tuple(blocked[i] for i in order)
        else:
            panels = [[stream.randrange(5)] for _ in range(4)]
            for panel in panels:
                for _ in range(6):
                    panel.append(stream.choice([v for v in range(5) if v != panel[-1]]))
            bodies = tuple(tuple(body) for body in panels)
            masks = tuple(set(stream.sample(range(7), 2)) for _ in bodies)
        calculated = solve(bodies, masks, threshold=4, time_cap=10)
        assert calculated["complete"]
        row = {}
        for menu in MENUS:
            answer = brute_tiny(bodies, masks, menu, threshold=4)
            prediction = calculated["menus"][menu]["euler"]
            got = prediction["cell_cost"] if prediction else None
            assert answer == got, (case, menu, answer, got)
            found.add(got)
            row[menu] = got
        cases.append(row)
    assert None in found and 0 in found and any(cost is not None and cost > 0 for cost in found)
    return {"sets_of_minima": cases}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("audit", "eye"))
    args = parser.parse_args()
    started = timestamp()
    clock = perf_counter()
    if args.stage == "audit":
        result, name = audit(), "mask_cost_audit.json"
    else:
        bodies = physical_bodies()
        masks = tuple({i for low, high in group for i in range(low, high)}
                      for group in EYE_INTERVALS)
        result, name = solve(bodies, masks, threshold=24, time_cap=300), "mask_cost_eye.json"
    result.update(started_utc=started, finished_utc=timestamp(), elapsed_seconds=perf_counter() - clock)
    dump(name, result)
    print(name, {k: (v["literal"]["cell_cost"] if v["literal"] else None,
                    v["euler"]["cell_cost"] if v["euler"] else None, v["euler_optimal"])
                 for k, v in result.get("menus", {}).items()}, result["elapsed_seconds"])


if __name__ == "__main__":
    main()
