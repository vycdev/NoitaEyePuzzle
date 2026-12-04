"""Independent cyclic-polynomial replay of W300 contrast certificates."""

import json
import random
import time
from functools import lru_cache
from itertools import product

import fork_bounds
import mean_screen
import relative_pitches
import replay
import trial as literal
from trial import PANELS, RESULTS, SEED, bareiss, matrix

PRIME = 83
ONE = (1,)
Z = (0, 1)
REPRESENTATIONS = ("printed",) + relative_pitches.MODES


def trim(coefficients):
    values = [value % PRIME for value in coefficients]
    while values and values[-1] == 0:
        values.pop()
    return tuple(values)


def subtract(left, right):
    width = max(len(left), len(right))
    left = left + (0,) * (width - len(left))
    right = right + (0,) * (width - len(right))
    return trim(a - b for a, b in zip(left, right))


def multiply(left, right):
    output = [0] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            output[i + j] += a * b
    return trim(output)


def divide(dividend, divisor):
    assert divisor
    quotient = [0] * max(0, len(dividend) - len(divisor) + 1)
    scale = pow(divisor[-1], -1, PRIME)
    while len(dividend) >= len(divisor):
        shift = len(dividend) - len(divisor)
        coeff = dividend[-1] * scale % PRIME
        quotient[shift] = coeff
        dividend = subtract(dividend, (0,) * shift + tuple(value * coeff for value in divisor))
    return trim(quotient), dividend


def euclid(value, modulus):
    last, current = modulus, value
    last_coeff, current_coeff = (), ONE
    while current:
        quotient, remainder = divide(last, current)
        last, current = current, remainder
        last_coeff, current_coeff = current_coeff, subtract(last_coeff, multiply(quotient, current_coeff))
    scale = pow(last[-1], -1, PRIME)
    gcd = trim(coefficient * scale for coefficient in last)
    bezout = trim(coefficient * scale for coefficient in last_coeff)
    assert divide(subtract(multiply(bezout, value), gcd), modulus)[1] == ()
    return gcd, bezout


def power_mod(value, exponent, modulus):
    output = ONE
    while exponent:
        if exponent % 2:
            output = divide(multiply(output, value), modulus)[1]
        value = divide(multiply(value, value), modulus)[1]
        exponent //= 2
    return output


def kernel(row, width, transpose, diagonal):
    result = [0] * width
    for lag, value in enumerate(row[:width]):
        result[lag if transpose else -lag % width] = value
    result[0] += diagonal
    return trim(result)


@lru_cache(maxsize=None)
def inverse(row, width, transpose, diagonal):
    modulus = (1,) * width
    value = divide(kernel(row, width, transpose, diagonal), modulus)[1]
    gcd, bezout = euclid(value, modulus)
    if gcd == ONE:
        return divide(bezout, modulus)[1], ()
    null, residue = divide(modulus, gcd)
    assert not residue and null
    assert divide(multiply(value, null), modulus)[1] == ()
    return None, null


def center(values, width):
    plain = values + (0,) * (width - len(values))
    mean = sum(plain) * pow(width, -1, PRIME) % PRIME
    return tuple((value - mean) % PRIME for value in plain)


def centered_inverse(cipher, polynomial):
    width = len(cipher)
    product = multiply(trim(cipher), polynomial)
    return center(divide(product, (1,) * width)[1], width)


def rows(representation):
    if representation == "printed":
        return replay.SOURCE_PITCHES
    return relative_pitches.reference_rows(representation)


