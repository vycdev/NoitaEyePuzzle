"""Upper bound on omission accuracy from paired, supplied bank charts."""

import argparse
import json
import math
import time
from collections import Counter
from itertools import combinations, groupby, product
from pathlib import Path

import numpy as np

from audit import third_ranks
from screen import read_eye, rng_for


OUT = Path("results/work/W195/omission_oracle.json")
EXPOSURES = (1, 2, 4, 8)
DOSES = (.25, .5, .75, 1., 1.25, 1.5)
CASES = 512


def chart_pairs(a):
    b = a + 1
    available = tuple(rank for rank in range(28) if rank != a)
    alternatives = []
    for rotation in range(27):
        first = available[rotation:] + available[:rotation]
        second = tuple(a if rank == b else rank for rank in first)
        first_mult = 1 + (first[0] == b)
        second_mult = 1 + (second[0] == (b + 1) % 28)
        alternatives.append((first, second, first.index(b), first_mult, second_mult))
    return alternatives


def check_chart_pairs():
    pairs = [chart_pairs(a) for a in range(0, 28, 2)]
    for a, possibilities in zip(range(0, 28, 2), pairs, strict=True):
        for column, omit in enumerate((a, a + 1)):
            exact = Counter(third_ranks(s, omit) for s in range(28))
            oracle_counts = {row[column]: row[3 + column] for row in possibilities}
            assert exact == oracle_counts
        for first, second, marker, _, _ in possibilities:
            assert [i for i in range(27) if first[i] != second[i]] == [marker]
    return pairs


def run_geometry(predecessors, words):
    runs = Counter()
    for predecessor, word in zip(predecessors, words, strict=True):
        for i, (third, entries) in enumerate(groupby(word >= 56)):
            length = sum(1 for _ in entries)
            if third:
                previous = predecessor - 56 if i == 0 and predecessor >= 56 else -1
                runs[length, previous] += 1
    return runs


def counted_run(weights, marker, length, predecessor):
    """Conditional marker-count law via last-letter states."""
    law = np.zeros((len(weights), length + 1))
    law[:, 0] = weights
    if predecessor >= 0:
        law[predecessor, 0] = 0
    law[marker, 1] = law[marker, 0]
    law[marker, 0] = 0
    for _ in range(1, length):
        law = weights[:, None] * (law.sum(axis=0) - law)
        law[marker, 1:] = law[marker, :-1]
        law[marker, 0] = 0
    counts = law.sum(axis=0)
    return counts / counts.sum()


def counted_packet(weights, marker, runs):
    result = np.ones(1)
    for (length, predecessor), times in runs.items():
        counts = counted_run(weights, marker, length, predecessor)
        if times > 1:
            counts = np.polynomial.polynomial.polypow(counts, times)
        result = np.convolve(result, counts)
    return result / result.sum()


def fft_counts(weights, marker, runs, exposure):
    """Independent coefficient extraction from direct transfer evaluations."""
    n = exposure * sum(length * times for (length, _), times in runs.items())
    size = 1 << n.bit_length()
    roots = np.exp(-2j * np.pi * np.arange(size) / size)
    weighted_roots = np.broadcast_to(weights, (size, len(weights))).astype(complex).copy()
    weighted_roots[:, marker] *= roots
    transform = np.ones(size, dtype=complex)
    for (length, predecessor), times in runs.items():
        end = weighted_roots.copy()
        if predecessor >= 0:
            end[:, predecessor] = 0
        for _ in range(1, length):
            end = (end.sum(axis=1, keepdims=True) - end) * weighted_roots
        values = end.sum(axis=1)
        transform *= (values / values[0]) ** (times * exposure)
    result = np.fft.ifft(transform)
    assert np.max(np.abs(result.imag)) < 1e-10
    assert result.real.min() > -1e-10
    return result.real[:n + 1]


