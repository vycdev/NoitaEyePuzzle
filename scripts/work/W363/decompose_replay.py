"""Reproduce the decomposition with alternate counts and calculations."""

from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import permutations
import json
import math
import time

from corpus import CELLS, MODES, SECTIONS, SOURCES, book_bytes, digest, read_json
from decompose import METHODS, expected_shape, iid_likelihood
from decompose_run import DATA, DEV_SECTIONS, EVAL_COUNT, REPLICATES, check_frozen, stream
from replay import SIZES, alternate_starts, alt_crop, densify, replay_book, replay_shape, reserve
from run import BULK, cell_name, pin, save, unpack, utc


@lru_cache(maxsize=None)
def inverse_moment(profile):
    width = sum(profile)
    equal_pair = 0
    triple_all = 0
    triple_one = 0
    lags = [Fraction(0)] * 5 + [Fraction(len(profile))]
    for n in profile:
        if n < 2:
            continue
        endpoint = Fraction(n * (n - 1), width * (width - 1))
        equal_pair += (width - 1) * endpoint
        triple_all += endpoint * (n - 2)
        triple_one += endpoint * (width - n)
        for gap in range(1, width):
            free_cells = gap - 1
            probability = endpoint * Fraction(
                math.comb(width - n, free_cells), math.comb(width - 2, free_cells),
            )
            slot = next(i for i, hi in enumerate((1, 2, 4, 8, width)) if gap <= hi)
            lags[slot] += (width - gap) * probability
    all_distinct = width - 2 - triple_all - 3 * triple_one
    return (lags, [width - 1 - equal_pair, equal_pair],
            [triple_all, triple_one, triple_one, triple_one, all_distinct])


@lru_cache(maxsize=None)
def recursive_prob(profile, probabilities):
    bins = tuple(sorted(Counter(profile).items()))
    powers = tuple(tuple(p ** m for m, _ in bins) for p in probabilities)

    @lru_cache(maxsize=None)
    def search(letter, state):
        total = sum(state)
        if not total:
            return 1.0
        if total > len(probabilities) - letter:
            return 0.0
        parts = [search(letter + 1, state)] if total < len(probabilities) - letter else []
        for i, count in enumerate(state):
            if count:
                tail = state[:i] + (count - 1,) + state[i + 1:]
                parts.append(count * powers[letter][i] * search(letter + 1, tail))
        return math.fsum(parts)
    return search(0, tuple(n for _, n in bins))


def all_partitions(total, lower=1):
    if total == 0:
        yield ()
    for first in range(lower, total + 1):
        for rest in all_partitions(total - first, first):
            yield (first,) + rest


def check_tiny():
    tiny_controls = 0
    probabilities = (0.1, 0.2, 0.3, 0.4)
    for width in range(3, 8):
        for profile in all_partitions(width):
            explicit = set(permutations(tuple(i for i, n in enumerate(profile) for _ in range(n))))
            totals = [[0] * size for size in SIZES]
            for body in explicit:
                for total, counts in zip(totals, densify(replay_shape(body))):
                    for i, count in enumerate(counts):
                        total[i] += count
            for total, analytic, original in zip(totals, inverse_moment(profile), expected_shape(profile)):
                assert [Fraction(n, len(explicit)) for n in total] == analytic
                assert all(abs(float(a) - b) < 1e-12 for a, b in zip(analytic, original))
            enumerated = math.fsum(math.prod(p ** k for p, k in zip(order, profile))
                                   for order in permutations(probabilities, len(profile)))
            assert math.isclose(enumerated, recursive_prob(profile, probabilities), rel_tol=1e-13)
            assert math.isclose(enumerated, iid_likelihood(profile, probabilities), rel_tol=1e-13)
            tiny_controls += 1
    return tiny_controls


