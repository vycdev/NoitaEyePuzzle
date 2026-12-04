"""Finite reversible cubic mean tests and affine exception lower bounds."""

import json
import random
import time
from functools import lru_cache
from itertools import product

import mean_bijection as mb
import mean_screen as screen
import replay
import trial as literal
from trial import ALPHABET, ALL_A, COUNT, EAST_WEST, RESULTS, SEED, inverse

PRIME = 83
WIDTH = 5


def classify(prime):
    permutation_terms = []
    collisions = {}
    for linear in range(prime):
        seen = {}
        for x in range(prime):
            y = (x ** 3 + linear * x) % prime
            if y in seen:
                collisions[linear] = (seen[y], x, y)
                break
            seen[y] = x
        else:
            permutation_terms.append(linear)
    assert permutation_terms == [0]
    for linear, (x, y, image) in collisions.items():
        assert x != y and (x ** 3 + linear * x) % prime == (y ** 3 + linear * y) % prime == image
    return collisions


@lru_cache(maxsize=None)
def powers(prime, exponent):
    assert len({pow(x, exponent, prime) for x in range(prime)}) == prime
    return tuple(tuple(pow((mean + shift) % prime, exponent, prime) for mean in range(prime))
                 for shift in range(prime))


def cubic_compatible(allowed, exponent, prime=PRIME):
    all_intercepts = (1 << prime) - 1
    groups = sorted(allowed.items(), key=lambda entry: bin(entry[1]).count("1"))
    for shape in powers(prime, exponent):
        for gain in range(1, prime):
            intercepts = all_intercepts
            for source, mask in groups:
                value = gain * shape[source] % prime
                intercepts &= (mask >> value) | ((mask << (prime - value)) & all_intercepts)
                if not intercepts:
                    break
            if intercepts:
                return True
    return False


def cubic_independent(allowed, exponent, prime=PRIME):
    groups = {source: set(mb.bits(mask)) for source, mask in allowed.items()}
    if not all(groups.values()):
        return False
    if len(groups) < 2:
        return True
    first, second = sorted(groups, key=lambda source: len(groups[source]))[:2]
    targets = [(a, b) for a, b in product(groups[first], groups[second]) if a != b]
    for shift in range(prime):
        x1 = pow(first + shift, exponent, prime)
        x2 = pow(second + shift, exponent, prime)
        reciprocal = pow(x2 - x1, -1, prime)
        for t1, t2 in targets:
            scale = (t2 - t1) * reciprocal % prime
            offset = (t1 - scale * x1) % prime
            if all((scale * pow(source + shift, exponent, prime) + offset) % prime in rises
                   for source, rises in groups.items()):
                return True
    return False


def affine_exceptions(allowed, prime=PRIME):
    """Count support for each intercept by accumulating group incidences."""
    edges = [(source, list(mb.bits(mask))) for source, mask in allowed.items()]
    largest = 0
    for slope in range(1, prime):
        supporting = [0] * prime
        for source, targets in edges:
            offset = slope * source % prime
            for target in targets:
                supporting[(target - offset) % prime] += 1
        largest = max(largest, max(supporting))
    return len(allowed) - largest


def independent_exceptions(allowed, prime=PRIME):
    """Read each affine image in turn and check its graph edge directly."""
    best = len(allowed)
    for slope, intercept in product(range(1, prime), range(prime)):
        failed = 0
        for source, mask in allowed.items():
            failed += not bool(mask & (1 << ((slope * source + intercept) % prime)))
            if failed >= best:
                break
        best = min(best, failed)
    return best


def finite_checks():
    rng = random.Random(SEED + 9 * 65536)
    prime = 11
    exponents = (3, pow(3, -1, prime - 1))
    for draw in range(96):
        sources = rng.sample(range(prime), 3 + draw % 9)
        allowed = {source: rng.randrange(1 << prime) for source in sources}
        for exponent in exponents:
            if draw % 2:
                scale, shift, intercept = rng.randrange(1, prime), rng.randrange(prime), rng.randrange(prime)
                for source in sources:
                    intended = (scale * pow(source + shift, exponent, prime) + intercept) % prime
                    allowed[source] |= 1 << intended
            brute = any(
                all(mask & (1 << ((gain * pow(source + shift, exponent, prime) + bias) % prime))
                    for source, mask in allowed.items())
                for gain, shift, bias in product(range(1, prime), range(prime), range(prime))
            )
            assert cubic_compatible(allowed, exponent, prime) == brute
            assert cubic_independent(allowed, exponent, prime) == brute
        assert affine_exceptions(allowed, prime) == independent_exceptions(allowed, prime)


