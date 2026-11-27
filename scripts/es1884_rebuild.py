"""Rebuild constraint candidates using glyphs and no planted letters."""

from collections import defaultdict
import ctypes
from itertools import combinations
import subprocess

from cr1768_geometry import opening_edges, window_edges
from es1884_load import INDEX, LENGTHS, WORK
from fs1883_geometry import Detector, forks, trim

SOFT_BAND = (1, 8)
SHORT = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
WINDOW_FIELDS = ("i", "s", "j", "t", "n")


def record(cls, kind, cells, relation, **details):
    return dict(zip(("class", "kind", "cells", "relation"), (cls, kind, cells, relation)), **details)


def opening_tree(rows, pairs):
    """Group branches by whole glyph prefixes, then by their next glyph."""
    result = []
    for depth in sorted({n for _, _, n in pairs}):
        parents = defaultdict(lambda: defaultdict(list))
        for i, row in enumerate(rows):
            if depth < len(row):
                parents[tuple(row[:depth])][row[depth]].append(i)
        for children in parents.values():
            if len(children) > 1:
                result.append([depth, sorted(children.values())])
    return result


def opening_records(pairs, headers=None):
    edges = opening_edges(pairs)
    records = [record("opening", "equal", edge, "letter_equal") for edge in edges]
    records.extend(record("fork", "different", ((i, n), (j, n)), "letter_different")
                   for i, j, n in pairs if n < min(LENGTHS[i], LENGTHS[j]))
    if headers is not None and len(set(headers)) == len(LENGTHS):
        records.extend(record("header", "equal", edge, "first_move_pull_equal",
                              requires=["encrypted_first_glyph", "shared_hidden_body_prefix"])
                       for edge in edges)
    return records


def soft_records(rows, pairs):
    lo, hi = SOFT_BAND
    return [record("soft", "soft-equal", ((i, p), (j, p)), "letter_equal",
                   band=SOFT_BAND, clock=p - n)
            for i, j, n in pairs for p in range(n + lo, min(n + hi + 1, LENGTHS[i], LENGTHS[j]))
            if rows[i][p] == rows[j][p]]


def windows_by_id(hits):
    return [dict(id=i, **dict(zip(WINDOW_FIELDS, window, strict=True))) for i, window in enumerate(hits)]


def window_records(windows):
    support = defaultdict(list)
    for w in windows:
        hit = tuple(w[k] for k in WINDOW_FIELDS)
        for edge in window_edges(trim([hit])):
            support[edge].append(w["id"])
    return [record("window", "equal", edge, "letter_equal", window_ids=sorted(ids))
            for edge, ids in sorted(support.items())]


def glyph_map(rows, w):
    i, s, j, t, n = (w[k] for k in WINDOW_FIELDS)
    return dict(zip(rows[i][s:s+n], rows[j][t:t+n], strict=True))


def gap_overlaps(rows, windows):
    """Replay same-diagonal overlaps, including one-omission bridges."""
    by_diagonal = defaultdict(list)
    for w in windows:
        by_diagonal[w["i"], w["j"], w["t"] - w["s"]].append(w)
    results = {}
    for group in by_diagonal.values():
        group.sort(key=lambda w: w["s"])
        for i, a in enumerate(group):
            for distance, b in enumerate(group[i+1:i+3], start=1):
                spacing = b["s"] - a["s"] - a["n"]
                if spacing >= 0:
                    continue
                left, right = glyph_map(rows, a), glyph_map(rows, b)
                inverse = [{v: k for k, v in m.items()} for m in (left, right)]

                def conflicts(first, second):
                    return [[g, first[g], second[g]] for g in sorted(first.keys() & second.keys())
                            if first[g] != second[g]]

                fwd = conflicts(left, right)
                rev = conflicts(*inverse)
                results[tuple(sorted((a["id"], b["id"])))] = dict(
                    adjacent=distance == 1, signed_spacing=spacing, overlap=-spacing,
                    shared=len(left.keys() & right.keys()), D=len(fwd),
                    D_after_allowance=max(0, len(fwd) - 3), disagreeing_arrows=fwd,
                    inverse_disagreeing_arrows=rev, raw_copy_conflict=bool(fwd or rev),
                    conflict_after_allowance=len(fwd) > 3)
    return results


def offset_guards(rows, pairs):
    records, spans = [], []
    for i, j, depth in pairs:
        # Skip the mismatching fork. Group all maximal equal output runs.
        runs = []
        begin = depth + 1
        end = min(LENGTHS[i], LENGTHS[j])
        while begin < end:
            stop = begin
            while stop < end and rows[i][stop] == rows[j][stop]:
                stop += 1
            if stop - begin >= 3:
                runs.append([begin, stop])
            begin = stop + 1
        if not runs:
            continue
        spans.append(dict(pair=[SHORT[i], SHORT[j]], first_fork=depth, runs_ge3=runs))
        for s, e in runs:
            records.append(record("guard", "guard", ((i, s), (j, s)), "offset0_literal_identity",
                                  requires=["literal_run"], flanks=[[s, e]],
                                  observed_glyphs=sorted(set(rows[i][s:e]))))
        if (i, j) != (0, 1):
            continue
        previous = [0, depth]
        for k, flank in enumerate(runs[:2]):
            gap = [previous[1], flank[0]]
            if gap[1] - gap[0] == 4:
                before, after = (set(rows[i][s:e]) for s, e in (previous, flank))
                records.append(record(
                    "guard", "guard", ((i, gap[0]), (j, gap[0])), "offset0_gap_fixed_points",
                    requires=["common_reset", "literal_flanks"] if k == 0 else ["literal_flanks"],
                    gap=gap, flanks=[previous, flank],
                    observed_glyphs=sorted(after if k == 0 else before & after)))
            previous = flank
    return records, spans


