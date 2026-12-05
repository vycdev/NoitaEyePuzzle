"""Count palette-legal Euler controls from both ends of each frozen suffix."""

from collections import Counter, defaultdict
from functools import reduce
from itertools import product, permutations
from math import factorial, log10, prod
import signal
from time import process_time

import replay
import samples
from model import (
    BULK, KEYS, MUTABLE, OUT, PREFIX, RADIX, decode, decode_terms, hamming,
    read, utc, write,
)

MIN_DISTANCE = (MUTABLE + 3) // 4
NODE_CAP = 1_000_000
UNION_CAP = 100_000
CPU_CAP = 600


class Capped(RuntimeError):
    pass


class FamilyCap(RuntimeError):
    pass


def expire(_signal, _frame):
    raise FamilyCap("600 CPU-second family cap")


def edge_inventory(trail, backwards=False):
    edges = Counter(zip(trail, trail[1:]))
    neighbors = defaultdict(list)
    for u, v in edges:
        if backwards:
            neighbors[v].append(u)
        else:
            neighbors[u].append(v)
    return edges, neighbors


def forward_paths(trail, left_glyph, first_plain, key, charts, radix, size):
    k, a, b, _ = key
    edges, adjacent = edge_inventory(trail)
    end = trail[-1]
    result = set()
    path = [trail[0]]
    visits = 0

    def visit(older, last, p):
        nonlocal visits
        visits += 1
        if visits > NODE_CAP:
            raise Capped("forward traversal node cap")
        if len(path) == len(trail):
            assert last == end
            result.add(tuple(path))
            return
        shift = -(k + a * p + b * older + last * last)
        for now in adjacent[last]:
            edge = (last, now)
            if edges[edge] == 0:
                continue
            letter = (charts[last].index(now) + shift) % radix
            if letter >= size:
                continue
            path.append(now)
            edges[edge] -= 1
            visit(last, now, letter)
            edges[edge] += 1
            path.pop()

    visit(left_glyph, trail[0], first_plain)
    return result, visits


def reverse_paths(trail, left_glyph, first_plain, key, charts, radix, size):
    k, a, b, _ = key
    inverse = pow(a % radix, -1, radix)
    edges, incoming = edge_inventory(trail, backwards=True)
    result = set()
    visits = 0
    start, terminal = trail[0], trail[-1]
    path = [terminal]

    def visit(last, now, current_plain):
        nonlocal visits
        visits += 1
        if visits > NODE_CAP:
            raise Capped("reverse traversal node cap")
        residual = charts[last].index(now) - k - last * last - current_plain
        if len(path) == len(trail):
            assert last == start
            if ((residual - b * left_glyph) * inverse) % radix == first_plain:
                result.add(tuple(reversed(path)))
            return
        for older in incoming[last]:
            edge = (older, last)
            if edges[edge] == 0:
                continue
            predecessor = ((residual - b * older) * inverse) % radix
            if predecessor >= size:
                continue
            path.append(older)
            edges[edge] -= 1
            visit(older, last, predecessor)
            edges[edge] += 1
            path.pop()

    for last in incoming[terminal]:
        edge = last, terminal
        edges[edge] -= 1
        path.append(last)
        for p in range(size):
            visit(last, terminal, p)
        path.pop()
        edges[edge] += 1
    return result, visits


def bareiss(matrix):
    n = len(matrix)
    if n == 0:
        return 1
    m = [row[:] for row in matrix]
    prior, sign = 1, 1
    for i in range(n - 1):
        if not m[i][i]:
            below = next((k for k in range(i + 1, n) if m[k][i]), None)
            if below is None:
                return 0
            m[i], m[below] = m[below], m[i]
            sign = -sign
        pivot = m[i][i]
        for j in range(i + 1, n):
            value = m[j][i]
            for k in range(i + 1, n):
                m[j][k], remainder = divmod(pivot * m[j][k] - value * m[i][k], prior)
                assert remainder == 0
            m[j][i] = 0
        prior = pivot
    return m[-1][-1] * sign


