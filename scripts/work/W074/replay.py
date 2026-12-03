#!/usr/bin/env python3
"""Reconstruct W074 from derived JSON using minimum deletions in the conflict graph."""

import argparse
import hashlib
import json
import random
import time
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import permutations, product
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W074"
ATLAS_NOTE = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
MESSAGES = ROOT / "data/derived/messages.json"
BODY_ORDER = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")


def graph(left, right):
    """Make an ordered edge list using class membership on each side."""
    left_classes = {}
    right_classes = {}
    for cell, label in enumerate(left):
        left_classes.setdefault(label, set()).add(cell)
    for cell, label in enumerate(right):
        right_classes.setdefault(label, set()).add(cell)
    edges = []
    for cell, (x, y) in enumerate(zip(left, right)):
        discordant = left_classes[x] ^ right_classes[y]
        edges.extend((cell, other) for other in sorted(discordant) if other > cell)
    repeats = [sum(len(group) > 1 for group in classes.values())
               for classes in (left_classes, right_classes)]
    return tuple(edges), repeats


def minimum_cover(edges):
    """Delete a pivot, or keep it and delete all its neighbors."""
    @lru_cache(maxsize=None)
    def cover(remaining):
        if not remaining:
            return 0
        degrees = Counter(cell for edge in remaining for cell in edge)
        pivot = max(degrees, key=degrees.get)
        neighbors = {second if first == pivot else first
                     for first, second in remaining if pivot in (first, second)}
        delete = tuple(edge for edge in remaining if pivot not in edge)
        keep = tuple(edge for edge in delete if neighbors.isdisjoint(edge))
        return min(1 + cover(delete), len(neighbors) + cover(keep))

    answer = cover(edges)
    cover.cache_clear()
    return answer


def disjoint_edges(edges):
    accepted = []
    occupied = set()
    for edge in edges:
        if occupied.isdisjoint(edge):
            accepted.append(edge)
            occupied.update(edge)
    return accepted


def literal_cost(left, right, source_alphabet, target_alphabet):
    best = len(left)
    for permuted in permutations(target_alphabet):
        rule = dict(zip(source_alphabet, permuted))
        best = min(best, sum(rule[x] != y for x, y in zip(left, right)))
    return best


def write_json(name, data):
    (OUT / name).write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")


