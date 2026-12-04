"""First-occurrence and physical-row audit for W278."""
from __future__ import annotations

from itertools import permutations, product
from pathlib import Path
import sys

from crib import Check, Equation, PANELS, PARITY, STARTS, STATIONARY, Trial

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W253"))
from replay import read_physical, signature


def oracle_forks(bodies):
    """Split panel groups one column at a time."""
    unresolved = [tuple(range(len(bodies)))]
    splits = {}
    for cell in range(min(map(len, bodies))):
        next_groups = []
        for group in unresolved:
            groups = {}
            for panel in group:
                groups.setdefault(bodies[panel][cell], []).append(panel)
            children = list(groups.values())
            for i, left in enumerate(children):
                for right in children[i + 1:]:
                    for a, b in product(left, right):
                        splits[min(a, b), max(a, b)] = cell
            next_groups.extend(child for child in children if len(child) > 1)
        unresolved = next_groups
        if not unresolved:
            break
    return {(i, j): splits.get((i, j)) for i in range(len(bodies)) for j in range(i + 1, len(bodies))}


def oracle_menu(bodies):
    trials = set()
    for start in STARTS:
        for i, j in permutations(range(len(bodies)), 2):
            left, right = bodies[i], bodies[j]
            if left[:start] != right[:start] or left[start:start + 8] == right[start:start + 8]:
                continue
            trials.update(Trial(i, j, title, start, spaces, law)
                          for title, spaces, law in product(range(2), (False, True), (STATIONARY, PARITY)))
    return trials


def oracle_spans(words, row, bodies):
    spans, cuts = [], []
    for panel, title in ((row.first, row.first_title), (row.second, 1 - row.first_title)):
        text = (" " if row.spaces else "").join((words[title], words[-1]))
        cut = len(text) - len(words[-1])
        sequence = []
        for index, character in enumerate(text):
            occurrence = text[:index + 1].count(character)
            parity = occurrence & 1 if row.law == PARITY and character.isalpha() else 0
            body = row.start + index
            sequence.append(Equation(panel, body, (character, parity), bodies[panel][body]))
        spans.append(tuple(sequence))
        cuts.append(cut)
    return spans, cuts


def signature_conflict(sequence):
    tags = signature(e.tag for e in sequence)
    glyphs = signature(e.glyph for e in sequence)
    for k, (t, g) in enumerate(zip(tags, glyphs)):
        if t != g:
            if t < k:
                return "forward", sequence[t], sequence[k]
            return "inverse", sequence[g], sequence[k]
    return ()


def oracle_check(words, row, bodies):
    spans, (a, b) = oracle_spans(words, row, bodies)
    first, second = spans
    training = tuple(e for k, e in enumerate(first) if k < a)
    training += tuple(e for k, e in enumerate(second) if k < b)
    training += tuple(e for k, e in enumerate(first) if k >= a)
    holdout = tuple(e for k, e in enumerate(second) if k >= b)
    local = tuple(signature_conflict(span) for span in spans)
    train_tags = tuple(e.tag for e in training)
    matches = tuple((e, train_tags.index(e.tag)) for e in holdout if e.tag in train_tags)
    conflict = signature_conflict(training)
    exposure = len({e.tag for e, _ in matches})
    if conflict:
        return Check(local, exposure, None, (), conflict, holdout[0].body)
    frozen = tuple((tag, training[train_tags.index(tag)].glyph) for tag in sorted(set(train_tags)))
    forecasts = tuple((e, training[i].glyph) for e, i in matches)
    full = training + holdout
    conflict = signature_conflict(full)
    if not conflict:
        # Pick either first-occurrence representative and verify both directions.
        for value in (lambda e: e.tag, lambda e: e.glyph):
            for e, position in zip(full, signature(value(e) for e in full)):
                assert e.tag == full[position].tag and e.glyph == full[position].glyph
    return Check(local, exposure, frozen, forecasts, conflict, holdout[0].body)
