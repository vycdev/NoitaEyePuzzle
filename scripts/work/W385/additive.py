"""Exact shared additive-clock consistency and a bounded cell-error check."""

import argparse
from collections import Counter, defaultdict
from random import Random
from time import perf_counter

import alternatives as alt
import screen

SEED = 38522535
MOD = 83
LETTERS = tuple(sorted(set(alt.H + alt.C)))


def derive_edges(bodies, site):
    (p, h), (q, c) = site
    return [(t, alt.H[t - h], alt.C[t - c], (bodies[p][t] - bodies[q][t]) % MOD)
            for t in alt.overlapping(site)]


def fit_disjoint(components, modulus):
    groups = sorted(components, key=len, reverse=True)

    def place(index, occupied):
        if index == len(groups):
            return True
        group = groups[index]
        for offset in range(modulus):
            shifted = {(value + offset) % modulus for value in group}
            if shifted.isdisjoint(occupied) and place(index + 1, shifted | occupied):
                return True
        return False

    return not groups or place(1, set(groups[0]))


def contradiction(edges, letters=LETTERS, modulus=MOD):
    graph = {letter: [] for letter in letters}
    for time, a, b, delta in edges:
        if a == b:
            if delta:
                return "cycle", (time,)
            continue
        graph[a].append((b, -delta, time))
        graph[b].append((a, delta, time))

    potential, paths = {}, {}
    components = []
    for root in graph:
        if root in potential:
            continue
        potential[root], paths[root] = 0, frozenset()
        pending = [root]
        assigned = {0: root}
        for vertex in pending:
            for neighbor, change, time in graph[vertex]:
                rank = (potential[vertex] + change) % modulus
                if neighbor in potential:
                    if potential[neighbor] != rank:
                        cycle = paths[vertex] ^ paths[neighbor] ^ {time}
                        return "cycle", tuple(sorted(cycle))
                else:
                    path = paths[vertex] | {time}
                    if rank in assigned:
                        conflict = path ^ paths[assigned[rank]]
                        return "name_collision", tuple(sorted(conflict))
                    potential[neighbor], paths[neighbor] = rank, path
                    assigned[rank] = neighbor
                    pending.append(neighbor)
        components.append(tuple(assigned))

    if not fit_disjoint(components, modulus):
        return "component_packing", tuple(time for time, a, b, _ in edges if a != b)
    return None, ()


def with_repairs(edges, required, remaining):
    relevant = {time for time, *_ in edges}
    memo = set()

    def visit(removed, count):
        if removed in memo:
            return None
        memo.add(removed)
        conflict, witness = contradiction([edge for edge in edges if edge[0] not in removed])
        if conflict is None:
            return removed
        if count:
            assert witness and set(witness) <= relevant - removed
            for time in witness:
                corrected = visit(removed | {time}, count - 1)
                if corrected is not None:
                    return corrected
        return None

    return visit(frozenset(required), remaining)


def grade(bodies, site):
    edges = derive_edges(bodies, site)
    required = [time for time, a, b, difference in edges if (a == b) != (difference == 0)]
    if required:
        failure, witness = "clock_conflict", (required[0],)
    else:
        failure, witness = contradiction(edges)
    if failure is None:
        return [0, None, [], 0, []]
    for total in range(len(required), 3):
        if not total:
            continue
        repaired = with_repairs(edges, required, total - len(required))
        if repaired is not None:
            return [len(required), failure, witness, total, sorted(repaired)]
    return [len(required), failure, witness, None, []]


def all_eye(bodies, menu):
    groups = defaultdict(Counter)
    rows = []
    for site, _, group in menu:
        observation = grade(bodies, site)
        rows.append(observation)
        groups[group]["min_" + (str(observation[3]) if observation[3] is not None else "gt2")] += 1
        groups[group][observation[1] or "compatible"] += 1
    return {"counts": groups, "rows": rows}


def available(rng, forbidden):
    return rng.choice([glyph for glyph in range(MOD) if glyph not in forbidden])


