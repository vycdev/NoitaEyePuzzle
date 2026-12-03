"""Independent diagonals, coordinate controls and synthetic packet checks."""
from __future__ import annotations

from collections import Counter
from itertools import combinations
import argparse
import hashlib
import json
import random
import sys

import slots


# Reuse the repository's maximal-window two-way map scanner. It reads no data
# when imported. This differs from the primary exact partition-string index.
sys.path.insert(0, str(slots.ROOT / "scripts"))
from lag4_isomorph_precision import fast_scan


def repeat_labels(window):
    return sum(count >= 2 for count in Counter(window).values())


def lcp(left, right):
    for pos, (x, y) in enumerate(zip(left, right)):
        if x != y:
            return pos
    return min(len(left), len(right))


def replay_openings(bodies):
    uncounted = set(range(len(bodies)))
    groups = []
    while uncounted:
        i = min(uncounted)
        group = tuple(j for j in sorted(uncounted) if lcp(bodies[i], bodies[j]) >= 19)
        uncounted.difference_update(group)
        if len(group) >= 3:
            groups.append(group)
    return groups


def diag_pairs(bodies):
    # A qualified interval sits inside some maximal compatible interval at its
    # offset. Extension up to length 34 preserves repeats and nonliteral status.
    offset_base = slots.TAIL_START
    tails = {i: body[offset_base:] for i, body in enumerate(bodies)}
    out = {}
    for i, s, end, j, t, _, _, _ in fast_scan(tails, 2, False):
        if s == t or end - s < slots.MIN_WINDOW:
            continue
        kinds = out.get((i, j), set())
        if len(kinds) == 2:
            continue
        offset = t - s
        for left in range(s, end - slots.MIN_WINDOW + 1):
            right = left + offset
            span = min(end - left, slots.MAX_WINDOW)
            word = tails[i][left:left + span]
            if repeat_labels(word) < 2:
                continue
            kinds.add("any")
            if word != tails[j][right:right + span]:
                kinds.add("nonliteral")
                break
        if kinds:
            out[i, j] = kinds
    return out


def equal_kernel(left, right):
    seen_left = {}
    seen_right = {}
    if len(left) != len(right):
        return False
    for x, y in zip(left, right):
        if x not in seen_left and y not in seen_right:
            seen_left[x] = y
            seen_right[y] = x
        elif seen_left.get(x) != y or seen_right.get(y) != x:
            return False
    return True


def verify_witnesses(bodies, pairs):
    count = 0
    for i, j, hits in pairs:
        assert i < j
        assert "any" in hits and set(hits) <= {"any", "nonliteral"}
        for label, (s, t, n) in hits.items():
            assert s != t and min(s, t) >= slots.TAIL_START
            assert slots.MIN_WINDOW <= n <= slots.MAX_WINDOW
            x, y = bodies[i][s:s + n], bodies[j][t:t + n]
            assert len(x) == n == len(y)
            assert repeat_labels(x) >= 2 and repeat_labels(y) >= 2
            assert equal_kernel(x, y)
            if label == "nonliteral":
                assert x != y
            count += 1
    return count


def sentinel(n, starts, mode="distinct"):
    words = []
    for alias, start in enumerate(starts):
        row = bytearray(range(83))
        core = bytearray(range(17, 17 + n))
        core[-1] = core[0]
        if mode == "distinct":
            core[-2] = core[1]
        else:
            core[-2] = core[0]
        # Shift the monotonically increasing carrier out of the core's label
        # set before insertion so no incidental repeat can complete the test.
        body = bytearray(range(83))
        body[start:start + n] = core
        remaining = iter(sorted(set(row) - set(core)))
        for j in range(len(body)):
            if not start <= j < start + n:
                body[j] = next(remaining)
        words.append(bytes((v + 13 * alias) % 83 for v in body))
    return words


def sentinels():
    cases = {
        "min_length": (sentinel(25, (28, 37)), {(0, 1): {"any", "nonliteral"}}),
        "max_length": (sentinel(34, (28, 39)), {(0, 1): {"any", "nonliteral"}}),
        "same_clock": (sentinel(34, (28, 28)), {}),
        "one_early_start": (sentinel(34, (27, 38)), {}),
        "only_one_repeating_label": (sentinel(34, (28, 39), "one"), {}),
        "three_pairs": (sentinel(30, (28, 35, 44)), {
            (0, 1): {"any", "nonliteral"},
            (0, 2): {"any", "nonliteral"},
            (1, 2): {"any", "nonliteral"},
        }),
    }
    # Two distinct repeats needing 35 cells cannot both fit in 34. In the
    # longer word keep the second repeat at the same final cell span so first
    # and last cells are both required.
    cases["too_long"] = (sentinel(35, (28, 39)), {})
    positive = cases["min_length"][0]
    remap = list(range(83))
    random.Random(840003).shuffle(remap)
    cases["independent_relabel"] = ([positive[0], bytes(remap[x] for x in positive[1])],
                                   cases["min_length"][1])
    for name, (words, expected) in cases.items():
        primary = slots.scan(words)
        assert {k: set(v) for k, v in primary.items()} == expected, name
        assert diag_pairs(words) == expected, name
        verify_witnesses(words, [(i, j, hits) for (i, j), hits in primary.items()])
    assert slots.scan(positive)[0, 1]["any"] == (28, 37, 25)
    opening_words = [bytes([v]) * 19 + bytes([i]) for i, v in enumerate([0, 0, 0, 1, 1, 1, 2, 3, 4])]
    assert slots.opening_groups(opening_words) == replay_openings(opening_words) == [(0, 1, 2), (3, 4, 5)]
    # Independently enumerate the positional menu via flattened offsets.
    menu = 0
    for n in range(25, 35):
        for a, b in combinations(slots.LENGTHS, 2):
            menu += sum(
                max(0, min(a - n, b - n - offset) - max(28, 28 - offset) + 1)
                for offset in range(28 - (a - n), b - n - 28 + 1)
                if offset
            )
    assert menu == slots.eligible_menu()
    return sorted(cases)


