"""Compare sealed pair cribs with first-letter-matched charts and verse priors."""

import itertools
import math
import random
import time
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

import audit
import fresh
import prepare
from ceiling import section_hash
from prepare import GENERATED, RESULTS, ROOT, digest, read_json, utc, write_json


HEADING = "### Follow-up 5 — Stronger comparators and length of exact runs"
WIDTHS = (3, 5, 10)
DRAWS = 399
SEED = 124031


def shape(triple):
    a, b, c = triple
    return a == b, b == c, a == c


def pattern(triple):
    return "".join(pair[0] for pair in triple), shape(triple)


def source_prior(path, language, words):
    corpus = audit.verse_lines(path, language)
    _, unigrams = audit.book_inventory(corpus)
    counts = defaultdict(Counter)
    for rune in range(1, 26):
        stream = [pair for _, _, row in corpus[rune] for pair in row]
        for trip in zip(stream, stream[1:], stream[2:]):
            if words.issuperset(trip):
                counts[pattern(trip)][trip] += 1
    index = {p: min(rows, key=lambda tri: (-rows[tri], tri)) for p, rows in counts.items()}
    return unigrams, counts, index


def prefix_buckets(inventory):
    groups = defaultdict(list)
    for pair in inventory:
        groups[pair[0]].append(pair)
    return groups


def compatible_candidates(group, query):
    first, equalities = query
    return [
        triple for triple in itertools.product(*(group[letter] for letter in first))
        if shape(triple) == equalities
    ]


def corpus_guess(query, groups, prior, cache):
    if query in cache:
        return cache[query]
    unigrams, counts, index = prior
    candidates = compatible_candidates(groups, query)
    lookup = index.get(query)
    if lookup is None:
        lookup = min(candidates, key=lambda row: (-math.prod(unigrams[p] for p in row), row))
    # Exhaust candidates with a direct sort, including ties and the fallback.
    ranked = sorted(candidates, key=lambda row: (
        -counts.get(query, {}).get(row, 0), row,
    ))
    if counts.get(query):
        assert lookup == ranked[0]
    else:
        assert lookup == sorted(candidates, key=lambda row: (
            -unigrams[row[0]] * unigrams[row[1]] * unigrams[row[2]], row,
        ))[0]
    cache[query] = lookup
    return lookup


def fixed_probability(group_counts, distinct):
    return Fraction(1, math.prod(
        math.prod(range(group_counts[letter] - n + 1, group_counts[letter] + 1))
        for letter, n in distinct.items()
    ))


def tiny_replay():
    original = ("AA", "AB", "AC", "BA", "BB")
    permutations = [a + b for a in itertools.permutations(original[:3])
                    for b in itertools.permutations(original[3:])]
    groups = Counter(pair[0] for pair in original)
    for context in itertools.product(range(len(original)), repeat=3):
        agree = sum(all(alt[g] == original[g] for g in context) for alt in permutations)
        distinct = Counter(original[g][0] for g in set(context))
        assert Fraction(agree, len(permutations)) == fixed_probability(groups, distinct)
    return len(original) ** 3


def count_widths(fits, complete):
    result = {}
    for width in WIDTHS:
        total = len(fits) - width + 1
        covered = sum(all(fits[i:i + width]) for i in range(total))
        possible = sum(all(complete[i:i + width]) for i in range(total))
        run_lengths = [sum(1 for _ in run) for ok, run in itertools.groupby(fits) if ok]
        oracle_lengths = [sum(1 for _ in run) for ok, run in itertools.groupby(complete) if ok]
        assert covered == sum(max(0, length - width + 1) for length in run_lengths)
        assert possible == sum(max(0, length - width + 1) for length in oracle_lengths)
        result[width] = {"starts": total, "covered": covered, "full_chart_covered": possible}
    return result, max(run_lengths, default=0), Counter(run_lengths)


def analyze_body(cipher, truth, sealed, inverse, source, groups, cache):
    guess_starts = [i for i, _, _ in sealed]
    raw_contexts = [tuple(cipher[i:i + 3]) for i in guess_starts]
    glyph_cases = Counter(map(frozenset, raw_contexts))
    seen = set().union(*glyph_cases)
    family = {label: pair[0] for label, pair in inverse.items()}
    group_counts = Counter(family.values())
    mean = sum((fixed_probability(group_counts, Counter(family[g] for g in triple)) * reps
                for triple, reps in glyph_cases.items()), Fraction(0))
    exact_chart = fixed_probability(group_counts, Counter(family[g] for g in seen))
    invisible = sum(a not in seen and b not in seen for a, b in itertools.combinations(inverse, 2))
    assert invisible == math.comb(83 - len(seen), 2)

    lexical_correct, known_patterns = 0, 0
    for (i, ref, _), raw in zip(sealed, raw_contexts):
        true = tuple(truth[i:i + 3])
        assert true == tuple(inverse[g] for g in raw) and "".join(true) == ref
        query = ("".join(family[g] for g in raw), shape(raw))
        lexical_correct += corpus_guess(query, groups, source, cache) == true
        known_patterns += query in source[2]
    return glyph_cases, mean, exact_chart, invisible, lexical_correct, known_patterns


def matched_draws(bodies, rng):
    totals = []
    for _ in range(DRAWS):
        exact = 0
        for buckets, contexts in bodies:
            fixed = set()
            for group in buckets:
                permuted = list(group)
                rng.shuffle(permuted)
                fixed.update(a for a, b in zip(group, permuted) if a == b)
            exact += sum(count for g, count in contexts.items() if g <= fixed)
        totals.append(exact)
    return totals


