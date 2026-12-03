"""Replay distinct-card hold traces and compare small equality partitions."""

import sys
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W057"))
from return_screen import canonical, partitions, physical_outputs, traced_outputs

TARGET = (0, 1, 0, 2, 1, 0, 1)
PAIRS = tuple((left, right, TARGET[left] == TARGET[right])
              for left, right in combinations(range(len(TARGET)), 2))
GAPS = range(1, len(TARGET))
SHARED_SOURCE = (0, 0, 0, 1, 1, 1, 1, 0)
SHARED_OUTPUT = (0, 1, 2, 1, 0, 2, 1, 2)


def first_occurrence_match(values):
    return canonical(values) == TARGET


def pairwise_match(values):
    return len(values) == len(TARGET) and all(
        (values[left] == values[right]) == equal for left, right, equal in PAIRS
    )


def starts(values, matches):
    width = len(TARGET)
    return [start for start in range(len(values) - width + 1)
            if matches(values[start:start + width])]


def observed(trace, gap):
    return trace[:gap] + trace[gap + 1:]


def first_occurrence_after_omission(trace, gap):
    return first_occurrence_match(observed(trace, gap))


def pairwise_after_omission(trace, gap):
    return all(
        (trace[left + (left >= gap)] == trace[right + (right >= gap)]) == equal
        for left, right, equal in PAIRS
    )


def hidden_class(trace, gap):
    """Class 0/1/2 is observed A/B/C, class 3 is a distinct card."""
    cells = observed(trace, gap)
    hidden = trace[gap]
    return next((code for code, index in enumerate((0, 1, 3)) if cells[index] == hidden), 3)


def omissions(values, matches):
    width = len(TARGET) + 1
    hits = []
    for start in range(len(values) - width + 1):
        trace = values[start:start + width]
        for gap in GAPS:
            if matches(trace, gap):
                hits.append((start, gap, hidden_class(trace, gap)))
    return hits


def physical_positions(size, readers, holders, source, initial):
    """Advance individual card positions from an arbitrary bijective deck."""
    positions = dict(zip(initial, range(len(initial))))
    assert len(positions) == len(initial)
    output = []
    for letter in source:
        reader, hold = readers[letter], holders[letter]
        output.append(next(card for card, site in positions.items() if site == reader))
        for card, site in positions.items():
            if site == reader:
                site = hold
            elif site == hold:
                site = reader
            positions[card] = (site + 1) % size if site < size else site
    deck = tuple(sorted(positions, key=positions.__getitem__))
    return tuple(output), deck


def replay(size, readers, holders, source, initial):
    forward = tuple(initial[index] for index in physical_outputs(size, readers, holders, source))
    backward = tuple(initial[index] for index in traced_outputs(size, readers, holders, source))
    cards, final = physical_positions(size, readers, holders, source, initial)
    assert forward == backward == cards
    return cards, final


def rewind(size, readers, holders, source, final):
    deck = list(final)
    for letter in reversed(source):
        deck[:size] = deck[1:size] + deck[:1]
        reader, hold = readers[letter], holders[letter]
        deck[reader], deck[hold] = deck[hold], deck[reader]
    return tuple(deck)
