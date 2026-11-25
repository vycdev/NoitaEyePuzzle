"""Rank reader candidates from 840 supplied letters, then allocate site menus."""

from collections import Counter
from math import exp, log, prod
from unittest.mock import patch

from ft1578_runtime import read, write
import jl1778_outer as outer
from jl1778_signal import N, Residual
from jr1787_stage0 import letter_candidates
import sp1788_paths as path

BUDGET = 4 ** 8
WEIGHTS = (.5, 1., 2.)
TEMPERATURES = (.7, 1.4, 2.8)


class IndependentResidual(Residual):
    """Reset-free fallback for shuffles whose exact common reset rejects them."""

    def __init__(self, packet):
        parts = [Residual(dict(a=packet["a"], crib=[text], ciphertext=[glyphs]))
                 for text, glyphs in zip(packet["crib"], packet["ciphertext"], strict=True)]
        self.terms = dict(Counter({k: sum(p.terms[k] for p in parts) for k in parts[0].terms}))
        self.pairs = {pair: [(0, sum(part.pairs[pair][d][1] - 8 * part.pairs[pair][d][0]
                                   for part in parts)) for d in range(N)]
                      for pair in parts[0].pairs}


def fit_null(supplied):
    with patch.multiple(outer, Residual=IndependentResidual, reset_contradiction=lambda _: None):
        return outer.fit(supplied)


def rank(supplied, bank, anchor, *, independent=False):
    paths = tuple(path.pairs(supplied))
    count = Counter(letter for body in supplied["crib"] for letter in body)
    rows = {}
    residual = (IndependentResidual if independent else Residual)(supplied)
    for letter in sorted(count):
        ranked = letter_candidates(residual, bank, letter, count, anchor)
        sites = [item[2] for item in ranked]
        corrections, learned = path.corrections(paths, bank, letter, sites)
        nearby = [distance for a, b, _, _, equal, distance, _ in paths
                  if equal and a != b and letter in (a, b)]
        same_letter = [distance for a, b, _, _, equal, distance, _ in paths
                       if equal and letter == a == b]
        rows[str(letter)] = dict(
            occurrences=count[letter], fitted_site=bank[letter],
            candidates=[[*item, round(float(correction), 10)]
                        for item, correction in zip(ranked, corrections, strict=True)],
            learned=learned, same_glyph_cross_letter_gaps=sorted(nearby),
            same_glyph_same_letter_gaps=sorted(same_letter))
    return dict(rows=rows, anchor=anchor, path_pairs=len(paths), independent_reset=independent)


def ranked_sites(rows, weight):
    return {letter: sorted((hard, round(soft - weight * correction, 10), site)
                           for hard, soft, site, correction in row["candidates"])
            for letter, row in rows.items()}


def margin_order(ranks):
    return sorted((letter for letter, sites in ranks.items() if len(sites) > 1),
                  key=lambda letter: (ranks[letter][1][0] - ranks[letter][0][0],
                                      ranks[letter][1][1] - ranks[letter][0][1], int(letter)))


def probabilities(ranking, temperature):
    hard0, cost0, _ = ranking[0]
    weights = [exp(-max(0., (cost - cost0 + (hard - hard0) * 25) / temperature))
               if hard == hard0 else 0. for hard, cost, _ in ranking]
    total = sum(weights)
    floor = .01 / sum(hard == hard0 for hard, _, _ in ranking)
    mass = 0.
    scores = []
    for (hard, _, _), weight in zip(ranking, weights, strict=True):
        if hard != hard0:
            break
        mass += .99 * weight / total + floor
        scores.append(log(min(1., mass)))
    return scores


def allocate(ranks, shape, temperature=None):
    """Pick prefix widths below 4^8, using a Pareto frontier of products."""
    if shape == "8x4":
        uncertain = set(margin_order(ranks)[:8])
        return {letter: [item[2] for item in ranking[:4 if letter in uncertain else 1]]
                for letter, ranking in ranks.items()}
    assert shape == "adaptive" and temperature is not None
    frontier = {1: (0., ())}
    for letter in ranks:
        scores = probabilities(ranks[letter], temperature)
        updates = {}
        for product, (quality, widths) in frontier.items():
            for width, score in enumerate(scores, 1):
                size = product * width
                if size > BUDGET:
                    break
                proposal = quality + score, (*widths, width)
                if size not in updates or proposal > updates[size]:
                    updates[size] = proposal
        frontier = {}
        best = -float("inf")
        for size, proposals in sorted(updates.items()):
            if proposals[0] > best + 1e-12:
                best = proposals[0]
                frontier[size] = proposals
    _, widths = list(frontier.values())[-1]
    return {letter: [item[2] for item in ranks[letter][:width]]
            for letter, width in zip(ranks, widths, strict=True)}


def recipe_specs():
    for weight in WEIGHTS:
        yield dict(weight=weight, shape="8x4")
        for temperature in TEMPERATURES:
            yield dict(weight=weight, shape="adaptive", temperature=temperature)


def grade_menu(menu, truth):
    missing = [int(letter) for letter, site in truth.items() if site not in menu.get(letter, [])]
    size = prod(map(len, menu.values()))
    assert size <= BUDGET
    return dict(missing=missing, banks=size,
                covered=not missing, widths={letter: len(sites) for letter, sites in menu.items()})


def rank_worker(source, output):
    inputs = read(source)
    supplied, fitted = inputs["supplied"], inputs["fitted"]
    independent = fitted["status"] != "READY"
    if independent:
        assert fitted["status"] == "PROVED_KEYLESS", fitted
        fitted = fit_null(supplied)
        assert fitted["status"] == "READY", fitted
    result = rank(supplied, fitted["candidates"][0]["sites"], fitted["anchor"], independent=independent)
    write(output, result)