def verify_placements(record, bodies):
    tail_bank = record["tail_bank"]
    if tail_bank is None:
        assert record["trace"] is None
        return 0
    assert len(tail_bank) == record.get("tail_bank_size", 16)
    for block in tail_bank:
        assert 8 <= len(block) <= 16
        assert all(x != y for x, y in zip(block, block[1:]))
    seen_opening = {}
    placements = 0
    for body, (indices, trace) in zip(bodies, record["trace"]):
        assert len(indices) == len(slots.WIDTHS)
        start = 0
        for slot, (index, width) in enumerate(zip(indices, slots.WIDTHS)):
            assert 0 <= index < 4
            word = body[start:start + width]
            assert all(x != y for x, y in zip(word, word[1:]))
            assert seen_opening.setdefault((slot, index), word) == word
            start += width
        for pos, index in trace:
            assert pos == start and pos < len(body)
            block = bytes(tail_bank[index])
            assert block[0] != body[pos - 1]
            stop = min(len(body), pos + len(block))
            assert body[pos:stop] == block[:stop - pos]
            start = stop
            placements += 1
        assert start == len(body)
    return placements


def verify_packet(record, row):
    bodies = [bytes(body) for body in record["bodies"]]
    assert tuple(map(len, bodies)) == slots.LENGTHS
    assert {record["head"]}.union(*map(set, bodies)) == set(range(83))
    assert replay_openings(bodies) == [tuple(group) for group in row["groups"]]
    pairs = {(i, j): set(hits) for i, j, hits in row["pair_witnesses"]}
    assert diag_pairs(bodies) == pairs
    assert row["opening"] == (len(row["groups"]) >= 2)
    assert row["late"] == (len(pairs) >= 3)
    assert row["joint"] == (row["opening"] and row["late"])
    assert row["nonliteral_late"] == (sum("nonliteral" in hit for hit in pairs.values()) >= 3)
    doubles = sum(
        (body[0] == record["head"]) + sum(x == y for x, y in zip(body, body[1:]))
        for body in bodies
    )
    assert row["adjacent_doubles"] == doubles
    if "lcp_depths" in row:
        assert sorted({lcp(x, y) for x, y in combinations(bodies, 2)}) == row["lcp_depths"]
    if "depth_groups" in record:
        assigned = record["depth_groups"]
        assert sorted(tuple(group) for _, group in assigned) == replay_openings(bodies)
        for depth, group in assigned:
            assert all(lcp(bodies[a], bodies[b]) == depth for a, b in combinations(group, 2))
    return verify_witnesses(bodies, row["pair_witnesses"]), verify_placements(record, bodies)


def audit(name):
    receipt = json.loads((slots.RESULTS / f"{name}.json").read_text())
    artifact = slots.ROOT / receipt["packets"]["path"]
    assert hashlib.sha256(artifact.read_bytes()).hexdigest() == receipt["packets"]["sha256"]
    packets = slots.load_packets(name)
    witnesses = placements = total = matched = 0
    for arm, rows in receipt["scores"].items():
        assert len(packets[arm]) == len(rows)
        for packet, row in zip(packets[arm], rows):
            assert packet["proposal"] == row["proposal"]
            checked_witnesses, checked_placements = verify_packet(packet, row)
            witnesses += checked_witnesses
            placements += checked_placements
            total += 1
        assert sum(row["joint"] for row in rows) == receipt["summary"][arm]["joint"]
    if "prefix_matched" in packets:
        parents = {record["proposal"]: record for record in packets["correlated"]}
        for control in packets["prefix_matched"]:
            parent = parents[control["proposal"]]
            assert control["head"] == parent["head"]
            assert all(x[:26] == y[:26] for x, y in zip(control["bodies"], parent["bodies"]))
            assert len({tuple(indices[:3]) for indices, _ in parent["trace"]}) <= 3
            matched += 1
    if "histogram_matched" in packets:
        parents = {record["proposal"]: record for record in slots.load_packets("banks")["16"]}
        for control in packets["histogram_matched"]:
            parent = parents[control["proposal"]]
            assert parent["head"] == control["head"]
            for pre, post in zip(parent["bodies"], control["bodies"]):
                assert pre[:26] == post[:26] and sorted(pre) == sorted(post)
                assert all(x != y for x, y in zip(post[25:], post[26:]))
            matched += 1
    return {"packets": total, "witnesses": witnesses,
            "pair_classifications": total * 36, "physical_tail_placements": placements,
            "exact_prefix_matches": matched}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("name", nargs="?", default="controls")
    args = parser.parse_args()
    checks = {"sentinels": sentinels(), "late_menu_per_packet": slots.eligible_menu()}
    if args.name != "controls":
        checks.update(audit(args.name))
        slots.save_json(slots.RESULTS / f"{args.name}_replay.json", checks)
    print(json.dumps(checks, indent=2))


if __name__ == "__main__":
    main()
