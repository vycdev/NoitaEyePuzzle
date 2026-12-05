"""Bound joint transfer under a common affine wheel without choosing a chart."""

import argparse
import json
import random
from collections import Counter, defaultdict
from itertools import accumulate, combinations
from pathlib import Path
from time import perf_counter, process_time

import wheel
from affine_chart import affine_local
from chart_certificate import RowSpace, equality, signature
from replay import OUT, P, PANELS, physical_bodies


NODE_CAP = 12_000
CPU_CAP = 720


def graph_obstruction(edges, prime, inverse):
    adjacent = defaultdict(list)
    for before, after, rank in edges:
        adjacent[before].append((after, rank, 1))
        adjacent[after].append((before, -rank, -1))
    potentials = {}
    components = []
    required = None
    for root in sorted(adjacent):
        if root in potentials:
            continue
        potentials[root] = (0, 0)
        member = [root]
        for node in member:
            x, y = potentials[node]
            for other, rank, clock in adjacent[node]:
                form = ((x + rank) % prime, (y + clock) % prime)
                if other not in potentials:
                    potentials[other] = form
                    member.append(other)
                    continue
                existing = potentials[other]
                u, v = (form[0] - existing[0]) % prime, (form[1] - existing[1]) % prime
                if v:
                    direction = u * inverse[v] % prime
                    if required is not None and required != direction:
                        return "zero_multiplier", None
                    required = direction
                elif u:
                    return "zero_multiplier", None
        components.append(member)

    forbidden = set()
    for member in components:
        for first, second in combinations(member, 2):
            x1, y1 = potentials[first]
            x2, y2 = potentials[second]
            u, v = (x2 - x1) % prime, (y2 - y1) % prime
            if required is not None:
                if (u - required * v) % prime == 0:
                    return "glyph_collision", (first, second)
            elif v:
                forbidden.add(u * inverse[v] % prime)
            elif u == 0:
                return "glyph_collision", (first, second)
    if len(forbidden) == prime:
        return "all_directions_forbidden", components
    return None


def verify_obstruction(edges, reason, prime):
    name, constraint = reason
    # The independent solver works on incidence rows with glyph-coordinate
    # symbols. It does not construct the graph's relative forms or a chart.
    space = RowSpace([affine_local(u, v, p, prime) for u, v, p in reversed(edges)], prime)
    alpha = signature(space.project(equality(prime)), prime)
    if name == "zero_multiplier":
        assert not alpha
    elif name == "glyph_collision":
        assert not space.project(equality(*constraint))
    else:
        assert alpha
        signatures = {alpha}
        for component in constraint:
            for first, second in combinations(component, 2):
                key = signature(space.project(equality(first, second)), prime)
                assert key
                signatures.add(key)
        assert len(signatures) == prime + 1


def edges_for(wire, start, ranks):
    return [(wire[start + i - 1], wire[start + i], rank) for i, rank in enumerate(ranks)]


def paired_candidates(left, right):
    by_edge = defaultdict(lambda: [0, 0])
    first_seen = {}
    for t, pair in enumerate(zip(left, right)):
        for i, edge in enumerate(pair):
            by_edge[edge][i] += 1
            first_seen.setdefault(edge, 2 * t + i)
    return sorted(by_edge.items(), key=lambda item: (-int(all(item[1])), -sum(item[1]), first_seen[item[0]]))


def compare_pair(e1, heldouts, threshold, prime, deadline, max_nodes=NODE_CAP):
    inverse = [0] + [pow(i, -1, prime) for i in range(1, prime)]
    audits = Counter()
    counts = Counter()
    candidates = paired_candidates(*heldouts)
    active = []

    def test(rows):
        reason = graph_obstruction(rows, prime, inverse)
        if reason is None:
            return True
        verify_obstruction(rows, reason, prime)
        audits[reason[0]] += 1
        return False

    if process_time() >= deadline:
        return "cap", counts, audits
    if not test(e1):
        return "excluded", counts, audits
    for edge, weights in candidates:
        if process_time() >= deadline:
            return "cap", counts, audits
        if test([*e1, edge]):
            active.append((edge, weights))
        else:
            counts["blocked_individually"] += 1
    suffix = [[0, 0] for _ in range(len(active) + 1)]
    for i in range(len(active) - 1, -1, -1):
        weights = active[i][1]
        suffix[i] = [suffix[i + 1][0] + weights[0], suffix[i + 1][1] + weights[1]]

    selected = list(e1)

    def search(i, first, second):
        if counts["nodes"] >= max_nodes or process_time() >= deadline:
            return "cap"
        counts["nodes"] += 1
        if first >= threshold and second >= threshold:
            return "unresolved"
        if first + suffix[i][0] < threshold or second + suffix[i][1] < threshold:
            counts["insufficient_remaining_positions"] += 1
            return "excluded"
        edge, (lweight, rweight) = active[i]
        selected.append(edge)
        if test(selected):
            with_edge = search(i + 1, first + lweight, second + rweight)
            if with_edge != "excluded":
                selected.pop()
                return with_edge
        selected.pop()
        return search(i + 1, first, second)

    return search(0, 0, 0), counts, audits


def placement(bodies, ranks, start, deadline, ceilings=None):
    equations = {p: edges_for(bodies[p], start, ranks) for p in PANELS}
    rows = []
    for left, right in combinations(PANELS[1:], 2):
        if ceilings and min(ceilings[p]["ceiling"] for p in (left, right)) < 12:
            rows.append({"holdouts": [left, right], "status": "excluded_by_C"})
            continue
        status, counts, certificates = compare_pair(equations["east1"], [equations[left], equations[right]],
                                                     12, P, deadline)
        rows.append({"holdouts": [left, right], "status": status, "search": counts, "certificates": certificates})
        if status == "unresolved":
            return "unresolved", rows
    if any(row["status"] == "cap" for row in rows):
        return "cap", rows
    return "excluded", rows