def digest(value):
    serialized = json.dumps(value, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


def validate_controls():
    # Import the primary matcher only for the pre-Eye cross-checks.
    from screen import optimal_deletions

    started = time.perf_counter()
    cases = [
        ("exact", (0, 1, 0, 2, 1, 2), (9, 8, 9, 7, 8, 7), (0, 1, 2), (7, 8, 9), 0),
        ("one_replacement", (0, 1, 0, 2, 1, 2, 0), (9, 8, 9, 7, 8, 7, 6),
         (0, 1, 2, 3), (6, 7, 8, 9), 1),
        ("unrelated", (0, 1, 0, 1, 0, 1), (6, 7, 8, 6, 7, 8), (0, 1, 2), (6, 7, 8), 4),
        ("greedy_gap", (0, 1, 0, 2, 0), (5, 6, 7, 8, 9),
         (0, 1, 2, 3, 4), (5, 6, 7, 8, 9), 2),
    ]
    fixtures = []
    for name, left, right, source_names, target_names, expected in cases:
        edges, repeats = graph(left, right)
        witness = disjoint_edges(edges)
        brute = literal_cost(left, right, source_names, target_names)
        assert brute == expected == minimum_cover(edges) == len(optimal_deletions(left, right)[0])
        assert len(witness) <= expected
        fixtures.append({"case": name, "left": left, "right": right, "cost": brute,
                         "conflicts": edges, "greedy_witness": witness, "repeat_counts": repeats})
    alphabet = (0, 1, 2)
    totals = Counter()
    distribution = Counter()
    for width in range(6):
        words = [word for word in product(alphabet, repeat=width)
                 if all(word[pos] != word[pos - 1] for pos in range(1, width))]
        for left, right in product(words, repeat=2):
            brute = literal_cost(left, right, alphabet, alphabet)
            edges, _ = graph(left, right)
            assert brute == minimum_cover(edges) == len(optimal_deletions(left, right)[0])
            assert len(disjoint_edges(edges)) <= brute
            totals[width] += 1
            distribution[brute] += 1

    report = {"fixture_checks": fixtures, "tiny_ordered_pairs": sum(totals.values()),
              "tiny_pairs_by_width": totals, "tiny_costs": distribution,
              "wall_seconds": round(time.perf_counter() - started, 6)}
    write_json("controls.json", report)
    print(json.dumps({"fixtures": len(fixtures), "tiny_pairs": report["tiny_ordered_pairs"],
                      "wall_seconds": report["wall_seconds"]}))


def read_atlas_columns():
    entries = []
    for line in ATLAS_NOTE.read_text().splitlines():
        if not line.startswith("| P"):
            continue
        fields = line.strip("|").split("|")
        # The context-termination table repeats IDs but has no paired intervals.
        if " / " not in fields[1]:
            continue
        endpoints = []
        for interval in fields[1].split(" / "):
            body, bounds = interval.split()
            first, last = map(int, bounds[1:-1].split(","))
            endpoints.append((body, first, last))
        entries.append((fields[0].strip(), *endpoints))
    assert len(entries) == 18
    return entries


def read_json_sequences():
    entries = json.loads(MESSAGES.read_text())["messages"]
    framed = {}
    for body, item in zip(BODY_ORDER, sorted(entries.values(), key=lambda row: row["engine_id"])):
        side = "east" if body.startswith("E") else "west"
        assert (item["side"], item["ordinal"]) == (side, int(body[1]))
        framed[body] = item["values"]
        assert framed[body] == [cell["value"] for cell in item["trigrams"]]
    return framed


def legal_offsets(seq):
    # When a nonzero rotation makes the old end/start edge internal, it must be
    # non-double, and the shifted first cell must differ from the fixed prefix.
    first = 24
    if seq[first] == seq[-1]:
        return [0]
    return [0] + [offset for offset, label in enumerate(seq[first + 1:], 1)
                  if label != seq[first - 1]]


def score_window(left, right):
    edges, repeats = graph(left, right)
    if min(repeats) < 2:
        return "low_repeats", None, None, repeats
    cost = minimum_cover(edges)
    return ("eligible" if cost > 0 else "exact"), cost, len(disjoint_edges(edges)), repeats


def verify_eye_certificate(row, left, right):
    edges, _ = graph(left, right)
    assert row["witness"] == [list(edge) for edge in disjoint_edges(edges)]
    bad = set(row["deletions"])
    assert len(bad) == row["cost"]
    assert all(not bad.isdisjoint(edge) for edge in edges)
    map_pairs = {tuple(pair) for pair in row["retained_map"]}
    assert len(map_pairs) == len({x for x, _ in map_pairs}) == len({y for _, y in map_pairs})
    assert map_pairs == {(x, y) for i, (x, y) in enumerate(zip(left, right)) if i not in bad}
    assert all((x, y) not in map_pairs for i, (x, y) in enumerate(zip(left, right)) if i in bad)


def replay_menu(bodies, entries, report, eye_rows=None):
    statuses = Counter()
    distribution = Counter()
    bounds = Counter()
    body_pairs = set()
    records = []
    for id_, source, target in entries:
        left_name, left_lo, left_hi = source
        right_name, right_lo, right_hi = target
        left = bodies[left_name][left_lo:left_hi]
        assert len(left) == left_hi - left_lo
        for shift in (-2, -1, 1, 2):
            lo, hi = right_lo + shift, right_hi + shift
            if 0 <= lo < hi <= len(bodies[right_name]):
                right = bodies[right_name][lo:hi]
                assert len(right) == len(left)
                status, cost, bound, repeats = score_window(left, right)
            else:
                status, cost, bound, repeats = "out_of_body", None, None, None
            if eye_rows is not None:
                row = eye_rows[id_, shift]
                assert row["source"] == list(source) and row["target"] == [right_name, lo, hi]
                assert [row["status"], row["cost"], row["greedy_bound"], row["repeating_labels"]] == [
                    status, cost, bound, repeats]
                if cost is not None:
                    verify_eye_certificate(row, left, right)
            records.append([id_, shift, status, cost, bound, repeats])
            statuses[status] += 1
            if status == "eligible":
                distribution[str(cost)] += 1
                bounds[str(bound)] += 1
                if cost == 1:
                    body_pairs.add((left_name, right_name))

    assert report["rows_sha256"] == digest(records)
    assert report["dispositions"] == statuses
    assert report["costs"] == distribution and report["greedy_bounds"] == bounds
    assert report["hit_pairs"] == [list(pair) for pair in sorted(body_pairs)]
    assert report["hits"] == distribution["1"]
    return Fraction(distribution["1"], statuses["eligible"] or 1)


def replay_primary():
    started = time.perf_counter()
    entries = read_atlas_columns()
    framed = read_json_sequences()
    bodies = {body: seq[1:] for body, seq in framed.items()}
    for _, (left, lo, hi), (right, start, end) in entries:
        a, b = bodies[left][lo:hi], bodies[right][start:end]
        assert len(a) == len(b) == hi - lo == end - start
        assert not graph(a, b)[0]
    report = json.loads((OUT / "primary.json").read_text())
    assert report["framed_sequences_sha256"] == digest(framed)
    assert report["atlas_cores_exact"] == len(entries) and report["body_order"] == list(BODY_ORDER)
    legal = {body: legal_offsets(seq) for body, seq in bodies.items()}
    assert report["admissible_offsets"] == {body: len(shift) for body, shift in legal.items()}
    rows = {(row["id"], row["delta"]): row for row in report["eye"]["rows"]}
    eye = replay_menu(bodies, entries, report["eye"], rows)
    exceed = 0
    assert len(report["nulls"]) == 399 and report["seed"] == 74012026
    rng = random.Random(74012026)
    rotation_checks = 0
    for packet in report["nulls"]:
        offsets = [legal[body][rng.randrange(len(legal[body]))] for body in BODY_ORDER]
        assert packet["offsets"] == offsets
        rotated = {}
        for body, offset in zip(BODY_ORDER, offsets):
            seq = bodies[body]
            shifted = seq[:24] + [seq[24 + ((i + offset) % (len(seq) - 24))]
                                  for i in range(len(seq) - 24)]
            assert shifted[:24] == seq[:24] and Counter(shifted) == Counter(seq)
            assert all(shifted[i - 1] != shifted[i] for i in range(1, len(shifted)))
            rotated[body] = shifted
            rotation_checks += 1
        exceed += replay_menu(rotated, entries, packet) >= eye
    p = Fraction(exceed + 1, 400)
    assert exceed == report["null_exceedances"] and str(p) == report["inclusive_p"]
    verdict = "NOTHING"
    if report["eye"]["hits"] > 0:
        verdict = "SIGNAL" if p <= Fraction(1, 20) and len(report["eye"]["hit_pairs"]) >= 2 else "UNCLEAR"
    assert verdict == report["verdict"]
    checks = {
        "atlas_cores": len(entries),
        "eye_rows": len(rows),
        "null_rows": 399 * len(rows),
        "verified_rotations": rotation_checks,
        "derived_json_sha256": hashlib.sha256(MESSAGES.read_bytes()).hexdigest(),
        "fraction": str(eye),
        "inclusive_p": str(p),
        "verdict": verdict,
        "wall_seconds": round(time.perf_counter() - started, 6),
    }
    write_json("replay.json", checks)
    print(json.dumps(checks))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("controls", "primary"))
    args = parser.parse_args()
    if args.mode == "controls":
        validate_controls()
    else:
        replay_primary()
