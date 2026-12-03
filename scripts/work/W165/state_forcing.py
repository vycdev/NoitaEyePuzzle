"""Follow-up F. Refute state counts by forced equalities, without assigning states."""

import itertools
import json
import time
from collections import defaultdict

from parity_replay import directed_jump, from_physical_rows
from state_bound import divergence, known_state_packets, starts, trie_clique
from wheel import RESULTS, charts, read_csv, unpack_ranks


class Cap(Exception):
    pass


class Budget:
    def __init__(self):
        self.visits = 0
        self.stop = time.process_time() + 120.0

    def visit(self):
        self.visits += 1
        if self.visits > 1_000_000 or (self.visits % 128 == 0 and time.process_time() > self.stop):
            raise Cap


class UnionFind:
    def __init__(self, size):
        self.parents = list(range(size))

    def find(self, site):
        while self.parents[site] != site:
            self.parents[site] = self.parents[self.parents[site]]
            site = self.parents[site]
        return site

    def merge(self, first, second):
        a, b = sorted((self.find(first), self.find(second)))
        self.parents[b] = a
        return a != b


def conflict_rows(traces, locations):
    grouped = defaultdict(list)
    for i, (body, jump) in enumerate(locations):
        grouped[traces[body][jump][0]].append(i)
    for group in grouped.values():
        for i, j in itertools.combinations(group, 2):
            lag = divergence(traces, locations[i], locations[j], None)
            if lag is not None:
                yield i, j, lag


def quotient(conflicts, classes):
    witnesses = {}
    neighbors = defaultdict(set)
    for i, j, lag in conflicts:
        p, q = sorted((classes.find(i), classes.find(j)))
        if p == q:
            return {}, {}, (i, j, lag)
        witnesses.setdefault((p, q), (i, j, lag))
        neighbors[p].add(q)
        neighbors[q].add(p)
    return neighbors, witnesses, None


def cliques(neighbors, k, budget):
    def visit(prefix, waiting):
        budget.visit()
        todo = set(waiting)
        for node in sorted(waiting):
            if len(todo) + len(prefix) < k:
                break
            todo.remove(node)
            group = (*prefix, node)
            if len(group) == k:
                yield group
            else:
                yield from visit(group, todo & neighbors[node])

    yield from visit((), set(neighbors))


def conflict_witness(witnesses, p, q):
    return witnesses[min(p, q), max(p, q)]


def force(traces, max_states, budget):
    locations = starts(traces, range(len(traces)))
    symbols = [traces[b][j][0] for b, j in locations]
    site = {loc: idx for idx, loc in enumerate(locations)}
    following = [site.get((b, j + 1)) for b, j in locations]
    original = list(conflict_rows(traces, locations))
    report = {"states": max_states, "rounds": [], "raw_conflicts": len(original)}
    classes = UnionFind(len(locations))
    try:
        while True:
            budget.visit()
            neighbors, witnesses, collapse = quotient(original, classes)
            if collapse is not None:
                report.update(status="contradicted", collapsed=collapse)
                break
            tranche = {"clique": [], "successor": []}
            report["rounds"].append(tranche)
            too_many = None
            for clique in cliques(neighbors, max_states, budget):
                for candidate in clique:
                    others = tuple(member for member in clique if member != candidate)
                    eligible = set(neighbors) if not others else set.intersection(*(neighbors[m] for m in others))
                    for same in sorted(eligible - {candidate}):
                        if same in neighbors[candidate]:
                            oversized = (*clique, same)
                            too_many = {
                                "references": oversized,
                                "proof": [conflict_witness(witnesses, a, b)
                                          for a, b in itertools.combinations(oversized, 2)],
                            }
                            break
                        if classes.merge(candidate, same):
                            evidence = [conflict_witness(witnesses, a, b)
                                        for a, b in itertools.combinations(clique, 2)]
                            evidence.extend(conflict_witness(witnesses, same, other) for other in others)
                            tranche["clique"].append((candidate, same, clique, evidence))
                    if too_many is not None:
                        break
                if too_many is not None:
                    break
            if too_many is not None:
                report.update(status="contradicted", oversized=too_many)
                break

            first_seen = {}
            for i, next_site in enumerate(following):
                if next_site is None:
                    continue
                key = (classes.find(i), symbols[i])
                equivalent = first_seen.setdefault(key, i)
                if classes.merge(next_site, following[equivalent]):
                    tranche["successor"].append((i, equivalent, next_site, following[equivalent]))
            if not (tranche["clique"] or tranche["successor"]):
                report["status"] = "fixed"
                break
    except Cap:
        report["status"] = "cap"
    report["clique_visits_total"] = budget.visits
    return report


