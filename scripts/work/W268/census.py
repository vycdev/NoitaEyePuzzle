"""Finite census of clean scores and their exact within-inventory null means."""

import math
import time
from bisect import bisect_left, bisect_right
from itertools import accumulate, product

from experiment import (BOOKS, RESULTS, WIDTH, WORD, load_books, read_json, rng,
                        train_models, utc, write_json)
from inventory import boundary_weights
from replay import RecountedModel, book_parts


ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"
INDEX = {letter: i for i, letter in enumerate(ALPHABET)}
FIELDS = ("clean", "expected_permuted", "centered")


class InventoryMean:
    def __init__(self, weights):
        self.weights = weights
        self.by_first = [0.0] * len(ALPHABET)
        self.by_last = [0.0] * len(ALPHABET)
        self.cross = self.self_edges = 0.0
        self.count = 0

    def update(self, head, tail, change):
        single = self.weights[tail][head]
        self.cross += change * (self.by_last[tail] + self.by_first[head]) + single
        self.self_edges += change * single
        self.count += change
        for i in range(len(ALPHABET)):
            self.by_first[i] += change * self.weights[tail][i]
            self.by_last[i] += change * self.weights[i][head]

    def expected(self, left, right):
        if self.count == 0:
            return self.weights[left][right]
        return (self.cross - self.self_edges + self.by_last[left] + self.by_first[right]) / self.count


def moving_scores(text, model, weight):
    words = list(WORD.finditer(text))
    starts = [match.start() for match in words]
    ends = [match.end() for match in words]
    heads = [INDEX[text[i]] for i in starts]
    tails = [INDEX[text[i - 1]] for i in ends]
    edges = list(accumulate([0.0] + [weight[tail][head] for tail, head in zip(tails, heads[1:])]))
    grams = (tuple(text[i:i + 3]) for i in range(len(text) - 2))
    terms = list(accumulate((model.log(gram) for gram in grams), initial=0.0))
    first = bisect_right(ends, 0)
    last = bisect_left(starts, WIDTH) - 1
    inventory = InventoryMean(weight)
    for i in range(first + 1, last):
        inventory.update(heads[i], tails[i], 1)
    for start in range(len(text) - WIDTH + 1):
        stop = start + WIDTH
        while ends[first] <= start:
            first += 1
            inventory.update(heads[first], tails[first], -1)
        while last + 1 < len(words) and starts[last + 1] < stop:
            inventory.update(heads[last], tails[last], 1)
            last += 1
        assert 0 <= inventory.count == last - first - 1
        observed = edges[last] - edges[first]
        expected = inventory.expected(tails[first], heads[last])
        raw = (terms[stop - 2] - terms[start]) / (WIDTH - 2)
        centered = (observed - expected) / (WIDTH - 2)
        yield raw, raw - centered, centered


def explicit_score(text, model):
    words = text.split()
    inside = words[1:-1]
    observed = math.fsum(model.logp(a[-1] + " " + b[0]) for a, b in zip(words, words[1:]))
    interior = math.fsum(
        model.logp(a[-1] + " " + b[0]) for i, a in enumerate(inside) for j, b in enumerate(inside) if i != j
    )
    edge = math.fsum(model.logp(words[0][-1] + " " + a[0]) + model.logp(a[-1] + " " + words[-1][0]) for a in inside)
    expected = (interior + edge) / len(inside) if inside else observed
    clean = model.score(text)
    centered = (observed - expected) / (WIDTH - 2)
    return clean, clean - centered, centered


def stats(packets):
    sums = [math.fsum(col) for col in zip(*packets)]
    return dict(count=len(packets), means={field: value / len(packets) for field, value in zip(FIELDS, sums)})


def source_census(source, text_blocks, model, weight, independent_parts, independent_model):
    output = []
    independent = {(num, lo): text for num, lo, text in independent_parts}
    checks = 0
    max_error = 0.0
    for num, lo, text in text_blocks:
        if len(text) < WIDTH:
            continue
        values = list(moving_scores(text, model, weight))
        assert len(values) == len(text) - WIDTH + 1
        stream = rng("census", source, num, "replay")
        offsets = {0, (len(values) - 1) // 2, len(values) - 1}
        offsets.update(stream.randrange(len(values)) for _ in range(12))
        for offset in sorted(offsets):
            candidate = independent[num, lo][offset:offset + WIDTH]
            delta = max(abs(a - b) for a, b in zip(explicit_score(candidate, independent_model), values[offset]))
            max_error = max(max_error, delta)
            checks += 1
        output.append(dict(section=num, offset=lo, all=stats(values), stepped=stats(values[::WIDTH])))
    assert max_error <= 2e-11
    return output, dict(replayed_starts=checks, max_score_error=max_error)


def pooled(rows, mode):
    count = sum(row[mode]["count"] for row in rows)
    means = {field: math.fsum(row[mode]["means"][field] * row[mode]["count"] for row in rows) / count for field in FIELDS}
    return dict(count=count, means=means)


def spread(census):
    comparisons = {}
    for mode in ("all", "stepped"):
        first, second = (census[s][mode]["means"] for s in ("epic_fi", "tales_fi"))
        differences = {field: first[field] - second[field] for field in FIELDS}
        limits = [abs(first["centered"]), abs(second["centered"])]
        comparisons[mode] = dict(differences=differences, means_exceed_gaps=abs(differences["clean"]) >= max(limits))
    differences, hits = [], 0
    for a, b in product(census["epic_fi"]["sections"], census["tales_fi"]["sections"]):
        first, second = a["all"]["means"], b["all"]["means"]
        change = first["clean"] - second["clean"]
        differences.append(change)
        hits += abs(change) >= max(abs(first["centered"]), abs(second["centered"]))
    comparisons["section_pairs"] = dict(count=len(differences), hits=hits, fraction=hits / len(differences),
                                        clean_range=[min(differences), max(differences)])
    comparisons["qualifies"] = comparisons["all"]["means_exceed_gaps"] and hits / len(differences) >= 0.90
    return comparisons


def main():
    start = utc()
    timer = time.perf_counter()
    primary = read_json(RESULTS / "primary.json")
    books = load_books()
    scores = train_models(books)
    independent = {source: book_parts(source, primary["sources"][source]) for source in BOOKS}
    checks = {BOOKS[source]: RecountedModel([text for _, _, text in independent[source]["train"]])
              for source in ("epic_en", "epic_fi")}
    output = {}
    for source, language in BOOKS.items():
        model = scores[language]
        weights = boundary_weights(model)
        matrix = [[weights[a, b] for b in ALPHABET] for a in ALPHABET]
        sections, audit = source_census(source, books[source]["splits"]["eval"], model, matrix,
                                        independent[source]["eval"], checks[language])
        output[source] = dict(sections=sections, audit=audit, all=pooled(sections, "all"),
                              stepped=pooled(sections, "stepped"))
    comparisons = spread(output)
    write_json(RESULTS / "census.json", dict(start=start, end=utc(), wall_seconds=time.perf_counter() - timer,
                                             sources=output, comparisons=comparisons))
    print(comparisons)


if __name__ == "__main__":
    main()
