"""Certify exact transition-removal margins using weighted degree constraints."""

import random
from collections import Counter, deque
from itertools import combinations
from time import perf_counter, process_time

import bank
import replay
from capacity import first_failure, observed_rows
from run import N, load_eyes, save, utc

SEED = 20261203431
SIZES = (15, 16, 17, 18, 19)


class MinCost:
    def __init__(self, vertices):
        self.outgoing = [[] for _ in range(vertices)]
        self.arcs = []

    def add(self, u, v, capacity, price):
        index = len(self.arcs)
        self.outgoing[u].append(index)
        self.outgoing[v].append(index + 1)
        self.arcs.extend([[u, v, capacity, price], [v, u, 0, -price]])
        return index

    def shortest(self, source, sink):
        distance = {source: 0}
        parent = {}
        pending = deque([source])
        queued = {source}
        while pending:
            u = pending.popleft()
            queued.remove(u)
            for idx in self.outgoing[u]:
                _, v, cap, price = self.arcs[idx]
                if not cap:
                    continue
                score = distance[u] + price
                if v not in distance or score < distance[v]:
                    distance[v] = score
                    parent[v] = idx
                    if v not in queued:
                        pending.append(v)
                        queued.add(v)
        return distance.get(sink), parent

    def optimise(self, source, sink, deadline):
        while process_time() < deadline:
            price, parent = self.shortest(source, sink)
            if price is None or price >= 0:
                return
            v = sink
            while v != source:
                idx = parent[v]
                self.arcs[idx][2] -= 1
                self.arcs[idx ^ 1][2] += 1
                v = self.arcs[idx][0]
        raise TimeoutError("weighted completion audit exceeded its CPU cap")


def degree_counts(edges):
    return Counter(u for u, _ in edges), Counter(v for _, v in edges)


def certificate(n, k, weights, selected):
    """Build the residual of the feasible circulation independently."""
    source, sink = 2 * n, 2 * n + 1
    outgoing, incoming = degree_counts(selected)
    residual = []
    for u in range(n):
        assert outgoing[u] <= k and incoming[u] <= k
        if outgoing[u] < k:
            residual.append((source, u, 0))
        if outgoing[u]:
            residual.append((u, source, 0))
        if incoming[u] < k:
            residual.append((n + u, sink, 0))
        if incoming[u]:
            residual.append((sink, n + u, 0))
    for (u, v), weight in weights.items():
        if (u, v) in selected:
            residual.append((n + v, u, weight))
        else:
            residual.append((u, n + v, -weight))
    if len(selected) < n * k:
        residual.append((sink, source, 0))
    if selected:
        residual.append((source, sink, 0))
    prices = [0] * (2 * n + 2)
    for _ in prices:
        progress = False
        for u, v, cost in residual:
            if cost + prices[u] < prices[v]:
                prices[v] = cost + prices[u]
                progress = True
        if not progress:
            break
    else:
        raise AssertionError("potential certificate found a negative residual cycle")
    assert all(cost + prices[u] - prices[v] >= 0 for u, v, cost in residual)
    return prices


def optimum(n, k, weights, deadline):
    source, sink = 2 * n, 2 * n + 1
    network = MinCost(2 * n + 2)
    for u in range(n):
        network.add(source, u, k, 0)
        network.add(n + u, sink, k, 0)
    edges = {edge: network.add(edge[0], n + edge[1], 1, -weight)
             for edge, weight in sorted(weights.items())}
    network.optimise(source, sink, deadline)
    selected = {edge for edge, i in edges.items() if network.arcs[i][2] == 0}
    prices = certificate(n, k, weights, selected)
    loss = sum(weight for edge, weight in weights.items() if edge not in selected)
    return loss, selected, prices


def direct_removals(k, weights):
    """Enumerate omissions shared by two overloaded vertices, then fill quotas."""
    outgoing, incoming = degree_counts(weights)
    quotas = {(0, u): d - k for u, d in outgoing.items() if d > k}
    quotas.update({(1, v): d - k for v, d in incoming.items() if d > k})
    both = []
    private = {node: [] for node in quotas}
    for (u, v), cost in weights.items():
        left, right = (0, u), (1, v)
        if left in quotas and right in quotas:
            both.append((left, right, cost))
        elif left in quotas:
            private[left].append(cost)
        elif right in quotas:
            private[right].append(cost)
    prices = {}
    for node, quota in quotas.items():
        costs = sorted(private[node])
        subtotal = 0
        prices[node] = [0]
        for cost in costs[:quota]:
            subtotal += cost
            prices[node].append(subtotal)
    best = sum(weights.values())
    checked = 0
    for size in range(len(both) + 1):
        for omissions in combinations(both, size):
            checked += 1
            needs = quotas.copy()
            cost = 0
            for left, right, weight in omissions:
                needs[left] -= 1
                needs[right] -= 1
                cost += weight
            for node, need in needs.items():
                options = prices[node]
                if need >= len(options):
                    break
                cost += options[max(need, 0)]
            else:
                best = min(best, cost)
    assert checked == 2 ** len(both)
    return best, len(both), checked


