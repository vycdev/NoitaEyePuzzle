"""Answer-free language phases and exact absent-move cubes for the practice puzzle."""
from collections import defaultdict

import numpy as np

from mt1529_common import WORK, read
from sc1409_replay_sat import FALSE, TRUE


def predictions(encoding, language, interpolation):
    prior = read(WORK / "prior.json")[language]
    unigram = np.asarray(prior["unigrams"], dtype=float) + 1
    unigram /= unigram.sum()
    bigram = np.asarray(prior["bigrams"], dtype=float) + 1
    bigram /= bigram.sum(axis=1, keepdims=True)
    transition = (1 - interpolation) * bigram + interpolation * unigram
    edges = defaultdict(lambda: np.zeros(encoding.case.a))
    total = np.zeros(encoding.case.a)
    for crib, path in zip(encoding.case.crib, encoding.paths, strict=True):
        state = unigram
        for position, letter in enumerate(crib):
            if letter is None:
                edges[path[position + 1]] += state
                total += state
                state = state @ transition
            else:
                state = transition[letter]
    return edges, total


def set_hints(encoding, language, variable_class, variant):
    interpolation = (.25, .60)[variant]
    edges, expected = predictions(encoding, language, interpolation)
    desired = {}
    if variable_class == "hidden":
        for edge, scores in edges.items():
            if edge in encoding.known:
                continue
            options = encoding.letters[edge]
            best = max(options, key=lambda letter: (scores[letter], -letter))
            desired.update({lit: lit if letter == best else -lit
                            for letter, lit in options.items() if lit > 1})
    else:
        assert variable_class == "move"
        cutoff = np.quantile(expected, (.50, .75)[variant])
        for letter, move in enumerate(encoding.moves):
            prefer_identity = expected[letter] >= cutoff
            for new, options in enumerate(move.inverse):
                # A move with T[new] = new is represented after the +1 step.
                diag = (new + 1) % encoding.case.n
                desired.update({lit: lit if (old == diag) == prefer_identity else -lit
                                for old, lit in options.items() if lit > 1})
    phases = encoding.formula.phases
    stock_variables = set(map(abs, phases))
    phases[:] = [desired.get(abs(lit), lit) for lit in phases]
    phases.extend(value for lit, value in desired.items() if lit not in stock_variables)


def absent_letters(case, language):
    counts = read(WORK / "prior.json")[language]["unigrams"]
    known = {x for row in case.crib for x in row if x is not None}
    absent = set(range(case.a)) - known
    return sorted(absent, key=lambda x: (-counts[x], x))[:3]


def apply_cube(encoding, language, cube):
    case = encoding.case
    formula = encoding.formula
    absent = absent_letters(case, language)
    assert 0 <= cube < (1 << len(absent))
    for i, letter in enumerate(absent):
        diag = [options.get((new + 1) % case.n, FALSE)
                for new, options in enumerate(encoding.moves[letter].inverse)]
        if cube & (1 << i):
            for lit in diag:
                formula.add(lit)
        else:
            formula.add(*[-lit for lit in diag if lit != TRUE])
