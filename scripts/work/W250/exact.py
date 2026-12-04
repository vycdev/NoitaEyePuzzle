"""Count Euler reference motif events using labelled-edge contractions."""

import argparse
import itertools
import json
import math
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))

from work.W056 import screen as w056
from work.W250.oracle import FIXTURES, unlabelled_trails
from work.W250.screen import OUT, bigrams, dump, maximal_runs, rng, run_starts, timestamp


class Capped(RuntimeError):
    pass


class Budget:
    def __init__(self):
        self.started = perf_counter()
        self.subsets = 0

    def check(self, subsets=0, states=0):
        self.subsets += subsets
        if self.subsets > 250_000 or states > 250_000 or perf_counter() - self.started > 900:
            raise Capped(f"{self.subsets} subsets, {states} states, "
                         f"{perf_counter() - self.started:.3f} seconds")


def determinant(matrix):
    """Fraction-free elimination of the rooted Laplacian cofactor."""
    if not matrix:
        return 1
    previous = 1
    for k in range(len(matrix) - 1):
        pivot = matrix[k][k]
        assert pivot > 0
        for i in range(k + 1, len(matrix)):
            for j in range(k + 1, len(matrix)):
                a = pivot * matrix[i][j] - matrix[i][k] * matrix[k][j]
                matrix[i][j], remainder = divmod(a, previous)
                assert remainder == 0
            matrix[i][k] = 0
        previous = pivot
    return matrix[-1][-1]


def cofactor(adjacency, root):
    vertices = sorted(set(adjacency) - {root})
    pos = {v: i for i, v in enumerate(vertices)}
    matrix = [[0] * len(pos) for _ in pos]
    for u in vertices:
        row = matrix[pos[u]]
        row[pos[u]] = sum(adjacency[u].values())
        for v, count in adjacency[u].items():
            if v != root:
                row[pos[v]] -= count
    return determinant(matrix)


def tree_count(adjacency, root):
    """Contract non-root vertices with just one possible departure label."""
    remaining = {u: Counter(row) for u, row in adjacency.items() if u != root}
    factor = 1
    while True:
        for v, outgoing in remaining.items():
            if len(outgoing) == 1:
                break
        else:
            return factor * cofactor(remaining, root)
        destination, count = next(iter(outgoing.items()))
        factor *= count
        del remaining[v]
        for u, row in remaining.items():
            incoming = row.pop(v, 0)
            if incoming and u != destination:
                row[destination] += incoming


def labelled_count(edges, start, end, verify=False):
    """Number of linear trails with distinct IDs for all edge instances."""
    out, into = Counter(), Counter()
    adjacency = defaultdict(Counter)
    parents = defaultdict(set)
    for (u, v), count in edges.items():
        if count:
            out[u] += count
            into[v] += count
            if u != v:
                adjacency[u][v] = count
                parents[v].add(u)
    vertices = out.keys() | into.keys() | {start, end}
    if any(out[v] - into[v] != int(v == start) - int(v == end) for v in vertices):
        return 0
    reached = {end}
    agenda = [end]
    while agenda:
        extensions = parents[agenda.pop()] - reached
        reached.update(extensions)
        agenda.extend(extensions)
    if reached != vertices:
        return 0
    trees = tree_count(adjacency, end)
    if verify:
        assert trees == cofactor(adjacency, end)
    local_orders = math.factorial(out[end])
    for vertex in vertices - {end}:
        local_orders *= math.factorial(out[vertex] - 1)
    return trees * local_orders


def contract_ids(ids, wanted, start, end):
    successor = {}
    predecessor = set()
    for a, b in wanted:
        if a in successor or b in predecessor:
            return 0
        successor[a] = b
        predecessor.add(b)
    contracted = Counter()
    visited = 0
    for first in range(len(ids)):
        if first in predecessor:
            continue
        last = first
        visited += 1
        while last in successor:
            last = successor[last]
            visited += 1
        contracted[ids[first][0], ids[last][1]] += 1
    if visited != len(ids):
        return 0
    return labelled_count(contracted, start, end)


