"""Physical block coordinates and two implementations of the reordered score."""

import csv
import json
import subprocess
from collections import defaultdict
from functools import lru_cache
from itertools import combinations, groupby
from pathlib import Path

from work.W056.replay import EYE_INTERVALS
from work.W086.replay import physical_panels
from work.W250.screen import maximal_runs, w056


ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W308"
WIDTHS = (4, 5)
ORDER = w056.ORDER
CSV = ROOT / "data/derived/trigrams.csv"


def timestamp():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def dump(name, data):
    (OUT / f"{name}.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def csv_panels():
    with CSV.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    panels = {name: list(group) for name, group in groupby(rows, key=lambda row: row["message"])}
    assert tuple(panels) == ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
    assert tuple(len(rows) - 1 for rows in panels.values()) == w056.LENGTHS
    for rows in panels.values():
        assert all(int(row["index"]) == i for i, row in enumerate(rows))
    return tuple(panels.values())


def geometry(rows, widths=WIDTHS):
    masks, runs = maximal_runs()
    bounds = tuple(
        tuple((int(group[0]["index"]) - 1, int(group[-1]["index"]))
              for _, cells in groupby(panel, key=lambda row: row["row_pair"])
              for group in [list(cells)])
        for panel in rows
    )
    starts = {
        width: tuple(
            tuple(start for lo, hi in spans for start in range(lo, hi - width + 1, width)
                  if start >= 0 and mask.isdisjoint(range(start, start + width)))
            for spans, mask in zip(bounds, masks)
        )
        for width in widths
    }
    return masks, runs, bounds, starts


def replay_geometry():
    rebuilt = tuple(physical_panels().values())
    slots = {width: [] for width in WIDTHS}
    for cells, intervals in zip(rebuilt, EYE_INTERVALS):
        forbidden = {x + 1 for lo, hi in intervals for x in range(lo, hi)} | {0}
        for width in WIDTHS:
            selected = []
            ordinal = 0
            for i, cell in enumerate(cells):
                if i == 0 or cell[0] != cells[i - 1][0]:
                    ordinal = 0
                last = i + width - 1
                if (ordinal % width == 0 and last < len(cells) and cells[last][0] == cell[0]
                        and all(x not in forbidden for x in range(i, last + 1))):
                    selected.append(i - 1)
                ordinal += 1
            slots[width].append(tuple(selected))
    return (
        tuple(tuple(cell[3] for cell in panel[1:]) for panel in rebuilt),
        tuple(tuple(cell[1] for cell in panel[1:]) for panel in rebuilt),
        {width: tuple(groups) for width, groups in slots.items()},
    )


def load_eye():
    rows = csv_panels()
    masks, runs, bounds, starts = geometry(rows)
    bodies = tuple(tuple(int(row["value"]) for row in panel[1:]) for panel in rows)
    orientations = tuple(tuple(row["type"] for row in panel[1:]) for panel in rows)
    assert replay_geometry() == (bodies, orientations, starts)
    for mask, intervals in zip(masks, EYE_INTERVALS):
        assert mask == {i for lo, hi in intervals for i in range(lo, hi)}
    return bodies, orientations, masks, runs, bounds, starts


@lru_cache(maxsize=4096)
def matching(edges):
    adj = defaultdict(list)
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)

    @lru_cache(maxsize=None)
    def visit(remaining):
        if not remaining:
            return 0
        first = remaining & -remaining
        rest = remaining ^ first
        best = visit(rest)
        for v in adj[first.bit_length() - 1]:
            if rest & (1 << v):
                best = max(best, 1 + visit(rest ^ (1 << v)))
        return best

    return visit(sum(1 << v for v in adj))


def independent_matching(edges):
    occupied = {0}
    for a, b in edges:
        both = (1 << a) | (1 << b)
        occupied |= {prior | both for prior in occupied if not prior & both}
    return max(bin(used).count("1") // 2 for used in occupied)


def direct_witnesses(bodies, starts, width):
    """Compare every cross-panel pair using a glyph-membership bitset."""
    windows = []
    for body, positions in zip(bodies, starts):
        group = []
        for start in positions:
            order = body[start:start + width]
            flags = 0
            for label in order:
                flags |= 1 << label
            if bin(flags).count("1") == width:
                group.append((flags, start, order))
        windows.append(group)
    result = defaultdict(list)
    for a, b in combinations(range(len(bodies)), 2):
        for bits, x, order in windows[a]:
            for other_bits, y, other_order in windows[b]:
                if bits == other_bits and order != other_order:
                    result[tuple(sorted(order)), a, b].append((x, y))
    return dict(result), [len(group) for group in windows]


def evaluate(bodies, starts):
    witnesses, counts = w056.scan(bodies, starts)
    scores = {}
    for width, matches in witnesses.items():
        replay, direct_count = direct_witnesses(bodies, starts[width], width)
        assert counts[width] == direct_count
        assert matches.keys() == replay.keys()
        for key, positions in matches.items():
            assert sorted(positions) == sorted(replay[key])
        panel_edges = tuple(sorted({(a, b) for _, a, b in matches}))
        number = matching(panel_edges)
        assert number == independent_matching(panel_edges)
        scores[width] = (number, len({key for key, _, _ in matches}))
    maximum = max(scores.values())
    return maximum, scores, witnesses, counts
