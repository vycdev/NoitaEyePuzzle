#!/usr/bin/env python3
"""Score cyclic wrap predictions from registered partial substitution maps."""

import csv
import io
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
WORK = ROOT / "scripts/work"
sys.path.insert(0, str(WORK / "W059"))
sys.path.insert(0, str(WORK / "W074"))

import scan
from replay import BODY_ORDER, read_atlas_columns, read_json_sequences

ATLAS = ROOT / scan.ATLAS
CSV = ROOT / scan.CORPUS
MESSAGES = ROOT / "data/derived/messages.json"
NOTE = ROOT / "notes/work/WORK_W094.md"
OUT = ROOT / "results/work/W094"


@dataclass(frozen=True)
class Trial:
    identifier: str
    side: str
    k: int
    source: tuple
    target: tuple
    core: frozenset
    wrap: tuple
    novel: tuple
    spans: tuple
    shift: int

    @property
    def key(self):
        return f"{self.identifier}:{self.side}:{self.k}"

    @property
    def pair(self):
        return self.source[0], self.target[0]

    @property
    def boundary(self):
        source, target = self.pair
        return frozenset((source, a) for a, _ in self.wrap) | frozenset(
            (target, b) for _, b in self.wrap
        )

    @property
    def physical(self):
        return frozenset((name, i) for name, lo, hi in self.spans for i in range(lo, hi))


def load_inputs():
    atlas = ATLAS.read_text(encoding="utf-8")
    registered = scan.parse_atlas(atlas)
    entries = [
        (identifier, (BODY_ORDER[a.body], a.start, a.start + a.width),
         (BODY_ORDER[b.body], b.start, b.start + b.width))
        for identifier, a, b in registered
    ]
    assert tuple(BODY_ORDER) == scan.BODY_NAMES
    assert entries == read_atlas_columns()

    raw_csv = CSV.read_text(encoding="utf-8")
    csv_bodies = scan.load_bodies(raw_csv)
    json_bodies = read_json_sequences()
    csv_rows = defaultdict(list)
    for row in csv.DictReader(io.StringIO(raw_csv)):
        csv_rows[row["message"]].append(int(row["value"]))
    for name, body in zip(scan.NAMES, BODY_ORDER):
        assert csv_rows[name] == json_bodies[body]
    assert [tuple(json_bodies[body][1:]) for body in BODY_ORDER] == list(csv_bodies)
    return {body: json_bodies[body][1:] for body in BODY_ORDER}, entries


def core_pairs(source, target):
    _, a0, a1 = source
    _, b0, b1 = target
    assert a1 - a0 == b1 - b0 > 0
    return frozenset(zip(range(a0, a1), range(b0, b1)))


def menu(entries, widths=range(1, 5)):
    aligned = defaultdict(set)
    for _, source, target in entries:
        aligned[source[0], target[0]].update(core_pairs(source, target))
    trials = []
    for identifier, source, target in entries:
        a, a0, a1 = source
        b, b0, b1 = target
        core = core_pairs(source, target)
        for side in ("left", "right"):
            for k in widths:
                if side == "left":
                    spans = ((a, a0 - k, a1), (b, b0, b1 + k))
                    wrap = tuple((a0 - k + i, b1 + i) for i in range(k))
                    shift = a1 - a0
                else:
                    spans = ((a, a0, a1 + k), (b, b0 - k, b1))
                    wrap = tuple((a1 + i, b0 - k + i) for i in range(k))
                    shift = k
                novel = tuple(pair not in aligned[a, b] for pair in wrap)
                trials.append(Trial(identifier, side, k, source, target, core,
                                    wrap, novel, spans, shift))
    return trials


def maps(packet, entries):
    result = {}
    for identifier, (a, a0, a1), (b, b0, b1) in entries:
        chart = scan.bijection(tuple(packet[a][a0:a1]), tuple(packet[b][b0:b1]))
        assert chart is not None, identifier
        result[identifier] = chart
    return result


def in_body(packet, trial):
    return all(0 <= lo < hi <= len(packet[body]) for body, lo, hi in trial.spans)


def wrap_labels(packet, trial):
    a, b = trial.pair
    return tuple((packet[a][x], packet[b][y]) for x, y in trial.wrap)


def disposition(arrows, novel, forward, inverse):
    extra_f, extra_i = {}, {}
    reuse = False
    for (a, b), held_out in zip(arrows, novel):
        if a in forward or b in inverse:
            if forward.get(a) != b:
                return "conflict"
            reuse |= held_out
        elif extra_f.setdefault(a, b) != b or extra_i.setdefault(b, a) != a:
            return "conflict"
    return "hit" if reuse else "compatible_without_reuse"


def connected_hits(hits):
    """Union hits linked by a wrap cell or by an aligned core coordinate pair."""
    parent = list(range(len(hits)))

    def root(index):
        while parent[index] != index:
            index = parent[index]
        return index

    by_cell, by_core = {}, {}
    for index, trial in enumerate(hits):
        for cell in trial.boundary:
            parent[root(index)] = root(by_cell.setdefault(cell, index))
        for a, b in trial.core:
            key = trial.pair, a, b
            parent[root(index)] = root(by_core.setdefault(key, index))
    groups = defaultdict(list)
    for index, hit in enumerate(hits):
        groups[root(index)].append(hit)
    return list(groups.values())


def select_independent(groups):
    best = []
    choices = [[(trial, trial.physical) for trial in group] for group in groups]

    def visit(index, chosen, pairs, occupied):
        nonlocal best
        if len(chosen) > len(best):
            best = chosen
        if index == len(groups) or len(chosen) + len(groups) - index <= len(best):
            return
        for trial, cells in choices[index]:
            if trial.pair not in pairs and cells.isdisjoint(occupied):
                visit(index + 1, chosen + [trial], pairs | {trial.pair}, occupied | cells)
        visit(index + 1, chosen, pairs, occupied)

    visit(0, [], set(), set())
    return best


def counts_from_hits(hits):
    groups = connected_hits(hits)
    selected = select_independent(groups)
    return {
        "hits": [trial.key for trial in hits],
        "components": [[trial.key for trial in group] for group in groups],
        "body_pairs": sorted({trial.pair for trial in hits}),
        "selected": [trial.key for trial in selected],
        "T": len(selected),
    }


def score(packet, trials, charts, keep_rows=False):
    rows = []
    hits = []
    counts = Counter()
    for trial in trials:
        arrows = wrap_labels(packet, trial) if in_body(packet, trial) else ()
        status = (disposition(arrows, trial.novel, *charts[trial.identifier])
                  if arrows else "out_of_body")
        counts[status] += 1
        if status == "hit":
            hits.append(trial)
        if keep_rows:
            forward, _ = charts[trial.identifier]
            rows.append({
                "id": trial.key, "spans": trial.spans, "target_left_shift": trial.shift,
                "wrap_cells": list(zip(trial.wrap, arrows)), "novel_cells": trial.novel,
                "reuse_cells": [cell for cell, (a, b), novel in zip(trial.wrap, arrows, trial.novel)
                                if novel and forward.get(a) == b],
                "status": status,
            })
    result = {"counts": counts, **counts_from_hits(hits)}
    if keep_rows:
        result["rows"] = rows
    return result


def independent_component_control(trials, expected):
    """Exercise component collapse and full-cell disjointness on supplied hits."""
    groups = connected_hits(trials)
    assert sorted(map(len, groups)) == sorted(expected[0])
    assert len(select_independent(groups)) == expected[1]
    for a, b in combinations(select_independent(groups), 2):
        assert a.pair != b.pair and a.physical.isdisjoint(b.physical)