def analyze_setting(cohort, words, source, rng):
    groups = prefix_buckets(words)
    cache = {}
    draws, run_lengths = [], Counter()
    coverage = defaultdict(Counter)
    longest, expected, chance_all = [], Fraction(0), Fraction(1)
    lexical_count = in_prior = invisible_swaps = chart_bodies = 0
    for secret, cipher_rows, fitted in cohort:
        inverse = dict(zip(secret["chart"], words))
        glyph_buckets = [
            tuple(sorted(g for g in inverse if inverse[g][0] == initial))
            for initial in sorted(groups)
        ]
        installed = {g for g, _ in fitted["bindings"]}
        for cipher, truth, sealed in zip(cipher_rows, secret["pairs"][6:], fitted["holdouts"]):
            context, mean, exact_chance, invisible, lexical, observed = analyze_body(
                cipher, truth, sealed, inverse, source, groups, cache,
            )
            expected += mean
            chance_all *= exact_chance
            invisible_swaps += invisible
            chart_bodies += 1
            lexical_count += lexical
            in_prior += observed
            draws.append((glyph_buckets, context))
            widths, best, lengths = count_widths(
                [g in installed for g in cipher], [g is not None for g in cipher],
            )
            assert widths[3]["covered"] == len(sealed)
            for width, cells in widths.items():
                coverage[width].update(cells)
            longest.append(best)
            run_lengths.update(lengths)

    denominator = coverage[3]["covered"]
    nulls = matched_draws(draws, rng)
    full_agreement = sum(n >= denominator for n in nulls)
    return {
        "widths": dict(coverage), "bodies": chart_bodies,
        "covered_runs_by_length": dict(run_lengths), "longest_run_per_body": longest,
        "first_letter_shuffle_uniform": {
            "exact_expected_hits": str(expected), "expected_accuracy": float(expected / denominator),
            "all_exact_probability_log10": math.log10(chance_all.numerator) - math.log10(chance_all.denominator),
            "absolute_null_hits": nulls, "inclusive_tail_all_correct": (1 + full_agreement) / (1 + len(nulls)),
        },
        "corpus_baseline_exact": lexical_count,
        "covered_starts_with_a_prior_pattern": in_prior, "unique_patterns_audited": len(cache),
        "single_label_swaps_invisible": invisible_swaps,
        "single_label_swaps_total": chart_bodies * math.comb(83, 2),
        "both_strong_controls_at_most_five_percent": (
            20 * expected <= denominator and 20 * lexical_count <= denominator
        ),
    }


def main():
    started, tick = utc(), time.monotonic()
    primary = read_json(RESULTS / "primary.json")
    p_answer = read_json(GENERATED / "primary_answers.json")
    p_inputs = read_json(GENERATED / "primary_inputs.json")
    p_fit = read_json(GENERATED / "primary_predictions.json")
    assert digest(GENERATED / "primary_predictions.json") == primary["prediction_seal"]["predictions_sha256"]
    a_answer, a_hold, a_fit = map(read_json, (fresh.ANSWERS, fresh.HOLDOUTS, fresh.PREDICTIONS))
    anchor = read_json(fresh.RESULT)
    assert digest(fresh.PREDICTIONS) == anchor["prediction_seal"]["predictions_sha256"]
    rng = random.Random(SEED)
    books = {}
    for language, path in zip(("EN", "FI"), primary["preparation"]["input_files"]):
        pairs = [p for p, _ in p_answer["books"][language]["inventory"]]
        source = source_prior(ROOT / path, language, set(pairs))
        books[language] = {
            "primary32": analyze_setting(zip(
                p_answer["packets"][language], (v["holdouts"] for v in p_inputs[language]), p_fit[language],
            ), pairs, source, rng),
        }
        for setting in ("singleton64", "targeted32"):
            books[language][setting] = analyze_setting(zip(
                a_answer[language], a_hold[language], (v[setting] for v in a_fit[language]),
            ), pairs, source, rng)
        assert books[language]["primary32"]["widths"][3]["covered"] == primary["books"][language]["metrics"]["covered"]
        for setting in ("singleton64", "targeted32"):
            n = anchor["books"][language]["policies"][setting]["metrics"]["covered"]
            assert books[language][setting]["widths"][3]["covered"] == n

    receipt = {
        "books": books, "chart_draws_per_edition_and_setting": DRAWS, "seed": SEED,
        "tiny_contexts_checked": tiny_replay(),
        "started_utc": started, "finished_utc": utc(),
        "elapsed_seconds": round(time.monotonic() - tick, 6),
        "protocol_sha256": section_hash(HEADING),
        "script_sha256": digest(Path(__file__)),
        "prediction_seals": {"primary": primary["prediction_seal"], "anchor": anchor["prediction_seal"]},
        "command": "python3 -B scripts/work/W124/strong_controls.py",
    }
    write_json(RESULTS / "strong_controls.json", receipt)
    print({lang: {
        setting: [row["first_letter_shuffle_uniform"]["expected_accuracy"],
                  row["corpus_baseline_exact"], row["widths"][3]["covered"]]
        for setting, row in policies.items()
    } for lang, policies in books.items()})


if __name__ == "__main__":
    main()
