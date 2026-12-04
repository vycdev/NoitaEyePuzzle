"""Enumerate all finite cutoff breakpoints and rebuild decisive grid scores."""

import math
import time
from bisect import bisect_left
from collections import Counter, defaultdict
from functools import lru_cache

from experiment import RESULTS, read_json, utc, write_json
from replay import FILES, RecountedModel, book_parts, entropy
from replay_followups import add_spaces, direct_expectation, direct_join_sum, make_weights, words_bank


FORMS = ("raw", "trigram", "two_sided")
ARMS = ("ordinary", "search_max", "block")
GROUPS = {
    "epic_en": ("epic_en",), "epic_fi": ("epic_fi",), "tales_fi": ("tales_fi",),
    "both_fi": ("epic_fi", "tales_fi"),
}
WIDTH = 1027


def lower_hull_cost(targets, negatives):
    """Compute min Cllr from slopes of the lower cumulative-count hull."""
    t, n = Counter(targets), Counter(negatives)
    vertices = [(0, 0)]
    x = y = 0
    for tag in sorted(set(t) | set(n)):
        y += len(negatives) * t[tag]
        x += len(negatives) * t[tag] + len(targets) * n[tag]
        while len(vertices) > 1:
            a, b = vertices[-2:]
            if (b[1] - a[1]) * (x - b[0]) <= (y - b[1]) * (b[0] - a[0]):
                break
            vertices.pop()
        vertices.append((x, y))
    return math.fsum((b - a) * entropy((d - c) / (b - a)) for (a, c), (b, d) in zip(vertices, vertices[1:])) / x


def explicit_grid(book, split):
    for section, origin, passage in book[split]:
        count = len(passage) // WIDTH
        for i in range(count):
            block = passage[WIDTH * i:WIDTH * (i + 1)]
            yield [section, origin + WIDTH * i, WIDTH], block


def selected_cutoffs(scores, stored):
    positions = defaultdict(set)
    tests = 0
    for name, sources in GROUPS.items():
        for form in FORMS:
            for mode, split in (("oracle", "eval"), ("development", "cal")):
                labels = stored[name][form][mode]
                positives = {source: sorted(row[form]["clean"] for row in scores[source][split]) for source in sources}
                breakpoints = sorted({row[form][role] for source in sources for row in scores[source][split]
                                      for role in ("clean", *ARMS)})
                tests += len(breakpoints)
                allowed = [x for x in breakpoints if all(4 * (len(values) - bisect_left(values, x)) >= 3 * len(values)
                                                         for values in positives.values())]
                assert labels["cutoff"] == allowed[-1]
                feasible = True
                for source in sources:
                    eval_rows = scores[source]["eval"]
                    cut = labels["cutoff"]
                    assert labels["retained"][source] == sum(row[form]["clean"] >= cut for row in eval_rows)
                    feasible = feasible and 4 * labels["retained"][source] >= 3 * len(eval_rows)
                    for arm in ARMS:
                        assert labels["calls"][source][arm] == sum(row[form][arm] >= cut for row in eval_rows)
                        feasible = feasible and 10 * labels["calls"][source][arm] <= len(eval_rows)
                    for role in ("clean", *ARMS):
                        variants = [row[form][role] for row in eval_rows]
                        i = min(range(len(eval_rows)), key=lambda j: abs(variants[j] - cut))
                        positions[source, "eval"].add(i)
                    for i, row in enumerate(scores[source][split]):
                        if row[form]["clean"] == cut:
                            positions[source, split].add(i)
                assert feasible == labels["feasible"]
    return positions, tests


