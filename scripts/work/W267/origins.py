"""W267 follow-up C: exact free-origin constraints and matched carriers."""

import json
import random
import time
from collections import Counter, defaultdict
from itertools import combinations, groupby, permutations, product

from replay import ATLAS, NAMES, OUT, PERIODS, digest, eye_records, physical_bodies, sha, utc
from screen import deranged_slots


def project(rows, period):
    return [(u, t % period, x, v, s % period, y) for u, t, x, v, s, y in rows]


def apply_origins(records, period, origins):
    return [((t + origins[u]) % period, x, (s + origins[v]) % period, y)
            for u, t, x, v, s, y in records]


def chart_conflict(facts):
    parent = {}

    def find(vertex):
        parent.setdefault(vertex, vertex)
        while parent[vertex] != vertex:
            parent[vertex] = parent[parent[vertex]]
            vertex = parent[vertex]
        return vertex

    for p, x, q, y in facts:
        parent[find((p, x))] = find((q, y))
    layers = {}
    for p, x in parent:
        layer = find((p, x)), p
        if layer in layers and layers[layer] != x:
            return True
        layers[layer] = x
    return False


def group_score(facts):
    groups = defaultdict(Counter)
    equal = 0
    identity_wrong = 0
    for p, x, q, y in facts:
        groups[p, q, x][y] += 1
        equal += p == q
        identity_wrong += p == q and x != y
    repeats = len(facts) - len(groups)
    drops = 0
    for (p, q, x), destinations in groups.items():
        retained = destinations[x] if p == q else max(destinations.values())
        drops += sum(destinations.values()) - retained
    level = 0
    if not identity_wrong:
        level = 1
        if not drops:
            level = 2
            correspondences = {}
            for p, x, q, y in facts:
                for a, b, u, v in ((p, q, x, y), (q, p, y, x)):
                    key = a, b, u
                    if correspondences.get(key, v) != v:
                        return level, equal, repeats, drops
                    correspondences[key] = v
            level = 3 + (not chart_conflict(facts))
    return level, equal, repeats, drops


def clauses(projected):
    result = []
    for i, j in combinations(range(len(projected)), 2):
        _, _, x, _, _, y = projected[i]
        _, _, a, _, _, b = projected[j]
        if x == a and y != b:
            result.append((i, j, False, 2))
        if x != a and y == b:
            result.append((i, j, False, 3))
        if (x == b) != (y == a):
            result.append((i, j, True, 3))
    return result


def graph_components(edges):
    adj = defaultdict(list)
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    seen = set()
    for start in adj:
        if start in seen:
            continue
        seen.add(start)
        queue = [start]
        for node in queue:
            for other in adj[node]:
                if other not in seen:
                    seen.add(other)
                    queue.append(other)
        yield queue


def clause_score(facts, tests):
    cap = 4
    phases = [(p, q) for p, _, q, _ in facts]
    for i, j, reverse, condition in tests:
        if condition - 1 >= cap:
            continue
        other = phases[j][::-1] if reverse else phases[j]
        if phases[i] == other:
            cap = condition - 1
    equal = sum(p == q for p, q in phases)
    if any(p == q and x != y for p, x, q, y in facts):
        cap = 0
    keys, kept = 0, 0
    for (p, x, q), readings in groupby(sorted(facts), key=lambda row: row[:3]):
        destinations = Counter(row[-1] for row in readings)
        kept += destinations[x] if p == q else max(destinations.values())
        keys += 1
    if cap == 4:
        for component in graph_components((((p, x), (q, y)) for p, x, q, y in facts)):
            if len({phase for phase, _ in component}) < len(component):
                cap = 3
                break
    return cap, equal, len(facts) - keys, len(facts) - kept


def origins_menu(bodies, period):
    anchor, *others = bodies
    origins = {anchor: 0}
    for values in product(range(period), repeat=len(others)):
        origins.update(zip(others, values))
        yield origins


