"""Direct chart matcher for the four fixed W253 invocation cribs."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from pathlib import Path
from string import ascii_uppercase
import sys


ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W253"
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
FORM_IDS = "ABCD"
FORMS = (
    "IN NOMINE DEI",
    "IN NOMINE DOMINI NOSTRI IHESU CHRISTI",
    "IN NOMINE SANCTAE ET INDIVIDUAE TRINITATIS",
    "IN NOMINE PATRIS ET FILII ET SPIRITUS SANCTI",
)
MARKER = 66
STEM = "IN NOMINE"
FLOOR = 4


@dataclass(frozen=True)
class Arm:
    start: int
    spaces: bool

    @property
    def name(self):
        return f"start{self.start}-{'spaced' if self.spaces else 'compact'}"

    @property
    def reserved(self):
        return MARKER if self.start == 1 else None


ARMS = tuple(Arm(start, spaces) for start, spaces in product((0, 1), (True, False)))


@dataclass(frozen=True)
class Local:
    glyphs: tuple
    compatible: int
    conflict: tuple

    @property
    def exact(self):
        return not self.conflict


@dataclass(frozen=True)
class Training:
    cut: int
    bindings: tuple | None
    tail: tuple


@dataclass(frozen=True)
class Pair:
    common: int
    predictions: tuple
    exact: bool

    @property
    def independent_correct(self):
        return len({letter for _, letter, expected, actual in self.predictions if expected == actual})


@dataclass(frozen=True)
class Evaluation:
    local: dict
    training: dict
    pairs: dict

    @property
    def score(self):
        return max((pair.independent_correct for pair in self.pairs.values() if pair.exact), default=0)


def normalize(forms, arm):
    assert all(text and set(text) <= set(ascii_uppercase + " ") for text in forms)
    return forms if arm.spaces else tuple(text.replace(" ", "") for text in forms)


def read_direct():
    sys.path.insert(0, str(ROOT / "scripts"))
    from corpus import NAMES, load

    messages = load()
    raw = tuple(tuple(messages[name]["values"]) for name in NAMES)
    return raw, tuple(panel[1:] for panel in raw)


def bind(source, glyphs, reserved):
    """Stop at the first inconsistent equation. Keep first indices for witnesses."""
    assert len(source) == len(glyphs)
    forward, inverse = {}, {}
    for i, (letter, glyph) in enumerate(zip(source, glyphs)):
        previous_glyph = forward.get(letter)
        previous_letter = inverse.get(glyph)
        if glyph == reserved:
            return i, (i, i, "reserved"), {}
        if previous_glyph is not None and previous_glyph[0] != glyph:
            return i, (previous_glyph[1], i, "forward"), {}
        if previous_letter is not None and previous_letter[0] != letter:
            return i, (previous_letter[1], i, "inverse"), {}
        forward.setdefault(letter, (glyph, i))
        inverse.setdefault(glyph, (letter, i))
    return len(source), (), {letter: glyph for letter, (glyph, _) in forward.items()}


def common_prefix(left, right):
    for i, (a, b) in enumerate(zip(left, right)):
        if a != b:
            return i
    return min(len(left), len(right))


def predict(source, glyphs, start, chart, letters_only=False):
    return tuple(
        (i, letter, chart[letter], glyphs[i])
        for i, letter in enumerate(source)
        if i >= start and letter in chart and (not letters_only or letter != " ")
    )


def round_trip(source, observed, chart):
    inverse = {glyph: letter for letter, glyph in chart.items()}
    assert len(inverse) == len(chart)
    assert tuple(chart[letter] for letter in source) == observed
    assert "".join(inverse[glyph] for glyph in observed) == source


def evaluate(bodies, forms, arm):
    """Use only the first panel's training prefix in either prediction field."""
    local, training, pairs = {}, {}, {}
    for panel, body in enumerate(bodies):
        assert body[0] == MARKER
        for form, source in enumerate(forms):
            glyphs = body[arm.start:arm.start + len(source)]
            compatible, conflict, _ = bind(source, glyphs, arm.reserved)
            local[panel, form] = Local(glyphs, compatible, conflict)
            if panel < 6:
                cut = 2 * len(source) // 3
                _, prefix_conflict, chart = bind(source[:cut], glyphs[:cut], arm.reserved)
                sealed = None if prefix_conflict else tuple(sorted(chart.items()))
                tail = predict(source, glyphs, cut, chart)
                training[panel, form] = Training(cut, sealed, tail)

    common = {(a, b): common_prefix(forms[a], forms[b]) for a, b in product(range(4), repeat=2)}
    for (first, left), train in training.items():
        first_local = local[first, left]
        chart = dict(train.bindings or ())
        for second, right in product(range(6, 9), range(4)):
            if left == right:
                continue
            second_local = local[second, right]
            lcp = common[left, right]
            predictions = predict(forms[right], second_local.glyphs, lcp, chart, letters_only=True)
            exact = False
            if first_local.exact and second_local.exact:
                source = forms[left] + forms[right]
                glyphs = first_local.glyphs + second_local.glyphs
                _, conflict, extension = bind(source, glyphs, arm.reserved)
                exact = not conflict
                if exact:
                    assert all(extension[letter] == glyph for letter, glyph in chart.items())
                    round_trip(source, glyphs, extension)
            pairs[first, left, second, right] = Pair(lcp, predictions, exact)
    return Evaluation(local, training, pairs)