def check_small():
    rng = rng_for(12)
    largest = 0.
    paths = 0
    for _ in range(96):
        alphabet = int(rng.integers(2, 5))
        length = int(rng.integers(1, 6))
        marker = int(rng.integers(alphabet))
        previous = int(rng.integers(-1, alphabet))
        weights = rng.integers(1, 7, size=alphabet)
        exact = [0] * (length + 1)
        for word in product(range(alphabet), repeat=length):
            if word[0] != previous and all(a != b for a, b in zip(word, word[1:])):
                exact[word.count(marker)] += math.prod(int(weights[glyph]) for glyph in word)
                paths += 1
        score = counted_run(weights, marker, length, previous)
        predicted = np.array(exact, dtype=float) / sum(exact)
        largest = max(largest, float(np.max(np.abs(score - predicted))))
    assert largest < 1e-13
    return paths, largest


def check_sufficiency(first, second, marker, q0, q1):
    # Among legal paths of a fixed tape, common path weights cancel. The
    # normalizers are constant, leaving an exponential tilt on marker count.
    comparable = (q0 > 1e-160) & (q1 > 1e-160)
    x = np.arange(len(q0))[comparable]
    log_tilt = np.log(q1[comparable]) - np.log(q0[comparable]) - x * np.log(second[marker] / first[marker])
    assert np.ptp(log_tilt) < 1e-9
    return float(np.ptp(log_tilt))


def run_oracle(cpu_cap):
    wall0, cpu0 = time.perf_counter(), time.process_time()
    predecessors, words = read_eye()
    runs = run_geometry(predecessors, words)
    pairs = check_chart_pairs()
    tiny_paths, tiny_error = check_small()
    results = []
    max_fft = 0.
    max_tilt = 0.
    for d, exponent in enumerate(DOSES):
        result = []
        for case in range(CASES):
            if time.process_time() - cpu0 > cpu_cap:
                break
            rng = rng_for(11, d * CASES + case)
            source = rng.permutation(np.arange(1, 29, dtype=float) ** -exponent)
            alternatives = pairs[int(rng.integers(14))]
            chart_masses = [a + b for _, _, _, a, b in alternatives]
            which = rng.choice(27, p=np.array(chart_masses) / 56)
            chart0, chart1, marker, mult0, mult1 = alternatives[which]
            weights0, weights1 = source[list(chart0)], source[list(chart1)]
            law0 = counted_packet(weights0, marker, runs)
            law1 = counted_packet(weights1, marker, runs)
            max_tilt = max(max_tilt, check_sufficiency(weights0, weights1, marker, law0, law1))
            prior0 = mult0 / (mult0 + mult1)
            numbers = []
            for exposure in EXPOSURES:
                numbers.append(float(np.maximum(prior0 * law0, (1 - prior0) * law1).sum()))
                if case == 0:
                    check0 = fft_counts(weights0, marker, runs, exposure)
                    check1 = fft_counts(weights1, marker, runs, exposure)
                    # Polynomial powering trims structurally impossible trailing counts.
                    padded0 = np.pad(law0, (0, len(check0) - len(law0)))
                    padded1 = np.pad(law1, (0, len(check1) - len(law1)))
                    error = max(np.max(np.abs(padded0 - check0)), np.max(np.abs(padded1 - check1)))
                    max_fft = max(max_fft, float(error))
                if exposure < EXPOSURES[-1]:
                    law0, law1 = np.convolve(law0, law0), np.convolve(law1, law1)
            assert all(.5 - 1e-13 <= accuracy <= 1 + 1e-13 for accuracy in numbers)
            assert all(a <= b + 1e-13 for a, b in zip(numbers, numbers[1:]))
            result.append(numbers)
        if not result:
            break
        numbers = np.array(result)
        bound_width = math.sqrt(math.log(24 / .05) / (8 * len(numbers)))
        means = numbers.mean(axis=0)
        bounds = np.minimum(1, means + bound_width)
        results.append({
            "exponent": exponent, "n": len(numbers), "means": means.tolist(),
            "hoeffding_upper": bounds.tolist(),
            "quantiles": np.quantile(numbers, [.05, .5, .95], axis=0).tolist(),
            "cases": numbers.round(12).tolist(),
        })
    assert max_fft < 1e-10
    data = {
        "exposures": EXPOSURES, "runs": [[*key, count] for key, count in sorted(runs.items())],
        "physical_glyphs": sum(length * count for (length, _), count in runs.items()),
        "chart_pairs_verified": len(pairs) * 27, "tiny_paths": tiny_paths,
        "maximum_tiny_error": tiny_error, "maximum_fft_error": max_fft, "maximum_log_tilt_range": max_tilt,
        "doses": results, "capped": sum(row["n"] for row in results) != len(DOSES) * CASES,
        "wall_seconds": time.perf_counter() - wall0, "cpu_seconds": time.process_time() - cpu0,
    }
    OUT.write_text(json.dumps(data, separators=(",", ":"), allow_nan=False) + "\n")
    print(json.dumps({**data, "doses": [{k: v for k, v in row.items() if k != "cases"}
                                       for row in results]}), flush=True)


