"""A deterministic disjoint grid and exact finite cutoff feasibility."""

import math
import time

from boundary import TwoSidedWeights, match_model
from experiment import (BOOKS, RESULTS, WIDTH, load_books, permute, rng, score_text,
                        train_models, utc, write_json)
from inventory import ARMS, N_BANK, boundary_weights, permute_blocks
from metrics import comparison, fit


FORMS = ("raw", "trigram", "two_sided")
GROUPS = {
    "epic_en": ("epic_en",), "epic_fi": ("epic_fi",), "tales_fi": ("tales_fi",),
    "both_fi": ("epic_fi", "tales_fi"),
}


def disjoint_offsets(fragments):
    for section, origin, passage in fragments:
        for start in range(0, len(passage) - WIDTH + 1, WIDTH):
            yield (section, origin + start, WIDTH), passage[start:start + WIDTH]


def grid_window(text, source, split, index, models, weights):
    bank = [permute(text, "word", rng("grid", source, split, index, "word", j)) for j in range(N_BANK)]
    block = permute_blocks(text, rng("grid", source, split, index, "block"))
    tokens = text.split(), [word_order.split() for word_order in bank], block.split()
    t = match_model(tokens, 1, weights[0])
    longer = match_model(tokens, 2, weights[1])
    top = t["max_index"]
    raw = dict(zip(("clean", *ARMS), (score_text(models, candidate) for candidate in (text, bank[0], bank[top], block))))
    named = {"raw": raw, "trigram": t, "two_sided": longer}
    return {name: {key: named[name][key] for key in ("clean", *ARMS)} for name in FORMS}


def calc_scores(books, models, weights):
    scores = {}
    for source, lang in BOOKS.items():
        scores[source] = {}
        for split in ("cal", "eval"):
            scores[source][split] = [dict(position=position, **grid_window(text, source, split, index,
                                                                          models[lang], weights[lang]))
                                     for index, (position, text) in enumerate(disjoint_offsets(books[source]["splits"][split]))]
    return scores


def vectors(records, form, arm):
    return [row[form]["clean"] for row in records], [row[form][arm] for row in records]


def results_by_arm(scores):
    summaries = {}
    for source, book in scores.items():
        summaries[source] = {}
        for form in FORMS:
            summaries[source][form] = {
                arm: comparison(*vectors(book["eval"], form, arm), fit(*vectors(book["cal"], form, arm)))
                for arm in ARMS
            }
    return summaries


def cutoff(scores, sources, form, split):
    return min(sorted((row[form]["clean"] for row in scores[source][split]), reverse=True)[
        math.ceil(0.75 * len(scores[source][split])) - 1] for source in sources)


def evaluate_cutoff(value, scores, sources, form):
    retained = {}
    calls = {}
    feasible = True
    for source in sources:
        rows = scores[source]["eval"]
        retained[source] = sum(row[form]["clean"] >= value for row in rows)
        calls[source] = {arm: sum(row[form][arm] >= value for row in rows) for arm in ARMS}
        feasible = feasible and (4 * retained[source] >= 3 * len(rows)
                                 and 10 * max(calls[source].values()) <= len(rows))
    return dict(cutoff=value, retained=retained, calls=calls, feasible=feasible)


def threshold_grid(scores):
    output = {}
    for name, sources in GROUPS.items():
        output[name] = {}
        for form in FORMS:
            output[name][form] = {label: evaluate_cutoff(cutoff(scores, sources, form, split), scores, sources, form)
                                  for label, split in (("oracle", "eval"), ("development", "cal"))}
    return output


def main():
    start = utc()
    timer = time.perf_counter()
    books = load_books()
    models = train_models(books)
    long = {BOOKS[source]: TwoSidedWeights([text for _, _, text in books[source]["splits"]["train"]])
            for source in ("epic_en", "epic_fi")}
    weights = {lang: (boundary_weights(model), long[lang]) for lang, model in models.items()}
    scores = calc_scores(books, models, weights)
    stats = results_by_arm(scores)
    thresholds = threshold_grid(scores)
    write_json(RESULTS / "grid.json", dict(start=start, end=utc(), wall_seconds=time.perf_counter() - timer,
                                          scores=scores, summary=stats, cutoffs=thresholds))
    for name, condition in thresholds.items():
        print(name, {form: data["oracle"]["feasible"] for form, data in condition.items()})


if __name__ == "__main__":
    main()