def event_count(edges, order, start, end):
    """Inclusion-exclusion over disjoint instances of one distinct-label order."""
    a, b, c = order
    m, n = edges[a, b], edges[b, c]
    total = 0
    for k in range(1, min(m, n) + 1):
        contracted = edges.copy()
        contracted[a, b] -= k
        contracted[b, c] -= k
        contracted[a, c] += k
        ways = math.comb(m, k) * math.comb(n, k) * math.factorial(k)
        total += (-1) ** (k + 1) * ways * labelled_count(contracted, start, end, verify=True)
    return total


def paths(edges):
    outgoing = defaultdict(set)
    for a, b in edges:
        outgoing[a].add(b)
    return sorted({(a, b, c) for a, b in edges for c in outgoing[b] if len({a, b, c}) == 3})


def joint_run(run, flags, counts, total, budget):
    ids = list(zip(run, run[1:]))
    occurrences = defaultdict(list)
    for index, edge in enumerate(ids):
        occurrences[edge].append(index)
    atomic = []
    certain = 0
    for order, flag in flags.items():
        n = counts[order]
        if n == 0:
            continue
        a, b, c = order
        links = [(left, right) for left in occurrences[a, b] for right in occurrences[b, c]]
        feasible = []
        guaranteed = False
        for link in links:
            count = contract_ids(ids, [link], run[0], run[-1])
            if count == total:
                guaranteed = True
            elif count:
                feasible.append((link, flag, count))
        if guaranteed:
            certain |= flag
        else:
            atomic.extend(feasible)
    if len(atomic) > 16:
        raise Capped(f"{len(atomic)} atomic events in one run")
    all_subsets = 1 << len(atomic)
    budget.check(subsets=all_subsets)
    superset_counts = [total] + [0] * (all_subsets - 1)
    projected = [certain] * all_subsets
    for subset in range(1, all_subsets):
        chosen = [atomic[i] for i in range(len(atomic)) if subset & (1 << i)]
        if len(chosen) == 1:
            superset_counts[subset] = chosen[0][2]
        else:
            superset_counts[subset] = contract_ids(ids, [edge for edge, _, _ in chosen],
                                                   run[0], run[-1])
        for _, flag, _ in chosen:
            projected[subset] |= flag
        if subset % 256 == 0:
            budget.check()
    for i in range(len(atomic)):
        bit = 1 << i
        for subset in range(all_subsets):
            if not subset & bit:
                superset_counts[subset] -= superset_counts[subset | bit]
    distribution = Counter()
    for flag, n in zip(projected, superset_counts):
        assert n >= 0
        if n:
            distribution[flag] += n
    assert sum(distribution.values()) == total
    for order, flag in flags.items():
        assert sum(n for presence, n in distribution.items() if presence & flag) == counts[order]
    return distribution, len(atomic)


def choose_flags(run_orders):
    orders_by_key = defaultdict(dict)
    for panel, groups in enumerate(run_orders):
        for order in set(itertools.chain.from_iterable(groups)):
            key = tuple(sorted(order))
            orders_by_key[key].setdefault(panel, set()).add(order)
    relevant = set()
    witnesses = defaultdict(list)
    for key, by_panel in sorted(orders_by_key.items()):
        for left, right in itertools.combinations(sorted(by_panel), 2):
            for first, second in itertools.product(sorted(by_panel[left]), sorted(by_panel[right])):
                if first != second:
                    a, b = (left, first), (right, second)
                    relevant.update((a, b))
                    witnesses[key, left, right].append((a, b))
    flags = {place: 1 << i for i, place in enumerate(sorted(relevant))}
    return flags, witnesses


def projected_score(state, witnesses, flags):
    found = set()
    for key, combinations in witnesses.items():
        for a, b in combinations:
            if state & flags[a] and state & flags[b]:
                found.add(key)
                break
    return found


def paired_score(state, flags):
    panels = defaultdict(lambda: defaultdict(set))
    for (panel, order), flag in flags.items():
        if state & flag:
            panels[panel][tuple(sorted(order))].add(order)
    matches = set()
    for left, right in itertools.combinations(sorted(panels), 2):
        for key in panels[left].keys() & panels[right].keys():
            combined = panels[left][key] | panels[right][key]
            if len(combined) > 1:
                matches.add((key, left, right))
    return matches


def convolve(first, second, budget):
    out = Counter()
    for a, n in first.items():
        for b, m in second.items():
            out[a | b] += n * m
        budget.check(states=len(out))
    return out


