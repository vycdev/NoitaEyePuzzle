"""Reconcile sampled relocation with exact position-specific trail counts."""

import argparse
import itertools
import json
import math
import sys
from collections import Counter, defaultdict, deque
from fractions import Fraction
from pathlib import Path
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))

from work.W056.replay import physical_bodies
from work.W250.conditional_power import Present
from work.W250.exact import event_count, fractions, labelled_count
from work.W250.oracle import FIXTURES, unlabelled_trails
from work.W250.screen import OUT, bigrams, dump, rng, timestamp


class Capped(RuntimeError):
    pass


def unlabelled_count(edges, first, last):
    labelled = labelled_count(edges, first, last, verify=True)
    duplicates = math.prod(math.factorial(m) for m in edges.values())
    size, remainder = divmod(labelled, duplicates)
    assert remainder == 0
    return size


def count_position(sequence, order, offset, deadline):
    """Reserve one copy of each motif edge and count prefix/suffix completions."""
    if offset > len(sequence) - offset - 3:
        sequence = sequence[::-1]
        order = order[::-1]
        offset = len(sequence) - offset - 3
    a, b, c = order
    edges = bigrams(sequence)
    if not edges[a, b] or not edges[b, c]:
        return 0, 0
    edges[a, b] -= 1
    edges[b, c] -= 1
    outgoing, incoming = defaultdict(list), defaultdict(list)
    for (u, v), m in edges.items():
        if m:
            outgoing[u].append(v)
            incoming[v].append(u)
    distance = {a: 0}
    frontier = deque([a])
    while frontier:
        current = frontier.popleft()
        for before in incoming[current]:
            if before not in distance:
                distance[before] = distance[current] + 1
                frontier.append(before)

    nodes = 0
    cache = {}
    ordered_edges = tuple(edges)

    def visit(cur, left):
        nonlocal nodes
        nodes += 1
        if nodes > 2_000_000 or perf_counter() > deadline:
            raise Capped(f"{nodes} compatible-prefix visits")
        if distance.get(cur, left + 1) > left:
            return 0
        if left == 0:
            assert cur == a
            signature = tuple(edges[edge] for edge in ordered_edges)
            if signature not in cache:
                cache[signature] = unlabelled_count(edges, c, sequence[-1])
            return cache[signature]
        count = 0
        for nxt in outgoing[cur]:
            if edges[cur, nxt]:
                edges[cur, nxt] -= 1
                count += visit(nxt, left - 1)
                edges[cur, nxt] += 1
        return count

    return visit(sequence[0], offset), nodes


def audit():
    cases = []
    for i, original in enumerate(FIXTURES):
        labels = sorted(set(original))
        chart = dict(zip(labels, rng("position-tiny", i).sample(range(83), len(labels))))
        for body in (original, tuple(chart[v] for v in original)):
            exact = tuple(unlabelled_trails(body))
            counts = Counter((start, trail[start:start + 3]) for trail in exact
                             for start in range(len(trail) - 2)
                             if len(set(trail[start:start + 3])) == 3)
            checked = 0
            for order in itertools.permutations(sorted(set(body)), 3):
                for position in range(len(body) - 2):
                    count, _ = count_position(body, order, position, float("inf"))
                    assert count == counts[position, order]
                    checked += 1
            cases.append({"trails": len(exact), "location_order_checks": checked})
    return {"tiny": cases}


def eye():
    original = json.loads((OUT / "eye.json").read_text(encoding="utf-8"))
    assert len(original["witnesses"]) == 1
    witness = original["witnesses"][0]
    assert len(witness["occurrences"]) == 1
    bodies = physical_bodies()
    panels = [original["panel_order"].index(name) for name in witness["bodies"]]
    occurrence = witness["occurrences"][0]
    deadline = perf_counter() + 180
    records = []
    for panel, start, order in zip(panels, occurrence["starts"], occurrence["orders"]):
        order = tuple(order)
        lo, hi = next((lo, hi) for lo, hi in original["runs"][panel] if lo <= start and start + 3 <= hi)
        sequence = bodies[panel][lo:hi]
        assert sequence[start - lo:start - lo + 3] == order
        table = bigrams(sequence)
        denominator = labelled_count(table, sequence[0], sequence[-1], verify=True)
        presence = Fraction(event_count(table, order, sequence[0], sequence[-1]), denominator)
        size = unlabelled_count(table, sequence[0], sequence[-1])
        record = {"panel": panel, "run": (lo, hi), "order": order, "start": start, "type_size": size,
                  "anywhere_probability": fractions(presence)}
        try:
            count, visits = count_position(sequence, order, start - lo, deadline)
        except Capped as exc:
            record.update(position_cap=str(exc))
        else:
            fixed = Fraction(count, size)
            assert 0 < fixed <= presence
            record.update(prefix_visits=visits, fixed_position_probability=fractions(fixed),
                          conditional_position_probability=fractions(fixed / presence))
            if panel == 4:
                exact_trails = tuple(unlabelled_trails(sequence))
                assert len(exact_trails) == size
                exact_locations = Counter(i + lo for trail in exact_trails for i in range(len(trail) - 2)
                                          if trail[i:i + 3] == order)
                assert exact_locations[start] == count
                assert Fraction(sum(exact_locations.values()), size) == presence
                record["independent_location_counts"] = sorted(exact_locations.items())
        stream = rng("mobility-present", panel)
        conditional = Present(sequence, ((0, len(sequence)),), tuple(range(len(sequence) - 2)), order)
        assert conditional.probability == presence
        locations = Counter()
        for _ in range(4096):
            sample, _ = conditional.draw(stream)
            assert bigrams(sample) == table and sample[0] == sequence[0] and sample[-1] == sequence[-1]
            where = [i + lo for i in range(len(sample) - 2) if sample[i:i + 3] == order]
            assert len(where) == 1
            locations[where[0]] += 1
        record["conditional_location_draws"] = sorted(locations.items())
        record["conditional_sample_at_observed"] = locations[start]
        if "conditional_position_probability" in record:
            probability = record["conditional_position_probability"]["decimal"]
            deviation = abs(locations[start] - 4096 * probability)
            sd = math.sqrt(4096 * probability * (1 - probability))
            assert deviation <= 6 * sd
            record["standardized_retention_deviation"] = deviation / sd
        records.append(record)
    return {"legs": records}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("audit", "eye"))
    args = parser.parse_args()
    started = timestamp()
    clock = perf_counter()
    result = {"audit": audit, "eye": eye}[args.stage]()
    result.update(started_utc=started, finished_utc=timestamp(), elapsed_seconds=perf_counter() - clock)
    dump(f"position_{args.stage}.json", result)
    print(args.stage, result["elapsed_seconds"])


if __name__ == "__main__":
    main()
