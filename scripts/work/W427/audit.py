"""Independent IID-rejection sampler, finite toy oracle, and geometry replay."""

import itertools
import json
import math
from collections import Counter
from fractions import Fraction
from pathlib import Path

import numpy as np

from screen import (DOSES, K, NAMES, RESULTS, build_packet, panel_ranks_and_coverage,
                    primary_ranks, primary_words, rng_for, simulate, ticket_weights,
                    verify_packet)

AUDIT_SEED = 4272026120502
TINY_K = 3
TINY_LENGTHS = (3, 4)
TINY_START = 2
TINY_DRAWS = 50000


def audit_words(rng, n, draws, k, fixed, no_double, weights=None):
    if weights is not None:
        cumulative = weights.cumsum()
        outcomes = np.empty((n, draws), dtype=np.uint8)
        outcomes[0] = fixed
        for t in range(1, n):
            pending = np.arange(draws)
            while pending.size:
                candidate = np.searchsorted(cumulative, rng.integers(cumulative[-1], size=pending.size), side="right")
                legal = candidate != outcomes[t - 1, pending]
                outcomes[t, pending[legal]] = candidate[legal]
                pending = pending[~legal]
        return outcomes.T

    if not no_double:
        independent = np.arange(k, dtype=np.uint8)
        return rng.choice(independent, size=(draws, n))

    output = np.empty((draws, n), dtype=np.uint8)
    accepted = 0
    proposed = 0
    cap = 32 * draws
    while accepted < draws and proposed < cap:
        batch = min(cap - proposed, max(32, 2 * (draws - accepted)), 4096)
        candidates = rng.integers(0, k, size=(batch, n), dtype=np.uint8)
        proposed += batch
        if fixed is not None:
            candidates[:, 0] = fixed
        valid = np.all(candidates[:, 1:] != candidates[:, :-1], axis=1)
        keep = candidates[valid][:draws - accepted]
        output[accepted:accepted + len(keep)] = keep
        accepted += len(keep)
    if accepted != draws:
        raise TimeoutError(f"whole-panel rejection cap: {accepted}/{draws} in {proposed}")
    return output


def rational_scores(packet, k):
    full = Counter()
    trimmed = Counter()
    panel_total = Fraction()
    for word in packet:
        full.update(map(int, word))
        trimmed.update(map(int, word[1:]))
        panel_total += pearson(Counter(map(int, word)), len(word), k)
    return (
        pearson(full, sum(map(len, packet)), k),
        pearson(trimmed, sum(map(len, packet)) - len(packet), k),
        panel_total,
    )


def pearson(counts, n, k):
    expected = Fraction(n, k)
    return sum((counts[label] - expected) ** 2 / expected for label in range(k))


def independent_eye():
    source = Path("data/derived/messages.json")
    records = json.loads(source.read_text(encoding="utf-8"))["messages"]
    packet = []
    stems = []
    physical_cells = 0
    for name in NAMES:
        body_record = records[name]
        rows = [list(map(int, row)) for row in body_record["rendered_stream"].split("5")[:-1]]
        assert rows == body_record["rows"]
        decoded = []
        assigned = 0
        for top, bottom in zip(rows[::2], rows[1::2]):
            for x in range(0, max(len(top), len(bottom)), 3):
                upper, lower = top[x:x + 3], bottom[x:x + 3]
                if upper or lower:
                    assert (len(upper), len(lower)) in ((2, 1), (3, 3))
                    decoded.append(int("".join(map(str, upper[:2] + lower[:1])), 5))
                    assigned += 3
                    if len(upper) == 3:
                        decoded.append(int("".join(map(str, lower[1:][::-1] + upper[2:])), 5))
                        assigned += 3
        assert assigned == sum(map(len, rows))
        assert decoded == body_record["values"]
        stems.append(decoded[0])
        packet.append(tuple(decoded[1:]))
        physical_cells += assigned
    return tuple(packet), {"frames": stems, "physical_cells_checked": physical_cells,
                           "trigrams_checked": sum(map(len, packet)) + len(packet)}


def direct_words(law, n):
    """Enumerate all words and assign whole-path mass."""
    legal = {}
    fixed = law in ("fixed_66", "shift_15")
    weighted = law in DOSES
    if weighted:
        q = Fraction(1, TINY_K)
        weights = (q + DOSES[law], q - DOSES[law] / 2, q - DOSES[law] / 2)
    for word in itertools.product(range(TINY_K), repeat=n):
        if fixed and word[0] != TINY_START:
            continue
        if law != "iid" and any(a == b for a, b in zip(word, word[1:])):
            continue
        probability = Fraction(1)
        if weighted:
            for a, b in zip(word, word[1:]):
                probability *= weights[b] / (1 - weights[a])
        legal[word] = probability
    normalizer = sum(legal.values())
    if weighted:
        assert normalizer == 1
    return {word: mass / normalizer for word, mass in legal.items()}


