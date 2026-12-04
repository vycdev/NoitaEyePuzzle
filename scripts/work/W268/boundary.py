"""One fixed extension of the word-join context, with matched search pressure."""

import math
import time
from collections import Counter

from experiment import (BOOKS, N_BOOT, N_WINDOWS, RESULTS, draw_windows, load_books,
                        permute, read_json, rng, train_models, utc, write_json)
from inventory import (ARMS, N_BANK, boundary_moments, boundary_total, boundary_weights,
                       permute_blocks)
from metrics import comparison, fit, minimum_cllr, quantiles


FORMS = ("trigram", "two_sided")


class TwoSidedWeights(dict):
    def __init__(self, fragments):
        super().__init__()
        self.pairs = Counter()
        for text in fragments:
            words = text.split()
            self.pairs.update((a[-2:], b[:2]) for a, b in zip(words, words[1:]))
        self.left = Counter()
        for (prefix, _), n in self.pairs.items():
            self.left[prefix] += n

    def __missing__(self, key):
        a, b = key
        weight = math.log((self.pairs[key] + 1) / (self.left[a] + 29 + 29**2))
        self[key] = weight
        return weight


def load_exclusions():
    receipts = [read_json(RESULTS / f"{name}.json")["scores"] for name in ("primary", "transfer", "inventory")]
    return {source: {split: [row for scores in receipts for row in scores[source][split]]
                     for split in ("cal", "eval")} for source in BOOKS}


def match_model(texts, context, weights):
    initial, bank, block = texts
    expect, variance = boundary_moments(initial, weights, context)
    sd = math.sqrt(variance)

    def standardized(tokens):
        observed = boundary_total(tokens, weights, context)
        return (observed - expect) / sd if sd else 0.0

    scores = list(map(standardized, bank))
    top = max(range(len(scores)), key=scores.__getitem__)
    return dict(clean=standardized(initial), ordinary=scores[0], search_max=scores[top], block=standardized(block),
                max_index=top, bank=scores, expectation=expect, variance=variance)


def score_windows(stage_draws, weights):
    scored = {}
    for source, splits in stage_draws.items():
        scored[source] = {}
        for split, rows in splits.items():
            group = []
            for index, position, text in rows:
                bank = [permute(text, "word", rng("boundary", source, split, index, "word", j)).split()
                        for j in range(N_BANK)]
                tokens = text.split()
                blocks = permute_blocks(text, rng("boundary", source, split, index, "block")).split()
                hist = Counter(tokens)
                for shuffled in [*bank, blocks]:
                    assert Counter(shuffled) == hist and (shuffled[0], shuffled[-1]) == (tokens[0], tokens[-1])
                values = (tokens, bank, blocks)
                first, second = weights[BOOKS[source]]
                group.append(dict(
                    position=position, trigram=match_model(values, 1, first), two_sided=match_model(values, 2, second),
                ))
            scored[source][split] = group
    return scored


def vectors(rows, arm, form):
    return [rec[form]["clean"] for rec in rows], [rec[form][arm] for rec in rows]


def analyze(raw, by_source):
    out = {}
    for arm in ARMS:
        results = {}
        for form in FORMS:
            model = fit(*vectors(raw["cal"], arm, form))
            results[form] = dict(fit=model, **comparison(*by_source[arm, form], model))
        out[arm] = results
    for model, other in (FORMS, FORMS[::-1]):
        diff = [row[model]["clean"] - row[model]["bank"][row[other]["max_index"]] for row in raw["eval"]]
        out["search_max"][model]["comparison_to_other_max"] = dict(
            wins=sum(delta > 0 for delta in diff), ties=sum(delta == 0 for delta in diff),
            losses=sum(delta < 0 for delta in diff),
        )
    return out


def effects(candidates, stats):
    draws = {(source, arm): [] for source in BOOKS for arm in ARMS}
    stream = rng("boundary", "bootstrap")
    for _ in range(N_BOOT):
        for source in BOOKS:
            inds = [stream.randrange(N_WINDOWS) for _ in range(N_WINDOWS)]
            for arm in ARMS:
                mins = []
                for form in FORMS:
                    target, decoy = candidates[source][arm, form]
                    mins.append(minimum_cllr([target[i] for i in inds], [decoy[i] for i in inds]))
                draws[source, arm].append(mins[0] - mins[1])
    out = {source: {} for source in BOOKS}
    for (source, arm), results in draws.items():
        first, second = (stats[source][arm][form]["minimum"] for form in FORMS)
        point = first - second
        low, high, adjusted = quantiles(results, (0.025, 0.975, 0.05 / len(draws)))
        out[source][arm] = dict(point=point, interval95=[low, high], adjusted_lower=adjusted,
                                hit=min(point, adjusted) >= 0.1)
    return out


def main():
    started = utc()
    timer = time.perf_counter()
    books = load_books()
    models = train_models(books)
    long = {BOOKS[source]: TwoSidedWeights([text for _, _, text in books[source]["splits"]["train"]])
            for source in ("epic_en", "epic_fi")}
    weights = {lang: (boundary_weights(model), long[lang]) for lang, model in models.items()}
    scored = score_windows(draw_windows(books, "boundary", load_exclusions()), weights)
    vectors_eval = {source: {(arm, form): vectors(book["eval"], arm, form) for arm in ARMS for form in FORMS}
                    for source, book in scored.items()}
    stats = {source: analyze(book, vectors_eval[source]) for source, book in scored.items()}
    comparisons = effects(vectors_eval, stats)
    repeated = {arm: all(comparisons[source][arm]["hit"] for source in ("epic_fi", "tales_fi")) for arm in ARMS}
    write_json(RESULTS / "boundary.json", dict(
        start=started, end=utc(), wall_seconds=time.perf_counter() - timer,
        train_joins={lang: sum(table.pairs.values()) for lang, table in long.items()}, scores=scored,
        summary=stats, effects=comparisons, repeated_finnish=repeated,
    ))
    print(repeated)


if __name__ == "__main__":
    main()
