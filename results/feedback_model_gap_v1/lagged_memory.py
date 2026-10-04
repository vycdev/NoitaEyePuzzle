"""Synthetic, key-independent support bounds for lagged affine plaintext memory.

Model after a d-symbol reset: q[i] = c[i] + beta*q[i-d] + delta (mod M).
No corpus, message, result, or optimizer is loaded.
"""
import random
import sys


def explicit(condition, message):
    if not condition:
        raise RuntimeError(message)


def encrypt(plain, beta, delta, modulus, lag):
    cipher = [0] * len(plain)
    for i, p in enumerate(plain):
        cipher[i] = p if i < lag else (p - beta*plain[i-lag] - delta) % modulus
    return cipher


def residue_chains(cipher, lag):
    # Each chain starts at its own unknown reset plaintext q[r].
    return [[cipher[i] for i in range(r+lag, len(cipher), lag)]
            for r in range(min(lag, len(cipher)))]


def support_values(cipher_chain, seed, beta, delta, modulus):
    q = seed
    values = [q]
    for c in cipher_chain:
        q = (c + beta*q + delta) % modulus
        values.append(q)
    return values


def min_residue_support(cipher, beta, modulus, lag):
    """Safe lower bound on plaintext-codebook cardinality; no vector-key search.

    For beta != 1, delta is removed by one common translation and support is
    invariant. Each residue chain's initial state is minimized independently.
    For beta == 1, an unknown delta is scanned, while each chain's seed is a
    pure translation and cannot affect its support.
    """
    chains = residue_chains(cipher, lag)
    if beta % modulus == 1:
        best = None
        for delta in range(modulus):
            row = [len(set(support_values(chain, 0, beta, delta, modulus)))
                   for chain in chains]
            bound = max(row, default=0)
            if best is None or bound < best[0]:
                best = (bound, delta, row)
        return {"lower_bound": best[0], "delta_witness": best[1],
                "per_residue_supports": best[2], "seed_vectors_enumerated": 0,
                "deltas_tested": modulus}
    row = []
    for chain in chains:
        row.append(min(len(set(support_values(chain, seed, beta, 0, modulus)))
                       for seed in range(modulus)))
    return {"lower_bound": max(row, default=0), "delta_witness": "absorbed by translation",
            "per_residue_supports": row, "seed_vectors_enumerated": 0,
            "per_residue_seed_values_scanned": modulus, "deltas_tested": 0}


def planted(modulus, lag, beta, delta, alphabet_size, length, rng):
    alphabet = list(range(alphabet_size))
    plain = [rng.choice(alphabet) for _ in range(length)]
    # Encode explicitly with the initial lag symbols as arbitrary reset state.
    cipher = encrypt(plain, beta, delta, modulus, lag)
    return plain, cipher


def run_controls():
    if sys.flags.optimize != 0:
        raise RuntimeError("run with normal Python checks")
    rng = random.Random(850503)
    positives = []
    cases = [(17, 2, 1, 4, 7), (17, 3, 5, 5, 9),
             (83, 2, 9, 11, 13), (83, 4, 82, 26, 15),
             (83, 7, 1, 20, 21), (83, 8, 37, 14, 22)]
    for modulus, lag, beta, delta, k in cases:
        for trial in range(8):
            plain, cipher = planted(modulus, lag, beta, delta, k, 160, rng)
            bound = min_residue_support(cipher, beta, modulus, lag)
            explicit(bound["lower_bound"] <= k,
                     f"planted positive violated necessary bound: {(modulus,lag,beta,delta,k,trial,bound)}")
            positives.append({"modulus": modulus, "lag": lag, "beta": beta,
                              "delta": delta, "alphabet_size": k,
                              "bound": bound["lower_bound"]})
    # Fixed synthetic rejection: under M=17,d=2,beta=1, all delta choices
    # leave >3 distinct values in residue chain zero, regardless of its seed.
    invalid = [0, 0, 3, 0, 8, 0, 1, 0, 11, 0, 6, 0, 4, 0, 2, 0, 14, 0, 9, 0, 5]
    invalid_bound = min_residue_support(invalid, beta=1, modulus=17, lag=2)
    explicit(invalid_bound["lower_bound"] > 3,
             f"fixed invalid control did not exceed K=3: {invalid_bound}")
    # Exact key-independence checks: adding an arbitrary initial seed to each
    # residue chain only translates its beta=1 plaintext values.
    for seed in range(17):
        chain = residue_chains(invalid, 2)[0]
        a = support_values(chain, seed, 1, invalid_bound["delta_witness"], 17)
        b = support_values(chain, 0, 1, invalid_bound["delta_witness"], 17)
        explicit(len(set(a)) == len(set(b)), "beta=1 support depended on seed translation")
    return {"status": "PASS", "fixed_seed": 850503,
            "planted_cases": len(positives), "planted_cases_all_passed": True,
            "invalid_control": {"modulus": 17, "lag": 2, "beta": 1,
                                "alphabet_size_cap": 3, "support_lower_bound": invalid_bound["lower_bound"],
                                "per_residue_supports": invalid_bound["per_residue_supports"],
                                "delta_witness": invalid_bound["delta_witness"]},
            "examples": positives}


if __name__ == "__main__":
    import json
    print(json.dumps(run_controls(), indent=2))
