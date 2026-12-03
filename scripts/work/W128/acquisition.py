"""Choose independent calibration words for the marker-free four-chart assay."""

from collections import Counter, defaultdict
from math import lcm
import random
import time

from alternating import new_charts
from marker_free import planted_carriers, predict, token_roles
from replay import physical_tokens
from role_alias import calibration_fit, certificate
from screen import ENDINGS, RESULTS, corpus_slots, draw_recipes, form, only_letters, source, utc, write


RUNGS = (4, 8, 16, 24)


def row_set(stem, ending, start):
    return frozenset(zip(token_roles(stem, ending, start, 0), stem + ending))


def candidate_lines(slots, verse, recipes):
    protected_lines = {token.line for recipe in recipes for token in recipe[-2:]}
    protected_words = {form(recipe[5], role) for recipe in recipes for role in range(4)}
    for token, stem, side, role in slots:
        if token.half == 0 and token.line not in protected_lines and token.word not in protected_words:
            start = len(only_letters(verse[token.line][:token.start]))
            yield (token, stem, ENDINGS[side][role], start)


def denominators(frequencies):
    totals = [sum(count for (role, _), count in frequencies.items() if role == i) for i in range(4)]
    common = lcm(*totals)
    return [common // size for size in totals]


def acquire(choices, rng, audits):
    counts = Counter()
    options = []
    line_involvement = defaultdict(list)
    for index, record in enumerate(choices):
        token, stem, ending, start = record
        rows = row_set(stem, ending, start)
        line_involvement[token.line].append(index)
        # Frequencies count occurrences, while one reference covers each row at most once.
        counts.update(zip(token_roles(stem, ending, start, 0), stem + ending))
        options.append(rows)
    multipliers = denominators(counts)
    weights = {row: count * multipliers[row[0]] for row, count in counts.items()}
    random_candidates = [rng.choice(line_involvement[line])
                         for line in rng.sample(sorted(line_involvement), RUNGS[-1])]
    greedy_candidates = []
    previously_chosen = set()
    available = sorted(range(len(choices)), key=lambda i: (choices[i][0].word, choices[i][0].line,
                                                            choices[i][0].start))
    for _ in range(RUNGS[-1]):
        greedy = max(available, key=lambda i: sum(weights[row] for row in options[i] - previously_chosen))
        official_weight = sum(weights[row] for row in options[greedy] - previously_chosen)
        # Rebuild each weight from its occurrence count and chart denominator.
        candidates_by_weight = {i: sum(counts[row] * multipliers[row[0]] for row in options[i]
                                       if row not in previously_chosen) for i in available}
        assert candidates_by_weight[greedy] == official_weight == max(candidates_by_weight.values())
        assert greedy == next(i for i in available if candidates_by_weight[i] == official_weight)
        audits["candidate_scores_checked"] += len(available)
        greedy_candidates.append(greedy)
        previously_chosen.update(options[greedy])
        blocked = set(line_involvement[choices[greedy][0].line])
        available = [i for i in available if i not in blocked]
    return {"random": [choices[i] for i in random_candidates],
            "greedy": [choices[i] for i in greedy_candidates]}


def physical_recipe(recipe, starts, index):
    role, row = recipe[4], recipe[5]
    stem = row[0 if role == 1 else 1]
    end = ENDINGS[row[2]][role]
    return stem, end, starts[index][1]


def upper_support(recipes, printed, references, index):
    support = references | set().union(*(row_set(*physical_recipe(recipes[j], printed, j))
                                        for j in range(index, index + 3)))
    stem, end, _ = physical_recipe(recipes[index + 3], printed, index + 3)
    return row_set(stem, end, 0) | row_set(stem, end, 1) <= support


def run():
    verse, tokens = source()
    _, checked = physical_tokens()
    checked = set(checked)
    slots = corpus_slots(tokens)
    table = {law: {policy: {rung: Counter() for rung in RUNGS} for policy in ("random", "greedy")}
             for law in ("separate", "identical")}
    audits = Counter()
    example_refs = {}
    for seed in range(1289001, 1289033):
        rng = random.Random(seed)
        recipes = draw_recipes(tokens, slots, rng)
        independent = new_charts(rng)
        policies = acquire(list(candidate_lines(slots, verse, recipes)), rng, audits)
        if not example_refs:
            example_refs = {policy: [token.line for token, *_ in records] for policy, records in policies.items()}
        identical = independent[:2] * 2
        for label, key in (("separate", independent), ("identical", identical)):
            printout = planted_carriers(verse, recipes, key)
            for policy, records in policies.items():
                assert len({record[0].line for record in records}) == 24
                for rung in RUNGS:
                    blocker, _, encoded = certificate(records[:rung], key, audits, checked)
                    calibrate = calibration_fit(encoded, audits)
                    known = set().union(*(row_set(stem, ending, start) for _, stem, ending, start in records[:rung]))
                    stats = table[label][policy][rung]
                    exact = wrong = upper = 0
                    for index in range(64, 128, 4):
                        r1, r2 = recipes[index][5], recipes[index + 2][5]
                        data = [(line, start // 8 * 8) for line, start, _, _ in printout[index:index + 3]]
                        _, alternatives, forecast = predict((r1[0], r2[0]), r1[2], data, 8, calibrate, audits)
                        assert alternatives
                        coverage = upper_support(recipes, printout, known, index)
                        upper += coverage
                        if forecast is not None:
                            assert coverage
                            _, start, expected_word, expected_glyphs = printout[index + 3]
                            outcome = (forecast[0], forecast[1 + start % 2]) == (expected_word, expected_glyphs)
                            exact += outcome
                            wrong += not outcome
                    stats["true placement coverage upper"] += upper
                    stats["qualified task coverage"] += exact >= 12 and wrong == 0
                    stats["pooled chart refuted"] += blocker is not None
                    stats["fourth exact"] += exact
                    stats["fourth wrong"] += wrong
                    stats["joint qualified"] += exact >= 12 and wrong == 0 and blocker is not None
    result = {}
    for policy, rungs in table["separate"].items():
        result[policy] = next((rung for rung, score in rungs.items()
                               if score["joint qualified"] >= 24 and not score["fourth wrong"]
                               and table["identical"][policy][rung]["joint qualified"] == 0), None)
    return {"first_qualified_rungs": result, "counts": table, "audit": audits,
            "example_calibration_lines": example_refs}


if __name__ == "__main__":
    began = utc()
    start = time.monotonic()
    result = run()
    result.update(followup="L", started_utc=began, finished_utc=utc(), seconds=time.monotonic() - start)
    write(RESULTS / "acquisition.json", result)
    print(result["first_qualified_rungs"], result["audit"])
    for law, policies in result["counts"].items():
        for policy, rungs in policies.items():
            print(law, policy, [(rung, scores["pooled chart refuted"], scores["joint qualified"],
                                scores["qualified task coverage"]) for rung, scores in rungs.items()])
