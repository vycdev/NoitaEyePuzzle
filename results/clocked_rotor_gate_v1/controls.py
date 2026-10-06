"""Synthetic controls for the phase-clocked 83-cycle output model.

No Eye data is imported.  For c_i = x^{-1}(i + q_i), the observable
constraint is x(c_i)-i in Q, with x a bijection and |Q| <= K.
"""
from itertools import permutations, combinations
import random


def occurrence_phases(streams, n):
    phases = [set() for _ in range(n)]
    for body in streams:
        for i, c in enumerate(body):
            phases[c].add(i % n)
    return phases


def residual_sets(streams, n):
    """For label a, R_a contains -i for every reset-body occurrence at i."""
    sets = [set() for _ in range(n)]
    for body in streams:
        for i, c in enumerate(body):
            sets[c].add((-i) % n)
    return sets


def triple_bound(sets, labels, n):
    """Exact minimum union size over distinct unknown coordinates x(a)."""
    a, b, c = labels
    best = n
    for s in range(1, n):
        shifted_b = {(r+s) % n for r in sets[b]}
        for t in range(1, n):
            if t == s:
                continue
            union = sets[a] | shifted_b | {(r+t) % n for r in sets[c]}
            best = min(best, len(union))
    return best


def frozen_top_triple_bound(streams, n):
    sets = residual_sets(streams, n)
    # Protocol tie-break: descending residual-set size, then ascending label.
    chosen = tuple(sorted(range(n), key=lambda a: (-len(sets[a]), a))[:3])
    return chosen, triple_bound(sets, chosen, n)


def domains_for_q(phases, q, n):
    """Allowed x(a) residues: intersection over r in R_a of (Q+r)."""
    return [set.intersection(*( {(v+r) % n for v in q} for r in rs))
            if rs else set(range(n)) for rs in phases]


def covers_distinct(domains):
    """Bipartite matching check: can each listed label receive unique x(a)?"""
    owner = {}
    def augment(a, seen):
        for v in sorted(domains[a]):
            if v in seen:
                continue
            seen.add(v)
            if v not in owner or augment(owner[v], seen):
                owner[v] = a
                return True
        return False
    return all(augment(a, set()) for a in range(len(domains)))


def encode(plaintext, x, q, n):
    inv = [0] * n
    for c, phase in enumerate(x):
        inv[phase] = c
    return [inv[(i + q[p % len(q)]) % n] for i, p in enumerate(plaintext)]


def valid(streams, x, q, n, k):
    return (len(x) == n and sorted(x) == list(range(n)) and
            len(set(q)) <= k and
            all((x[c]-i) % n in set(q) for body in streams
                for i, c in enumerate(body)))


def small_exhaustive():
    # Exhaustively enumerate every bijection and Q (up to size two) for n=5.
    n, k = 5, 2
    xs = list(permutations(range(n)))
    qsets = [q for size in range(1, k+1)
             for q in combinations(range(n), size)]
    checked = 0
    for x in xs:
        for q in qsets:
            # All plaintext strings of length n over two symbols.
            for plain in product(range(2), repeat=n):
                stream = [encode(plain, x, q, n)]
                assert valid(stream, x, q, n, k)
                phases = occurrence_phases(stream, n)
                dom = domains_for_q(phases, q, n)
                assert all(x[a] in dom[a] for a in range(n))
                assert covers_distinct(dom)
                # For every label triple, compare the optimized formula with
                # a literal enumeration of all distinct coordinate triples.
                rs = residual_sets(stream, n)
                for tri in combinations(range(n), 3):
                    literal = min(len(rs[tri[0]] | {(r+s)%n for r in rs[tri[1]]} |
                                    {(r+t)%n for r in rs[tri[2]]})
                                  for s in range(1, n) for t in range(1, n)
                                  if s != t)
                    assert triple_bound(rs, tri, n) == literal
                checked += 1
    return checked


def plant83():
    n, k = 83, 30
    rng = random.Random(20261006)
    x = list(range(n)); rng.shuffle(x)
    q = rng.sample(range(n), 27)
    # Eight reset bodies, 114 positions each. The solver/control checker is
    # given streams and Q only; x is retained in this function for validation.
    bodies = []
    for b in range(8):
        plain = [rng.randrange(len(q)) for _ in range(114)]
        bodies.append(encode(plain, x, q, n))
    assert valid(bodies, x, q, n, k)
    phases = occurrence_phases(bodies, n)
    dom = domains_for_q(phases, q, n)
    observed = [a for a, rs in enumerate(phases) if rs]
    assert all(x[a] in dom[a] for a in observed)
    assert covers_distinct([dom[a] for a in observed])
    chosen, lower_bound = frozen_top_triple_bound(bodies, n)
    assert lower_bound <= len(q)
    return {"labels_observed": len(observed),
            "phase_occurrences": sum(map(len, phases)),
            "frozen_top_three_labels": chosen,
            "three_label_lower_bound": lower_bound,
            "planted_Q_size": len(q),
            "planted_key_satisfies_translation_domains": True,
            "observed_label_matching_exists": True}


from itertools import product


if __name__ == '__main__':
    print({"small_exhaustive_cases": small_exhaustive(),
           "83_label_plant": plant83(),
           "scope": "synthetic only"})
