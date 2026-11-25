"""Independent observation and finite matching checks for step 1770."""

from collections import defaultdict
from itertools import permutations
from math import factorial, log2
from random import Random

from rn1770_measure import ARMS, WINDOWS, bit_bounds, candidate_sites, measure, prune
from rr1769_measure import N, SITES, occurrences


def trie_hits(cipher, window):
    groups = defaultdict(set)
    for i, body in enumerate(cipher):
        for depth in range(window):
            groups[tuple(body[:depth + 1])].add(i)
    hits = defaultdict(list)
    for prefix, members in groups.items():
        hits[prefix[-1]].append((len(prefix) - 1, sum(1 << i for i in members)))
    return hits


def domain_oracle(hits, window, arm):
    out = []
    for glyph in range(N):
        readers_possible = [set((s + t) % N for s in SITES)
                            for t, _ in hits.get(glyph, ()) if t < window]
        if len(readers_possible) < 2:
            domain = set(range(N))
        elif arm == 'strict':
            domain = set.intersection(*readers_possible)
        else:
            domain = set.union(*(set.intersection(*(readers_possible[:i] + readers_possible[i + 1:]))
                                 for i in range(len(readers_possible))))
        out.append(domain)
    return out


def audit_packet(cipher, nodes, grid, reset, rename_seed):
    hits = occurrences(cipher, nodes)
    independent = trie_hits(cipher, max(WINDOWS))
    assert {g: sorted(v) for g, v in hits.items()} == {g: sorted(v) for g, v in independent.items()}
    mapping = Random(rename_seed).sample(range(N), N)
    renamed = occurrences([[mapping[g] for g in body] for body in cipher], nodes)
    renamed_reset = [mapping[g] for g in reset]
    rows = []
    for window in WINDOWS:
        for arm in ARMS:
            summary, raw, kept, _, _ = measure(hits, window, arm, grid, reset)
            check, raw_renamed, kept_renamed, _, _ = measure(renamed, window, arm, grid, renamed_reset)
            assert all(summary[k] == check[k] for k in summary if k != 'bits')
            if kept is not None:
                assert all(abs(a - b) < 1e-9 for a, b in zip(summary['bits'], check['bits'], strict=True))
                assert kept == [kept_renamed[mapping[g]] for g in range(N)]
            assert raw == [raw_renamed[mapping[g]] for g in range(N)] == domain_oracle(independent, window, arm)
            rows.append(summary)
    return rows


def finite_matching_checks():
    """Compare every three-card graph and 200 four-card graphs to exhaustive assignments."""
    rng = Random(1770)
    checked = 0
    for n, graphs in ((3, range(1 << 9)), (4, [rng.getrandbits(16) for _ in range(200)])):
        assignments = list(permutations(range(n)))
        for flags in graphs:
            domains = [frozenset(s for s in range(n) if flags & (1 << (g * n + s))) for g in range(n)]
            counts = [sum(s in domain for s, domain in zip(assignment, domains, strict=True))
                      for assignment in assignments]
            exact = [assignment for assignment, count in zip(assignments, counts, strict=True) if count == n]
            size, kept = prune(domains)
            assert size == max(counts)
            if exact:
                assert kept == [set(assignment[g] for assignment in exact) for g in range(n)]
                lower, upper = bit_bounds(kept)
                answer = log2(factorial(n) / len(exact))
                assert lower - 1e-9 <= answer <= upper + 1e-9
            else:
                assert kept is None
            checked += 1
    return checked


def audit_eye_inputs(cipher, nodes, grid, window, arm, raw):
    hits = occurrences(cipher, nodes)
    assert candidate_sites(hits, window, arm, grid)[0] == raw
    assert domain_oracle(trie_hits(cipher, window), window, arm) == raw
