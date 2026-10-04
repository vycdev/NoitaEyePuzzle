"""Independent synthetic checks for third-order input-driven feedback algebra."""
from itertools import product
import random
import sys


def residuals(c, coeffs, modulus):
    b1, b2, b3 = coeffs
    if b3 % modulus == 0:
        raise ValueError("b3 must be nonzero for the reversal map")
    return [(c[i] - b1*c[i-1] - b2*c[i-2] - b3*c[i-3]) % modulus
            for i in range(3, len(c))]


def reverse_coefficients(coeffs, modulus):
    b1, b2, b3 = (x % modulus for x in coeffs)
    if b3 == 0:
        raise ValueError("b3 must be nonzero")
    r = pow(b3, -1, modulus)
    return ((-b2*r) % modulus, (-b1*r) % modulus, r)


def encode(plain_residual, initial, coeffs, modulus):
    b1, b2, b3 = (x % modulus for x in coeffs)
    c = [x % modulus for x in initial]
    for q in plain_residual:
        i = len(c)
        c.append((q + b1*c[i-1] + b2*c[i-2] + b3*c[i-3]) % modulus)
    return c


def explicit(ok, msg):
    if not ok:
        raise RuntimeError(msg)


def check_all_small_field_triples():
    modulus = 5
    rng = random.Random(851003)
    triples = 0
    sequence_checks = 0
    domain = [(a, b, d) for a in range(modulus) for b in range(modulus)
              for d in range(1, modulus)]
    transformed = [reverse_coefficients(row, modulus) for row in domain]
    explicit(set(transformed) == set(domain), "small-field reverse map is not a permutation")
    for coeffs in domain:
        rev = reverse_coefficients(coeffs, modulus)
        explicit(reverse_coefficients(rev, modulus) == coeffs,
                 f"small-field transform not involutive: {coeffs}")
        triples += 1
        for _ in range(3):
            c = [rng.randrange(modulus) for _ in range(19)]
            q = residuals(c, coeffs, modulus)
            qr = residuals(c[::-1], rev, modulus)
            expected = [(-pow(coeffs[2], -1, modulus)*x) % modulus for x in q[::-1]]
            explicit(qr == expected, f"small-field residual reversal identity failed: {coeffs}")
            sequence_checks += 1
    return triples, sequence_checks


def check_full_83_coefficient_bijection():
    modulus = 83
    domain = ((a, b, d) for a in range(modulus) for b in range(modulus)
              for d in range(1, modulus))
    seen = set()
    for coeffs in domain:
        transformed = reverse_coefficients(coeffs, modulus)
        if transformed in seen:
            raise RuntimeError("83-field reversal transform not injective")
        seen.add(transformed)
        if reverse_coefficients(transformed, modulus) != coeffs:
            raise RuntimeError("83-field reversal transform not involutive")
    expected = modulus*modulus*(modulus-1)
    explicit(len(seen) == expected == 564898, "incorrect full 83-field coefficient menu")
    return len(seen)


def run_controls():
    if sys.flags.optimize != 0:
        raise RuntimeError("run with normal Python checks")
    small_triples, small_sequences = check_all_small_field_triples()
    full_menu = check_full_83_coefficient_bijection()
    rng = random.Random(851004)
    positives = 0
    for modulus, K, coeffs, scale, offset, length in (
        (5, 3, (2, 4, 1), 3, 2, 31),
        (83, 30, (17, 51, 82), 29, 73, 181),
        (83, 26, (0, 82, 7), 2, 11, 167),
    ):
        plain = [rng.randrange(K) for _ in range(length-3)]
        q = [(scale*p+offset) % modulus for p in plain]
        initial = [rng.randrange(modulus) for _ in range(3)]
        c = encode(q, initial, coeffs, modulus)
        forward = residuals(c, coeffs, modulus)
        explicit(forward == q, "synthetic encoder did not reproduce chosen residuals")
        reverse_coeffs = reverse_coefficients(coeffs, modulus)
        backward = residuals(c[::-1], reverse_coeffs, modulus)
        r = pow(coeffs[2], -1, modulus)
        explicit(backward == [(-r*x) % modulus for x in forward[::-1]],
                 "synthetic reversed residual identity failed")
        explicit(len(set(forward)) <= K and len(set(backward)) <= K,
                 "positive residual support exceeds planted alphabet")
        # Global affine relabeling changes residuals only by a nonzero scale
        # and constant, hence leaves support cardinality unchanged.
        u, v = rng.randrange(1, modulus), rng.randrange(modulus)
        relabeled = [(u*x+v) % modulus for x in c]
        q2 = residuals(relabeled, coeffs, modulus)
        shift = (v*(1-sum(coeffs))) % modulus
        expected2 = [(u*x+shift) % modulus for x in forward]
        explicit(q2 == expected2, "global affine-label covariance failed")
        explicit(len(set(q2)) == len(set(forward)), "affine relabel changed residual support")
        positives += 1
    return {"status": "PASS", "small_field": {"modulus": 5,
            "coefficient_triples_checked": small_triples,
            "reversal_sequence_identities_checked": small_sequences},
            "modulus_83": {"coefficient_triples_checked": full_menu,
                           "all_transform_images_unique": True,
                           "involutions_checked": full_menu},
            "synthetic_positive_controls": positives,
            "synthetic_checks": ["encoder/residual roundtrip", "full reversal residual identity",
                                 "global affine label covariance", "support-size invariance"],
            "actual_data_read": False}


if __name__ == "__main__":
    import json
    print(json.dumps(run_controls(), indent=2))
