"""Rank every disclosed alternative using three frozen Finnish scores."""

from collections import Counter, defaultdict
from math import fsum, log1p

from protocol import ALPHABET, METHODS, OFFSETS, SUFFIXES
from common import TOL
from score import Tetragrams, tables_for

ENCODE = {letter: value for value, letter in enumerate(ALPHABET)}
def encoded(text):
    return bytes(ENCODE[letter] for letter in text)


def lexicon(training):
    forms = Counter(word for story in training for word in story.split())
    evidence = defaultdict(set)
    for word in forms:
        for case, endings in enumerate(SUFFIXES):
            for ending in endings:
                if word.endswith(ending) and len(word) >= len(ending) + 4:
                    evidence[word[:-len(ending)]].add(case)
    stems = {stem: sorted(cases) for stem, cases in evidence.items() if len(cases) >= 2}
    return forms, stems


class Models:
    def __init__(self, corpora):
        self.tetragrams = Tetragrams(corpora["verse"][:16], ALPHABET)
        self.forms, self.stems = lexicon(corpora["prose"][:16])
        self.accepted = {encoded(stem + ending) for stem in self.stems
                         for endings in SUFFIXES for ending in endings}
        self.frequency = {encoded(word): log1p(count) for word, count in self.forms.items()}


def word_templates(raw, slots):
    return Counter(bytes(raw[i] for i in word) for body in slots for word in body)


def gram_templates(raw):
    return Counter(raw[i:i + 4] for lo, hi in zip(OFFSETS, OFFSETS[1:]) for i in range(lo, hi - 3))


def scores_for(raw, slots, tables, models):
    grams = gram_templates(raw)
    words = word_templates(raw, slots)
    denominator = sum(grams.values())
    assert denominator == 1000
    result = []
    for table in tables:
        named = [(word.translate(table), count) for word, count in words.items()]
        morph = sum(count for word, count in named if word in models.accepted)
        tetragram = fsum(count * models.tetragrams.log(gram.translate(table))
                        for gram, count in grams.items()) / denominator
        frequency = fsum(count * models.frequency.get(word, 0.0) for word, count in named)
        result.append([morph, tetragram, frequency])
    return result


def select(grid):
    flat = [(i, j, m, t, f) for i, row in enumerate(grid) for j, (m, t, f) in enumerate(row)]
    cut_m = max(row[2] for row in flat)
    cut_f = max(row[4] for row in flat)
    pools = ([row for row in flat if row[2] == cut_m], flat, [row for row in flat if cut_f - row[4] <= TOL])
    result = {}
    for method, pool in zip(METHODS, pools):
        best = max(row[3] for row in pool)
        finalists = [[i, j] for i, j, _, t, _ in pool if best - t <= TOL]
        result[method] = dict(tetragram=best, winners=finalists)
    result["morphology"]["lexical"] = cut_m
    result["frequency"]["lexical"] = cut_f
    return result


def score_view(view, models):
    tables = tables_for(view)[1]
    assert len(tables) == 120
    grid = [scores_for(bytes.fromhex(raw), view["slots"], tables, models) for raw in view["vectors"]]
    return dict(grid=grid, selections=select(grid))