def summarize_rows(records, bodies, period):
    tick = time.monotonic()
    levels = Counter()
    minima = Counter()
    evidence = Counter()
    score_rows = []
    first_legal = None
    project_rows = project(records, period)
    tests = clauses(project_rows)
    for i, origins in enumerate(origins_menu(bodies, period)):
        facts = apply_origins(project_rows, period, origins)
        score = group_score(facts)
        score_rows.append(score)
        level, equal, repeats, drops = score
        levels[level] += 1
        minima[drops] += 1
        if equal >= 8 and repeats >= 8 and level > 0:
            evidence[level] += 1
        if level == 4 and first_legal is None:
            first_legal = dict(origins)
        if i % 1024 == 0 and time.monotonic() - tick > 180:
            raise TimeoutError("Eye grouped route exceeded 180 seconds")
    group_seconds = time.monotonic() - tick
    tick = time.monotonic()
    witness_count = 0
    for i, origins in enumerate(origins_menu(bodies, period)):
        facts = apply_origins(project_rows, period, origins)
        assert clause_score(facts, tests) == score_rows[i]
        witness_count += 1
        if i % 1024 == 0 and time.monotonic() - tick > 180:
            raise TimeoutError("Eye clause route exceeded 180 seconds")
    assert witness_count == period ** (len(bodies) - 1) and sum(levels.values()) == witness_count
    names = ("identity", "forward", "reversible", "closure")
    return {"gauge_fixed_origins": witness_count, "absolute_reset": score_rows[0],
            "compatible": {name: sum(levels[k] for k in range(index, 5)) for index, name in enumerate(names, 1)},
            "both_floors_and_compatible": {name: sum(evidence[k] for k in range(index, 5))
                                           for index, name in enumerate(names, 1)},
            "first_closure_witness": first_legal,
            "minimum_forward_edge_withdrawals": min(minima), "forward_edge_withdrawal_histogram": sorted(minima.items()),
            "counts_sha256": digest(score_rows), "group_seconds": group_seconds, "clause_seconds": time.monotonic() - tick}


def compatible_prefix(records, bodies, period):
    # Assign the most constrained body first whenever the origin gauge permits it.
    anchor, *others = bodies
    degree = Counter(panel for u, _, _, v, _, _ in records for panel in (u, v))
    order = [anchor] + sorted(others, key=lambda panel: (-degree[panel], panel))
    at_depth = defaultdict(list)
    order_index = {panel: j for j, panel in enumerate(order)}
    for record in project(records, period):
        at_depth[max(order_index[record[0]], order_index[record[3]])].append(record)
    origins = {}
    nodes = 0

    def visit(depth, facts):
        nonlocal nodes
        if depth == len(order):
            return dict(origins)
        panel = order[depth]
        for shift in range(period if depth else 1):
            origins[panel] = shift
            new_facts = facts + apply_origins(at_depth[depth], period, origins)
            nodes += 1
            if not chart_conflict(new_facts):
                result = visit(depth + 1, new_facts)
                if result is not None:
                    return result
        origins.pop(panel, None)
        return None

    return visit(0, []), nodes


def perm_power(order, values, rng):
    names = list(values)
    rng.shuffle(names)
    table = {name: name for name in names}
    for i in range(0, len(names) - len(names) % order, order):
        cycle = names[i:i + order]
        table.update(zip(cycle, cycle[1:] + cycle[:1]))
    return table


