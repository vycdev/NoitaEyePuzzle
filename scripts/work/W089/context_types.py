"""Use the same transition search and count exact types at longer context orders."""

import itertools
import math
from collections import Counter
from fractions import Fraction

from decoys import LanguageModel
from transition_search import SCALE, TransitionGraph


def graph_input(grams, start, end):
    states = sorted({gram[:-1] for gram in grams} | {gram[1:] for gram in grams})
    symbols = {state: chr(0xE000 + k) for k, state in enumerate(states)}
    by_symbol = {symbol: state for state, symbol in symbols.items()}
    arcs = {symbols[gram[:-1]] + symbols[gram[1:]]: n for gram, n in grams.items()}
    return arcs, symbols[start], symbols[end], by_symbol


def optimize_type(query, model):
    arcs, start, end, states = graph_input(**query)

    def weight(gram):
        long_gram = states[gram[0]] + states[gram[1]][-1] + states[gram[2]][-1]
        return round(SCALE * model.log(tuple(long_gram)))

    witness = TransitionGraph(arcs, start, end, weight).optimize()
    walk = witness["text"]
    text = states[walk[0]] + "".join(states[symbol][-1] for symbol in walk[1:])
    order = len(query["start"]) + 1
    expected = Counter(text[i : i + order] for i in range(len(text) + 1 - order))
    assert expected == query["grams"]
    assert text[:order - 1] == query["start"] and text[1 - order:] == query["end"]
    score = model.score(text)
    assert abs(score - witness["lower"] / SCALE) <= (len(text) - order) / (2 * SCALE) + 1e-10
    witness["text"] = text
    witness["score"] = score
    return witness


def reduced_laplacian(grams, root):
    states = sorted(({gram[:-1] for gram in grams} | {gram[1:] for gram in grams}) - {root})
    indexes = {state: i for i, state in enumerate(states)}
    rows = [Counter() for _ in states]
    for gram, n in grams.items():
        left, right = gram[:-1], gram[1:]
        if left == right or left == root:
            continue
        i = indexes[left]
        rows[i][i] += n
        if right != root:
            rows[i][indexes[right]] -= n
    return rows


def sparse_determinant(rows):
    """Exact sparse Gaussian elimination on a rooted directed Laplacian."""
    matrix = [dict(row) for row in rows]
    determinant = 1
    for pivot_index, row in enumerate(matrix):
        pivot = row[pivot_index]
        assert pivot > 0
        determinant *= pivot
        for later in matrix[pivot_index + 1:]:
            cell = later.pop(pivot_index, 0)
            if not cell:
                continue
            factor = Fraction(cell, pivot) if isinstance(cell, int) and isinstance(pivot, int) else cell / pivot
            for col, value in row.items():
                if col == pivot_index:
                    continue
                updated = later.get(col, 0) - factor * value
                if updated:
                    later[col] = updated
                elif col in later:
                    del later[col]
    assert determinant == int(determinant)
    return int(determinant)


def type_size(grams, end):
    outgoing = Counter()
    for gram, count in grams.items():
        outgoing[gram[:-1]] += count
    assert all(gram[1:] == end or gram[1:] in outgoing for gram in grams)
    numerator = sparse_determinant(reduced_laplacian(grams, end))
    numerator *= math.factorial(outgoing.pop(end, 0))
    for count in outgoing.values():
        numerator *= math.factorial(count - 1)
    denominator = math.prod(math.factorial(n) for n in grams.values())
    size, remainder = divmod(numerator, denominator)
    assert not remainder and size >= 1
    return size


def query_for(body, order):
    return dict(
        grams=Counter(body[i : i + order] for i in range(len(body) + 1 - order)),
        start=body[:order - 1],
        end=body[1 - order:],
    )


def exhaustive_type_check():
    total, nontrivial, scores = 0, 0, 0
    for order in range(2, 6):
        classes = Counter()
        for width in range(max(order, 3), 10):
            for letters in itertools.product("AB", repeat=width):
                query = query_for("".join(letters), order)
                classes[query["start"], query["end"], tuple(sorted(query["grams"].items()))] += 1
        model = LanguageModel(
            ["AABABABABBBBAABABAAABAAA", "BAAAAABBBBAABABAABBBAAABB"],
            order + 1,
        )
        weights = {}
        for start, end, entries in classes:
            size = type_size(dict(entries), end)
            expected = classes[start, end, entries]
            assert size == expected
            total += 1
            nontrivial += size > 1
            if sum(n for _, n in entries) > 1:
                weights[start, end, entries] = optimize_type(dict(grams=dict(entries), start=start, end=end), model)
        for width in range(order + 1, 10):
            for letters in itertools.product("AB", repeat=width):
                text = "".join(letters)
                query = query_for(text, order)
                ref = weights[query["start"], query["end"], tuple(sorted(query["grams"].items()))]
                score = sum(round(SCALE * model.log(tuple(text[i : i + order + 1]))) for i in range(width - order))
                assert ref["lower"] == ref["upper"] and score <= ref["lower"]
                scores += 1
    return dict(classes=total, nontrivial_classes=nontrivial, enrolled_scores=scores)