def fractions(value):
    return {"numerator": value.numerator, "denominator": value.denominator, "decimal": float(value)}


def packet_distribution(run_values):
    all_orders = tuple(tuple(paths(bigrams(run)) for run in panel) for panel in run_values)
    flags, witness_edges = choose_flags(all_orders)
    run_rows = []
    run_inputs = []
    absent = defaultdict(lambda: Fraction(1))
    for panel, runs in enumerate(run_values):
        for index, run in enumerate(runs):
            edges = bigrams(run)
            total = labelled_count(edges, run[0], run[-1], verify=True)
            multiplicity = math.prod(math.factorial(m) for m in edges.values())
            size, remainder = divmod(total, multiplicity)
            assert remainder == 0 and size > 0
            local_flags = {order: flags[panel, order] for order in all_orders[panel][index]
                           if (panel, order) in flags}
            counts = {order: event_count(edges, order, run[0], run[-1]) for order in local_flags}
            for order, count in counts.items():
                assert 0 <= count <= total
                absent[panel, order] *= Fraction(total - count, total)
            run_rows.append({
                "panel": panel, "run": index, "length": len(run), "type_size": size,
                "labelled_size": total,
                "order_occurrences": [
                    {"order": order, "probability": fractions(Fraction(count, total))}
                    for order, count in counts.items()
                ],
            })
            run_inputs.append((run, local_flags, counts, total))
    lower = []
    for key, edges in witness_edges.items():
        lower.append((key, max((1 - absent[a]) * (1 - absent[b]) for a, b in edges)))
    lower.sort(key=lambda row: (-row[1], row[0]))
    result = {
        "runs": run_rows,
        "flags_before_feasibility": len(flags),
        "nonzero_flags": sum(probability != 1 for probability in absent.values()),
        "candidate_keys_before_feasibility": len(witness_edges),
        "positive_keys": sum(probability > 0 for _, probability in lower),
        "key_lower_bounds": [
            {"key": key, "probability": fractions(probability)} for key, probability in lower
        ],
    }

    budget = Budget()
    try:
        combined = Counter({0: 1})
        for row, (run, local, counts, total) in zip(run_rows, run_inputs):
            flags_in_run, atomic_count = joint_run(run, local, counts, total, budget)
            row["projected_states"] = len(flags_in_run)
            row["atomic_count"] = atomic_count
            combined = convolve(combined, flags_in_run, budget)
        histogram = Counter()
        key_counts = Counter()
        for state, count in combined.items():
            hits = projected_score(state, witness_edges, flags)
            assert hits == paired_score(state, flags)
            panel_pairs = {(left, right) for _, left, right in hits}
            disjoint = any(len(set(first + second)) == 4 for first, second
                           in itertools.combinations(panel_pairs, 2))
            histogram[len(hits), disjoint] += count
            for key in hits:
                key_counts[key] += count
        trail_count = math.prod(row["labelled_size"] for row in run_rows)
        assert sum(histogram.values()) == trail_count
        for key, probability in lower:
            assert Fraction(key_counts[key], trail_count) >= probability
        states = len(combined)
        result.update(
            complete=True, labelled_packet_size=trail_count, projected_packet_states=states,
            histogram=[{"score": score, "disjoint": disjoint, "labelled_count": n,
                        "probability": fractions(Fraction(n, trail_count))}
                       for (score, disjoint), n in sorted(histogram.items())],
            key_probabilities=[{"key": key, "probability": fractions(Fraction(n, trail_count))}
                               for key, n in sorted(key_counts.items())],
        )
    except Capped as exc:
        result.update(complete=False, cap=str(exc))
    result["subsets"] = budget.subsets
    return result


