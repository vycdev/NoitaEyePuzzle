"""W215's historical replay, geometry and fixed join-support statistic."""

from __future__ import annotations

import hashlib
import itertools
import json
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "W190"))
from compare import NAMES, count_windows, layout, load_inputs, ordered_values, select
from recipe import compare_enumerators, relation_windows, report
from replay_row_local import build_paths

ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
RESULTS = ROOT / "results/work/W215"
WIDTHS = range(25, 35)
ORIENTATIONS = ("up", "down")


class Window(NamedTuple):
    panel: int
    start: int
    width: int

    @property
    def stop(self):
        return self.start + self.width


@dataclass(frozen=True)
class Panel:
    framed: tuple
    path: tuple
    cuts: tuple
    masked: frozenset
    strata: tuple


@dataclass
class Scan:
    legal: tuple
    repeated: tuple
    pairs: dict
    events: tuple

    @property
    def qualified(self):
        return {pair for pair, (a, b) in self.pairs.items() if a and b}


def atlas_mask():
    text = ATLAS.read_text()
    table = text.split("## Passage table\n", 1)[1].split("\n## ", 1)[0]
    intervals = re.findall(
        r"^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\)",
        table, re.MULTILINE,
    )
    assert [row[0] for row in intervals] == [f"P{i:02}" for i in range(1, 19)]
    core = {name: set() for name in NAMES}
    for _, a, first, last, b, second, end in intervals:
        core[a].update(range(int(first), int(last)))
        core[b].update(range(int(second), int(end)))
    assert sum(map(len, core.values())) == 363
    return tuple(frozenset({0} | {index + 1 for index in core[name] | set(range(24))})
                 for name in NAMES)


def reproduce_history(trigrams, values, separated, row_local):
    counts = {}
    arms = {"separate": layout(values, separated)["A18"], "row_local": row_local}
    for key, paths in arms.items():
        rows = ordered_values(values, paths)
        candidates = count_windows(rows, (0,) * len(rows)).candidates
        compatible = select(candidates, rows, shared_sections=True)
        tally = report(rows, compatible)["totals"]
        counts[key] = {"tally": tally, "eligible": compare_enumerators(
            rows, relation_windows(rows, 40))}
    assert counts["separate"]["tally"] == (16, 33, "79.26")
    assert counts["row_local"]["tally"] == (22, 47, "107.70")
    # A numerical count difference alone does not identify which physical
    # windows were gained. For the new screen use the exact W190 row-local path.
    for panel, stream in zip(trigrams, row_local):
        assert stream.indices[0] == 0
        assert len(stream.indices) == len(panel["trigrams"])
    return counts


def prepare():
    trigrams, values, _, separated, hashes = load_inputs()
    local = build_paths(trigrams)
    history = reproduce_history(trigrams, values, separated, local)
    masks = atlas_mask()
    panels = []
    for panel, stream, masked in zip(trigrams, local, masks):
        assert max(masked) < len(stream.indices)
        triangles = panel["trigrams"]
        strata = tuple(
            tuple(t["index"] for t in group)
            for _, group in itertools.groupby(
                sorted(triangles, key=lambda t: (t["row_pair"], t["type"])),
                key=lambda t: (t["row_pair"], t["type"]),
            )
        )
        assert sorted(itertools.chain.from_iterable(strata)) == list(range(len(triangles)))
        path = stream.indices[1:]
        cuts = tuple(
            i for i in range(1, len(path))
            if triangles[path[i - 1]]["row_pair"] == triangles[path[i]]["row_pair"]
            and (triangles[path[i - 1]]["type"], triangles[path[i]]["type"]) == ORIENTATIONS
        )
        panels.append(Panel(values[stream.panel], path, cuts, masked, strata))
    hashes[str(ATLAS.relative_to(ROOT))] = hashlib.sha256(ATLAS.read_bytes()).hexdigest()
    return tuple(panels), trigrams, history, hashes


def geometry(panels, all_cuts=None, widths=WIDTHS):
    if all_cuts is None:
        all_cuts = tuple(panel.cuts for panel in panels)
    sites = {}
    for panel_index, (panel, cuts) in enumerate(zip(panels, all_cuts)):
        occupied = [0]
        for index in panel.path:
            occupied.append(occupied[-1] + (index in panel.masked))
        for width in widths:
            for start in range(len(panel.path) - width + 1):
                stop = start + width
                if occupied[start] == occupied[stop]:
                    sites[Window(panel_index, start, width)] = tuple(
                        cut - start for cut in cuts if start < cut < stop
                    )
    return sites


def support(first_last, cuts, minimum_links=2):
    crossing = ((cut, sum(first < cut <= last for first, last in first_last.values()))
                for cut in cuts)
    return tuple((cut, count) for cut, count in crossing if count >= minimum_links)


def canonical_signature(values):
    first_last = {}
    signature = []
    repeated = set()
    for i, value in enumerate(values):
        if value in first_last:
            first = first_last[value][0]
            repeated.add(value)
        else:
            first = i
        first_last[value] = first, i
        signature.append(first)
    return tuple(signature), first_last, len(repeated)


def overlap(a, b):
    return a.start < b.stop and b.start < a.stop


def collapse(qualified):
    by_panel = defaultdict(list)
    for a, b in sorted(qualified):
        by_panel[a.panel, b.panel].append((a, b))
    components = []
    for group in by_panel.values():
        parents = list(range(len(group)))

        def find(index):
            while index != parents[index]:
                index = parents[index]
            return index

        for i, (a, b) in enumerate(group):
            for j in range(i):
                c, d = group[j]
                if overlap(a, c) and overlap(b, d):
                    parents[find(i)] = find(j)
        by_root = defaultdict(list)
        for i, pair in enumerate(group):
            by_root[find(i)].append(pair)
        components.extend(tuple(group) for group in by_root.values())
    return tuple(sorted(components))


def scan(packet, panels, sites, widths=WIDTHS):
    rows = tuple(tuple(body[index] for index in panel.path)
                 for body, panel in zip(packet, panels))
    groups = defaultdict(list)
    legal, repeated = Counter(), Counter()
    for window, cuts in sites.items():
        panel, start, width = window
        legal[width] += 1
        signature, first_last, n_types = canonical_signature(rows[panel][start:start + width])
        if n_types >= 2:
            repeated[width] += 1
            groups[signature].append((window, support(first_last, cuts)))
    pairs = {}
    for entries in groups.values():
        for (a, left), (b, right) in itertools.combinations(entries, 2):
            if a.panel != b.panel:
                # Enumerators have different loop nesting. Normalize the pair
                # and the support tuples together to compare complete ledgers.
                if a.panel < b.panel:
                    pairs[a, b] = left, right
                else:
                    pairs[b, a] = right, left
    qualified = [pair for pair, (left, right) in pairs.items() if left and right]
    return Scan(tuple(legal[w] for w in widths), tuple(repeated[w] for w in widths),
                pairs, collapse(qualified))


def panel_pairs(events):
    return sorted({(event[0][0].panel, event[0][1].panel) for event in events})


def disjoint_pairs(events):
    return any(len(set(a + b)) == 4 for a, b in itertools.combinations(panel_pairs(events), 2))


def write_receipt(filename, data):
    encoded = (json.dumps(data, sort_keys=True, separators=(",", ":")) + "\n").encode()
    assert len(encoded) < 1024**2
    (RESULTS / filename).write_bytes(encoded)
