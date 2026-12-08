#!/usr/bin/env python3
"""Replay a window alignment and its removal ledger.

A window fixes two body rows and one interval in each.  An aligned pair is the
absolute coordinate (body_a, position_a, body_b, position_b); the labels at
those positions are read from the body rows.  A removal ledger drops listed
occurrences from named windows, one entry at a time, and states which unique
pairs that entry must thereby lose.

Every body file, window list and removal list is a command-line argument.  The
program embeds no puzzle constants, no paths and no body names.

Base modes
----------
given   the window list already is the pre-removal geometry.
extend  the window list is the post-removal geometry; each window's base span
        is widened to the smallest contiguous interval that still contains
        every occurrence the ledger attributes to that window.  The widening
        must be equal on both sides; a body-id mismatch is refused.

In both modes the ledger is applied entry by entry, in the recorded order and
grouping.  Each listed occurrence must be present in the named window when its
entry is reached, and every entry's declared lost-unique-pair set must equal the
set of pairs that actually stop being unique.  Any mismatch stops the run with a
named error that quotes the entry.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys


class ReplayError(Exception):
    pass


def fail(message: str) -> None:
    print("REPLAY ERROR: " + message, file=sys.stderr)
    raise SystemExit(2)


def load_json(path: str, key: str | None):
    with open(path, "r", encoding="utf-8") as handle:
        obj = json.load(handle)
    if key:
        for part in key.split("."):
            if isinstance(obj, dict) and part in obj:
                obj = obj[part]
            elif isinstance(obj, list) and part.isdigit() and int(part) < len(obj):
                obj = obj[int(part)]
            else:
                raise ReplayError(f"key {key!r} does not resolve at {part!r} in {path}")
    return obj


def as_int(value, where: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ReplayError(f"{where} must be an integer, got {value!r}")
    return value


def parse_pair(value, where: str) -> tuple[int, int, int, int]:
    if not isinstance(value, (list, tuple)) or len(value) != 4:
        raise ReplayError(f"{where} must be a list of four integers, got {value!r}")
    return tuple(as_int(x, where) for x in value)


class Body:
    __slots__ = ("bid", "name", "labels")

    def __init__(self, bid: int, name: str, labels: list[str]):
        self.bid = bid
        self.name = name
        self.labels = labels


def load_bodies_tsv(path: str) -> dict[int, Body]:
    bodies: dict[int, Body] = {}
    with open(path, "r", encoding="utf-8") as handle:
        for lineno, line in enumerate(handle, 1):
            line = line.rstrip("\n")
            if not line.strip():
                continue
            parts = line.split("\t")
            if len(parts) != 2:
                raise ReplayError(f"{path}:{lineno}: expected name<TAB>labels")
            name = parts[0].strip()
            labels = parts[1].split()
            if not labels:
                raise ReplayError(f"{path}:{lineno}: empty body {name!r}")
            bid = len(bodies)
            if bid in bodies:
                raise ReplayError(f"{path}:{lineno}: duplicate body id {bid}")
            bodies[bid] = Body(bid, name, labels)
    if not bodies:
        raise ReplayError(f"{path}: no bodies")
    return bodies


def load_bodies_csv(args) -> dict[int, Body]:
    start_text, _, stop_text = args.csv_value_cols.partition(":")
    try:
        start = int(start_text)
        stop = int(stop_text) if stop_text.strip() else None
    except ValueError as exc:
        raise ReplayError(f"--csv-value-cols must look like START:STOP ({exc})") from exc
    bodies: dict[int, Body] = {}
    with open(args.bodies, "r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.reader(handle))
    for offset, row in enumerate(rows[args.csv_skip_rows:], args.csv_skip_rows + 1):
        if not row or all(not cell.strip() for cell in row):
            continue
        try:
            bid = int(row[args.csv_id_col])
        except (IndexError, ValueError) as exc:
            raise ReplayError(f"{args.bodies}:{offset}: bad id column ({exc})") from exc
        try:
            name = row[args.csv_name_col].strip() or f"body{bid}"
        except IndexError as exc:
            raise ReplayError(f"{args.bodies}:{offset}: bad name column ({exc})") from exc
        values = [cell.strip() for cell in row[start:stop]]
        while values and not values[-1]:
            values.pop()
        if any(not value for value in values):
            raise ReplayError(f"{args.bodies}:{offset}: interior empty value cell")
        if not values:
            raise ReplayError(f"{args.bodies}:{offset}: body {name!r} has no values")
        if bid in bodies:
            raise ReplayError(f"{args.bodies}:{offset}: duplicate body id {bid}")
        bodies[bid] = Body(bid, name, values)
    if not bodies:
        raise ReplayError(f"{args.bodies}: no bodies")
    return bodies


def load_bodies(args) -> dict[int, Body]:
    if args.bodies_format == "tsv":
        return load_bodies_tsv(args.bodies)
    return load_bodies_csv(args)


def parse_windows(obj) -> list[dict]:
    if not isinstance(obj, list):
        raise ReplayError("window list must be a JSON list")
    windows: list[dict] = []
    seen: set[int] = set()
    for index, item in enumerate(obj, 1):
        if isinstance(item, dict):
            wid = as_int(item.get("window", index), f"window {index} id")
            try:
                bodies = item["bodies"]
                starts = item["starts"]
                width = item["width"]
            except KeyError as exc:
                raise ReplayError(f"window {index}: missing key {exc}") from exc
            if not isinstance(bodies, (list, tuple)) or len(bodies) != 2:
                raise ReplayError(f"window {index}: bodies must have two entries")
            if not isinstance(starts, (list, tuple)) or len(starts) != 2:
                raise ReplayError(f"window {index}: starts must have two entries")
            a, b = (as_int(x, f"window {index} body") for x in bodies)
            sa, sb = (as_int(x, f"window {index} start") for x in starts)
            w = as_int(width, f"window {index} width")
        elif isinstance(item, (list, tuple)) and len(item) == 5:
            wid = index
            a, sa, b, sb, w = (as_int(x, f"window {index} field") for x in item)
        else:
            raise ReplayError(f"window {index}: unrecognised entry {item!r}")
        if w <= 0:
            raise ReplayError(f"window {wid}: width must be positive, got {w}")
        if sa < 0 or sb < 0:
            raise ReplayError(f"window {wid}: starts must be non-negative")
        if wid in seen:
            raise ReplayError(f"window id {wid} appears twice")
        seen.add(wid)
        windows.append({"id": wid, "a": a, "b": b, "sa": sa, "sb": sb, "width": w})
    return windows


def parse_removals(obj) -> list[dict]:
    if not isinstance(obj, list):
        raise ReplayError("removal list must be a JSON list")
    removals = []
    for index, item in enumerate(obj, 1):
        if not isinstance(item, dict):
            raise ReplayError(f"removal entry {index}: expected an object")
        kind = str(item.get("kind", ""))
        groups = []
        occurrences = item.get("removed_occurrences", [])
        if not isinstance(occurrences, list):
            raise ReplayError(f"entry {index}: removed_occurrences must be a list")
        for group_index, group in enumerate(occurrences, 1):
            if not isinstance(group, dict):
                raise ReplayError(f"entry {index}: occurrence group {group_index} must be an object")
            wid = as_int(group.get("window"), f"entry {index} group {group_index} window")
            pairs = [parse_pair(p, f"entry {index} group {group_index} pair") for p in group.get("pairs", [])]
            groups.append((wid, pairs))
        lost = [parse_pair(p, f"entry {index} lost pair") for p in item.get("lost_unique_pairs", [])]
        removals.append({"index": index, "kind": kind, "groups": groups, "lost": lost, "raw": item})
    return removals


def entry_brief(entry: dict) -> str:
    return f"entry {entry['index']} kind={entry['kind']!r}"


def entry_json(entry: dict) -> str:
    return json.dumps(entry["raw"], separators=(",", ":"), sort_keys=True)[:240]


def window_span(window: dict) -> list[int]:
    return [
        window["a"], window["sa"], window["b"], window["sb"],
        window["sa"] + window["width"], window["sb"] + window["width"],
    ]


def span_coords(span: list[int]) -> set[tuple[int, int, int, int]]:
    a, sa, b, sb, end_a, end_b = span
    width = end_a - sa
    if width != end_b - sb:
        raise ReplayError("window span widens unequally on its two sides")
    return {(a, sa + d, b, sb + d) for d in range(width)}


def build_occurrences(windows: list[dict], removals: list[dict], mode: str):
    spans = {window["id"]: window_span(window) for window in windows}
    if mode == "extend":
        for entry in removals:
            for wid, pairs in entry["groups"]:
                if wid not in spans:
                    fail(f"{entry_brief(entry)} names window {wid}, which is not in the window list; "
                         f"entry_json={entry_json(entry)}")
                span = spans[wid]
                for pair in pairs:
                    if pair[0] != span[0] or pair[2] != span[2]:
                        fail(f"{entry_brief(entry)} lists pair {list(pair)} under window {wid} "
                             f"whose bodies are {span[0]} and {span[2]}; "
                             f"entry_json={entry_json(entry)}")
                    span[1] = min(span[1], pair[1])
                    span[3] = min(span[3], pair[3])
                    span[4] = max(span[4], pair[1] + 1)
                    span[5] = max(span[5], pair[3] + 1)
        for wid, span in spans.items():
            if span[4] - span[1] != span[5] - span[3]:
                fail(f"window {wid}: ledger occurrences widen the two bodies unequally "
                     f"(spans {span[4] - span[1]} and {span[5] - span[3]})")
    occurrences = {}
    for wid, span in spans.items():
        occurrences[wid] = span_coords(span)
    return occurrences


def check_bounds(occurrences: dict[int, set], bodies: dict[int, Body], removals: list[dict]) -> None:
    where = {}
    for entry in removals:
        for wid, pairs in entry["groups"]:
            for pair in pairs:
                where[pair] = entry
    for wid, coords in occurrences.items():
        for pair in coords:
            for bid, pos in ((pair[0], pair[1]), (pair[2], pair[3])):
                if bid not in bodies:
                    fail(f"window {wid}: coordinate {list(pair)} names body {bid}, which is not loaded")
                if not 0 <= pos < len(bodies[bid].labels):
                    entry = where.get(pair)
                    tail = f"; {entry_brief(entry)} entry_json={entry_json(entry)}" if entry else ""
                    fail(f"window {wid}: coordinate {list(pair)} is outside body {bid} "
                         f"(length {len(bodies[bid].labels)}){tail}")


def apply_removals(occurrences: dict[int, set], removals: list[dict]) -> set:
    for entry in removals:
        before = set().union(*occurrences.values()) if occurrences else set()
        for wid, pairs in entry["groups"]:
            if wid not in occurrences:
                fail(f"{entry_brief(entry)} names window {wid}, which is not in the window list; "
                     f"entry_json={entry_json(entry)}")
            for pair in pairs:
                if pair not in occurrences[wid]:
                    fail(f"{entry_brief(entry)} window={wid} pair={list(pair)} is not present in that "
                         f"window; entry_json={entry_json(entry)}")
                occurrences[wid].discard(pair)
        after = set().union(*occurrences.values()) if occurrences else set()
        lost = before - after
        declared = set(entry["lost"])
        if lost != declared:
            missing = sorted(declared - lost)
            extra = sorted(lost - declared)
            fail(f"{entry_brief(entry)} declared lost_unique_pairs do not match the pairs actually "
                 f"lost (declared-but-still-unique={missing}, lost-but-undeclared={extra}); "
                 f"entry_json={entry_json(entry)}")
    return set().union(*occurrences.values()) if occurrences else set()


def write_pairs(path: str | None, surviving: set, bodies: dict[int, Body]) -> None:
    header = ["body_a", "name_a", "pos_a", "body_b", "name_b", "pos_b", "label_a", "label_b"]
    lines = ["\t".join(header)]
    for a, pa, b, pb in sorted(surviving):
        lines.append("\t".join([
            str(a), bodies[a].name, str(pa), str(b), bodies[b].name, str(pb),
            bodies[a].labels[pa], bodies[b].labels[pb],
        ]))
    text = "\n".join(lines) + "\n"
    if path:
        with open(path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
    else:
        sys.stdout.write(text)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Replay window alignments and a removal ledger.")
    parser.add_argument("--bodies", required=True)
    parser.add_argument("--bodies-format", required=True, choices=["tsv", "csv"])
    parser.add_argument("--csv-id-col", type=int, default=0)
    parser.add_argument("--csv-name-col", type=int, default=1)
    parser.add_argument("--csv-value-cols", default=":")
    parser.add_argument("--csv-skip-rows", type=int, default=1)
    parser.add_argument("--windows", required=True)
    parser.add_argument("--windows-key")
    parser.add_argument("--removals", required=True)
    parser.add_argument("--removals-key")
    parser.add_argument("--base-mode", required=True, choices=["given", "extend"])
    parser.add_argument("--out")
    args = parser.parse_args(argv)

    try:
        bodies = load_bodies(args)
        windows = parse_windows(load_json(args.windows, args.windows_key))
        removals = parse_removals(load_json(args.removals, args.removals_key))
        occurrences = build_occurrences(windows, removals, args.base_mode)
        check_bounds(occurrences, bodies, removals)
        surviving = apply_removals(occurrences, removals)
    except ReplayError as exc:
        fail(str(exc))

    write_pairs(args.out, surviving, bodies)
    print(f"mode\t{args.base_mode}")
    print(f"windows\t{len(windows)}")
    print(f"removal_entries\t{len(removals)}")
    for entry in removals:
        print(f"entry\t{entry['index']}\t{entry['kind']}\tlost\t{len(entry['lost'])}")
    print(f"surviving_pairs\t{len(surviving)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