def shapes_check():
    modulus = (1,) * 5
    assert power_mod(Z, PRIME ** 4, modulus) == Z
    for depth in (1, 2):
        residue = subtract(power_mod(Z, PRIME ** depth, modulus), Z)
        assert euclid(residue, modulus)[0] == ONE

    singular = []
    basis = 0
    determinant_splits = 0
    for representation, phase, transpose, width, diagonal in product(
            REPRESENTATIONS, range(2), (False, True), range(2, 6), range(PRIME)):
        row = rows(representation)[phase]
        undo, null = inverse(row, width, transpose, diagonal)
        if null:
            vector = center(null, width)
            assert any(vector)
            assert replay.convolve(vector, row, transpose, diagonal) == (0,) * width
            singular.append([representation, phase, transpose, width, diagonal])
        else:
            assert undo is not None
            for active in range(width):
                unit = tuple(int(index == active) for index in range(width))
                cipher = replay.convolve(unit, row, transpose, diagonal)
                assert centered_inverse(cipher, undo) == center(unit, width)
                basis += 1
        if diagonal in (0, 1):
            full = matrix(row, width, transpose, diagonal)
            quotient = tuple(tuple(full[i][j] - full[0][j] for j in range(1, width))
                             for i in range(1, width))
            gain = sum(row[:width]) + diagonal
            assert bareiss(full) == gain * bareiss(quotient)
            determinant_splits += 1
    return singular, basis, determinant_splits


def rotate(values, shift):
    width = len(values)
    return tuple(values[(index - shift) % width] for index in range(width))


def rotations_check():
    rng = random.Random(SEED + 11 * 65536)
    cases = 0
    for representation, phase, transpose, width, draw in product(
            REPRESENTATIONS, range(2), (False, True), range(2, 6), range(2)):
        row = rows(representation)[phase]
        diagonal = rng.randrange(PRIME)
        undo, _ = inverse(row, width, transpose, diagonal)
        while undo is None:
            diagonal = (diagonal + 1) % PRIME
            undo, _ = inverse(row, width, transpose, diagonal)
        source = tuple(rng.randrange(PRIME) for _ in range(width))
        base = replay.convolve(source, row, transpose, diagonal)
        clear_mean = mean_screen.mean(source)
        target_mean = (clear_mean ** 3 + 29) % PRIME
        change = target_mean - mean_screen.mean(base)
        cipher = tuple((value + change) % PRIME for value in base)
        assert centered_inverse(cipher, undo) == center(source, width)
        for shift in range(width):
            new_kernel = divide((0,) * shift + kernel(row, width, transpose, diagonal), (1,) * width)[1]
            gcd, new_undo = euclid(new_kernel, (1,) * width)
            assert gcd == ONE
            rotated_source = rotate(source, -shift)
            assert centered_inverse(cipher, new_undo) == center(rotated_source, width)
            composed = replay.convolve(rotated_source, row, transpose, diagonal)
            rotated_cipher = rotate(tuple((value + change) % PRIME for value in composed), shift)
            assert rotated_cipher == cipher
        cases += 1
    return cases


def mask_witnesses():
    report = json.loads((RESULTS / "means.json").read_text(encoding="utf-8"))
    counts = 0
    for cell in report["settings"]:
        if cell["width"] != 5:
            continue
        palette = set(report["palettes"][1])
        witnesses = {json.dumps(cell["palettes"][1][field])
                     for field in ("first_witness", "equal_sum_witness")}
        for witness_json in witnesses:
            witness = json.loads(witness_json)
            if witness is None:
                continue
            row = replay.SOURCE_PITCHES["AB".index(witness["phase"])]
            undo, _ = inverse(row, 5, cell["transpose"], cell["diagonal"])
            centered = [centered_inverse(tuple(block), undo) for _, _, block in witness["blocks"]]
            assert all(sum(block) % PRIME == witness["sum"] for _, _, block in witness["blocks"])
            common = set(range(PRIME))
            for block in centered:
                for residue in block:
                    common &= {(rank - residue) % PRIME for rank in palette}
            assert not common
            counts += 1
    return counts


