"""Check fixed atlas intervals without assigning letters or recovering keys."""

import json
import random
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import product
from time import perf_counter

import trial

ATLAS = trial.ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
RECEIPT = trial.ROOT / "results/work/W198/copies.json"
PATTERN = re.compile(r"^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\) \|")
SHORT_NAMES = {panel[0].upper() + panel[-1]: panel for panel in trial.PANELS}
SEED = 2026120319801


@dataclass(frozen=True)
class Cell:
    site: tuple
    index: int
    glyph: int
    indicator: int
    payload_index: int


def atlas_windows():
    windows = {}
    for line in ATLAS.read_text(encoding="utf-8").splitlines():
        match = PATTERN.match(line)
        if match:
            key, a, lo, hi, b, start, stop = match.groups()
            assert key not in windows
            windows[key] = (SHORT_NAMES[a], int(lo), int(hi), SHORT_NAMES[b], int(start), int(stop))
    assert tuple(windows) == tuple(f"P{i:02}" for i in range(1, 19))
    return windows


def cells_by_body(panels, mode):
    result = {}
    for name, raw in panels.items():
        cells = []
        payload_pos = 0
        for pair, row in enumerate(trial.body_rows(raw)):
            if mode == "body":
                indicator_pos = 0 if pair == 0 else None
                indicator = raw[0][1]
                site = (name, 0)
            else:
                indicator_pos = 0 if mode == "row" else 1
                indicator = row[indicator_pos]
                site = (name, pair)
            for col, glyph in enumerate(row):
                if col == indicator_pos:
                    cells.append(None)
                else:
                    cells.append(Cell(site, len(cells), glyph, indicator, payload_pos))
                    payload_pos += 1
        result[name] = cells
    return result


def aligned_pairs(a, b, alignment):
    if alignment == "physical":
        assert len(a) == len(b)
        return [(u, v) for u, v in zip(a, b) if u is not None and v is not None], None
    source, target = [cell for cell in a if cell is not None], [cell for cell in b if cell is not None]
    if len(source) != len(target):
        return [], (len(source), len(target))
    return list(zip(source, target)), None


def discrepancy(u, v, sign):
    return (v.glyph - u.glyph - sign * (v.indicator - u.indicator)) % 83


def orientation(u, v):
    return (u, v) if u.site <= v.site else (v, u)


def observations(pairs):
    return [(u.site, v.site, (v.glyph - u.glyph) % 83, (u, v)) for u, v in pairs]


def known_path(forest, start, target):
    pending = [(start, [])]
    seen = {start}
    while pending:
        current, path = pending.pop()
        if current == target:
            return path
        for dest, value, evidence, direction in forest[current]:
            if dest not in seen:
                pending.append((dest, path + [(value, evidence, direction)]))
                seen.add(dest)
    return None


def rotation_bound(edges, modulus):
    groups = defaultdict(Counter)
    evidence = {}
    self_edges = []
    for start, target, delta, witness in edges:
        if start == target:
            if delta:
                self_edges.append(witness)
            continue
        if start > target:
            start, target, delta = target, start, -delta % modulus
            direction = -1
        else:
            direction = 1
        groups[start, target][delta] += 1
        evidence.setdefault((start, target, delta), (witness, direction))

    bound = len(self_edges)
    first_conflict = {"kind": "self", "evidence": self_edges[0]} if self_edges else None
    forest = defaultdict(list)
    cycle = None
    for (start, target), counts in groups.items():
        ranked = counts.most_common()
        delta, top = ranked[0]
        bound += sum(counts.values()) - top
        if len(ranked) > 1:
            other, runner_up = ranked[1]
            if first_conflict is None:
                first_conflict = {"kind": "parallel", "evidence": [evidence[start, target, val] for val in (delta, other)]}
            if top == runner_up:
                continue  # Either maximizer could attain the groupwise bound.
        witness, direction = evidence[start, target, delta]
        path = known_path(forest, start, target)
        if path is None:
            forest[start].append((target, delta, witness, direction))
            forest[target].append((start, -delta % modulus, witness, -direction))
        elif cycle is None and (sum(entry[0] for entry in path) - delta) % modulus:
            cycle = {"kind": "cycle", "evidence": [(item, orient) for _, item, orient in path] + [(witness, -direction)]}

    return bound, first_conflict, cycle


def verify_witness(witness, edges, modulus):
    lookup = {record: (u, v, delta) for u, v, delta, record in edges}
    if witness["kind"] == "self":
        u, v, delta = lookup[witness["evidence"]]
        assert u == v and delta
        return
    oriented = []
    for record, direction in witness["evidence"]:
        u, v, delta = lookup[record]
        oriented.append((u, v, delta) if direction == 1 else (v, u, -delta % modulus))
    if witness["kind"] == "parallel":
        assert oriented[0][:2] == oriented[1][:2] and oriented[0][2] != oriented[1][2]
    else:
        assert all(v == u for (_, v, _), (u, _, _) in zip(oriented, oriented[1:] + oriented[:1]))
        assert sum(delta for _, _, delta in oriented) % modulus


