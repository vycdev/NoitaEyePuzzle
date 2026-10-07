"""Diagnostic for a body-offset-invariant pair-difference relaxation (N=83)."""
import itertools
import random

N = 83
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119)
SEED = 2026100608


def difference_cover(seed=SEED, cap=30):
    """Find a deterministic seeded set Q with Q-Q=Z_83; fail if none found."""
    rng = random.Random(seed)
    # Randomized greedy restarts; return the first complete difference basis.
    for _ in range(20000):
        q = {rng.randrange(N)}
        while len(q) < cap:
            covered = {(a-b) % N for a in q for b in q}
            missing = set(range(N)) - covered
            if not missing:
                return sorted(q)
            best, gain = None, -1
            candidates = list(set(range(N)) - q)
            rng.shuffle(candidates)
            for c in candidates:
                newgain = sum(1 for d in missing
                              if (c-d) % N in q or (d+c) % N in q)
                if newgain > gain:
                    best, gain = c, newgain
            if not gain:
                break
            q.add(best)
    raise AssertionError("No <=30 difference basis found")


def encode_positive(rng):
    """Generate all eight bodies from a true bijective x and shared q."""
    x = list(range(N)); rng.shuffle(x)
    invx = [x.index(y) for y in range(N)]
    support = rng.sample(range(N), 24)
    # Cycle through the sampled support so the image has exactly 24 values.
    q = [support[p % len(support)] for p in range(N)]
    delta = [rng.randrange(N) for _ in LENGTHS]
    plaintext = [[rng.randrange(N) for _ in range(n)] for n in LENGTHS]
    cipher = [[invx[(i + delta[b] + q[p]) % N]
               for i, p in enumerate(row)] for b, row in enumerate(plaintext)]
    assert len(set(x)) == N and len(set(q)) <= 24
    assert all(x[c] == (i + delta[b] + q[plaintext[b][i]]) % N
               for b, row in enumerate(cipher) for i, c in enumerate(row))
    return x, support, delta, plaintext, cipher


def pair_projection_pass(rows, q):
    """Necessary pair-difference relaxation; retain all label/body pairs."""
    dq = {(a-b) % N for a in q for b in q}
    for row in rows:
        positions = [[] for _ in range(N)]
        for i, label in enumerate(row):
            positions[label].append(i % N)
        for pos in positions:
            for i, j in itertools.combinations(pos, 2):
                if (i-j) % N not in dq:
                    return False
    return True


def main():
    q = difference_cover()
    dq = {(a-b) % N for a in q for b in q}
    assert len(q) <= 30 and len(dq) == N
    rng = random.Random(SEED)
    _, planted_q, _, _, positive_cipher = encode_positive(rng)
    assert len(planted_q) == 24
    assert pair_projection_pass(positive_cipher, q)
    # These settings are frozen before generating the uniform surrogates.
    surrogate_count, seed = 8, SEED + 1
    null_rng = random.Random(seed)
    null_passes = []
    for _ in range(surrogate_count):
        null = [[null_rng.randrange(N) for _ in range(n)] for n in LENGTHS]
        null_passes.append(pair_projection_pass(null, q))
    assert all(null_passes)
    witnesses = {}
    for a in q:
        for b in q:
            witnesses.setdefault((a-b) % N, [a, b])
    assert len(witnesses) == N
    print({"status": "PASS", "seed": SEED, "difference_basis": q,
           "difference_witnesses": [witnesses[d] for d in range(N)],
           "difference_basis_size": len(q),
           "difference_coverage": len(dq), "planted_q_size": len(planted_q),
           "positive_bodies": len(positive_cipher), "fixed_surrogate_count": surrogate_count,
           "surrogate_seed": seed, "uniform_surrogate_passes": null_passes,
           "diagnostic": "pair projection is mathematically vacuous: a <=30 Q has all 83 differences"})

if __name__ == "__main__":
    main()