def audit():
    cases = []
    for index, fixture in enumerate(FIXTURES):
        labels = sorted(set(fixture))
        relabel = dict(zip(labels, rng("tiny", index).sample(range(83), len(labels))))
        for sequence in (fixture, tuple(relabel[value] for value in fixture)):
            trails = list(unlabelled_trails(sequence))
            edges = bigrams(sequence)
            lift = math.prod(math.factorial(m) for m in edges.values())
            count = labelled_count(edges, sequence[0], sequence[-1], verify=True)
            assert count == len(trails) * lift
            orders = paths(edges)[:5]
            flags = {order: 1 << i for i, order in enumerate(orders)}
            expected = Counter()
            for trail in trails:
                have = set(zip(trail, trail[1:], trail[2:]))
                expected[sum(flag for order, flag in flags.items() if order in have)] += lift
            exact = {}
            for order in itertools.permutations(sorted(set(sequence)), 3):
                result = event_count(edges, order, sequence[0], sequence[-1])
                brute = sum(order in set(zip(trail, trail[1:], trail[2:])) for trail in trails)
                assert result == brute * lift
                if order in flags:
                    exact[order] = result
            actual, atomic = joint_run(sequence, flags, exact, count, Budget())
            assert expected == actual
            cases.append({"trails": len(trails), "labelled": count, "tested_orders": len(exact),
                          "projected": len(expected), "atomic": atomic})

    tiny_packets = (
        ((FIXTURES[5],), (FIXTURES[6],), (FIXTURES[7],), (FIXTURES[8],)),
        ((FIXTURES[6], FIXTURES[5]), (FIXTURES[5],), (FIXTURES[8],), (FIXTURES[5],)),
        ((FIXTURES[1],), (FIXTURES[2],), (FIXTURES[3],), (FIXTURES[4],)),
        ((FIXTURES[11],), (FIXTURES[9],), (FIXTURES[7],), (FIXTURES[6],)),
    )
    packets = []
    for packet in tiny_packets:
        expected = Counter()
        choices = [tuple(itertools.product(*(unlabelled_trails(run) for run in group)))
                   for group in packet]
        for trails in itertools.product(*choices):
            blocks = []
            starts = []
            for group in trails:
                full = ()
                eligible = []
                for block in group:
                    eligible.extend(range(len(full), len(full) + len(block) - 2))
                    full += block
                blocks.append(full)
                starts.append(eligible)
            found, _ = w056.scan(blocks, {3: starts})
            panel_pairs = {(left, right) for _, left, right in found[3]}
            disjoint = any(not set(first).intersection(second) for first, second
                           in itertools.combinations(panel_pairs, 2))
            expected[len(found[3]), disjoint] += 1
        result = packet_distribution(packet)
        assert result["complete"]
        actual = {(row["score"], row["disjoint"]): Fraction(**{
            k: row["probability"][k] for k in ("numerator", "denominator")
        }) for row in result["histogram"]}
        assert actual == {key: Fraction(n, sum(expected.values())) for key, n in expected.items()}
        packets.append({"trails": sum(expected.values()), "distinct_scores": len(expected),
                        "disjoint_supported": any(disjoint for _, disjoint in expected)})
    return {"tiny_runs": cases, "tiny_packets": packets}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("audit", "eye"))
    args = parser.parse_args()
    started = timestamp()
    clock = perf_counter()
    if args.stage == "audit":
        result = audit()
        name = "exact_audit.json"
    else:
        primary = json.loads((OUT / "eye.json").read_text(encoding="utf-8"))
        assert (OUT / "exact_audit.json").is_file()
        _, runs = maximal_runs()
        bodies = w056.read_eye_bodies()
        run_values = tuple(tuple(body[lo:hi] for lo, hi in spans) for body, spans in zip(bodies, runs))
        assert len(w056.scan(bodies, {3: run_starts(runs)})[0][3]) == primary["primary"]["score"]
        observed = primary["primary"]["score"]
        result = packet_distribution(run_values)
        result["observed_score"] = observed
        result["panel_order"] = w056.ORDER
        if result["complete"]:
            histogram = result["histogram"]
            n = sum(row["labelled_count"] for row in histogram if row["score"] >= observed)
            result["inclusive_tail"] = fractions(Fraction(n, result["labelled_packet_size"]))
            n = sum(row["labelled_count"] for row in histogram if row["disjoint"])
            result["probability_of_disjoint"] = fractions(Fraction(n, result["labelled_packet_size"]))
        name = "exact_eye.json"
    result.update(started_utc=started, finished_utc=timestamp(), elapsed_seconds=perf_counter() - clock)
    dump(name, result)
    print(name, {k: result[k] for k in ("complete", "cap", "inclusive_tail", "elapsed_seconds")
                 if k in result})


if __name__ == "__main__":
    main()