def modular_det(matrix, prime):
    m = [[entry % prime for entry in row] for row in matrix]
    result = 1
    for i in range(len(m)):
        pivot_row = next((j for j in range(i, len(m)) if m[j][i]), None)
        if pivot_row is None:
            return 0
        if pivot_row != i:
            m[i], m[pivot_row] = m[pivot_row], m[i]
            result = -result
        pivot = m[i][i]
        result = (result * pivot) % prime
        inv = pow(pivot, -1, prime)
        for j in range(i + 1, len(m)):
            if m[j][i]:
                coefficient = m[j][i] * inv % prime
                for k in range(i + 1, len(m)):
                    m[j][k] = (m[j][k] - coefficient * m[i][k]) % prime
    return result % prime


def primes():
    value = 2_147_483_647
    while True:
        factor = 3
        while factor * factor <= value and value % factor:
            factor += 2
        if factor * factor > value:
            yield value
        value -= 2


def trail_count(trail):
    if len(trail) == 1:
        return 1
    edges = Counter(zip(trail, trail[1:]))
    out = Counter(trail[:-1])
    root = trail[-1]
    vertices = sorted(set(trail) - {root})
    matrix = [[out[u] - edges[u, v] if u == v else -edges[u, v] for v in vertices] for u in vertices]
    trees = bareiss(matrix)
    bound = prod(out[v] for v in vertices)
    assert 0 < trees <= bound
    checked = 1
    for prime in primes():
        assert trees % prime == modular_det(matrix, prime)
        checked *= prime
        if checked > bound:
            break
    numerator = trees * prod(factorial(out[v] - 1 + (v == root)) for v in set(trail))
    denominator = prod(map(factorial, edges.values()))
    quotient, remainder = divmod(numerator, denominator)
    assert not remainder and quotient >= 1
    return quotient


def continued_lower_bound(parent, witness):
    changed = 0
    cuts = []
    for old, new in zip(parent, witness):
        edge = PREFIX
        while changed < MIN_DISTANCE and edge < len(new) - 1:
            edge += 1
            changed += old[edge] != new[edge]
        cuts.append(edge)
    assert changed == MIN_DISTANCE
    branches = [trail_count(body[cut:]) for body, cut in zip(witness, cuts)]
    return prod(branches), cuts


def tiny_control():
    radix, size = 3, 2
    charts = replay.charts_for(radix)
    tested = 0
    all_trails, legal_trails = 0, 0
    for suffix in product(range(radix + 1), repeat=5):
        original = (2, *suffix)
        if any(u == v for u, v in zip(original, original[1:])):
            continue
        target = Counter(zip(original, original[1:]))
        literal = set()
        for middle in set(permutations(original[1:-1])):
            proposal = (original[0], *middle, original[-1])
            if Counter(zip(proposal, proposal[1:])) == target:
                literal.add(proposal)
        count = trail_count(original)
        assert count == len(literal)
        all_trails += count
        for k, a, b, first in product(range(radix), (1, -1), (1, 2), range(size)):
            key = (k, a, b, first)
            forward, _ = forward_paths(original, 1, first, key, charts, radix, size)
            reverse, _ = reverse_paths(original, 1, first, key, charts, radix, size)
            expected = set()
            for trial in literal:
                p = first
                for t in range(1, len(trial)):
                    older = trial[t - 2] if t > 1 else 1
                    options = [q for q in range(size)
                               if charts[trial[t - 1]][(q + k + a * p + b * older
                                                       + trial[t - 1]**2) % radix] == trial[t]]
                    if not options:
                        break
                    assert len(options) == 1
                    p = options[0]
                else:
                    expected.add(trial)
            assert forward == reverse == expected
            legal_trails += len(expected)
            tested += 1
    return {"tiny_key_tapes": tested, "tiny_euler_trails": all_trails,
            "tiny_legal_trails": legal_trails}


def distance_counts(body, trails):
    return Counter(sum(a != b for a, b in zip(body, trial)) for trial in trails)


def far_total(histograms):
    def combine(left, right):
        weights = Counter()
        for p, n in left.items():
            for q, m in right.items():
                weights[min(p + q, MIN_DISTANCE)] += n * m
        return weights
    return reduce(combine, histograms, Counter({0: 1}))[MIN_DISTANCE]


def locate_prefix_keys(parent):
    prefixes = [body[:PREFIX + 1] for body in parent]
    terms = [decode_terms(prefix) for prefix in prefixes]
    candidates = {}
    for key in KEYS:
        prefixes_plain = []
        for term in terms:
            text = decode(term, key)
            if text is None:
                break
            prefixes_plain.append(text)
        else:
            candidates[key] = prefixes_plain
    assert candidates == replay.independent_census(prefixes)
    return candidates