def independent_inputs():
    books = {s: replay_book(s, book_bytes(s)) for s in SOURCES}
    bookings = {s: {i: bytearray(len(text)) for i, text in book.items()} for s, book in books.items()}
    for row in unpack(BULK / "evaluator.json.gz").values():
        section, lo, hi = row["position"]
        bookings[row["source"]][section][lo:hi] = bytes([1]) * (hi - lo)
    dev = {}
    test = {}
    for source in ("EN", "FI"):
        dev[source], test[source] = [], []
        for role, sections in (("dev", DEV_SECTIONS), ("test", SECTIONS)):
            for section in sections:
                candidates = list(alternate_starts(section, books[source][section]))
                stream(role, source, section).shuffle(candidates)
                size = 12 if role == "dev" else (7 if section > 42 else 8)
                roots = reserve(candidates, bookings[source], size)
                (dev if role == "dev" else test)[source].extend(roots)
    minimum = 2 * sum(map(len, books["KIVI"].values())) // 3
    cursor = 0
    all_prose = []
    for section, text in books["KIVI"].items():
        all_prose.extend(pos for pos in alternate_starts(section, text) if cursor + pos[1] >= minimum)
        cursor += len(text)
    stream("test", "KIVI").shuffle(all_prose)
    test["KIVI"] = reserve(all_prose, bookings["KIVI"], EVAL_COUNT)
    return books, dev, test


def independent_frequencies(book, mode):
    counts = [Counter() for _ in range(2)]
    for i, source in enumerate(("EN", "FI")):
        for section in range(1, 17):
            counts[i].update(c for c in book[source][section] if c != " " or mode == "spaced")
    alphabet = sorted(set(counts[0]) | set(counts[1])) + ["\0"]
    return tuple(tuple((row[c] + 1) / (sum(row.values()) + len(alphabet)) for c in alphabet)
                 for row in counts)


def independent_margin(bins, table):
    english, finnish = table
    scores = []
    for bank in (english, finnish):
        value = sum(n * math.log((bank[i][j] + 1) / (sum(bank[i].values()) + SIZES[i]))
                    for i, row in enumerate(bins) for j, n in enumerate(row) if n)
        scores.append(value)
    return scores[1] - scores[0]


def uncoupled(body, table, probabilities):
    profile = tuple(sorted(body.count(v) for v in set(body)))
    probabilities = [recursive_prob(profile, row) for row in probabilities]
    hist = math.log(probabilities[1] / probabilities[0])
    original = independent_margin(densify(replay_shape(body)), table)
    center = independent_margin(inverse_moment(profile), table)
    return original, hist, original - center


def verify_calibration(inputs, target, saved):
    averages = [sum(column) / len(column) for column in zip(*inputs)]
    rms = [(sum((value - avg) ** 2 for value in column) / len(column)) ** 0.5 or 1.0
           for avg, column in zip(averages, zip(*inputs))]
    assert all(abs(a - b) <= 1e-10 for a, b in zip(averages, saved["center"]))
    assert all(abs(a - b) <= 1e-10 for a, b in zip(rms, saved["spread"]))
    deriv = [0.0, 0.0, 0.0]
    risk = 0.0
    coefs = saved["beta"]
    for row, label in zip(inputs, target):
        x = [1] + [(v - avg) / sd for v, avg, sd in zip(row, averages, rms)]
        score = sum(a * b for a, b in zip(x, coefs))
        fitted = 1 / (1 + math.exp(-score))
        for i, xi in enumerate(x):
            deriv[i] += (fitted - label) * xi
        risk -= math.log(fitted if label else 1 - fitted)
    scaled = [deriv[0] / len(target)] + [
        deriv[i] / len(target) + 0.01 * coefs[i] for i in (1, 2)]
    assert max(map(abs, scaled)) < 1e-8
    risk = risk / len(target) + 0.005 * (coefs[1] ** 2 + coefs[2] ** 2)
    assert abs(risk - saved["loss"]) < 1e-10
    return max(map(abs, scaled))


