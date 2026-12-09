"""Evaluate the fixed six-body test under exact spacing-matched pair swaps."""

from bisect import bisect_right
from collections import Counter
from functools import lru_cache
from itertools import accumulate, product
import json
from math import comb
import random
import time

from replay import BULK, RESULTS, load, pair_sites, replay_sources, sha


def direction(a, b):
    return int(a == 1 and b == 2), int(a == 2 and b == 1)


def add(old, new):
    return old[0] + new[0], old[1] + new[1]


def factorize(tape, roles, endpoints):
    a, b = map(set, roles)
    colors = [1 if token in a else 2 if token in b else 0 for token in tape]
    variables = {}
    for pair, (i, j, span) in enumerate(endpoints):
        assert j - i == span and i >= 24
        assert pair == 0 or endpoints[pair - 1][1] < i
        variables[i] = pair, j
        variables[j] = pair, i
    unary = [[(0, 0), (0, 0)] for _ in endpoints]
    interaction = [[[(0, 0)] * 2 for _ in range(2)] for _ in endpoints]
    constant = (0, 0)

    def evaluate(i, assignment):
        if i not in variables:
            return colors[i]
        pair, partner = variables[i]
        return colors[partner if assignment[pair] else i]

    for i in range(24, len(tape)):
        for distance in (2, 3, 4):
            j = i + distance
            if j >= len(tape):
                continue
            dependencies = sorted({variables[k][0] for k in (i, j) if k in variables})
            if not dependencies:
                constant = add(constant, direction(colors[i], colors[j]))
            elif len(dependencies) == 1:
                pair, = dependencies
                for flip in range(2):
                    assignment = {pair: flip}
                    counts = direction(evaluate(i, assignment), evaluate(j, assignment))
                    unary[pair][flip] = add(unary[pair][flip], counts)
            else:
                earlier, later = dependencies
                assert later == earlier + 1
                for first, last in product(range(2), repeat=2):
                    assignment = {earlier: first, later: last}
                    counts = direction(evaluate(i, assignment), evaluate(j, assignment))
                    interaction[later][first][last] = add(interaction[later][first][last], counts)
    return constant, unary, interaction


def factor_distribution(tape, roles, endpoints):
    constant, unary, interactions = factorize(tape, roles, endpoints)
    # Before the first pair has no interaction term, so a dummy sign is safe.
    states = Counter({(0, *constant): 1})
    for current, lag in zip(unary, interactions):
        following = Counter()
        for (prior, f, r), weight in states.items():
            for sign in range(2):
                edge = add(current[sign], lag[prior][sign])
                following[sign, f + edge[0], r + edge[1]] += weight
        states = following
    output = Counter()
    for (_, f, r), weight in states.items():
        output[f, r] += weight
    assert sum(output.values()) == 1 << len(endpoints)
    return output


def enumerate_body(tape, roles, endpoints):
    if len(endpoints) > 17:
        return None
    distribution = Counter()
    scratch = tape[:]
    a, b = map(set, roles)
    for mask in range(1 << len(endpoints)):
        for pair, (i, j, _) in enumerate(endpoints):
            if (mask >> pair) & 1:
                scratch[i], scratch[j] = tape[j], tape[i]
            else:
                scratch[i], scratch[j] = tape[i], tape[j]
        f, r = pair_sites(scratch, a, b)
        distribution[len(f), len(r)] += 1
    return distribution


def convolve(distributions):
    pooled = Counter({(0, 0): 1})
    for spectrum in distributions:
        advanced = Counter()
        for (f, r), count in pooled.items():
            for (g, s), weight in spectrum.items():
                advanced[f + g, r + s] += count * weight
        pooled = advanced
    return pooled


@lru_cache(maxsize=32768)
def fixed_rank(magnitudes, threshold):
    values = [0]
    for distance in magnitudes:
        values = [value + sign * distance for value in values for sign in (-1, 1)]
    return sum(value >= threshold for value in values)


def observed_rank(body_values):
    d = tuple(f - r for f, r in body_values)
    return fixed_rank(tuple(sorted(map(abs, d))), sum(d))


