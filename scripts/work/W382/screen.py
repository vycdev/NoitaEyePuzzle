"""Chronological fixed-crib screen. Every binding has a supplied text cell."""

from dataclasses import dataclass
from string import ascii_uppercase

FIRST = "SEEKINGTRUTHTHEWISE"
SECOND = "FINDINSTEADITSPROFOUNDABSENCE"
GAPS = (0, 2)
CLASSES = ("body0", "body1", "atlas")
MIN_FORECASTS = 8
EMPTY_SCORE = (-1, 0, 0)


@dataclass(frozen=True)
class Site:
    panel: str
    start: int
    start_class: str
    atlas_ids: tuple = ()


@dataclass(frozen=True)
class Window:
    site: Site
    gap: int
    first: tuple
    skipped: tuple
    second: tuple


@dataclass(frozen=True)
class Trial:
    clash: tuple
    bindings: tuple
    forecasts: tuple
    confirmations: tuple
    score: tuple


def register(panels, passages):
    atlas = {}
    for passage in passages:
        for panel, start in passage.legs:
            atlas.setdefault((panel, start), []).append(passage.identifier)
    starts = [Site(panel, start, f"body{start}") for panel in panels for start in range(2)]
    starts.extend(Site(panel, start, "atlas", tuple(ids))
                  for (panel, start), ids in sorted(
                      atlas.items(), key=lambda item: (panels.index(item[0][0]), item[0][1])))
    return tuple(starts)


def first_windows(bodies, sites, width):
    return {
        site: bodies[site.panel][site.start:site.start + width]
        for site in sites if site.start + width <= len(bodies[site.panel])
    }


def windows(bodies, sites, lengths, gaps=GAPS):
    n, m = lengths
    in_bounds, off_body = [], []
    for site in sites:
        start = site.start
        end_first = start + n
        body = bodies[site.panel]
        for gap in gaps:
            start_second = end_first + gap
            end_second = start_second + m
            if end_second > len(body):
                off_body.append((site, gap))
                continue
            in_bounds.append(Window(site, gap, body[start:end_first],
                                    body[end_first:start_second], body[start_second:end_second]))
    return in_bounds, off_body


def bind(text, glyphs, forward, inverse, offset=0):
    for i, (letter, glyph) in enumerate(zip(text, glyphs), offset):
        if letter in forward and forward[letter][0] != glyph:
            return (forward[letter][1], i, "forward")
        if glyph in inverse and inverse[glyph][0] != letter:
            return (inverse[glyph][1], i, "inverse")
        forward.setdefault(letter, (glyph, i))
        inverse.setdefault(glyph, (letter, i))
    return ()


def other_sites(site, heads):
    return (other for other in heads
            if other.panel != site.panel and other.start_class == site.start_class)


def confirm(first, site, heads, frozen):
    expected = tuple(frozen[letter][0] for letter in first)
    checks = []
    for other in other_sites(site, heads):
        difference = next(((i, a, b) for i, (a, b) in enumerate(zip(expected, heads[other]))
                           if a != b), ())
        checks.append((other, difference))
    return tuple(checks)


def evaluate(first, second, window, heads):
    assert len(window.first) == len(first) and len(window.second) == len(second)
    forward, inverse = {}, {}
    clash = bind(first, window.first, forward, inverse)
    trace = tuple((i, c, g) for c, (g, i) in forward.items())
    if clash:
        return Trial(clash, trace, (), (), (0, 0, clash[1]))
    forecasts = tuple((i, letter, forward[letter][0], glyph)
                      for i, (letter, glyph) in enumerate(zip(second, window.second))
                      if letter in forward)
    correct = sum(expected == actual for _, _, expected, actual in forecasts)
    frozen = forward.copy()
    clash = bind(second, window.second, forward, inverse, len(first))
    trace = tuple((i, c, g) for c, (g, i) in forward.items())
    if clash:
        return Trial(clash, trace, forecasts, (), (1, correct, clash[1]))
    confirmations = confirm(first, window.site, heads, frozen)
    stage = 3 if correct >= MIN_FORECASTS and any(not difference for _, difference in confirmations) else 2
    return Trial((), trace, forecasts, confirmations, (stage, correct, len(first) + len(second)))


def rename_clauses(rng, first, second):
    clauses = []
    for clause in (first, second):
        letters = sorted(set(clause))
        drawn = rng.sample(ascii_uppercase, len(letters))
        clauses.append(clause.translate(str.maketrans("".join(letters), "".join(drawn))))
    return tuple(clauses)


def shuffle_clauses(rng, first, second):
    clauses = []
    for clause in (first, second):
        letters = list(clause)
        rng.shuffle(letters)
        clauses.append("".join(letters))
    return tuple(clauses)