def array(values):
    return (ctypes.c_int * len(values))(*values)


class Detectors:
    """The archived window scan and copy-chart closure, built in task storage."""

    def __init__(self):
        libraries = []
        for source in ("eg1279_detect", "oc1251_fast"):
            target = WORK / f"{source}.dylib"
            subprocess.run(["clang++", "-std=c++17", "-O3", "-dynamiclib",
                            f"scripts/{source}.cpp", "-o", str(target)], check=True, timeout=60)
            libraries.append(ctypes.CDLL(str(target)))
        from fs1883_geometry import Hit
        self.scan = Detector.__call__.__get__(self)
        self.discover = libraries[0].discover
        self.discover.argtypes = [ctypes.POINTER(ctypes.c_int), ctypes.POINTER(Hit), ctypes.c_int]
        self.discover.restype = ctypes.c_int
        self.survives = libraries[1].oc1251_survives
        ptr = ctypes.POINTER(ctypes.c_int)
        self.survives.argtypes = [ptr, ptr, ctypes.c_int, ptr, ctypes.c_int, ptr, ctypes.c_int]
        self.survives.restype = ctypes.c_int

    def minimal_clauses(self, rows, windows, pairs, *, prune=True):
        """Rebuild inclusion-minimal conflicts through the receipt's arity of four."""
        glyphs = array([g for row in rows for g in row])
        links = opening_edges(pairs)
        background = array([INDEX[c] for edge in links for c in edge])
        selected = {w["id"]: [w[k] for k in WINDOW_FIELDS] for w in windows}
        adjacency = interaction_graph(selected, pairs)
        minimal = set()
        calls = 0
        for arity in (1, 2, 3, 4):
            for ids in combinations(sorted(selected), arity):
                if prune and not connected(ids, adjacency):
                    continue
                if any(c in minimal for n in range(1, arity) for c in combinations(ids, n)):
                    continue
                coordinates = array([v for i in ids for v in selected[i]])
                calls += 1
                if not self.survives(glyphs, coordinates, arity, background, len(links), None, 0):
                    minimal.add(ids)
        return minimal, calls


def interaction_graph(selected, pairs):
    """Windows in separate state components cannot create a joint conflict."""
    depths = {(i, j): n for i, j, n in pairs}
    adjacency = defaultdict(set)
    for left, right in combinations(selected, 2):
        i, s, j, t, n = selected[left]
        a, u, b, v, m = selected[right]
        for x, start in ((i, s), (j, t)):
            for y, other in ((a, u), (b, v)):
                end = min(start + n, other + m)
                if x != y:
                    end = min(end, depths[tuple(sorted((x, y)))])
                if max(start, other) <= end:
                    adjacency[left].add(right)
                    adjacency[right].add(left)
    return adjacency


def connected(ids, adjacency):
    remaining = set(ids[1:])
    reached = [ids[0]]
    while remaining and reached:
        new = adjacency[reached.pop()] & remaining
        remaining -= new
        reached.extend(new)
    return not remaining


def copy_clauses(windows, minimal, overlap):
    by_id = {w["id"]: w for w in windows}
    raw = {ids for ids, outcome in overlap.items() if outcome["raw_copy_conflict"]}
    records = []
    for ids in sorted(minimal | raw, key=lambda c: (len(c), c)):
        first, last = by_id[ids[0]], by_id[ids[-1]]
        # These cells locate the clause. Its operands are entire literal-window
        # flags, whose full coordinates are stored in the window table.
        anchors = ((first["i"], first["s"]), (last["i"], last["s"]))
        if len(ids) == 1:
            anchors = ((first["i"], first["s"]), (first["j"], first["t"]))
        outcome = overlap.get(ids) if ids in raw else None
        records.append(record(
            "guard", "forbidden pair" if len(ids) == 2 else "guard",
            anchors, "not_all_literal_windows", window_ids=list(ids),
            minimal_chart_conflict=ids in minimal, gap_overlap_witness=outcome,
            requires=["fixed_per_letter_actions", "common_body_reset_for_chart_closure"]))
    return records


def rebuild(rows, detectors, *, headers=None, archived_windows=None):
    pairs = forks(rows)
    hits = detectors.scan(rows)
    windows = windows_by_id(hits) if archived_windows is None else archived_windows
    assert sorted(hits) == sorted(tuple(w[k] for k in WINDOW_FIELDS) for w in windows)
    overlaps = gap_overlaps(rows, windows)
    minimal, calls = detectors.minimal_clauses(rows, windows, pairs)
    guards, spans = offset_guards(rows, pairs)
    records = (opening_records(pairs, headers) + window_records(windows)
               + soft_records(rows, pairs) + copy_clauses(windows, minimal, overlaps) + guards)
    return dict(pairs=pairs, tree=opening_tree(rows, pairs), hits=hits, windows=windows,
                minimal=minimal, oracle_calls=calls, overlaps=overlaps, spans=spans, records=records)