def carrier(site, seed):
    rng = Random(seed)
    chart = dict(zip(LETTERS, rng.sample(range(MOD), len(LETTERS))))
    bodies = {panel: [] for panel in alt.ORDER}
    observations = {(panel, start + pos): letter for (panel, start), source in zip(site, screen.SOURCE)
                    for pos, letter in enumerate(source)}
    offsets = []
    for time, nodes in enumerate(alt.trie_schedule()):
        assignments = []
        blocked = defaultdict(set)
        forbidden_offsets = set()
        for members, parent in nodes:
            forced = {observations[panel, time] for panel in members if (panel, time) in observations}
            assert len(forced) <= 1
            a = next(iter(forced), None)
            previous = bodies[members[0]][-1] if time else None
            if a is not None and time:
                forbidden_offsets.add((previous - chart[a]) % MOD)
            assignments.append((a, members, parent, previous))
        offset = available(rng, forbidden_offsets)
        if not time and assignments[0][0] is not None:
            offset = (66 - chart[assignments[0][0]]) % MOD
        offsets.append(offset)
        for a, members, parent, previous in sorted(assignments, key=lambda group: group[0] is None):
            unavailable = blocked[parent] | {previous}
            if not time:
                value = 66
            else:
                value = available(rng, unavailable) if a is None else (chart[a] + offset) % MOD
            assert value not in unavailable
            for panel in members:
                bodies[panel].append(value)
            blocked[parent].add(value)
    assert all((chart[a] + offsets[t]) % MOD == bodies[p][t] for (p, t), a in observations.items())
    screen.validate_bodies(bodies)
    return bodies, chart, offsets


def after_fork(site, fork):
    (_, h), (_, c) = site
    same = []
    distinct = defaultdict(list)
    for t in alt.overlapping(site):
        if t <= fork:
            continue
        a, b = alt.H[t - h], alt.C[t - c]
        if a == b:
            same.append(t)
        else:
            distinct[a, b].append(t)
    return same, [indices for indices in distinct.values() if len(indices) >= 2]


def alter(bodies, site, times, seed):
    rng = Random(seed)
    (p, _), (q, _) = site
    revised = {panel: body.copy() for panel, body in bodies.items()}
    for t in times:
        body = revised[q]
        body[t] = available(rng, {body[t - 1], body[t], body[t + 1], revised[p][t]})
    return revised


def controls(menu):
    rng = Random(SEED)
    feasible = defaultdict(list)
    equal_sites, repeat_sites = [], []
    for site, fork, group in menu:
        before, same_at_fork = alt.geometry(site, fork)
        if before or same_at_fork:
            continue
        feasible[group].append(site)
        equal, repeated = after_fork(site, fork)
        if len(equal) >= 2:
            equal_sites.append((site, equal[:2]))
        if repeated:
            repeat_sites.append((site, repeated[0][1:2]))

    rows = []

    def run(site, group, variants):
        seeds = [rng.getrandbits(64), rng.getrandbits(64)]
        planted, _, _ = carrier(site, seeds[0])
        trials = []
        for kind, times, minimum in variants:
            revised = alter(planted, site, times, seeds[1])
            result = grade(revised, site)
            assert result[3] == minimum
            if kind == "cycle_edit":
                assert result[0] == 0
                changed = next(edge for edge in derive_edges(revised, site) if edge[0] == times[0])
                assert any((a, b) == changed[1:3] and delta != changed[3]
                           for _, a, b, delta in derive_edges(revised, site))
            trials.append({"kind": kind, "edits": times, "grade": result})
        rows.append({"site": site, "group": group, "seeds": seeds, "trials": trials})

    for group in alt.MENU_GROUPS:
        choices = feasible[group]
        picked = rng.sample(choices, min(8, len(choices)))
        picked.extend(rng.choices(choices, k=8 - len(picked)))
        for site in picked:
            run(site, group, [("positive", [], 0)])
    for site, times in rng.sample(equal_sites, 8):
        run(site, "aligned_agreement_edits", [("one_edit", times[:1], 1), ("two_edits", times, 2)])
    for site, times in rng.sample(repeat_sites, 8):
        run(site, "cycle_edit", [("cycle_edit", times, 1)])
    return {"seed": SEED, "feasible_sites": {g: len(v) for g, v in feasible.items()}, "tickets": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eyes"))
    stage = parser.parse_args().stage
    start = perf_counter()
    menu = alt.all_sites()
    if stage == "controls":
        report = controls(menu)
    else:
        hashes = {}
        screen.validate_documents(hashes)
        bodies = screen.framing.eye_bodies(hashes)
        screen.validate_bodies(bodies)
        report = all_eye(bodies, menu)
        report["inputs"] = hashes
    report["seconds"] = perf_counter() - start
    screen.write(f"additive_{stage}.json", report, compact=stage == "eyes")
    print(stage, report["seconds"])


if __name__ == "__main__":
    main()