def replay(report, traces, bodies=None, chart=None):
    """Check proofs with set partitions and the literal indexed jump sequence."""
    locations = starts(traces, range(len(traces)))
    classes = [{i} for i in range(len(locations))]
    k = report["states"]

    def data(node, lag):
        b, j = locations[node]
        if bodies is None:
            return traces[b][j + lag]
        return directed_jump(chart, bodies[b][j + lag], bodies[b][j + lag + 1])

    def check_conflict(record):
        i, j, conflict = record
        for lag in range(conflict + 1):
            left_d, left_sign = data(i, lag)
            right_d, right_sign = data(j, lag)
            assert left_d == right_d
            assert (left_sign != right_sign) == (lag == conflict)
        return i, j

    def key(partition, a, b):
        return frozenset((min(partition[a]), min(partition[b])))

    def verify_conflicts(pairs, evidence, partition):
        expected = {key(partition, a, b) for a, b in pairs}
        actual = {key(partition, *check_conflict(proof)) for proof in evidence}
        assert expected == actual
        assert all(len(pair) == 2 for pair in actual)

    def merge(i, j):
        if classes[i] != classes[j]:
            joined = classes[i] | classes[j]
            for member in joined:
                classes[member] = joined

    for round_index, tranche in enumerate(report["rounds"]):
        snapshot = classes.copy()
        for candidate, source, clique, evidence in tranche["clique"]:
            assert len(clique) == k and len({min(snapshot[i]) for i in clique}) == k
            assert candidate in clique and source not in clique
            needed = list(itertools.combinations(clique, 2))
            needed.extend((source, other) for other in clique if other != candidate)
            verify_conflicts(needed, evidence, snapshot)
            merge(candidate, source)
        if "oversized" in report and round_index == len(report["rounds"]) - 1:
            conflict = report["oversized"]
            assert len(conflict["references"]) == k + 1
            verify_conflicts(itertools.combinations(conflict["references"], 2), conflict["proof"], snapshot)
        for a, b, next_a, next_b in tranche["successor"]:
            assert classes[a] == classes[b]
            assert data(a, 0)[0] == data(b, 0)[0]
            assert locations[next_a] == (locations[a][0], locations[a][1] + 1)
            assert locations[next_b] == (locations[b][0], locations[b][1] + 1)
            merge(next_a, next_b)
    if "collapsed" in report:
        a, b = check_conflict(report["collapsed"])
        assert classes[a] == classes[b]


def literal(traces, size):
    """Temporal truth-table enumeration for a deterministic two-state machine."""
    half = size // 2
    for tables in itertools.product((0, 1), repeat=4 * half):
        for initial in itertools.product((0, 1), repeat=len(traces)):
            legal = True
            for state, body in zip(initial, traces):
                for distance, sign in body:
                    block = 4 * (distance - 1)
                    if tables[block + state] != sign:
                        legal = False
                        break
                    state = tables[block + 2 + state]
                if not legal:
                    break
            if legal:
                return True
    return False


def tiny():
    four_paths = (((1, 0), (1, 0)), ((1, 0), (2, 0)), ((1, 1), (1, 0)), ((1, 1), (2, 1)))
    chart = tuple(range(5))
    physical = []
    for path in four_paths:
        row = [0]
        for distance, sign in path:
            row.append((row[-1] + (-distance if sign else distance)) % 5)
        physical.append(row)
    traces = unpack_ranks(physical, chart)
    assert traces == four_paths and not literal(traces, 5)
    assert len(trie_clique(traces, starts(traces, range(4)), None)) == 2
    report = force(traces, 2, Budget())
    assert report["status"] == "contradicted"
    replay(report, traces, physical, chart)

    census = {}
    for size in (3, 5):
        h = size // 2
        paths = tuple(itertools.product(itertools.product(range(1, h + 1), (0, 1)), repeat=2))
        exclusions = total = literal_exclusions = 0
        for packet in itertools.product(paths, repeat=2):
            tests = force(packet, 2, Budget())
            exact = literal(packet, size)
            replay(tests, packet)
            if tests["status"] == "contradicted":
                assert not exact
                exclusions += 1
            literal_exclusions += not exact
            total += 1
        census[size] = {"packets": total, "exclusions": exclusions, "literal_exclusions": literal_exclusions}
    return {"rising_bound_example": report, "census": census}


def main():
    before = time.perf_counter()
    calibration = tiny()
    controls = []
    for case, n, name, chart, seed, packet in known_state_packets():
        traces = unpack_ranks(packet, chart)
        result = force(traces, n, Budget())
        assert result["status"] != "contradicted"
        replay(result, traces, packet, chart)
        controls.append({"case": case, "states": n, "chart": name, "status": result["status"],
                         "clique_visits": result["clique_visits_total"]})
    bodies = from_physical_rows()
    assert bodies == read_csv()
    output = {}
    for name, chart in charts().items():
        traces = unpack_ranks(bodies, chart)
        initial = len(trie_clique(traces, starts(traces, range(len(traces))), None))
        results = []
        budget = Budget()
        for k in range(initial, 9):
            result = force(traces, k, budget)
            replay(result, traces, bodies, chart)
            results.append(result)
            if result["status"] != "contradicted":
                break
        output[name] = results
    receipt = {"calibration": calibration, "controls": controls, "eye": output,
               "seconds": round(time.perf_counter() - before, 6)}
    path = RESULTS / "state_forcing.json"
    path.write_text(json.dumps(receipt, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"State equality propagation checked in {receipt['seconds']} s")


if __name__ == "__main__":
    main()