def plant_audit():
    count = 0
    rng = random.Random(SEED + 10 * 65536)
    for origin, starts, transpose, exponent in product((0, 1), (ALL_A, EAST_WEST), (False, True), (3, 55)):
        diagonals = tuple(rng.randrange(PRIME) for _ in range(2))
        mean_maps = []
        for phase in range(2):
            gain, shift, intercept = rng.randrange(1, PRIME), rng.randrange(PRIME), rng.randrange(PRIME)
            lookup = [(gain * pow(mean + shift, exponent, PRIME) + intercept) % PRIME for mean in range(PRIME)]
            mean_maps.append({plain: cipher for cipher, plain in enumerate(lookup)})
        blocks = []
        for panel in range(9):
            original = (literal.EN, literal.FI)[panel % 2][panel % 3]
            ranks = [ALPHABET.index(char) for char in original]
            for block_index, first in enumerate(range(origin, len(ranks) - WIDTH + 1, WIDTH)):
                phase = starts[panel] ^ (block_index % 2)
                plain = tuple(ranks[first:first + WIDTH])
                cipher_mean = mean_maps[phase][screen.mean(plain)]
                encoded = replay.convolve(plain, replay.SOURCE_PITCHES[phase], transpose, diagonals[phase])
                offset = cipher_mean - screen.mean(encoded)
                blocks.append((panel, block_index, first, tuple((value + offset) % PRIME for value in encoded)))
        for phase, groups in enumerate(mb.group_differences(blocks, starts, WIDTH)):
            undo = inverse(mb.quotient(phase, WIDTH, transpose, diagonals[phase]))
            allowed = mb.allowed_means(groups, undo, pow(WIDTH, -1, PRIME))
            assert allowed is not None
            assert mb.matching(list(allowed.values()))
            assert cubic_compatible(allowed, exponent) and cubic_independent(allowed, exponent)
        count += 1
    return count


def analyze(blocks, starts, transpose, audit):
    groups = mb.group_differences(blocks, starts, WIDTH)
    results = []
    for phase in range(2):
        matches = {3: set(), 55: set()}
        exceptions = []
        for diagonal in range(PRIME):
            operator = inverse(mb.quotient(phase, WIDTH, transpose, diagonal))
            if operator is None:
                continue
            allowed = mb.allowed_means(groups[phase], operator, pow(WIDTH, -1, PRIME))
            if audit:
                independent = mb.quotient_inverse_independent(phase, WIDTH, transpose, diagonal)
                assert mb.allowed_means(groups[phase], independent, pow(WIDTH, -1, PRIME), independent=True) == allowed
            if allowed is None or not mb.matching(list(allowed.values())):
                continue
            missed = affine_exceptions(allowed)
            if audit:
                assert independent_exceptions(allowed) == missed
            exceptions.append(missed)
            for exponent in matches:
                accepted = cubic_compatible(allowed, exponent)
                if audit:
                    assert cubic_independent(allowed, exponent) == accepted
                if accepted:
                    matches[exponent].add(diagonal)
        results.append((exceptions, matches))
    first, second = results
    possible = bool(first[0]) and bool(second[0])
    return {"arbitrary_pairs": len(first[0]) * len(second[0]),
            "cubic_forward_pairs": len(first[1][55]) * len(second[1][55]),
            "cubic_inverse_pairs": len(first[1][3]) * len(second[1][3]),
            "either_direction_per_melody_pairs": len(first[1][55] | first[1][3]) * len(second[1][55] | second[1][3]),
            "required_affine_exceptions": min(first[0]) + min(second[0]) if possible else None,
            "minimum_exceptions_by_melody": [min(row[0], default=None) for row in results]}


def main():
    start = time.monotonic()
    collisions = classify(PRIME)
    finite_checks()
    positives = plant_audit()
    print(f"{len(collisions)} depressed-cubic collisions, 96 finite checks, "
          f"{positives} bilingual two-direction plants.", flush=True)
    raw, _, chart = literal.load_eyes()
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    prefix = list(literal.null_packets(raw))
    mean_receipt = json.loads((RESULTS / "means.json").read_text(encoding="utf-8"))
    diagonal_receipt = json.loads((RESULTS / "bijections.json").read_text(encoding="utf-8"))
    rng = random.Random(screen.SEED_SUMS)
    rows = []
    for width in range(2, 6):
        for origin in range(width + 1):
            summed = list(screen.blocks_matched_nulls(raw, width, origin, rng))
            expected = next(row["draws"] for row in mean_receipt["block_sum_null_seeds_and_attempts"]
                            if row["width"] == width and row["origin"] == origin)
            assert [list(record) for _, record in summed] == expected
            if width != WIDTH or origin not in (0, 1):
                continue
            cohorts = {name: [screen.complete_blocks(packet, ranks, WIDTH, origin) for packet, _ in cohort]
                       for name, cohort in (("prefix24", prefix), ("block_sum", summed))}
            eye_blocks = screen.complete_blocks(raw, ranks, WIDTH, origin)
            for (name, starts), transpose in product((("allA", ALL_A), ("eastA-westB", EAST_WEST)), (False, True)):
                eyes = analyze(eye_blocks, starts, transpose, audit=True)
                previous = next(cell for cell in diagonal_receipt["all_diagonals"]
                                if cell["origin"] == origin and cell["schedule"] == name and cell["transpose"] == transpose)
                assert eyes["arbitrary_pairs"] == previous["eye"]["bijective"]["independent"]
                arms = {arm: [analyze(blocks, starts, transpose, audit=False) for blocks in cohort]
                        for arm, cohort in cohorts.items()}
                assert all(len(cohort) == COUNT for cohort in arms.values())
                rows.append({"origin": origin, "schedule": name, "transpose": transpose, "eye": eyes, "nulls": arms})
                print(f"Finished {origin}/{name}/{int(transpose)}: {eyes}", flush=True)

    assert len(rows) == 8
    receipt = {"regenerate": "python3 -B scripts/work/W300/cubic_means.py",
               "script_seconds": time.monotonic() - start,
               "finite_checks": 96, "bilingual_plants": positives,
               "nonpermutation_collisions": collisions, "scopes": rows}
    (RESULTS / "cubic.json").write_text(json.dumps(receipt, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"Structured mean sweep finished in {receipt['script_seconds']:.2f}s.", flush=True)


if __name__ == "__main__":
    main()