def replay():
    began = time.monotonic()
    check_frozen()
    sealed = read_json(DATA / "seal.json")
    metadata = read_json(DATA / "prepare.json")
    paths = {name: DATA / f"{name}.json.gz" for name in sealed["inputs"]}
    for name, path in paths.items():
        assert pin(path) == sealed["inputs"][name]
    assert pin(DATA / "calibration.json") == sealed["calibration"]
    assert pin(DATA / "predictions.json.gz") == sealed["predictions"]
    assert pin(BULK / "evaluator.json.gz") == metadata["primary_evaluator"]
    calibration = read_json(DATA / "calibration.json")
    dev, test, models = [unpack(DATA / f"{name}.json.gz") for name in ("dev", "test", "frequencies")]
    scores = unpack(DATA / "predictions.json.gz")
    original_model = unpack(BULK / "counts.json.gz")
    books, dev_roots, test_roots = independent_inputs()
    assert {**dev_roots, "KIVI": []} == metadata["dev_roots"]
    by_mode = {mode: independent_frequencies(books, mode) for mode in MODES}
    assert {k: list(map(list, v)) for k, v in by_mode.items()} == models
    alphas = {source: {mode: sorted({ch for text in book.values() for ch in text
                                    if mode == "spaced" or ch != " "})
                       for mode in MODES}
              for source, book in books.items()}
    assert alphas == metadata["alpha"]
    order = [(s, i) for s in SOURCES for i in range(EVAL_COUNT)]
    stream("tickets").shuffle(order)
    expected_answers = {}
    error = 0.0
    natural = 0
    histogram = 0
    gradients = {}
    for mode, width in CELLS:
        key = cell_name(mode, width)
        beta = [list(map(dict, series)) for series in original_model[key]["repeat"]]
        d_counts = [dict(series[0]) for series in original_model[key]["distinct"]]
        probabilities = by_mode[mode]
        dev_features = []
        answers = []
        for source in ("EN", "FI"):
            expected = [alt_crop(books[source][section], lo, hi, mode, width)
                        for section, lo, hi in dev_roots[source]]
            assert expected == dev[key][source]
            for body in expected:
                dev_features.append(uncoupled(body, beta, probabilities)[1:])
                answers.append(source == "FI")
        fit = calibration[key]
        gradients[key] = verify_calibration(dev_features, answers, fit)

        def verify(body, recorded, actual_calls=None):
            nonlocal error
            original, hist, center = uncoupled(body, beta, probabilities)
            values = [(d[len(set(body))] + 1 if len(set(body)) in d else 1) / (sum(d.values()) + width)
                      for d in d_counts]
            distinct = math.log(values[1] / values[0])
            combined = (fit["beta"][0]
                        + ((hist - fit["center"][0]) / fit["spread"][0]) * fit["beta"][1]
                        + ((center - fit["center"][1]) / fit["spread"][1]) * fit["beta"][2])
            for i, value in enumerate((original, distinct, hist, center, combined)):
                diff = abs(value - recorded[i])
                assert diff < 1e-9, (key, value, recorded[i])
                error = max(error, diff)
                producer_call = int(recorded[i] > 1e-12) - int(recorded[i] < -1e-12)
                assert producer_call == int(value > 1e-12) - int(value < -1e-12)
                if actual_calls is not None:
                    assert producer_call == actual_calls[METHODS[i]]

        for ticket, (source, index) in enumerate(order):
            name = str(ticket)
            section, lo, hi = test_roots[source][index]
            body = alt_crop(books[source][section], lo, hi, mode, width)
            vocabulary = alphas[source][mode]
            selected = stream("names", source, index, mode, width).sample(range(1, 65), len(vocabulary))
            inverse = dict(zip(selected, vocabulary))
            marker, *positions = test[name][key]
            assert marker == 0 and len(positions) == width
            assert "".join(inverse[i] for i in positions) == body
            answer = expected_answers.setdefault(name, dict(source=source, index=index,
                                                           position=[section, lo, hi], names={}))
            answer["names"][key] = selected
            entry = scores[name][key]
            verify(body, [entry["scores"][method] for method in METHODS], entry["calls"])
            natural += 1
            randomizer = stream("histogram", name, key)
            assert len(entry["controls"]) == REPLICATES
            for row in entry["controls"]:
                indices = list(range(width))
                randomizer.shuffle(indices)
                perturbed = "".join(body[i] for i in indices)
                assert Counter(perturbed) == Counter(body)
                verify(perturbed, row)
                histogram += 1
    raw_answers = json.dumps(expected_answers, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    save(DATA / "replay.json", dict(utc=utc(), seconds=time.monotonic() - began,
                                   sealed=pin(DATA / "seal.json"), evaluator_payload_sha256=digest(raw_answers.encode()),
                                   tiny_controls=check_tiny(), max_score_error=error, max_gradients=gradients,
                                   checked_natural=natural, checked_histogram=histogram))


if __name__ == "__main__":
    replay()