def count_case(label, parent, decoy):
    samples.check_null(parent, decoy)
    charts = replay.charts_for(RADIX)
    suffixes = [body[PREFIX:] for body in parent]
    keys = locate_prefix_keys(parent)
    raw_counts = [trail_count(body) for body in suffixes]
    raw_total = prod(raw_counts)
    lower, cuts = continued_lower_bound(parent, decoy)
    assert 1 <= lower <= raw_total
    checked_paths = Counter()
    union = set()
    union_exact = True
    key_weight, details = 0, []
    for key, prefix_text in sorted(keys.items()):
        branches, histograms = [], []
        for cipher_prefix, plain_prefix, suffix in zip(parent, prefix_text, suffixes):
            older = cipher_prefix[PREFIX - 1]
            args = suffix, older, plain_prefix[-1], key, charts, RADIX, 29
            alternatives, forward = forward_paths(*args)
            backwards, reverse = reverse_paths(*args)
            assert backwards == alternatives
            checked_paths.update(forward=forward, reverse=reverse, legal=len(alternatives))
            for path in alternatives:
                wire = cipher_prefix[:PREFIX] + list(path)
                plain = decode(decode_terms(wire), key)
                assert plain is not None
                assert replay.emit(plain, key, charts=charts) == wire
                assert Counter(zip(path, path[1:])) == Counter(zip(suffix, suffix[1:]))
            branches.append(sorted(alternatives))
            histograms.append(distance_counts(suffix, alternatives))
        qualifying = far_total(histograms)
        key_weight += qualifying
        details.append({"key": key, "legal_suffix_counts": [len(group) for group in branches],
                        "distance_qualified": qualifying})
        if qualifying == 0:
            continue
        raw_product = prod(map(len, branches))
        if union_exact and checked_paths["union_products"] + raw_product <= UNION_CAP:
            for packet in product(*branches):
                if hamming(suffixes, packet) >= MIN_DISTANCE:
                    union.add(packet)
            checked_paths["union_products"] += raw_product
        else:
            union_exact = False
    possible = len(union) if union_exact else key_weight
    bound_log10 = min(0.0, log10(possible) - log10(lower)) if possible else None
    bound_remaining = (min(0.0, log10(possible) - log10(lower - 1))
                       if possible and lower > 1 else None)
    if union_exact and union:
        for packet in union:
            trial = [body[:PREFIX] + list(path) for body, path in zip(parent, packet)]
            samples.check_null(parent, trial)
    return {
        "status": "complete", "label": label, "prefix_keys": len(keys), "details": details,
        "distinct_euler_counts_by_body": raw_counts, "distinct_euler_packets": raw_total,
        "distance_acceptance_lower_count": lower, "lower_count_cut_indices": cuts,
        "distance_qualified_key_packet_pairs": key_weight,
        "distance_qualified_distinct_legal_packets": len(union) if union_exact else None,
        "log10_upper_probability_any_legal_first_null": bound_log10,
        "log10_upper_probability_any_legal_second_null": bound_remaining,
        "nodes": dict(checked_paths),
    }


def main():
    before = process_time()
    signal.signal(signal.SIGPROF, expire)
    signal.setitimer(signal.ITIMER_PROF, CPU_CAP)
    rows = []
    try:
        tiny = tiny_control()
        plants = read(BULK / "development.json")
        for i, plant in enumerate(plants, 1):
            parent = plant["wire"]
            decoy = samples.null_wire(parent, [parent], ("support-count", i))["wire"]
            try:
                rows.append(count_case(f"development-{i}", parent, decoy))
            except Capped as exc:
                rows.append({"status": "unknown", "label": f"development-{i}", "error": str(exc)})
        clauses = BULK / "closed_clause_control.json"
        if clauses.is_file():
            case = read(clauses)
            try:
                rows.append(count_case("authored-clause-reorder", case["wire_plant"],
                                       case["wire_control"]))
            except Capped as exc:
                rows.append({"status": "unknown", "label": "authored-clause-reorder", "error": str(exc)})
    except FamilyCap as exc:
        rows.append({"status": "unknown", "error": str(exc)})
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    write(OUT / "euler_support.json", {
        "utc": utc(), "cpu_seconds": process_time() - before, "distance": MIN_DISTANCE,
        "tiny": locals().get("tiny"), "parents": rows,
    })


if __name__ == "__main__":
    main()
