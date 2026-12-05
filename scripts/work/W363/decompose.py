"""Anonymous IID histogram likelihood, exact order centering, and calibration."""

from collections import Counter
from functools import lru_cache
import math
from statistics import mean, pstdev

from model import SHAPE_SUPPORTS, shape_counts


METHODS = ("repeat", "distinct", "histogram", "order", "combined")
RIDGE = 0.01


def histogram(body):
    return tuple(sorted(Counter(body).values()))


def parameters(books, mode):
    counts = []
    for source in ("EN", "FI"):
        text = "".join(books[source][i] for i in range(1, 17))
        if mode == "unspaced":
            text = text.replace(" ", "")
        counts.append(Counter(text))
    alphabet = sorted(counts[0].keys() | counts[1].keys()) + ["\0"]
    return tuple(tuple((counts[ch] + 1) / (sum(counts.values()) + len(alphabet)) for ch in alphabet)
                 for counts in counts)


@lru_cache(maxsize=None)
def iid_likelihood(profile, probabilities):
    """Coefficient of a product with at most one occupancy class per letter."""
    target = Counter(profile)
    multiplicities = sorted(target)
    maxima = tuple(target[k] for k in multiplicities)
    polynomial = {tuple(0 for _ in maxima): 1.0}
    for probability in probabilities:
        powers = [probability ** m for m in multiplicities]
        next_polynomial = polynomial.copy()
        for state, coefficient in polynomial.items():
            for i, power in enumerate(powers):
                if state[i] < maxima[i]:
                    advanced = state[:i] + (state[i] + 1,) + state[i + 1:]
                    next_polynomial[advanced] = next_polynomial.get(advanced, 0.0) + coefficient * power
        polynomial = next_polynomial
    coefficient = polynomial.get(maxima, 0.0)
    return coefficient * math.prod(math.factorial(k) for k in maxima)


def iid_margin(profile, frequency):
    english, finnish = (iid_likelihood(profile, row) for row in frequency)
    assert english > 0 and finnish > 0, (len(profile), len(frequency[0]))
    return math.log(finnish) - math.log(english)


@lru_cache(maxsize=None)
def falling(n, k):
    return math.prod(range(n - k + 1, n + 1)) if n >= k else 0


@lru_cache(maxsize=None)
def expected_shape(profile):
    width = sum(profile)
    multiplicities = Counter(profile)
    lags = [0.0] * 5 + [len(profile)]
    for gap in range(1, width):
        numerator = sum(repetitions * falling(n, 2) * falling(width - n, gap - 1)
                        for n, repetitions in multiplicities.items())
        e = (width - gap) * numerator / falling(width, gap + 1)
        category = (gap > 1) + (gap > 2) + (gap > 4) + (gap > 8)
        lags[category] += e
    pair = sum(falling(n, 2) for n in profile) / width
    triple_all = sum(falling(n, 3) for n in profile) / falling(width, 2)
    triple_pair = sum(falling(n, 2) * (width - n) for n in profile) / falling(width, 2)
    return (lags, [width - 1 - pair, pair],
            [triple_all, triple_pair, triple_pair, triple_pair, width - 2 - triple_all - 3 * triple_pair])


def coefficients(counts):
    en, fi = counts
    return tuple(tuple(
        math.log((right[i] + 1) / (sum(right.values()) + size))
        - math.log((left[i] + 1) / (sum(left.values()) + size))
        for i in range(size)
    ) for left, right, size in zip(en, fi, SHAPE_SUPPORTS))


def using_coefficients(bins, beta):
    return math.fsum(x * weight for family, weights in zip(bins, beta)
                     for x, weight in zip(family, weights))


def observed_shape(body):
    return [[family[i] for i in range(size)]
            for family, size in zip(shape_counts(body), SHAPE_SUPPORTS)]


def raw_scores(body, beta, frequency):
    profile = histogram(body)
    expected = using_coefficients(expected_shape(profile), beta)
    repeat = using_coefficients(observed_shape(body), beta)
    return repeat, iid_margin(profile, frequency), repeat - expected


def log_loss(value, answer):
    signed = -value if answer else value
    return max(0.0, signed) + math.log1p(math.exp(-abs(signed)))


def sigmoid(value):
    exp = math.exp(-abs(value))
    return 1 / (1 + exp) if value >= 0 else exp / (1 + exp)


def logistic_stats(values, labels, beta):
    logits = [math.fsum(w * x for w, x in zip(beta, row)) for row in values]
    loss = mean(log_loss(value, label) for value, label in zip(logits, labels))
    fitted = [sigmoid(value) for value in logits]
    error = [x - y for x, y in zip(fitted, labels)]
    slopes = [x * (1 - x) for x in fitted]
    # The intercept uses the unpenalized class prior.
    loss += RIDGE * (beta[1] ** 2 + beta[2] ** 2) / 2
    gradient = [mean(e * row[i] for e, row in zip(error, values)) + (RIDGE * beta[i] if i else 0)
                for i in range(3)]
    hessian = [[mean(s * row[i] * row[j] for s, row in zip(slopes, values))
                + (RIDGE if i == j and i else 0)
                for j in range(3)] for i in range(3)]
    return loss, gradient, hessian


def solve_three(hessian, gradient):
    matrix = [row + [target] for row, target in zip(hessian, gradient)]
    for col in range(3):
        pivot = max(range(col, 3), key=lambda row: abs(matrix[row][col]))
        matrix[col], matrix[pivot] = matrix[pivot], matrix[col]
        divisor = matrix[col][col]
        matrix[col] = [element / divisor for element in matrix[col]]
        for row in range(3):
            if row != col:
                factor = matrix[row][col]
                matrix[row] = [a - factor * b for a, b in zip(matrix[row], matrix[col])]
    return [row[-1] for row in matrix]


def calibrate(features, labels):
    center = [mean(column) for column in zip(*features)]
    spread = [pstdev(column) or 1.0 for column in zip(*features)]
    values = [[1.0] + [(x - m) / scale for x, m, scale in zip(row, center, spread)] for row in features]
    beta = [0.0, 0.0, 0.0]
    iterations = 0
    for _ in range(50):
        loss, grad, hess = logistic_stats(values, labels, beta)
        if max(map(abs, grad)) < 1e-10:
            break
        step = solve_three(hess, grad)
        fraction = 1.0
        while fraction > 2.0 ** -48:
            candidate = [a - fraction * b for a, b in zip(beta, step)]
            next_loss, _, _ = logistic_stats(values, labels, candidate)
            if next_loss <= loss:
                beta = candidate
                break
            fraction /= 2
        iterations += 1
    loss, grad, _ = logistic_stats(values, labels, beta)
    maximum_gradient = max(map(abs, grad))
    assert maximum_gradient <= 1e-8, maximum_gradient
    return dict(center=center, spread=spread, beta=beta, loss=loss, max_gradient=maximum_gradient,
                iterations=iterations)


def combined(hist, order, fitted):
    centered = [(x - m) / d for x, m, d in zip((hist, order), fitted["center"], fitted["spread"])]
    return fitted["beta"][0] + math.fsum(w * x for w, x in zip(fitted["beta"][1:], centered))
