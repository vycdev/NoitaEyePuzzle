#!/usr/bin/env python3
"""Exact matching-span bounds for any source text in Marculf's slot geometry."""

import itertools
import json
import random
import sys
import time
from collections import defaultdict
from pathlib import Path

from replay import physical_packet
from scan import CSV, JSON, NAMES, RESULT, load_csv

MODES = ("fixed_start", "shared_start", "independent_start", "independent_start_equal_allowed")
WIDTH1 = tuple(range(3, 9))
WIDTH2 = tuple(range(6, 17))
MIDDLE, MAX_HEAD, MAX_TAIL = 8, 44, 40


def empty(cap):
    return {mode: [None] * (cap + 1) for mode in MODES}


def prefix_grid(left, right):
    table = [[0] * (len(right) + 1) for _ in range(len(left) + 1)]
    for i in range(len(left) - 1, -1, -1):
        for j in range(len(right) - 1, -1, -1):
            if left[i] == right[j]:
                table[i][j] = 1 + table[i + 1][j + 1]
    return table


def improve(scores, mode, head, tail, a, b):
    previous = scores[mode][head]
    if previous is None or tail > previous[0]:
        scores[mode][head] = (tail, a, b)


def closing_options(forward, i, j, left_length, right_length, widths, middle, cap):
    """Keep the best closing run for each difference between the second widths."""
    best = {}
    for r, s in itertools.product(widths, repeat=2):
        x, y = i + middle + r, j + middle + s
        if x > left_length or y > right_length:
            continue
        option = (min(cap, forward[x][y]), r, s)
        if r - s not in best or option > best[r - s]:
            best[r - s] = option
    return sorted(best.values(), reverse=True)[:2]


def fill_shorter_heads(scores):
    # Moving the start right preserves the fields after the first slot.
    # This is legal in each mode with unrestricted starts.
    for mode in MODES[1:]:
        for head in range(len(scores[mode]) - 2, -1, -1):
            longer = scores[mode][head + 1]
            if longer is None:
                continue
            tail, (a, i, u, r), (b, j, v, s) = longer
            improve(scores, mode, head, tail, (a, i + 1, u, r), (b, j + 1, v, s))


def solve(packet, widths1=WIDTH1, widths2=WIDTH2, middle=MIDDLE, head_cap=MAX_HEAD, tail_cap=MAX_TAIL):
    scores = empty(head_cap)
    checks = {"first_title_coordinates": 0, "matching_first_titles": 0}
    for (a, left), (b, right) in itertools.combinations(packet.items(), 2):
        forward = prefix_grid(left, right)
        backward = prefix_grid(left[::-1], right[::-1])
        checks["first_title_coordinates"] += max(0, len(left) - middle + 1) * max(0, len(right) - middle + 1)
        for i in range(len(left) - middle + 1):
            for j in range(len(right) - middle + 1):
                if forward[i][j] < middle:
                    continue
                checks["matching_first_titles"] += 1
                closings = closing_options(forward, i, j, len(left), len(right), widths2, middle, tail_cap)
                if not closings:
                    continue
                for u, v in itertools.product(widths1, repeat=2):
                    end1 = i - u
                    end2 = j - v
                    if min(end1, end2) < 0:
                        continue
                    longest_head = min(head_cap, backward[len(left) - end1][len(right) - end2])
                    start1, start2 = end1 - longest_head, end2 - longest_head
                    tail, r, s = closings[0]
                    improve(scores, MODES[3], longest_head, tail, (a, start1, u, r), (b, start2, v, s))

                    # The width-total rule can exclude just one width difference.
                    # One of the two best distinct differences is sufficient.
                    valid = next((option for option in closings if u + option[1] != v + option[2]), None)
                    if valid is None:
                        continue
                    tail, r, s = valid
                    legs = (a, start1, u, r), (b, start2, v, s)
                    improve(scores, MODES[2], longest_head, tail, *legs)
                    if end1 == end2:
                        improve(scores, MODES[1], longest_head, tail, *legs)
                        for start in (0, 2):
                            head = end1 - start
                            if 0 <= head <= longest_head:
                                improve(scores, MODES[0], head, tail, (a, start, u, r), (b, start, v, s))
    fill_shorter_heads(scores)
    return scores, checks