def class_legal_packet(case, member, core, nodes):
    rng = random.Random(267214400 + case)
    p = PERIODS[case % 3]
    origins = (0,) + tuple(rng.randrange(p) for _ in NAMES[1:])
    center, outside = list(range(25)), list(range(25, 83))
    successor = {**perm_power(p, center, rng), **perm_power(p, outside, rng)}
    powers = [list(range(83))]
    for _ in range(p - 1):
        powers.append([successor[label] for label in powers[-1]])
    assigned = {}
    latent = {}
    linked = {cell for group in core for cell in group}
    components = sorted([sorted(group) for group in core] + [[cell] for cell in nodes if cell not in linked])
    for component in components:
        is_center = component[0] in member
        assert all((cell in member) == is_center for cell in component)
        phases = {cell: (cell[1] + origins[cell[0]]) % p for cell in component}
        candidates = []
        for symbol in (center if is_center else outside):
            outputs = {cell: powers[phase][symbol] for cell, phase in phases.items()}
            legal = True
            for (panel, t), glyph in outputs.items():
                for neighbor in ((panel, t - 1), (panel, t + 1)):
                    if outputs.get(neighbor, assigned.get(neighbor)) == glyph:
                        legal = False
                        break
                if not legal:
                    break
            if legal:
                candidates.append(symbol)
        if not candidates:
            raise RuntimeError("no latent symbol obeyed the frozen no-double rule")
        symbol = rng.choice(candidates)
        for cell, phase in phases.items():
            assigned[cell] = powers[phase][symbol]
            latent[cell] = symbol
    frames = [[assigned[panel, t] for t in range(length)] for panel, length in enumerate(nodes.lengths)]
    blind = []
    for body in frames:
        mapping = rng.sample(center, len(center)) + rng.sample(outside, len(outside))
        blind.append([mapping[x] for x in body])
    shuffles = [deranged_slots(rng, body) for body in frames]
    shuffled, attempts = zip(*shuffles)
    return p, origins, (frames, blind, shuffled), successor, latent, attempts


class Cells:
    def __init__(self, lengths):
        self.lengths = tuple(lengths)

    def __iter__(self):
        for panel, length in enumerate(self.lengths):
            for t in range(length):
                yield panel, t


def record_facts(frames, eligible):
    return [(u, t, frames[u][t], v, s, frames[v][s]) for (u, t), (v, s) in eligible]


def check_packet(p, origins, frames, successor, latent, member, eligible, registered):
    plant, relabel, shuffled = frames
    for panel, (one, two, three) in enumerate(zip(plant, relabel, shuffled)):
        assert Counter(one) == Counter(three)
        graph = defaultdict(set)
        for position, (x, y, z) in enumerate(zip(one, two, three)):
            cell = panel, position
            assert (x < 25) == (y < 25) == (z < 25) == (cell in member)
            graph[x].add(y)
            glyph = latent[cell]
            for _ in range((position + origins[panel]) % p):
                glyph = successor[glyph]
            assert glyph == x
        assert len(set.union(*graph.values())) == len(graph) and all(len(values) == 1 for values in graph.values())
        for body in (one, two, three):
            assert all(a != b for a, b in zip(body[:-1], body[1:]))
    assert all(latent[a] == latent[b] for a, b in eligible)
    by_leg = defaultdict(list)
    for leg, a, b in registered:
        by_leg[leg].append((a, b))
    for edges in by_leg.values():
        # A separate equality-kernel replay checks the relabelling within each window.
        for first, second in combinations(edges, 2):
            for a, b in zip(first, second):
                assert (plant[a[0]][a[1]] == plant[b[0]][b[1]]) == (relabel[a[0]][a[1]] == relabel[b[0]][b[1]])


def test_tiny():
    rng = random.Random("W267/origins/tiny")
    checked = 0
    bodies = tuple(range(4))
    for z in range(120):
        n = 2 + z % 2
        rows = []
        for _ in range(rng.randrange(0, 16)):
            a, b = sorted(rng.sample(bodies, 2))
            rows.append((a, rng.randrange(8), rng.randrange(3), b, rng.randrange(8), rng.randrange(3)))
        projected = project(rows, n)
        tests = clauses(projected)
        exhaustive = False
        for shifts in origins_menu(bodies, n):
            facts = apply_origins(projected, n, shifts)
            score = clause_score(facts, tests)
            assert score == group_score(facts)
            exhaustive |= score[0] == 4
        compatible, _ = compatible_prefix(rows, bodies, n)
        assert exhaustive == (compatible is not None)
        checked += 1
    # Three overlapping two-phase components need three names even though
    # a phase has only two glyphs and no component collides inside a phase.
    triangle = [(0, 0, 1, 0), (1, 1, 2, 0), (2, 1, 0, 1)]
    assert not chart_conflict(triangle)
    attempts = [((0, 1), a, b) for a, b in product(permutations(range(2)), repeat=2)]
    assert not any(all(charts[p][x] == charts[q][y] for p, x, q, y in triangle) for charts in attempts)
    return checked