def toy_numeric_possible(edges, prime):
    # Qualifying chart directions in the relaxation can be counted at a=1.
    # A numeric test is used here only for the tiny synthetic oracle.
    for intercept in range(prime):
        adjacency = defaultdict(dict)
        consistent = True
        for u, v, rank in edges:
            difference = (rank + intercept) % prime
            if v in adjacency[u] and adjacency[u][v] != difference:
                consistent = False
                break
            adjacency[u][v] = difference
            adjacency[v][u] = -difference % prime
        if not consistent:
            continue
        seen = set()
        for start in adjacency:
            if start in seen:
                continue
            values = {start: 0}
            pending = [start]
            for vertex in pending:
                for other, value in adjacency[vertex].items():
                    expected = (values[vertex] + value) % prime
                    if other not in values:
                        values[other] = expected
                        pending.append(other)
                    elif values[other] != expected:
                        consistent = False
            if len(set(values.values())) != len(values):
                consistent = False
            seen.update(values)
        if consistent:
            return True
    return False


def toy_controls(deadline):
    rng = random.Random(4201206)
    summary = Counter()
    for prime in (3, 5):
        for case in range(64):
            length = 3 + case % 2
            ranks = [rng.randrange(prime - 1) for _ in range(length)]
            a = rng.randrange(1, prime)
            b = rng.choice([b for b in range(prime) if all((a * rank + b) % prime for rank in ranks)])
            good = [(a * rank + b) % prime for rank in ranks]
            chart = list(range(prime))
            rng.shuffle(chart)
            bodies = []
            for panel in range(3):
                increments = good if panel == 0 or case < 32 else [rng.randrange(1, prime) for _ in ranks]
                bodies.append([chart[v % prime] for v in accumulate([rng.randrange(prime), *increments])])
            e1, *holdout_edges = [edges_for(body, 1, ranks) for body in bodies]
            outcome, counts, audits = compare_pair(e1, holdout_edges, 2, prime, deadline)
            assert outcome != "cap"
            feasible = any(toy_numeric_possible([*e1, *left, *right], prime)
                           for left in combinations(holdout_edges[0], 2) for right in combinations(holdout_edges[1], 2))
            assert (outcome == "unresolved") == feasible
            assert feasible or case >= 32
            summary[f"F{prime}/{outcome}"] += 1
            summary["numeric_subsets_available"] += (length * (length - 1) // 2) ** 2
            summary["search_nodes"] += counts["nodes"]
            summary["independently_verified_prunes"] += sum(audits.values())
    return summary


def full_controls(deadline):
    sources, by_source, _ = wheel.source_menu()
    rng = random.Random(4201204)
    rows = []
    for case, trial, positive, decoy in wheel.control_packets(sources, by_source):
        reorder = [v for v in range(P) if v != 66]
        rng.shuffle(reorder)
        reorder.insert(66, 66)
        results = []
        for packet in (positive, decoy):
            translated = {p: [reorder[v] for v in wire] for p, wire in packet.items()}
            results.append(placement(translated, trial.ranks, case["start"], deadline))
        assert results[0][0] == "unresolved", case
        rows.append({"case": case["case"], "positive": results[0], "decoy": results[1]})
    return {"cases": rows, "decoys": Counter(row["decoy"][0] for row in rows), "positives_survive": len(rows)}


def run_controls():
    start = perf_counter()
    deadline = process_time() + CPU_CAP
    return {"tiny": toy_controls(deadline), "supplied": full_controls(deadline),
            "script_sha256": wheel.sha256(Path(__file__)), "seconds": perf_counter() - start}


def run_eye():
    started = perf_counter()
    begun_cpu = process_time()
    deadline = begun_cpu + CPU_CAP
    controls = wheel.load_json(OUT / "joint_controls.json")
    assert controls["script_sha256"] == wheel.sha256(Path(__file__))
    assert controls["supplied"]["positives_survive"] == 24
    prior = wheel.load_json(OUT / "affine_chart_eye.json")
    bodies, _ = physical_bodies()
    _, _, groups = wheel.source_menu()
    notes = []
    by_start = defaultdict(Counter)
    considered = sorted((r for r in prior["rows"] if r["transfer_unresolved"]), key=lambda r: (r["start"], r["class"]))
    for declared in considered:
        start, group = declared["start"], declared["class"]
        if process_time() >= deadline:
            status, details = "global_cap_unrun", []
        else:
            status, details = placement(bodies, groups[group][0].ranks, start, deadline, declared["panels"])
        by_start[start][status] += 1
        notes.append({"start": start, "class": group, "status": status, "pairs": details})
    return {"rows": notes, "by_start": by_start, "wall_seconds": perf_counter() - started,
            "cpu_seconds": process_time() - begun_cpu, "cap_nodes_per_pair": NODE_CAP, "cap_cpu_seconds": CPU_CAP}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eye"))
    args = parser.parse_args()
    if args.stage == "controls":
        result = run_controls()
        wheel.save_json(OUT / "joint_controls.json", result)
        print(json.dumps({"tiny": result["tiny"], "decoys": result["supplied"]["decoys"], "seconds": result["seconds"]}))
    else:
        result = run_eye()
        wheel.save_json(OUT / "joint_eye.json", result)
        print(json.dumps({key: value for key, value in result.items() if key != "rows"}))


if __name__ == "__main__":
    main()
