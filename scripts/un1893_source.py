"""Pinned public-book models and the reset-tree practice framing."""

from collections import Counter, defaultdict
from functools import cache
from hashlib import sha256
from itertools import combinations
from math import ceil, log2
from random import Random
import re
import unicodedata

import numpy as np

from un1893_core import ROOT, partition

SOURCES = {
    "EN": {
        "train": ("results/near_class_replication_20261025/generated/sources/pg1400.txt",),
        "hold": ("results/near_class_recovery_gate_20261025/generated/sources/pg1342.txt",
                 "data/reference_texts/kalevala_english_pg5186.txt"),
    },
    "FI": {
        "train": ("results/near_class_replication_20261025/generated/sources/pg11940.txt",),
        "hold": ("results/near_class_recovery_gate_20261025/generated/sources/pg13691.txt",
                 "results/near_class_recovery_gate_20261025/generated/sources/pg13920.txt",
                 "data/reference_texts/kalevala_finnish_pg7000.txt"),
    },
}
ALPHABET = " abcdefghijklmnopqrstuvwxyz"
PRIOR = 8


def generator(*parts):
    label = "/".join(map(str, ("Noita", 1893, *parts)))
    return Random(int.from_bytes(sha256(label.encode()).digest()[:16], "big"))


@cache
def book(path):
    text = (ROOT / path).read_text(encoding="utf-8-sig")
    markers = list(re.finditer(r"^\*\*\*\s*(START|END) OF [^\n]+\*\*\*[^\S\n]*$",
                               text, re.M | re.I))
    assert [m.group(1).upper() for m in markers] == ["START", "END"], path
    body = text[markers[0].end():markers[1].start()]
    folded = unicodedata.normalize("NFKD", body.lower()).encode("ascii", "ignore").decode()
    normalized = " ".join(re.sub(r"[^a-z]+", " ", folded).split())
    assert len(normalized) >= 100_000, (path, len(normalized))
    return tuple(ALPHABET.index(x) for x in normalized)


class LetterModel:
    """Order is context length, with suffix interpolation to handle rare contexts."""

    def __init__(self, books, a, order):
        self.a, self.order = a, order
        self.rows = [Counter() for _ in range(order + 1)]
        self.totals = [Counter() for _ in range(order + 1)]
        mask = [a**k for k in range(order + 1)]
        for text in books:
            context = 0
            for i, x in enumerate(text):
                for k in range(min(i, order) + 1):
                    suffix = context % mask[k]
                    self.rows[k][suffix * a + x] += 1
                    self.totals[k][suffix] += 1
                context = (context * a + x) % mask[order]

    @cache
    def probabilities(self, context):
        p = [1.0 / self.a] * self.a
        a = self.a
        suffix, place = 0, 1
        for k in range(min(len(context), self.order) + 1):
            if k:
                suffix += place * context[-k]
                place *= a
            denominator = self.totals[k][suffix] + PRIOR
            row = self.rows[k]
            p = [(row[suffix * a + x] + PRIOR * prob) / denominator
                 for x, prob in enumerate(p)]
        return tuple(p)

    def table(self):
        assert self.order <= 2
        result = np.zeros((self.a + 1, self.a + 1, self.a), dtype=float)
        for p, q in np.ndindex(self.a + 1, self.a + 1):
            context = tuple(x for x in (p, q) if x < self.a)
            result[p, q] = self.probabilities(context)
        return result


@cache
def reduced(lang, a):
    text = book(SOURCES[lang]["train"][0])
    popular = sorted(range(27), key=lambda x: (-text_counts(text)[x], x))[:a-1]
    lookup = {symbol: i for i, symbol in enumerate(popular)}
    reduced_text = tuple(lookup.get(x, a - 1) for x in text)
    return reduced_text, [ALPHABET[i] for i in popular] + ["OTHER"]


@cache
def text_counts(text):
    return Counter(text)


@cache
def toy_models(lang, a):
    text, groups = reduced(lang, a)
    return LetterModel([text], a, 2), LetterModel([text], a, 0), groups


def update_band(start, stop, words, indices, root):
    """Choose the one class representative per level and message."""
    return [indices[root[m, p]] for p in range(start, stop) for m in words if (m, p) in root]


