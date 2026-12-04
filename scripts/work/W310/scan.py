"""Enumerate and score ordered companion markers in contiguous native runs."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import NamedTuple


NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
TRAIN = frozenset((0, 1, 2, 4, 6))
HELD = frozenset((3, 5, 7, 8))
GAPS = range(1, 9)


class Run(NamedTuple):
    panel: int
    row: int
    start: int
    word: tuple


@dataclass
class Census:
    heads: dict
    hits: dict
    windows: Counter


def scan(runs, width, panels):
    heads, hits = defaultdict(list), defaultdict(list)
    windows = Counter()
    for panel, _, start, word in runs:
        if panel not in panels:
            continue
        for at in range(len(word) - 2 * width):
            head = word[at:at + width]
            heads[head].append((panel, start + at))
            for gap in GAPS:
                right = at + width + gap
                if right + width > len(word):
                    break
                tail = word[right:right + width]
                hits[head, tail].append((panel, start + at, gap))
                windows[gap] += 1
    return Census(dict(heads), dict(hits), windows)


def select(training):
    ranking = []
    for pair, witnesses in training.hits.items():
        if len(training.heads[pair[0]]) < 2 or len({gap for _, _, gap in witnesses}) < 2:
            continue
        successful = {(panel, start) for panel, start, _ in witnesses}
        panels = {panel for panel, _ in successful}
        ranking.append((-len(panels), -len(successful), min(witnesses), pair))
    best = min(ranking) if ranking else None
    return (best[-1] if best else None), len(ranking)


def held_score(held, pair):
    opportunities = held.heads.get(pair[0], []) if pair else []
    witnesses = held.hits.get(pair, [])
    successful = {(panel, start) for panel, start, _ in witnesses}
    panels = {panel for panel, _ in opportunities}
    success_panels = {panel for panel, _ in successful}
    gaps = sorted({gap for _, _, gap in witnesses})
    exposed = len(opportunities) >= 4 and len(panels) >= 2
    score = len(successful) if exposed and len(success_panels) >= 2 and len(gaps) >= 2 else 0
    return dict(opportunities=len(opportunities), opportunity_panels=len(panels),
                successful_heads=len(successful), success_panels=len(success_panels),
                gaps=gaps, exposed=exposed, score=score)


def exposure(locations):
    across = {head: len(starts) for head, starts in locations.items()
              if len({panel for panel, _ in starts}) >= 2}
    across_max = max(across.values(), default=0)
    return dict(distinct=len(locations), all_max=max(map(len, locations.values()), default=0),
                across_panels_max=across_max,
                reaching_floor=sorted(head for head, count in across.items() if count >= 4),
                tied_max_heads=sorted(head for head, count in across.items()
                                      if count == across_max))


def inventory_heads(runs, width, panels):
    """Count all markers before requiring room on their right for a tail."""
    starts = defaultdict(list)
    for panel, _, start, word in runs:
        if panel in panels:
            for at in range(len(word) - width + 1):
                starts[word[at:at + width]].append((panel, start + at))
    return dict(starts)


def arm(runs, width):
    training = scan(runs, width, TRAIN)
    held = scan(runs, width, HELD)
    pair, candidate_count = select(training)
    return training, held, pair, candidate_count, held_score(held, pair)


def counts(census):
    return dict(windows=sum(census.windows.values()), windows_at_gap=dict(sorted(census.windows.items())),
                distinct_pairs=len(census.hits), distinct_heads=len(census.heads),
                head_opportunities=sum(map(len, census.heads.values())))