def agreement(left, right, cap):
    return next((i for i, (x, y) in enumerate(zip(left[:cap], right[:cap])) if x != y),
                min(len(left), len(right), cap))


def independent(packet, widths1, widths2, middle, head_cap, tail_cap):
    """Match exact title tuples, then compare the neighboring strings directly."""
    buckets = defaultdict(list)
    for name, body in packet.items():
        for i in range(len(body) - middle + 1):
            buckets[body[i:i + middle]].append((name, i))
    scores = {mode: [-1] * (head_cap + 1) for mode in MODES}
    differences = {u - v for u, v in itertools.product(widths1, repeat=2)}
    n_equal = 0
    for anchors in buckets.values():
        for (a, i), (b, j) in itertools.combinations(anchors, 2):
            if a == b:
                continue
            n_equal += 1
            left, right = packet[a], packet[b]
            endings = []
            for r, s in itertools.product(widths2, repeat=2):
                tail1, tail2 = i + middle + r, j + middle + s
                if tail1 <= len(left) and tail2 <= len(right):
                    endings.append((agreement(left[tail1:], right[tail2:], tail_cap), r, s))
            overall = max((tail for tail, _, _ in endings), default=-1)
            unequal = {diff: max((tail for tail, r, s in endings if diff + r != s), default=-1)
                       for diff in differences}
            for u, v in itertools.product(widths1, repeat=2):
                if u > i or v > j:
                    continue
                head = agreement(left[:i - u][::-1], right[:j - v][::-1], head_cap)
                tail = unequal[u - v]
                for length in range(head + 1):
                    l1, l2 = i - u - length, j - v - length
                    scores[MODES[3]][length] = max(scores[MODES[3]][length], overall)
                    scores[MODES[2]][length] = max(scores[MODES[2]][length], tail)
                    if l1 == l2:
                        scores[MODES[1]][length] = max(scores[MODES[1]][length], tail)
                        if l1 in (0, 2):
                            scores[MODES[0]][length] = max(scores[MODES[0]][length], tail)
    return scores, n_equal


def maxima(scores):
    return {mode: [record[0] if record is not None else -1 for record in values]
            for mode, values in scores.items()}


def brute_force(packet, widths1, widths2, middle, head_cap, tail_cap):
    left, right = packet.values()
    best = {mode: [-1] * (head_cap + 1) for mode in MODES}
    for h in range(head_cap + 1):
        for k in range(tail_cap + 1):
            matches = []
            for cells in (left, right):
                options = defaultdict(list)
                for u, v in itertools.product(widths1, widths2):
                    for start in range(len(cells) - h - middle - k - u - v + 1):
                        m = start + h + u
                        t = m + middle + v
                        key = (cells[start:start + h], cells[m:m + middle], cells[t:t + k])
                        options[key].append((start, u + v))
                matches.append(options)
            for key in matches[0].keys() & matches[1].keys():
                for (i, u), (j, v) in itertools.product(matches[0][key], matches[1][key]):
                    best["independent_start_equal_allowed"][h] = k
                    if u != v:
                        best["independent_start"][h] = k
                        if i == j:
                            best["shared_start"][h] = k
                            if i in (0, 2):
                                best["fixed_start"][h] = k
    return best


