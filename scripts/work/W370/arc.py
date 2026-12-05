"""Certified projected-energy bounds for arbitrary charts and increments."""

import gzip
import json
import math
import operator
import random
from fractions import Fraction
from itertools import permutations
from time import perf_counter

import independent
import model
import run

N = 83
TRIG_SCALE = 10**6
UNIT = 2 * TRIG_SCALE * N * N
PADDING = (20, 50, 100, 250, 500)
PLANT_SEED = 20261207370
FACTOR_PATH = run.BULK / "arc_factors.json.gz"
RECEIPT_PATH = run.RESULTS / "arc.json"


def atan_interval(n, terms):
    partial = sum(Fraction((-1)**k, (2*k + 1)*n**(2*k + 1)) for k in range(terms))
    after = partial + Fraction((-1)**terms, (2*terms + 1)*n**(2*terms + 1))
    return min(partial, after), max(partial, after)


def pi_interval():
    a_lo, a_hi = atan_interval(5, 28)
    b_lo, b_hi = atan_interval(239, 12)
    return 16*a_lo - 4*b_hi, 16*a_hi - 4*b_lo


def cos_interval(multiplier, pi):
    """Bound cos(pi * multiplier) using an alternating series and Lipschitz bound."""
    multiplier = abs((multiplier + 1) % 2 - 1)
    if multiplier == 0:
        return Fraction(1), Fraction(1)
    pi_lo, pi_hi = pi
    scale = 10**20
    angle = Fraction(math.floor(multiplier * pi_lo * scale), scale)
    angle_error = multiplier * pi_hi - angle
    total = term = Fraction(1)
    for k in range(1, 21):
        term *= -angle * angle / ((2*k - 1) * (2*k))
        total += term
    next_sum = total - term * angle * angle / (41 * 42)
    return min(total, next_sum) - angle_error, max(total, next_sum) + angle_error


def trig_tables():
    pi = pi_interval()
    phases = []
    for delta in range(N):
        center = Fraction(2*delta + 29, N)
        approximations = []
        for angle in (center, Fraction(1, 2) - center):
            low, high = cos_interval(angle, pi)
            q = round(TRIG_SCALE * (low + high) / 2)
            assert low > Fraction(q - 1, TRIG_SCALE) and high < Fraction(q + 1, TRIG_SCALE)
            approximations.append(q)
        phases.append(tuple(approximations))
    weights = [
        math.floor(TRIG_SCALE * cos_interval(Fraction(2*p - 29, N), pi)[0]) - 2
        for p in range(30)
    ]
    return phases, tuple(sorted(weights))


def adjacency(packet, glyphs):
    indices = {glyph: i for i, glyph in enumerate(glyphs)}
    matrix = [[0] * N for _ in range(N)]
    for body in packet:
        for old, emitted in zip(body[1:], body[6:]):
            matrix[indices[old]][indices[emitted]] += 1
    return matrix


def lower_rational(matrix, weights):
    def direction(rows):
        total = 0
        for row in rows:
            frequencies = sorted((count for count in row if count), reverse=True)
            if len(frequencies) > len(weights):
                return None
            total += sum(map(operator.mul, frequencies, weights))
        return total

    outgoing, incoming = direction(matrix), direction(zip(*matrix))
    candidates = [number for number in (outgoing, incoming) if number is not None]
    return (max(candidates) if candidates else None), outgoing, incoming


def center(matrix):
    rows = list(map(sum, matrix))
    cols = list(map(sum, zip(*matrix)))
    total = sum(rows)
    return [[N*N*value - N*(rows[i] + cols[j]) + total for j, value in enumerate(row)]
            for i, row in enumerate(matrix)]


def hermitian(centered, cos_scaled, sin_scaled):
    real = [[cos_scaled * (centered[i][j] + centered[j][i]) for j in range(N)] for i in range(N)]
    imag = [[sin_scaled * (centered[j][i] - centered[i][j]) for j in range(N)] for i in range(N)]
    return ([a + [-value for value in b] for a, b in zip(real, imag)]
            + [a + b for a, b in zip(imag, real)])