class Frame:
    """Tree nodes retain move history; the copy quotient shares input letters."""

    def __init__(self, lengths, forks, copies):
        self.lengths = tuple(lengths)
        self.forks = tuple(forks)
        self.copies = tuple(copies)
        opens = [((i, p), (j, p)) for i, j, cut in forks for p in range(cut)]
        self.opening = partition(lengths, opens)
        quotient = partition(lengths, [*opens, *copies])
        ordered = sorted(quotient, key=lambda cell: (cell[1], cell[0]))
        self.ids = {}
        self.classes = []
        self.first = []
        self.previous = []
        self.exclude = []
        self.nodes = []
        self.node_of = {}
        self.end_at = [0]
        first_id = {}
        children = defaultdict(list)
        for m, t in ordered:
            cell = m, t
            root = quotient[cell]
            if root not in first_id:
                first_id[root] = len(self.classes)
                self.classes.append([])
                self.first.append(cell)
                self.previous.append(tuple(self.ids[m, p] for p in range(max(0, t - 2), t)))
                parent = self.node_of[m, t - 1] if t else -1
                self.exclude.append(tuple(children[parent]))
                self.end_at.append(len(self.nodes))
            x = first_id[root]
            self.ids[cell] = x
            self.classes[x].append(cell)
            if self.opening[cell] == cell:
                parent = self.node_of[m, t - 1] if t else -1
                self.node_of[cell] = len(self.nodes)
                self.nodes.append((parent, x, m, t))
                children[parent].append(x)
            else:
                self.node_of[cell] = self.node_of[self.opening[cell]]
        self.end_at.append(len(self.nodes))
        self.end_at = self.end_at[1:]
        self.class_count = len(self.classes)
        assert all(len(set(siblings)) == len(siblings) for siblings in children.values())
        assert all(len(siblings) <= 3 for siblings in children.values())
        assert len(self.end_at) == self.class_count + 1 and self.end_at[0] == 0
        assert all(max(x, default=-1) < i for i, x in enumerate(self.exclude))

    def expand(self, values):
        return [[values[self.ids[m, p]] for p in range(length)]
                for m, length in enumerate(self.lengths)]

    def samples(self, model, rng):
        values = []
        uncertainty = 0
        for context, exclude in zip(self.previous, self.exclude, strict=True):
            probabilities = list(model.probabilities(tuple(values[i] for i in context)))
            for i in exclude:
                probabilities[values[i]] = 0
            total = sum(probabilities)
            uncertainty += -sum(p / total * log2(p / total) for p in probabilities if p)
            values.append(rng.choices(range(model.a), weights=probabilities)[0])
        return values, uncertainty

    def shuffle(self, values, rng):
        letters = list(values)
        for _ in range(4096):
            rng.shuffle(letters)
            if all(all(letters[i] != letters[j] for j in prev)
                   for i, prev in enumerate(self.exclude)):
                return letters
        raise RuntimeError("Could not shuffle while preserving all forks")

    def source_logscore(self, named, model):
        values = named
        total = 0.0
        for i, x in enumerate(values):
            p = model.probabilities(tuple(values[j] for j in self.previous[i]))
            total += log2(p[x]) - log2(1 - sum(p[values[j]] for j in self.exclude[i]))
        return total


def toy_frame(geo):
    lengths = [ceil(n / 4) for n in geo.lengths]
    forks = [(i, j, ceil(t / 4)) for i, j, t in geo.forks]
    # Representative same-clock and shifted blocks after all scaled branch points.
    windows = [(0, 9, 1, 9, 5), (1, 17, 2, 19, 5), (3, 10, 4, 11, 4),
               (4, 20, 5, 17, 5), (6, 10, 7, 13, 4), (7, 21, 8, 20, 5)]
    copies = [((i, p+t), (j, q+t)) for i, p, j, q, n in windows for t in range(n)]
    frame = Frame(lengths, forks, copies)
    assert len(frame.nodes) == 231 and frame.class_count == 203
    return frame, windows


def open_forks(text):
    return [(i, j, next(p for p, (x, y) in enumerate(zip(left, right)) if x != y))
            for (i, left), (j, right) in combinations(enumerate(text), 2)]
