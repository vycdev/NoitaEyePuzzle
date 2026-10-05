"""Independent exact support counter for lag-2 affine plaintext memory (mod p).

The first two plaintext states are free and counted; cipher tokens at offsets
0 and 1 are discarded. For i >= 2: q[i] = c[i] + beta*q[i-2] + delta.
"""
from collections import Counter


def _mask(values):
    out = 0
    for value in values:
        out |= 1 << value
    return out


def _parity_masks(seq, parity, beta, initial_values):
    """Masks of q states on one parity, indexed by its free initial state."""
    cs = seq[parity::2]
    masks = []
    for seed in initial_values:
        q = seed
        vals = [q]  # free q0/q1 is included in support
        for c in cs[1:]:
            q = (c + beta * q) % 83
            vals.append(q)
        masks.append(_mask(vals))
    return masks


def _rotate(mask, shift, p=83):
    shift %= p
    full = (1 << p) - 1
    return ((mask << shift) | (mask >> (p - shift))) & full if shift else mask


def _one_beta(seq, beta):
    p = 83
    if beta != 1:
        even = _parity_masks(seq, 0, beta, range(p))
        odd = _parity_masks(seq, 1, beta, range(p))
        hist = Counter()
        best = p + 1
        witness = None
        for q0, em in enumerate(even):
            for q1, om in enumerate(odd):
                support = (em | om).bit_count()
                hist[support] += 1
                if support < best:
                    best, witness = support, {"q0": q0, "q1": q1, "delta": 0}
        return {"beta": beta, "minimum": best, "witness": witness,
                "histogram": dict(sorted(hist.items())), "settings": p*p}

    # For beta=1, common translation preserves delta; fix q0=0 and enumerate
    # q1, delta. Build the q1=0 odd support mask then rotate it globally.
    hist = Counter()
    best = p + 1
    witness = None
    for delta in range(p):
        even_vals = [0]
        q = 0
        for c in seq[2::2]:
            q = (c + q + delta) % p
            even_vals.append(q)
        odd_base = [0]
        q = 0
        for c in seq[3::2]:
            q = (c + q + delta) % p
            odd_base.append(q)
        em = _mask(even_vals)
        om0 = _mask(odd_base)
        for q1 in range(p):
            om = _rotate(om0, q1, p)
            support = (em | om).bit_count()
            hist[support] += 1
            if support < best:
                best = support
                witness = {"q0": 0, "q1": q1, "delta": delta}
    return {"beta": beta, "minimum": best, "witness": witness,
            "histogram": dict(sorted(hist.items())), "settings": p*p}


def analyze_body(cipher_tokens):
    """Exact 83^2 representatives per beta; returns per-beta and aggregate hist."""
    seq = [int(x) % 83 for x in cipher_tokens]
    if len(seq) < 2:
        raise ValueError("need at least two cipher tokens to supply the free-state positions")
    rows = [_one_beta(seq, beta) for beta in range(83)]
    overall = Counter()
    for row in rows:
        overall.update({int(k): int(v) for k, v in row["histogram"].items()})
    return {"body_length": len(seq), "beta_rows": rows,
            "overall_histogram": dict(sorted(overall.items())),
            "representatives": sum(r["settings"] for r in rows)}


def brute_unquotiented(seq, p, beta):
    """Tiny-prime oracle: enumerate q0,q1,delta with no gauge fixing."""
    hist = Counter()
    for q0 in range(p):
        for q1 in range(p):
            for delta in range(p):
                q = [q0, q1]
                for i in range(2, len(seq)):
                    q.append((seq[i] + beta*q[i-2] + delta) % p)
                hist[len(set(q))] += 1
    return dict(sorted(hist.items()))


def brute_quotiented(seq, p, beta):
    """Tiny-prime gauge representatives corresponding to the production quotient."""
    hist = Counter()
    if beta != 1:
        for q0 in range(p):
            for q1 in range(p):
                q = [q0, q1]
                for i in range(2, len(seq)):
                    q.append((seq[i] + beta*q[i-2]) % p)
                hist[len(set(q))] += p  # one full delta orbit per representative
    else:
        for delta in range(p):
            for q1 in range(p):
                q = [0, q1]
                for i in range(2, len(seq)):
                    q.append((seq[i] + q[i-2] + delta) % p)
                hist[len(set(q))] += p  # q0 translation orbit
    return dict(sorted(hist.items()))


def synthetic_controls():
    """Compare full and gauge-reduced histograms at p=5 over deterministic bodies."""
    p = 5
    fixtures = ([0, 1], [1, 4, 2], [0, 2, 4, 1, 3], [4, 4, 0, 2, 1, 3])
    checked = 0
    for seq in fixtures:
        for beta in range(p):
            full = brute_unquotiented(seq, p, beta)
            quotient = brute_quotiented(seq, p, beta)
            if full != quotient:
                raise AssertionError((seq, beta, full, quotient))
            checked += 1
    return {"prime": p, "fixture_count": len(fixtures), "beta_cases": checked,
            "status": "PASS", "scope": "synthetic gauge-orbit histogram equality"}


if __name__ == "__main__":
    import json
    print(json.dumps(synthetic_controls(), indent=2))