def ticket_words(law, n):
    """Calculate exact masses from each sampler's ticket multiplicities."""
    k = TINY_K
    fixed = law in ("fixed_66", "shift_15")
    weights = (ticket_weights(k, 1, DOSES[law]).tolist() if law in DOSES else [1] * k)
    bag = list(itertools.chain.from_iterable([label] * w for label, w in enumerate(weights)))
    begin = [TINY_START] if fixed else list(range(k))
    words = {(label,): Fraction(1, len(begin)) for label in begin}
    for _ in range(1, n):
        extended = {}
        for prefix, chance in words.items():
            tickets = bag if law == "iid" else [label for label in bag if label != prefix[-1]]
            if law != "iid":
                excluded = prefix[-1]
                prefix_size = sum(weights[:excluded])
                mapped = bag[:prefix_size] + bag[prefix_size + weights[excluded]:]
                assert mapped == tickets
            for label, m in Counter(tickets).items():
                extended[prefix + (label,)] = chance * Fraction(m, len(tickets))
        words = extended
    return words


def tiny_joint(law):
    lcms = (sum(TINY_LENGTHS), sum(TINY_LENGTHS) - len(TINY_LENGTHS), math.lcm(*TINY_LENGTHS))
    expected = {}
    for n in TINY_LENGTHS:
        head, tickets = direct_words(law, n), ticket_words(law, n)
        assert head == tickets
        expected[n] = head
    distribution = Counter()
    for a, b in itertools.product(*(expected[n] for n in TINY_LENGTHS)):
        panels = (a, b)
        exact = rational_scores(panels, TINY_K)
        derived = tuple((value + length) * lcm / TINY_K for value, length, lcm in
                        zip(exact, (lcms[0], lcms[1], lcms[0]), lcms))
        assert all(rank.denominator == 1 for rank in derived)
        ranks = tuple(map(int, derived))
        complete = len(set(a + b)) == TINY_K
        trimmed = len(set(a[1:] + b[1:])) == TINY_K
        built = tuple(np.asarray([word], dtype=np.uint8) for word in panels)
        for scorer in (primary_ranks, panel_ranks_and_coverage):
            score, cov, trim_cov = scorer(built, TINY_K)
            assert tuple(score[0]) == ranks and cov[0] == complete and trim_cov[0] == trimmed
        distribution[(*ranks, complete, trimmed)] += expected[len(a)][a] * expected[len(b)][b]
    assert sum(distribution.values()) == 1
    return distribution, math.prod(map(len, expected.values()))


def tiny_frequencies(distribution, observations):
    assert set(observations) <= set(distribution)
    small_mass = Fraction()
    small_count = 0
    cells = []
    for case, mass in distribution.items():
        count = observations[case]
        if mass >= Fraction(5, 1000):
            cells.append((count, mass))
        else:
            small_mass += mass
            small_count += count
    if small_mass:
        cells.append((small_count, small_mass))
    for index in (-1, -2):
        cells.append((sum(c for case, c in observations.items() if case[index]),
                      sum(p for case, p in distribution.items() if case[index])))
    errors = []
    for count, probability in cells:
        mean = float(TINY_DRAWS * probability)
        se = math.sqrt(mean * (1 - float(probability)))
        assert abs(count - mean) <= 6 * se + 1
        errors.append(abs(count - mean) / se if se else 0)
    return len(cells), max(errors)


def run_tiny():
    results = {}
    for stream, law in enumerate(("iid", "no_double", "fixed_66", "shift_15"), 100):
        distribution, exact_packets = tiny_joint(law)
        info = {
            "exact_packet_states": exact_packets,
            "joint_support": len(distribution),
            "coverage_probability": str(sum(p for case, p in distribution.items() if case[-2])),
            "trimmed_coverage_probability": str(sum(p for case, p in distribution.items() if case[-1])),
        }
        for name, sampler, scorer, seed in (
            ("primary", primary_words, primary_ranks, 42720261205),
            ("independent", audit_words, panel_ranks_and_coverage, AUDIT_SEED),
        ):
            rng = rng_for(seed, stream)
            packet = build_packet(rng, law, TINY_LENGTHS, TINY_DRAWS, sampler, TINY_K, TINY_START, 1)
            verify_packet(packet, law, TINY_K, TINY_START)
            ranks, coverage, trimmed = scorer(packet, TINY_K)
            observations = Counter(map(tuple, np.column_stack((ranks, coverage, trimmed)).tolist()))
            cells, max_error = tiny_frequencies(distribution, observations)
            info[name] = {"draws": TINY_DRAWS, "checked_cells": cells, "max_z": max_error}
        info["exact_joint_distribution"] = [
            {"ranks": list(case[:3]), "complete": case[-2], "trim_complete": case[-1], "p": str(p)}
            for case, p in sorted(distribution.items())
        ]
        results[law] = info
    path = RESULTS / "tiny_oracle.json"
    path.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {path}. All tiny exact-law and sample checks passed.", flush=True)


if __name__ == "__main__":
    run_tiny()
    simulate("audit", AUDIT_SEED, audit_words, panel_ranks_and_coverage)