def calibrate(member, eligible, bodies, registered, lengths):
    tick = time.monotonic()
    core = list(graph_components(eligible))
    nodes = Cells(lengths)
    arms = ("plant", "body_relabel", "no_double")
    outcomes = []
    hits = 0
    controls = Counter()
    for case in range(24):
        p, origins, packets, successor, latent, attempts = class_legal_packet(case, member, core, nodes)
        check_packet(p, origins, packets, successor, latent, member, eligible, registered)
        measures = {}
        for arm, packet in zip(arms, packets):
            constrained = record_facts(packet, eligible)
            nominations = []
            visited = {}
            witnesses = {}
            full_replay = {}
            for period in PERIODS:
                witness, nodes_visited = compatible_prefix(constrained, bodies, period)
                visited[period] = nodes_visited
                records = project(constrained, period)
                tests = clauses(records)
                if witness is not None:
                    facts = apply_origins(records, period, witness)
                    assert clause_score(facts, tests)[0] == 4
                    nominations.append(period)
                    witnesses[period] = witness
                else:
                    # Exhaustively audit a negative; an independently checked
                    # positive witness already establishes existence.
                    count = 0
                    for alternative in origins_menu(bodies, period):
                        assert clause_score(apply_origins(records, period, alternative), tests)[0] < 4
                        count += 1
                        if count % 1024 == 0 and time.monotonic() - tick > 360:
                            raise TimeoutError("control negative audit exceeded 360 seconds")
                    full_replay[period] = count
            if arm == "plant":
                planted = project(constrained, p)
                assert clause_score(apply_origins(planted, p, origins), clauses(planted))[0] == 4
                hits += p in nominations
            else:
                controls[arm] += bool(nominations)
            measures[arm] = {"compatible_periods": nominations, "witnesses": witnesses,
                             "prefix_nodes": visited, "independent_negative_audit": full_replay}
        outcomes.append({"case": case, "period": p, "packet_sha256": list(map(digest, packets)),
                         "supplied_origins": origins, "no_double_attempts": attempts, "arms": measures})
        if time.monotonic() - tick > 360:
            raise TimeoutError("control suite exceeded 360 seconds")
    return {"matched_positive_true_period": hits, "matched_negative_any_period": dict(controls),
            "qualified": hits >= 18 and all(count <= 2 for count in controls.values()), "case_results": outcomes,
            "seconds": time.monotonic() - tick}


def main():
    started, tick = utc(), time.monotonic()
    frames, pupils = physical_bodies()
    member = {cell for cell in Cells(map(len, frames)) if pupils[cell[0]][cell[1]][-1] == 0}
    recorded = eye_records()
    bodies = sorted({panel for _, a, b in recorded for panel, _ in (a, b)})
    eligible = {}
    for _, a, b in recorded:
        if a in member and b in member:
            eligible.setdefault(tuple(sorted((a, b))), (a, b))
    eligible = list(eligible.values())
    tiny = test_tiny()
    calibration = calibrate(member, eligible, bodies, recorded, list(map(len, frames)))
    (OUT / "origin_calibration.json").write_text(json.dumps(calibration, indent=2) + "\n")
    observed = record_facts(frames, eligible)
    results = {p: summarize_rows(observed, bodies, p) for p in PERIODS}
    output = {"started": started, "atlas_sha256": sha(ATLAS), "unique_both_center_edges": len(eligible),
              "active_bodies": [NAMES[panel] for panel in bodies], "gauge_anchor": NAMES[bodies[0]],
              "absolute_reset_fields": ["strongest_level_0_to_4", "equal", "repeats", "minimum_forward_edge_withdrawals"],
              "tiny_checks": tiny, "calibration_sha256": sha(OUT / "origin_calibration.json"), "periods": results,
              "finished": utc(), "seconds": time.monotonic() - tick}
    (OUT / "origins.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({"eligible": len(eligible), "calibration": [calibration["matched_positive_true_period"],
                                                                 calibration["matched_negative_any_period"]],
                      "eye": {p: out["compatible"] for p, out in results.items()}, "seconds": output["seconds"]}))


if __name__ == "__main__":
    main()