def run_exact(cpu_cap):
    wall0, cpu0 = time.perf_counter(), time.process_time()
    predecessors, words = read_eye()
    runs = run_geometry(predecessors, words)
    assert all(previous < 0 for _, previous in runs)
    for alternatives in check_chart_pairs():
        assert Counter((row[3], row[4]) for row in alternatives) == {(1, 1): 25, (2, 1): 1, (1, 2): 1}
    pairs = list(combinations(range(28), 2))
    audited = (0, len(pairs) // 2, len(pairs) - 1)
    masses = np.array([50, 3, 3]) / 56
    priors = np.array([.5, 1 / 3, 2 / 3])
    max_error = 0.
    max_tv_error = 0.
    results = []
    for exponent in DOSES:
        weights = np.arange(1, 29, dtype=float) ** -exponent
        accuracies = []
        from_tv = []
        for i, (a, b) in enumerate(pairs):
            if time.process_time() - cpu0 > cpu_cap:
                break
            rest = [w for k, w in enumerate(weights) if k not in (a, b)]
            law_a = np.array([weights[b], *rest])
            law_b = np.array([weights[a], *rest])
            counts_a = counted_packet(law_a, 0, runs)
            counts_b = counted_packet(law_b, 0, runs)
            measures = []
            l1_measures = []
            for exposure in EXPOSURES:
                p = priors[:, None] * counts_a
                q = (1 - priors[:, None]) * counts_b
                measures.append(float(masses @ np.maximum(p, q).sum(axis=1)))
                l1_measures.append(.5 + .5 * math.fsum(
                    m * math.fsum(abs(a_i - b_i) for a_i, b_i in zip(p_i, q_i))
                    for m, p_i, q_i in zip(masses, p, q, strict=True)))
                if i in audited:
                    check_a = fft_counts(law_a, 0, runs, exposure)
                    check_b = fft_counts(law_b, 0, runs, exposure)
                    fft_measure = masses @ np.maximum(priors[:, None] * check_a,
                                                      (1 - priors[:, None]) * check_b).sum(axis=1)
                    max_error = max(max_error, abs(measures[-1] - fft_measure))
                if exposure < EXPOSURES[-1]:
                    counts_a = np.convolve(counts_a, counts_a)
                    counts_b = np.convolve(counts_b, counts_b)
            accuracies.append(measures)
            from_tv.append(l1_measures)
        if not accuracies:
            break
        means = np.mean(accuracies, axis=0)
        tv_means = [math.fsum(cases) / len(accuracies) for cases in zip(*from_tv, strict=True)]
        max_tv_error = max(max_tv_error, float(np.max(np.abs(means - tv_means))))
        results.append({"exponent": exponent, "pairs": len(accuracies), "means": means.tolist(),
                        "cases": np.round(accuracies, 12).tolist()})
    assert max(max_error, max_tv_error) < 1e-10
    data = {
        "exposures": EXPOSURES, "doses": results, "maximum_fft_error": max_error,
        "maximum_aggregation_error": max_tv_error, "cpu_seconds": time.process_time() - cpu0,
        "wall_seconds": time.perf_counter() - wall0,
        "capped": sum(row["pairs"] for row in results) != len(DOSES) * len(pairs),
    }
    OUT.with_name("omission_exact.json").write_text(json.dumps(data, separators=(",", ":")) + "\n")
    print(json.dumps({**data, "doses": [{k: v for k, v in row.items() if k != "cases"}
                                       for row in results]}), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cpu-cap", type=float, default=300)
    parser.add_argument("--exact", action="store_true")
    args = parser.parse_args()
    runner = run_exact if args.exact else run_oracle
    runner(args.cpu_cap)