def fork_witnesses():
    report = json.loads((RESULTS / "forks.json").read_text(encoding="utf-8"))
    raw, _, chart = literal.load_eyes()
    chart_ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    groups = {(origin, label): starts for origin, label, starts in fork_bounds.scope_menu()}
    checked = 0
    for scope in report["scopes"]:
        origin = scope["origin"]
        starts = groups[origin, scope["schedule"]]
        blocks = []
        for anchors in scope["anchors"]:
            left, right, first = anchors[0]
            panel_a, panel_b = PANELS.index(left), PANELS.index(right)
            row = replay.SOURCE_PITCHES[(starts[panel_a] + (first - origin) // 5) % 2]
            left = [chart_ranks[value] for value in raw[panel_a][first + 1:first + 6]]
            right = [chart_ranks[value] for value in raw[panel_b][first + 1:first + 6]]
            blocks.append((row, tuple((b - a) % PRIME for a, b in zip(left, right))))
        for setting in scope["settings"]:
            exact = setting["kind"] == "literal"
            diagonal = setting["diagonal"]
            counts = [0] * 5
            for coefficients, delta in blocks:
                undo, _ = inverse(coefficients, 5, setting["transpose"], diagonal)
                contrast = centered_inverse(delta, undo)
                ct_mean = mean_screen.mean(delta)
                if exact:
                    mean = ct_mean * pow(sum(coefficients) + diagonal, -1, PRIME) % PRIME
                    change = sum((value + mean) % PRIME != 0 for value in contrast)
                else:
                    shifts = range(1, PRIME) if ct_mean else (0,)
                    change = min(sum((value + shift) % PRIME != 0 for value in contrast) for shift in shifts)
                counts[change - 1] += 1
                checked += 1
            assert counts == setting["distance_histogram"]
    return checked


def higher_degree_permutations():
    """Enumerate monic depressed polynomials after removing the constant."""
    quartics = []
    quintics = []
    squares = tuple(x * x % PRIME for x in range(PRIME))
    cubes = tuple(x * square % PRIME for x, square in enumerate(squares))
    fourths = tuple(square * square % PRIME for square in squares)
    fifths = tuple(x * fourth % PRIME for x, fourth in enumerate(fourths))
    for quadratic, linear in product(range(PRIME), repeat=2):
        image = {(fourth + quadratic * square + linear * x) % PRIME
                 for x, (fourth, square) in enumerate(zip(fourths, squares))}
        if len(image) == PRIME:
            quartics.append((quadratic, linear))
    for cubic, quadratic in product(range(PRIME), repeat=2):
        base = tuple((fifth + cubic * third + quadratic * square) % PRIME
                     for fifth, third, square in zip(fifths, cubes, squares))
        for linear in range(PRIME):
            image = {(value + linear * x) % PRIME for x, value in enumerate(base)}
            if len(image) == PRIME:
                quintics.append((cubic, quadratic, linear))
    return quartics, quintics


def main():
    start = time.monotonic()
    singular, basis, splits = shapes_check()
    rotations = rotations_check()
    witnessed = mask_witnesses()
    forks = fork_witnesses()
    quartics, quintics = higher_degree_permutations()
    receipt = {"regenerate": "python3 -B scripts/work/W300/polynomial_replay.py",
               "script_seconds": time.monotonic() - start,
               "irreducible_width_five_quotient": True,
               "quotient_operator_count": 3984,
               "singular_quotients": singular, "basis_checks": basis,
               "determinant_splits": splits, "rotation_controls": rotations,
               "equal_mean_mask_witnesses": witnessed, "eye_fork_distance_checks": forks,
               "depressed_quartic_count": PRIME ** 2, "depressed_quintic_count": PRIME ** 3,
               "permutation_quartics": quartics, "permutation_quintics": quintics}
    literal.write_json(RESULTS / "polynomial_replay.json", receipt)
    print(f"{basis} polynomial basis checks, {witnessed} mean witnesses, {forks} fork distances, "
          f"{len(quartics)} normalized quartics and {len(quintics)} normalized quintics that permute F83.",
          flush=True)


if __name__ == "__main__":
    main()