def approximate_top(form):
    """Power iteration is used only to propose the integer certificate."""
    dimension = len(form)
    matrix = [[entry / UNIT for entry in row] for row in form]
    shift = max(sum(map(abs, row)) for row in matrix)
    vector = [math.sin(i * 12.73) for i in range(dimension)]
    result = 0
    for _ in range(160):
        image = [sum(map(operator.mul, row, vector)) for row in matrix]
        result = sum(map(operator.mul, image, vector)) / sum(v*v for v in vector)
        next_vector = [a + shift*b for a, b in zip(image, vector)]
        norm = math.sqrt(sum(x*x for x in next_vector))
        if norm == 0:
            return 0
        vector = [x / norm for x in next_vector]
    return result


def cholesky(form, upper_milli):
    """Propose a rounded integer factor for a slightly smaller matrix."""
    factor = []
    diagonal = (upper_milli - 2) * UNIT
    for i, source in enumerate(form):
        row = []
        for j in range(i):
            other = factor[j]
            dot = sum(map(operator.mul, row, other))
            row.append((-1000*source[j] - dot) / other[j])
        square = diagonal - 1000*source[i] - sum(x*x for x in row)
        if square <= 0:
            return None
        row.append(math.sqrt(square))
        factor.append(row)
    return [[round(value) for value in row] for row in factor]


def certificate_margin(form, upper_milli, factor):
    """Pure integer check: target minus the candidate Gram matrix is positive."""
    n = len(form)
    assert len(factor) == n and all(len(row) == i + 1 for i, row in enumerate(factor))
    margin = [upper_milli * UNIT - 1000 * form[i][i] - sum(x*x for x in row)
              for i, row in enumerate(factor)]
    for i, row in enumerate(factor):
        for j in range(i):
            assert form[i][j] == form[j][i]
            difference = abs(-1000*form[i][j] - sum(map(operator.mul, row, factor[j])))
            margin[i] -= difference
            margin[j] -= difference
    return min(margin)


def validate_matrix_form(matrix, coordinates, delta, coefficients):
    """Direct projected edge sum versus matrix form on a supplied physical chart."""
    real, imag = coefficients
    theta = tuple(math.tau * q / N for q in coordinates)
    direct = 0
    for a, row in enumerate(matrix):
        for b, count in enumerate(row):
            phase = theta[b] - theta[a]
            direct += count * (real * math.cos(phase) + imag * math.sin(phase)) / TRIG_SCALE
    vector = [math.cos(t) for t in theta] + [math.sin(t) for t in theta]
    assert abs(sum(vector[:N])) < 10**-10 and abs(sum(vector[N:])) < 10**-10
    form = hermitian(center(matrix), *coefficients)
    factored = sum(v * sum(map(operator.mul, row, vector)) for v, row in zip(vector, form)) / UNIT
    assert abs(direct - factored) < 10**-8, delta
    return direct


def exception_bound(weight, upper_milli):
    # Each exceptional edge can lose at most 2 + 4/TRIG_SCALE units.
    # A matrix upper bound in thousandths applies to a vector with norm sqrt(N).
    gap = Fraction(weight, TRIG_SCALE) - Fraction(N * upper_milli, 1000)
    return max(0, math.ceil(gap / Fraction(2 * TRIG_SCALE + 4, TRIG_SCALE)))


def bound(matrix, weight, delta, coefficients):
    form = hermitian(center(matrix), *coefficients)
    estimate = approximate_top(form)
    for padding in PADDING:
        up = math.ceil(1000 * estimate) + padding
        factor = cholesky(form, up)
        if factor is None:
            continue
        margin = certificate_margin(form, up, factor)
        if margin > 0:
            return {
                "increment": delta, "upper_milli": up, "estimate": estimate, "padding": padding,
                "exact_minimum_margin": margin, "exception_lower_bound": exception_bound(weight, up),
            }, factor
    return {"increment": delta, "upper_milli": None, "estimate": estimate}, None