def replay(packet, scores, width1=WIDTH1, width2=WIDTH2, middle=MIDDLE):
    for mode, values in scores.items():
        for h, row in enumerate(values):
            if row is None:
                continue
            k, a, b = row
            fields = []
            for name, start, u, v in (a, b):
                assert start >= 0 and u in width1 and v in width2
                cells = packet[name]
                i = start + h + u
                j = i + middle + v
                assert j + k <= len(cells)
                fields.append((cells[start:start + h], cells[i:i + middle], cells[j:j + k]))
            assert a[0] != b[0] and fields[0] == fields[1]
            if mode != MODES[3]:
                assert sum(a[2:]) != sum(b[2:])
            if mode in MODES[:2]:
                assert a[1] == b[1]
            if mode == MODES[0]:
                assert a[1] in (0, 2)


def tiny_checks():
    params = ((1, 2), (1, 2), 1, 2, 2)
    rows = list(itertools.product(range(2), repeat=6))
    count = 0
    for a, b in itertools.combinations_with_replacement(rows, 2):
        packet = {"a": a, "b": b}
        found, meta = solve(packet, *params)
        direct, n_equal = independent(packet, *params)
        assert meta["matching_first_titles"] == n_equal
        assert maxima(found) == direct == brute_force(packet, *params)
        replay(packet, found, *params[:3])
        count += 1
    return count


def plant(arm, trial):
    rng = random.Random(20261203161000 + 4 * arm + trial)
    glyphs = list(range(125))
    rng.shuffle(glyphs)
    h, m, k = glyphs[:44], glyphs[44:52], glyphs[52:92]
    packet = {}
    for i, name in enumerate(NAMES):
        spare = glyphs[92 + 3 * i:95 + 3 * i]
        positions = {
            0: (2 * (trial % 2), 3 + i % 6, 6 + i),
            1: (4 + 2 * i, 3 + i % 6, 6 + i),
            2: (0, 3 + i % 6, 11 - i % 6),
            3: (0, 3 + i % 6, 6 + i),
        }
        start, u, v = positions[arm]
        tail = k[:-1] + [spare[0]] if arm == 3 else k
        cells = rng.choices(spare, k=start) + h + rng.choices(spare, k=u) + m + rng.choices(spare, k=v) + tail
        packet[name] = tuple(cells + rng.choices(spare, k=155 - len(cells)))
    return packet


def verify_frontier(packet, result, checks):
    independent_maxima, n_equal = independent(packet, WIDTH1, WIDTH2, MIDDLE, MAX_HEAD, MAX_TAIL)
    assert maxima(result) == independent_maxima
    assert checks["matching_first_titles"] == n_equal
    replay(packet, result)


def main():
    before = time.monotonic()
    report = {"tiny_pairs": tiny_checks(), "controls": []}
    expected = ((40, 40, 40, 40), (-1, -1, 40, 40),
                (-1, -1, -1, 40), (39, 39, 39, 39))
    for arm, trial in itertools.product(range(4), repeat=2):
        packet = plant(arm, trial)
        frontier, checks = solve(packet)
        verify_frontier(packet, frontier, checks)
        k_at_44 = [row[MAX_HEAD] for row in maxima(frontier).values()]
        # A smaller tail can start later inside the exact tail, even when the
        # exact (H,K) point cannot satisfy the width rule.
        for actual, required in zip(k_at_44, expected[arm]):
            if required >= 0 or arm == 1:
                assert actual == required
            else:
                assert actual < 40
        report["controls"].append(dict(arm=arm, trial=trial, k_at_44=k_at_44, **checks))
    report["control_seconds"] = time.monotonic() - before
    packet, frame = physical_packet(JSON, CSV)
    assert packet == load_csv()
    result, checks = solve(packet)
    verify_frontier(packet, result, checks)
    report["eye"] = dict(maxima=maxima(result), witnesses=result, **checks)
    report["frame"] = frame
    report["seconds"] = time.monotonic() - before
    receipt = Path(sys.argv[1]) if len(sys.argv) > 1 else RESULT.with_name("geometry.json")
    receipt.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"maxima": report["eye"]["maxima"], "menu": checks, "seconds": report["seconds"]}, indent=2))


if __name__ == "__main__":
    main()