def exact_conditional_variance(words, weight, mean_score):
    """Use the expected remaining score conditioned on each specific arc."""
    n = len(words)
    internal = n - 2
    center = mean_score / (internal + 1)
    links = {(i, j): weight(a, b) - center
             for i, a in enumerate(words[:-1]) for j, b in enumerate(words[1:], 1)
             if i != j and (i != 0 or j != n - 1)}
    out = defaultdict(float)
    incoming = defaultdict(float)
    for (i, j), value in links.items():
        out[i] += value
        incoming[j] += value
    total = math.fsum(links.values())
    moment = []
    for (i, j), value in links.items():
        other = total - out[i] - incoming[j] + value
        other -= links.get((j, i), 0.0)
        if i == 0:
            other -= links[j, n - 1]
        elif j == n - 1:
            other -= links[0, i]
        moment.append(value * (value + other / (internal - 1)))
    return math.fsum(moment) / internal - (total / internal) ** 2


def scalar_scores(source, split, i, text, count_model, weights):
    words = text.split()
    bank, block = words_bank(words, "grid", source, split, i)
    out = {}
    for j, form in enumerate(FORMS[1:]):
        weight = weights[j]
        moments = direct_expectation(words, weight)
        sigma = math.sqrt(exact_conditional_variance(words, weight, moments))
        bank_ranks = [direct_join_sum(shuffled, weight) for shuffled in bank]
        raw = [direct_join_sum(words, weight), bank_ranks[0], max(bank_ranks), direct_join_sum(block, weight)]
        out[form] = {key: (score - moments) / sigma for key, score in zip(("clean", *ARMS), raw)}
    raw_bank = [count_model.score(add_spaces(v, text)) for v in bank]
    raw_original = count_model.score(text)
    raw_block = count_model.score(add_spaces(block, text))
    out["raw"] = dict(zip(("clean", *ARMS), (raw_original, raw_bank[0], max(raw_bank), raw_block)))
    return out


def audit_grid(data, books, weights, models):
    picks, n_breaks = selected_cutoffs(data["scores"], data["cutoffs"])
    n_windows = n_cells = 0
    max_error = max_min_error = 0.0
    for source, splits in data["scores"].items():
        for split, rows in splits.items():
            idxs = picks[source, split] | {0, len(rows) // 2, len(rows) - 1}
            mine = list(explicit_grid(books[source], split))
            assert [position for position, _ in mine] == [row["position"] for row in rows]
            for i in sorted(idxs):
                _, text = mine[i]
                replayed = scalar_scores(source, split, i, text, models[source], weights[source])
                for form, view in replayed.items():
                    max_error = max(max_error, *(abs(rows[i][form][role] - x) for role, x in view.items()))
                    n_cells += len(view)
                n_windows += 1
        for form in FORMS:
            for arm in ARMS:
                t = [row[form]["clean"] for row in splits["eval"]]
                d = [row[form][arm] for row in splits["eval"]]
                err = abs(data["summary"][source][form][arm]["minimum"] - lower_hull_cost(t, d))
                max_min_error = max(max_min_error, err)
    assert max_error <= 2e-10 and max_min_error <= 2e-12
    return dict(replayed_windows=n_windows, replayed_score_cells=n_cells, cutoff_breakpoints=n_breaks,
                max_score_error=max_error, max_min_cllr_error=max_min_error)


def main():
    start = utc()
    timer = time.perf_counter()
    primary = read_json(RESULTS / "primary.json")
    boundary = read_json(RESULTS / "boundary.json")
    data = read_json(RESULTS / "grid.json")
    books = {source: book_parts(source, primary["sources"][source]) for source in FILES}
    models = {source: RecountedModel([text for _, _, text in books[source]["train"]])
              for source in ("epic_en", "epic_fi")}
    for model in models.values():
        model.logp = lru_cache(maxsize=30**3)(model.logp)
    models["tales_fi"] = models["epic_fi"]
    weights = make_weights(books, models, boundary["train_joins"])
    audit = audit_grid(data, books, weights, models)
    receipt = dict(start=start, end=utc(), wall_seconds=time.perf_counter() - timer, **audit)
    write_json(RESULTS / "replay_grid.json", receipt)
    print(receipt)


if __name__ == "__main__":
    main()
