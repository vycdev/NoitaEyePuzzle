"""Compare a uniform single-order null and the maximum of a fixed search bank."""

import math
import time

from boundary import FORMS, TwoSidedWeights
from experiment import BOOKS, RESULTS, load_books, read_json, rng, train_models, utc, write_json
from inventory import boundary_weights


BANKS = 100
DRAWS = 32
ROLES = ("natural", "single_null", "max_null")
REFERENCES = ("single", "maximum")
TOL = 1e-12


def bank_rows(source, case, words, weights):
    n = len(words)
    matrices = [[[weight[a[-context:], b[:context]] for b in words] for a in words]
                for context, weight in enumerate(weights, start=1)]

    def score(order, matrix):
        return math.fsum(matrix[a][b] for a, b in zip(order, order[1:]))

    natural = [score(range(n), matrix) for matrix in matrices]
    banks = [[] for _ in matrices]
    internal = range(1, n - 1)
    for i in range(BANKS):
        stream = rng("tail", source, case, i)
        values = [[] for _ in matrices]
        for _ in range(DRAWS):
            shuffled = list(internal)
            stream.shuffle(shuffled)
            order = [0, *shuffled, n - 1]
            for dest, matrix in zip(values, matrices):
                dest.append(score(order, matrix))
        for rows, value in zip(banks, values):
            rows.append((value[0], max(value)))
    return natural, banks


def rankings(natural, banks):
    result = {}
    for form, clean, rows in zip(FORMS, natural, banks):
        single_test, max_test = rows[-1]
        refs = {label: [row[j] for row in rows[:-1]] for j, label in enumerate(REFERENCES)}
        ranks = {role: {name: 1 + sum(value >= score - TOL for value in distribution)
                        for name, distribution in refs.items()}
                 for role, score in zip(ROLES, (clean, single_test, max_test))}
        result[form] = dict(ranks=ranks, natural=clean, single_null=single_test, max_null=max_test,
                            cutoff={name: sorted(values)[-5] for name, values in refs.items()})
    return result


def summarize(scores):
    out = {}
    for source, rows in scores.items():
        out[source] = {
            method: {role: {ref: sum(row[method]["ranks"][role][ref] <= 5 for row in rows) for ref in REFERENCES}
                     for role in ROLES} for method in FORMS
        }
    return out


def main():
    started = utc()
    timer = time.perf_counter()
    books = load_books()
    models = train_models(books)
    two_sided = {BOOKS[source]: TwoSidedWeights([text for _, _, text in books[source]["splits"]["train"]])
                 for source in ("epic_en", "epic_fi")}
    weights = {lang: (boundary_weights(model), two_sided[lang]) for lang, model in models.items()}
    boundary = read_json(RESULTS / "boundary.json")
    scores = {}
    for source, language in BOOKS.items():
        fragments = {num: (lo, text) for num, lo, text in books[source]["splits"]["eval"]}
        scores[source] = []
        for index, row in enumerate(boundary["scores"][source]["eval"]):
            num, pos, width = row["position"]
            origin, fragment = fragments[num]
            text = fragment[pos - origin:pos - origin + width]
            assert len(text) == width
            data = rankings(*bank_rows(source, index, text.split(), weights[language]))
            scores[source].append(dict(position=row["position"], **data))
    summary = summarize(scores)
    fins = ("epic_fi", "tales_fi")
    effect = {}
    for method in FORMS:
        maxnull = [summary[source][method]["max_null"] for source in fins]
        effect[method] = dict(
            repeated_mismatch=all(x["single"] - x["maximum"] >= 12 and x["maximum"] <= 3 for x in maxnull),
            repeated_natural_retention=all(summary[source][method]["natural"]["maximum"] >= 18 for source in fins),
        )
    benchmark = 1 - math.prod((95 + i) / (100 + i) for i in range(DRAWS))
    write_json(RESULTS / "tail.json", dict(start=started, end=utc(), wall_seconds=time.perf_counter() - timer,
                                          continuous_mismatch_benchmark=benchmark, scores=scores,
                                          summary=summary, effects=effect))
    print(summary, effect)


if __name__ == "__main__":
    main()
