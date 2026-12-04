"""Count possible matched Euler trails and audit the distance rejection step."""

import argparse
import itertools
import math
import time
from collections import Counter, defaultdict
from fractions import Fraction

from protocol import BULK, MUTABLE, OUT, read, rng_for, utc, write
from cases import EulerSampler, alternative_exists, reachable_undirected
from verify import edge_counts


def determinant(matrix):
    """Fraction-free elimination for the directed tree cofactor."""
    if not matrix:
        return 1
    table = [row[:] for row in matrix]
    sign, prior = 1, 1
    for t in range(len(table) - 1):
        pivot = next((row for row in range(t, len(table)) if table[row][t]), None)
        if pivot is None:
            return 0
        if pivot != t:
            table[t], table[pivot] = table[pivot], table[t]
            sign = -sign
        for i in range(t + 1, len(table)):
            for j in range(t + 1, len(table)):
                numerator = table[i][j] * table[t][t] - table[i][t] * table[t][j]
                table[i][j], remainder = divmod(numerator, prior)
                assert not remainder
            table[i][t] = 0
        prior = table[t][t]
    return sign * table[-1][-1]


def count_trails(trail):
    end = trail[-1]
    counts = edge_counts(trail)
    degrees = Counter(trail[:-1])
    vertices = sorted(set(trail) - {end})
    laplacian = [[degrees[x] - counts[x, x] if x == y else -counts[x, y]
                  for y in vertices] for x in vertices]
    trees = determinant(laplacian)
    orders = math.prod(math.factorial(degrees[x] - int(x != end)) for x in set(trail))
    relabelings = math.prod(math.factorial(count) for count in counts.values())
    distinct, remainder = divmod(trees * orders, relabelings)
    assert trees > 0 and distinct > 0 and not remainder
    return distinct


def exact_distances(original):
    remaining = edge_counts(original)
    choices = defaultdict(list)
    for left, right in sorted(remaining):
        choices[left].append(right)
    distribution = Counter()

    def visit(t, current, mismatches):
        if t == len(original):
            assert current == original[-1]
            distribution[mismatches] += 1
            return
        outgoing = [right for right in choices[current] if remaining[current, right]]
        for right in outgoing:
            edge = (current, right)
            remaining[edge] -= 1
            if len(outgoing) == 1 or reachable_undirected(remaining, right, original[-1]):
                visit(t + 1, right, mismatches + (right != original[t]))
            remaining[edge] += 1

    visit(1, original[0], 0)
    return distribution


def tiny_check():
    checked = 0
    for size in range(1, 9):
        groups = defaultdict(list)
        for trail in itertools.product(range(3), repeat=size):
            if any(a == b for a, b in zip(trail, trail[1:])):
                continue
            signature = trail[0], trail[-1], tuple(sorted(edge_counts(trail).items()))
            groups[signature].append(trail)
        for trails in groups.values():
            for path in trails:
                assert count_trails(path) == len(trails)
                expected = Counter(sum(a != b for a, b in zip(path, trial)) for trial in trails)
                assert exact_distances(path) == expected
                checked += 1
    return checked


def run_arm(packet, kind, ticket):
    trails = [body[24:] if kind == "euler24" else body[47:-11] for body in packet]
    counts = [count_trails(trail) for trail in trails]
    assert [count > 1 for count in counts] == [alternative_exists(trail) for trail in trails]
    exact = {}
    for body_index, (path, count) in enumerate(zip(trails, counts)):
        if count <= 128:
            distribution = exact_distances(path)
            assert sum(distribution.values()) == count and distribution[0] == 1
            exact[body_index] = dict(distribution)
    samplers = [EulerSampler(trail) for trail in trails]
    rng = rng_for("control-space", ticket, kind)
    changed, joint, eligible_movement, distance_met = [], 0, 0, 0
    for _ in range(256):
        distances = [sum(a != b for a, b in zip(path, sampler.draw(rng)))
                     for path, sampler in zip(trails, samplers)]
        moves = all(distance > 0 for count, distance in zip(counts, distances) if count > 1)
        total = sum(distances)
        at_threshold = 4 * total >= MUTABLE[kind]
        changed.append(total)
        eligible_movement += moves
        distance_met += at_threshold
        joint += at_threshold and (moves or kind == "euler24")
    p_move = math.prod(Fraction(n - 1, n) for n in counts if n > 1)
    return {"counts": counts, "exact_small_distance_censuses": exact,
            "log2_packet_space": math.fsum(math.log2(count) for count in counts),
            "all_eligible_move_probability": str(p_move),
            "all_eligible_move_probability_float": float(p_move),
            "first_draw_distance_range": [min(changed), max(changed)],
            "all_eligible_move_first_draws": eligible_movement,
            "distance_met_first_draws": distance_met, "accepted_first_draws": joint}


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    started = utc()
    cpu = time.process_time()
    tiny = tiny_check()
    rows = {}
    for ticket, case in read(BULK / "development.json")["tickets"].items():
        if case["kind"] == "plant":
            rows[ticket] = {kind: run_arm(case["cipher"], kind, ticket)
                            for kind in ("euler24", "euler48tail12")}
    write(OUT / "euler_space.json", {"started_utc": started, "finished_utc": utc(),
                                    "cpu_seconds": time.process_time() - cpu, "tiny_distinct_trails": tiny,
                                    "first_draws_per_ticket_per_arm": 256, "plants": rows})
    print("Euler trail spaces and first-draw acceptance audited", flush=True)


if __name__ == "__main__":
    main()
