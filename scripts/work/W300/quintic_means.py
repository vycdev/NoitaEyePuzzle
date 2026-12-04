"""Palette compatibility of every reversible quintic mean map and its inverse."""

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


@lru_cache(maxsize=None)
def normalized_shapes(prime):
    fifth = pow(5, -1, prime)
    shapes = []
    for coefficient in range(prime):
        linear = coefficient * coefficient * fifth % prime
        shape = tuple((pow(x, 5, prime) + coefficient * x ** 3 + linear * x) % prime for x in range(prime))
        assert len(set(shape)) == prime
        shapes.append(shape)
    return tuple(shapes)


@lru_cache(maxsize=None)
def shifted_shapes(prime, inverse_map):
    shifted = []
    for original in normalized_shapes(prime):
        if inverse_map:
            inversion = [0] * prime
            for source, target in enumerate(original):
                inversion[target] = source
            original = tuple(inversion)
        for shift in range(prime):
            shifted.append(original[shift:] + original[:shift])
    return tuple(shifted)


def compatible(allowed, shapes, prime):
    """Decide existence by two distinct known group coordinates."""
    by_size = sorted(allowed.items(), key=lambda entry: bin(entry[1]).count("1"))
    if not all(mask for _, mask in by_size):
        return False
    if len(by_size) < 2:
        return True
    (first, first_options), (second, second_options) = by_size[:2]
    targets = [(x, y - x) for x, y in product(mb.bits(first_options), mb.bits(second_options)) if x != y]
    tests = by_size[2:]
    inverses = [0] + [pow(x, -1, prime) for x in range(1, prime)]
    for shape in shapes:
        x1 = shape[first]
        gap_inverse = inverses[(shape[second] - x1) % prime]
        for target, delta in targets:
            scale = delta * gap_inverse % prime
            intercept = (target - scale * x1) % prime
            if all(mask & (1 << ((scale * shape[source] + intercept) % prime))
                   for source, mask in tests):
                return True
    return False


def independent_compatible(allowed, shapes, prime):
    """Test every shape/scale by intersecting masks for its intercept."""
    groups = sorted(allowed.items(), key=lambda entry: bin(entry[1]).count("1"))
    full = (1 << prime) - 1
    for shape in shapes:
        for scale in range(1, prime):
            intercepts = full
            for source, mask in groups:
                value = scale * shape[source] % prime
                intercepts &= (mask >> value) | ((mask << (prime - value)) & full)
                if not intercepts:
                    break
            if intercepts:
                return True
    return False


def verify_normalization():
    record = json.loads((RESULTS / "polynomial_replay.json").read_text(encoding="utf-8"))
    quintics = [tuple(coefficients) for coefficients in record["permutation_quintics"]]
    assert set(quintics) == {(a, 0, a * a * pow(5, -1, PRIME) % PRIME) for a in range(PRIME)}
    shapes = normalized_shapes(PRIME)
    assert pow(5, -1, PRIME - 1) == 33
    for a, scale in product(range(PRIME), range(1, PRIME)):
        reduced = a * pow(scale * scale, -1, PRIME) % PRIME
        factor = pow(scale, 5, PRIME)
        assert tuple(shapes[a][scale * x % PRIME] for x in range(PRIME)) == tuple(
            factor * y % PRIME for y in shapes[reduced])
    return PRIME * (PRIME - 1)


def finite_tests():
    prime = 7
    rng = random.Random(SEED + 12 * 65536)
    for draw in range(96):
        sources = rng.sample(range(prime), 3 + draw % 5)
        for inverse_map in (False, True):
            shapes = shifted_shapes(prime, inverse_map)
            allowed = {source: rng.randrange(1 << prime) for source in sources}
            if draw % 2:
                target = rng.choice(shapes)
                gain, offset = rng.randrange(1, prime), rng.randrange(prime)
                for source in sources:
                    allowed[source] |= 1 << ((gain * target[source] + offset) % prime)
            direct = any(
                all(mask & (1 << ((gain * shape[source] + offset) % prime)) for source, mask in allowed.items())
                for shape, gain, offset in product(shapes, range(1, prime), range(prime))
            )
            assert compatible(allowed, shapes, prime) == direct
            assert independent_compatible(allowed, shapes, prime) == direct


def plant_audit():
    rng = random.Random(SEED + 13 * 65536)
    cases = 0
    for origin, starts, transpose, inverse_map in product((0, 1), (ALL_A, EAST_WEST),
                                                          (False, True), (False, True)):
        shapes = shifted_shapes(PRIME, inverse_map)
        diagonals = tuple(rng.randrange(PRIME) for _ in range(2))
        mean_maps = []
        for phase in range(2):
            gain, offset = rng.randrange(1, PRIME), rng.randrange(PRIME)
            shape = rng.choice(shapes)
            lookup = [(gain * target + offset) % PRIME for target in shape]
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
            assert compatible(allowed, shapes, PRIME)
            assert independent_compatible(allowed, shapes, PRIME)
        cases += 1
    return cases


def analyze(blocks, starts, transpose, audit):
    groups = mb.group_differences(blocks, starts, WIDTH)
    matches = [{False: set(), True: set()}, {False: set(), True: set()}]
    arbitrary_counts = [0, 0]
    for phase in range(2):
        for diagonal in range(PRIME):
            operator = inverse(mb.quotient(phase, WIDTH, transpose, diagonal))
            if operator is None:
                continue
            allowed = mb.allowed_means(groups[phase], operator, pow(WIDTH, -1, PRIME))
            if allowed is None or not mb.matching(list(allowed.values())):
                continue
            arbitrary_counts[phase] += 1
            if audit:
                independent = mb.quotient_inverse_independent(phase, WIDTH, transpose, diagonal)
                assert mb.allowed_means(groups[phase], independent, pow(WIDTH, -1, PRIME), independent=True) == allowed
            for inverse_map in (False, True):
                shapes = shifted_shapes(PRIME, inverse_map)
                permitted = compatible(allowed, shapes, PRIME)
                if audit:
                    assert independent_compatible(allowed, shapes, PRIME) == permitted
                if permitted:
                    matches[phase][inverse_map].add(diagonal)
    first, second = matches
    return {"arbitrary_pairs": arbitrary_counts[0] * arbitrary_counts[1],
            "quintic_forward_pairs": len(first[True]) * len(second[True]),
            "quintic_inverse_pairs": len(first[False]) * len(second[False]),
            "either_direction_per_melody_pairs": len(first[True] | first[False]) * len(second[True] | second[False])}


def main():
    start = time.monotonic()
    normalization = verify_normalization()
    finite_tests()
    positives = plant_audit()
    print(f"{normalization} scaling identities, 96 finite checks and {positives} bilingual quintic controls.", flush=True)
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
    receipt = {"regenerate": "python3 -B scripts/work/W300/quintic_means.py",
               "script_seconds": time.monotonic() - start,
               "finite_checks": 96, "bilingual_plants": positives,
               "scaling_checks": normalization, "scopes": rows}
    (RESULTS / "quintic.json").write_text(json.dumps(receipt, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"Quintic mean sweep finished in {receipt['script_seconds']:.2f}s.", flush=True)


if __name__ == "__main__":
    main()