def check_assignment():
    cases = 0
    rng = random.Random(20261207371)
    for n in range(1, 7):
        for d in range(1, n + 1):
            for _ in range(8):
                counts = [rng.randint(1, 7) for _ in range(d)]
                weights = [rng.randint(-10, 10) for _ in range(n)]
                expected = min(sum(map(operator.mul, counts, choice)) for choice in permutations(weights, d))
                relaxed = sum(map(operator.mul, sorted(counts, reverse=True), sorted(weights)))
                assert expected == relaxed
                cases += 1
    return cases


def plant_packet(delta, exceptions, rng):
    chart = list(range(N))
    rng.shuffle(chart)
    indices = [chart.index(glyph) for glyph in range(N)]
    following = [(panel, t) for panel, size in enumerate(run.CANONICAL_LENGTHS) for t in range(5, size - 1)]
    outside = set(rng.sample(following, exceptions))
    packet, source = [], []
    for panel, size in enumerate(run.CANONICAL_LENGTHS):
        registers = rng.choices(range(N), k=5)
        body = [66]
        plain = []
        for t in range(size - 1):
            value = rng.randrange(30, N) if (panel, t) in outside else rng.randrange(30)
            lane = t % 5
            residue = (value + registers[lane]) % N
            body.append(chart[residue])
            plain.append(value)
            registers[lane] = (registers[lane] + value + delta) % N
        recovered = [(indices[body[t+1]] - indices[body[t-4]] - delta) % N for t in range(5, len(plain))]
        assert recovered == plain[5:]
        packet.append(tuple(body))
        source.append(plain)
    assert sum(p >= 30 for plain in source for p in plain[5:]) == exceptions
    return tuple(packet), indices


def qualify(phases, weights):
    rng = random.Random(PLANT_SEED)
    checks = []
    for trial in range(12):
        delta = (0, 1, rng.randrange(N))[trial % 3]
        exceptions = 0 if trial % 2 == 0 else 8
        packet, indices = plant_packet(delta, exceptions, rng)
        matrix = adjacency(packet, range(N))
        lower, _, _ = lower_rational(matrix, weights)
        assert lower is not None
        scores = validate_matrix_form(matrix, indices, delta, phases[delta])
        assert scores >= lower / TRIG_SCALE - exceptions * (2 + 4/TRIG_SCALE) - 10**-8
        row, factor = bound(matrix, lower, delta, phases[delta])
        assert factor is not None and row["exception_lower_bound"] <= exceptions
        checks.append({"increment": delta, "actual_exceptions": exceptions, "bound": row, "direct_scores": scores})
    return {"assignment_oracle_cases": check_assignment(), "packets": checks}


def main():
    start_utc, start = run.now(), perf_counter()
    phases, weights = trig_tables()
    quality = qualify(phases, weights)
    eyes, _, glyphs, _ = run.read_eyes()
    matrix = adjacency(eyes, glyphs)
    weight, rows, columns = lower_rational(matrix, weights)
    assert weight is not None
    bounds = []
    factors = []
    for delta, coefficients in enumerate(phases):
        result, factor = bound(matrix, weight, delta, coefficients)
        bounds.append(result)
        factors.append(factor)
    content = json.dumps(factors, separators=(",", ":")).encode("ascii")
    FACTOR_PATH.write_bytes(gzip.compress(content, mtime=0))
    receipt = {
        "start_utc": start_utc, "end_utc": run.now(), "wall_seconds": perf_counter() - start,
        "trig_scale": TRIG_SCALE, "matrix_unit": UNIT, "plant_seed": PLANT_SEED,
        "edge_counts": sum(map(sum, matrix)), "certified_arc_weights": weights,
        "row_score_lower": rows, "column_score_lower": columns, "phases": phases,
        "quality": quality, "bounds": bounds, "exact_factor_pin": run.fingerprint(FACTOR_PATH),
    }
    run.dump(RECEIPT_PATH, receipt)
    completed = [item["exception_lower_bound"] for item in bounds if item["upper_milli"] is not None]
    print({"certificates": len(completed), "completed_min": min(completed, default=None),
           "completed_max": max(completed, default=None), "lower_arc_mass": weight / TRIG_SCALE})


if __name__ == "__main__":
    main()
