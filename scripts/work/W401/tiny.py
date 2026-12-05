"""Exhaustive solutions on the fixed four-site small-prime geometry."""

from itertools import combinations, product
from time import perf_counter

from geometry import write_json
from linear import system


def value(terms, key, prime):
    return sum(c * key[i] for i, c in terms.items()) % prime


def coefficients(a, b, prime, period):
    terms = [0] * (period + 2)
    terms[a % 2 % period] -= 1
    terms[b % 2 % period] += 1
    terms[period + a // 2] -= 1
    terms[period + b // 2] += 1
    return {i: x % prime for i, x in enumerate(terms) if x % prime}


def tiny(prime, period):
    pairs = list(combinations(range(4), 2))
    rows = [coefficients(a, b, prime, period) for a, b in pairs]
    keys = list(product(range(prime), repeat=period + 2))
    vectors = set()
    reversed_checks = 0
    for key in keys:
        direct = [(key[i % 2 % period] + key[period + i // 2]) % prime for i in range(4)]
        vectors.add(tuple((direct[b] - direct[a]) % prime for a, b in pairs))
        for a, b in pairs:
            assert value(coefficients(b, a, prime, period), key, prime) == (direct[a] - direct[b]) % prime
            reversed_checks += 1
    checked = 0
    forced_checks = 0
    failures = 0
    for count in range(4):
        for indices in combinations(range(len(pairs)), count):
            selected = [rows[i] for i in indices]
            for rhs in product(range(prime), repeat=count):
                available = [v for v in vectors if tuple(v[i] for i in indices) == rhs]
                basis = system(selected, rhs, modulus=prime)
                checked += 1
                assert bool(available) == (basis.conflict is None)
                if not available:
                    proof = basis.conflict["weights"]
                    for j in range(len(keys[0])):
                        assert sum(weight * selected[i].get(j, 0) for i, weight in proof) % prime == 0
                    assert sum(rhs[i] * weight for i, weight in proof) % prime == basis.conflict["rhs"] != 0
                    failures += 1
                    continue
                witness = basis.witness()
                assert tuple(value(row, [witness.get(i, 0) for i in range(period + 2)], prime)
                             for row in rows) in available
                for i, candidate in enumerate(rows):
                    observed = {v[i] for v in available}
                    residual, provenance, prediction = basis.reduce(candidate)
                    assert (len(observed) == 1) == (not residual)
                    if not residual:
                        assert observed == {prediction}
                        assert prediction == sum(rhs[j] * c for j, c in provenance.items()) % prime
                    forced_checks += 1
    return {"field": prime, "period": period, "keys": len(keys), "achievable_vectors": len(vectors),
            "systems": checked, "inconsistent": failures, "forecast_checks": forced_checks,
            "reversed_checks": reversed_checks}


def main():
    start = perf_counter()
    results = [tiny(prime, period) for prime in (2, 3) for period in (1, 2)]
    path = write_json("tiny.json", {"cases": results, "seconds": round(perf_counter() - start, 6)})
    print(path, results)


if __name__ == "__main__":
    main()