def brute_subsets(k, prices):
    best = 0
    for count in range(len(prices) + 1):
        for subset in combinations(prices, count):
            outgoing, incoming = degree_counts(subset)
            if max([0, *outgoing.values(), *incoming.values()]) <= k:
                best = max(best, sum(prices[e] for e in subset))
    return sum(prices.values()) - best


def tiny_controls(deadline):
    fork = {(0, 2): 7, (0, 3): 1, (1, 2): 1}
    types = dict.fromkeys(fork, 1)
    count_loss, count_kept, _ = optimum(5, 1, types, deadline)
    weight_loss, weight_kept, _ = optimum(5, 1, fork, deadline)
    assert count_loss == 1 and set(fork) - count_kept == {(0, 2)}
    assert weight_loss == 2 and weight_kept == {(0, 2)}
    example = {"n": 5, "k": 1, "weights": [[u, v, c] for (u, v), c in fork.items()],
               "min_types": count_loss, "min_occurrences": weight_loss}

    rng = random.Random(SEED)
    n_checked = 0
    for n in (3, 5):
        universe = [(u, v) for u in range(n) for v in range(n)]
        for _ in range(64):
            k = rng.randrange(1, n + 1)
            edges = rng.sample(universe, rng.randrange(min(len(universe), 12) + 1))
            weighted = {edge: rng.randrange(1, 8) for edge in edges}
            for weights in (dict.fromkeys(edges, 1), weighted):
                loss, _, _ = optimum(n, k, weights, deadline)
                assert loss == brute_subsets(k, weights) == direct_removals(k, weights)[0]
                n_checked += 1
    return {"objective_checks": n_checked, "weighted_fork": example}


def analyse_case(packet, trim, k, multiplicities, by_occurrence, deadline):
    weights = multiplicities if by_occurrence else dict.fromkeys(multiplicities, 1)
    loss, selected, prices = optimum(N, k, weights, deadline)
    independent, shared, combinations_checked = direct_removals(k, weights)
    assert loss == independent

    allowed = bank.allowed_rows(N, True)
    assert len(selected) < first_failure(N, k, True)
    completion, failure = bank.complete(observed_rows(N, selected), allowed, k)
    assert failure is None
    moves = bank.decompose(completion)
    edge_colours = replay.check_bank(N, True, moves, selected, k)
    omitted = set(weights) - edge_colours.keys()
    assert omitted == set(weights) - selected
    discarded = []
    num_replayed = 0
    for panel_index, panel in enumerate(packet):
        for u in range(trim, len(panel) - 1):
            edge = panel[u], panel[u + 1]
            if edge in omitted:
                discarded.append((panel_index, u, *edge))
            else:
                assert moves[edge_colours[edge]][edge[0]] == edge[1]
                num_replayed += 1
    assert Counter((u, v) for _, _, u, v in discarded) == {
        edge: multiplicities[edge] for edge in omitted}
    assert num_replayed + len(discarded) == sum(multiplicities.values())
    assert loss == (len(discarded) if by_occurrence else len(omitted))
    return {"k": k, "objective": "occurrences" if by_occurrence else "edge_types", "minimum_loss": loss,
            "both_overloaded_edge_types": shared, "enumerated_shared_omissions": combinations_checked,
            "omitted_edges": sorted(omitted), "omitted_locations": discarded, "bank": moves,
            "residual_potential": prices, "replayed_pairs": num_replayed}


def main():
    cpu, wall, start = process_time(), perf_counter(), utc()
    deadline = cpu + 300
    controls = tiny_controls(deadline)
    packet, _ = load_eyes()
    cases = {}
    for trim, scope in enumerate(("retained", "trimmed")):
        counts = replay.graph(packet, trim)
        cases[scope] = [analyse_case(packet, trim, k, counts, weighted, deadline)
                        for k in SIZES for weighted in (False, True)]
    save("removal_margin.json", {"controls": controls, "eyes": cases, "seed": SEED,
                                "utc_start": start, "utc_end": utc(),
                                "wall_seconds": perf_counter() - wall,
                                "process_seconds": process_time() - cpu})
    print({key: [(row["k"], row["objective"], row["minimum_loss"]) for row in rows]
           for key, rows in cases.items()})


if __name__ == "__main__":
    main()
