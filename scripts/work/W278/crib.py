"""Finite two-formula tests at common-prefix forks."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from itertools import combinations, product

PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
STARTS = (1, 4, 8, 19, 23)
WORDS = ("SERENITAS", "MAIESTAS", "NOSTRA")
PARITY = "parity"
STATIONARY = "stationary"
FLOOR = 4


@dataclass(frozen=True)
class Trial:
    first: int
    second: int
    first_title: int
    start: int
    spaces: bool
    law: str

    @property
    def panels(self):
        return self.first, self.second

    @property
    def titles(self):
        return self.first_title, 1 - self.first_title


@dataclass(frozen=True)
class Equation:
    panel: int
    body: int
    tag: tuple
    glyph: int


@dataclass(frozen=True)
class Check:
    local: tuple
    exposure: int
    frozen: tuple | None
    forecasts: tuple
    conflict: tuple
    first_holdout: int

    @property
    def exact(self):
        return not self.conflict

    @property
    def score(self):
        return self.exposure if self.exact and self.exposure >= FLOOR else 0


def forks(bodies):
    return {
        (i, j): next((k for k, (a, b) in enumerate(zip(bodies[i], bodies[j])) if a != b), None)
        for i, j in combinations(range(len(bodies)), 2)
    }


def menu(fork_list):
    for (i, j), fork in fork_list.items():
        if fork is None:
            continue
        for start in STARTS:
            if not start <= fork < start + 8:
                continue
            for (p, q), title, spaces, law in product(
                ((i, j), (j, i)), (0, 1), (False, True), (PARITY, STATIONARY)
            ):
                yield Trial(p, q, title, start, spaces, law)


def tag_text(text, law):
    counts = Counter()
    tags = []
    for letter in text:
        counts[letter] += 1
        parity = counts[letter] % 2 if law == PARITY and letter != " " else 0
        tags.append((letter, parity))
    return tuple(tags)


def formula(words, title, spaces):
    stem = words[title] + (" " if spaces else "")
    return stem + words[2], len(stem)


def equations(words, trial, bodies):
    spans, cuts = [], []
    for title, panel in zip(trial.titles, trial.panels):
        text, cut = formula(words, title, trial.spaces)
        tags = tag_text(text, trial.law)
        glyphs = bodies[panel][trial.start:trial.start + len(tags)]
        assert len(glyphs) == len(tags)
        spans.append(tuple(Equation(panel, k, tag, glyph) for k, (tag, glyph) in
                           enumerate(zip(tags, glyphs), trial.start)))
        cuts.append(cut)
    return spans, cuts


def bind(forward, inverse, equation):
    before = forward.get(equation.tag)
    if before is not None and before.glyph != equation.glyph:
        return "forward", before, equation
    before = inverse.get(equation.glyph)
    if before is not None and before.tag != equation.tag:
        return "inverse", before, equation
    forward.setdefault(equation.tag, equation)
    inverse.setdefault(equation.glyph, equation)
    return ()


def first_conflict(equations_to_check, forward, inverse):
    for equation in equations_to_check:
        conflict = bind(forward, inverse, equation)
        if conflict:
            return conflict
    return ()


def assess(spans, cuts):
    first, second = spans
    a, b = cuts
    training = first[:a] + second[:b] + first[a:]
    held = second[b:]
    local = tuple(first_conflict(span, {}, {}) for span in spans)
    exposure = len({equation.tag for equation in training} & {equation.tag for equation in held})
    forward, inverse = {}, {}
    conflict = first_conflict(training, forward, inverse)
    if conflict:
        return Check(local, exposure, None, (), conflict, trial_holdout(held))
    frozen = tuple(sorted((tag, equation.glyph) for tag, equation in forward.items()))
    forecasts = tuple((equation, forward[equation.tag].glyph)
                      for equation in held if equation.tag in forward)
    conflict = first_conflict(held, forward, inverse)
    if not conflict:
        for span in spans:
            assert tuple(forward[e.tag].glyph for e in span) == tuple(e.glyph for e in span)
            assert tuple(inverse[e.glyph].tag for e in span) == tuple(e.tag for e in span)
    return Check(local, exposure, frozen, forecasts, conflict, trial_holdout(held))


def trial_holdout(held):
    return held[0].body


def shuffled(words, rng):
    output = []
    for word in words:
        letters = list(word)
        rng.shuffle(letters)
        output.append("".join(letters))
    return tuple(output)


def plan(i):
    return Trial(
        i % 9, (i + 1) % 9, int(i % 4 not in (0, 3)),
        STARTS[i % len(STARTS)], i % 4 in (0, 1), PARITY if i % 2 == 0 else STATIONARY,
    )


def planted_pair(trial, rng, independent):
    labels = [x for x in range(83) if x != 66]
    texts = tuple(formula(WORDS, title, trial.spaces) for title in trial.titles)
    (first, a), (second, b) = tuple((tag_text(text, trial.law), cut) for text, cut in texts)
    possible_forecasts = set(first + second[:b]) & set(second[b:])
    assert len(possible_forecasts) >= FLOOR

    def draw(tags):
        keys = sorted(set(tags))
        return dict(zip(keys, rng.sample(labels, len(keys))))

    left = draw(first if independent else first + second)
    right = draw(second) if independent else left
    used = set(left.values()) | set(right.values())
    filler = [x for x in labels if x not in used]
    bodies = []
    for _ in PANELS:
        body = [66]
        for _ in range(63):
            body.append(rng.choice([x for x in filler if x != body[-1]]))
        bodies.append(body)
    p, q = trial.panels
    start = trial.start
    bodies[q][:start] = bodies[p][:start]
    for panel, tags, chart in ((p, first, left), (q, second, right)):
        bodies[panel][start:start + len(tags)] = [chart[tag] for tag in tags]
    assert all(x != y for body in bodies for x, y in zip(body, body[1:]))
    return tuple(tuple(body) for body in bodies), used