def draw_from_distributions(distributions, ticket, samples=1023):
    draw = random.Random(f"20261209:W445:calibration:{ticket}")
    tables = []
    for spectrum in distributions:
        values = sorted(spectrum)
        prefix = list(accumulate(spectrum[pair] for pair in values))
        tables.append((values, prefix))
    n_floor = 0
    called = 0
    rejected_without_floor = 0
    for _ in range(samples):
        outcomes = [values[bisect_right(prefix, draw.randrange(prefix[-1]))] for values, prefix in tables]
        exposed = sum(f + r for f, r in outcomes) >= 12
        small = observed_rank(outcomes) <= 3
        n_floor += exposed
        called += exposed and small
        rejected_without_floor += small
    return [called, rejected_without_floor, n_floor, samples]


def binomial_upper_int(k, n):
    return sum(comb(n, x) * 19 ** (n - x) for x in range(k, n + 1))


def main():
    start = time.monotonic()
    tpath = BULK / "exposure_tapes.json"
    score_path = BULK / "exposure_balanced.json"
    frozen = (BULK / "exposure_balanced.sha256").read_text().strip()
    assert sha(score_path) == frozen
    scored = load(score_path)
    assert sha(tpath) == scored["input_sha256"]
    tapes = load(tpath)
    truth = load(BULK / "exposure_truth.json")
    primary = load(BULK / "main_truth.json")["editions"]
    reserve = {edition: [root for packet in packets for root in packet["roots"]]
               for edition, packets in primary.items()}
    wide = {base: tapes[ticket] for ticket, (base, profile) in truth["lookup"].items() if profile == "wide"}
    audited = replay_sources(wide, truth["wide"], extra=reserve)
    checks = Counter()
    observations = {}
    for ticket, (base, profile) in truth["lookup"].items():
        edition, packet, arm = truth["wide"]["lookup"][base]
        if profile != "wide" or arm == "phase":
            continue
        selected = scored["records"][ticket]
        roles = selected["roles"]
        distributions = []
        conditional = []
        for tape, body in zip(tapes[ticket][6:], audited[edition][packet][6:]):
            endpoints = body["arms"][arm]["partner"]
            factored = factor_distribution(tape, roles, endpoints)
            brute = enumerate_body(tape, roles, endpoints)
            checks["max_pairs_per_body"] = max(checks["max_pairs_per_body"], len(endpoints))
            if brute is not None:
                assert factored == brute
                checks["literal_body_distributions"] += 1
            else:
                checks["capped_literal_bodies"] += 1
            distributions.append(factored)
            conditional.append([[f, r, count] for (f, r), count in sorted(factored.items())])
        pooled = convolve(distributions)
        signed = sum(f - r for f, r in selected["body_hits"])
        exposures = sum(f + r for f, r in selected["body_hits"])
        p_pair_numerator = sum(count for (f, r), count in pooled.items() if f - r >= signed)
        p_pair_denominator = sum(pooled.values())
        assert p_pair_denominator == (1 << sum(len(body["arms"][arm]["partner"])
                                               for body in audited[edition][packet][6:]))
        assert p_pair_numerator > 0
        assert selected["rank"] == observed_rank(selected["body_hits"])
        sample = draw_from_distributions(distributions, ticket)
        observations[ticket] = {
            "edition": edition, "packet": packet, "arm": arm, "roles": roles,
            "body_prediction": selected["body_hits"], "n": exposures,
            "body_tail": [selected["rank"], 64], "pair_tail": [p_pair_numerator, p_pair_denominator],
            "conditional": conditional, "samples": sample,
        }
    comparisons = [(binomial_upper_int(row["samples"][0], 1023), ticket) for ticket, row in observations.items()]
    comparisons.sort()
    denominator = 20 ** 1023
    previous = 0
    for position, (raw, ticket) in enumerate(comparisons):
        value = raw * (len(comparisons) - position)
        previous = max(previous, value)
        observations[ticket]["binomial_p"] = raw / denominator
        observations[ticket]["holm_p"] = min(previous, denominator) / denominator
    with (RESULTS / "calibration.json").open("x", encoding="utf-8") as file:
        json.dump({"source_seal": frozen, "checks": checks, "rows": observations}, file,
                  separators=(",", ":"), sort_keys=True)
        file.write("\n")
    print(f"{len(observations)} conditioning cases, {dict(checks)}, {time.monotonic() - start:.3f} s")


if __name__ == "__main__":
    main()