def exhaustive_checks(rng):
    checked = Counter()
    for case in range(192):
        size = (3, 5, 7)[case % 3]
        sites = 3 + rng.randrange(3)
        source = [rng.randrange(size) for _ in range(sites)]
        edges = []
        arm = case % 4
        n = 2 if arm == 1 else 3
        coordinates = [(i, (i + 1) % n) for i in range(n)]
        for _ in range(rng.randrange(2, 8)):
            coordinates.append((rng.randrange(sites), rng.randrange(sites)))
        for index, (u, v) in enumerate(coordinates):
            delta = (source[v] - source[u] + (index == 0 and arm in (1, 2))) % size
            edges.append((u, v, delta, index))
        group, parallel, cycle = rotation_bound(edges, size)
        exact = min(sum((values[v] - values[u] - delta) % size != 0 for u, v, delta, _ in edges)
                    for tail in product(range(size), repeat=sites - 1) for values in ((0,) + tail,))
        lower = group + int(cycle is not None)
        assert (lower == 0) == (exact == 0) and lower <= exact
        assert (exact == 0) == (arm in (0, 3))
        for witness in (parallel, cycle):
            if witness is not None:
                verify_witness(witness, edges, size)
        checked[f"arm_{arm}"] += 1
        checked["cycles"] += cycle is not None
        checked["strict_bounds"] += lower < exact
    return dict(checked)


def ragged_checks(rng):
    checked = Counter()
    for case in range(24):
        mode = trial.MODES[case % 3]
        sign = trial.SIGNS[case % 2]
        keyword = trial.KEYWORDS[(case // 3) % 2]
        chart = trial.replay.disk(keyword)
        source = ["".join(rng.choices(trial.ALPHABET, k=rng.randrange(5, 20))) for _ in range(4)]
        panels = {}
        for name in ("s", "t"):
            active = rng.randrange(83)
            rows = []
            for j, text in enumerate(source):
                if mode != "body":
                    active = rng.randrange(83)
                marker = {"body": None if j else 0, "row": 0, "late": 1}[mode]
                rows.append(trial.replay.forward_row(text, chart, sign, active, marker))
            rows[0] = (rng.randrange(83),) + rows[0]
            panels[name] = tuple(rows)

        # A nonindicator in the second row has a known partner in both alignments.
        edited = list(panels["t"])
        edited[1] = edited[1][:-1] + ((edited[1][-1] + 1) % 83,)
        for fault in (False, True):
            packet = dict(panels, t=tuple(edited)) if fault else panels
            by_body = cells_by_body(packet, mode)
            for alignment in ("physical", "payload"):
                pairs, drift = aligned_pairs(by_body["s"], by_body["t"], alignment)
                assert drift is None and len(pairs) == sum(map(len, source))
                assert sum(bool(discrepancy(u, v, sign)) for u, v in pairs) == fault
                edges = observations(pairs)
                group, parallel, cycle = rotation_bound(edges, 83)
                assert group + int(cycle is not None) <= fault
                for witness in (parallel, cycle):
                    if witness is not None:
                        verify_witness(witness, edges, 83)
                checked[f"{mode}_{alignment}"] += 1
    return dict(checked)


def display_cell(cell):
    return {"panel": cell.site[0], "segment": cell.site[1], "body_index": cell.index,
            "glyph": cell.glyph, "indicator": cell.indicator}


def display_witness(witness):
    if witness is None:
        return None
    if witness["kind"] == "self":
        return {"kind": "self", "evidence": [display_cell(cell) for cell in witness["evidence"]]}
    return {"kind": witness["kind"], "evidence": [{"direction": direction, "cells": [display_cell(cell) for cell in pair]}
                                                for pair, direction in witness["evidence"]]}


def relaxed(rows):
    edges = observations(rows)
    lower, contradiction, cycle = rotation_bound(edges, 83)
    assert bool(lower) == (contradiction is not None)
    for witness in (contradiction, cycle):
        if witness is not None:
            verify_witness(witness, edges, 83)
    return {"comparisons": len(rows), "group_lower_bound": lower, "lower_bound": lower + int(cycle is not None),
            "first_local_conflict": display_witness(contradiction), "modal_cycle": display_witness(cycle)}


def fixed(rows, mode, candidates):
    summary = {}
    for sign in trial.SIGNS:
        conflicts = [bool(discrepancy(u, v, sign)) for u, v in rows]
        for keyword in trial.KEYWORDS:
            texts = candidates[f"{keyword}/{sign:+d}/{mode}"]["panels"]
            read_conflicts = [texts[u.site[0]]["text"][u.payload_index] != texts[v.site[0]]["text"][v.payload_index]
                              for u, v in rows]
            assert conflicts == read_conflicts
        mismatch = next((pair for pair, different in zip(rows, conflicts) if different), None)
        summary[str(sign)] = {"mismatches": sum(conflicts),
                              "first": [display_cell(cell) for cell in mismatch] if mismatch else None}
    return summary


def main():
    started = perf_counter()
    rng = random.Random(SEED)
    qualification = {"tiny": exhaustive_checks(rng), "ragged": ragged_checks(rng)}
    windows = atlas_windows()
    panels = trial.load_csv(trial.CSV.read_bytes())
    candidates = json.loads(trial.OUTPUT.read_text(encoding="utf-8"))["eye"]
    output = {}
    for mode in trial.MODES:
        mapped = cells_by_body(panels, mode)
        output[mode] = {}
        for alignment in ("physical", "payload"):
            window_results, pooled = {}, {}
            for key, (a, lo, hi, b, start, stop) in windows.items():
                pairs, drift = aligned_pairs(mapped[a][lo:hi], mapped[b][start:stop], alignment)
                if drift:
                    window_results[key] = {"payload_lengths": drift}
                else:
                    for u, v in pairs:
                        pooled.setdefault(orientation(u, v), None)
                    window_results[key] = {"relaxed": relaxed(pairs), "fixed": fixed(pairs, mode, candidates)}
            unique = list(pooled)
            output[mode][alignment] = {"windows": window_results, "pool": relaxed(unique),
                                       "pool_fixed": fixed(unique, mode, candidates)}
    receipt = {"seed": SEED, "controls": qualification, "results": output, "seconds": perf_counter() - started}
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"controls": qualification, "seconds": receipt["seconds"]}))


if __name__ == "__main__":
    main()
