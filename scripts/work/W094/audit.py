"""Independent physical, rotation, and equality-pattern checks for W094."""

import json
from collections import Counter
from itertools import combinations

from wraps import BODY_ORDER, MESSAGES


def physical_replay(packet):
    raw = json.loads(MESSAGES.read_text(encoding="utf-8"))["messages"]
    count = 0
    for name in BODY_ORDER:
        key = ("east" if name.startswith("E") else "west") + name[1:]
        item = raw[key]
        rows = item["rows"]
        values = []
        used = set()
        for r in range(0, len(rows), 2):
            for c in range(0, len(rows[r]), 3):
                up = ((r, c), (r, c + 1), (r + 1, c))
                down = ((r + 1, c + 2), (r + 1, c + 1), (r, c + 2))
                for triangle in (up, down):
                    anchor_row, anchor_col = triangle[0]
                    if anchor_col >= len(rows[anchor_row]):
                        continue
                    a, b, d = (rows[y][x] for y, x in triangle)
                    values.append((a * 5 + b) * 5 + d)
                    assert used.isdisjoint(triangle)
                    used.update(triangle)
        assert len(used) == sum(map(len, rows))
        assert values == item["values"] and values[1:] == packet[name]
        count += len(values)
    return count


def equality_disposition(core, wraps, novel):
    pairs = (*core, *wraps)
    for i, (x, y) in enumerate(pairs):
        if any((x == a) != (y == b) for a, b in pairs[:i]):
            return "conflict"
    return "hit" if any(eligible and arrow in core for arrow, eligible in zip(wraps, novel)) \
        else "compatible_without_reuse"


def replay_rows(packet, trials, result=None):
    counts = Counter()
    valid_hits = []
    certs = []
    for trial in trials:
        a, a0, a1 = trial.source
        b, b0, b1 = trial.target
        left_lo = a0 - trial.k if trial.side == "left" else a0
        right_lo = b0 if trial.side == "left" else b0 - trial.k
        count = a1 - a0 + trial.k
        if (min(left_lo, right_lo) < 0 or left_lo + count > len(packet[a])
                or right_lo + count > len(packet[b])):
            counts["out_of_body"] += 1
            certs.append({"id": trial.key, "status": "out_of_body"})
            continue

        left = list(range(left_lo, left_lo + count))
        right = list(range(right_lo, right_lo + count))
        # Determine the legal phase by rotating the coordinates themselves.
        for offset in range(count):
            if right[(left.index(a0) + offset) % count] == b0:
                break
        assert 0 < offset == trial.shift
        coordinated = tuple(zip(left, right[offset:] + right[:offset]))
        aligned = tuple((x, y) for x, y in coordinated if a0 <= x < a1)
        assert aligned == tuple(zip(range(a0, a1), range(b0, b1)))
        wrap = tuple((x, y) for x, y in coordinated if x < a0 or x >= a1)
        assert wrap == trial.wrap
        core = tuple((packet[a][x], packet[b][y]) for x, y in aligned)
        arrows = tuple((packet[a][x], packet[b][y]) for x, y in wrap)
        status = equality_disposition(core, arrows, trial.novel)
        counts[status] += 1
        if status == "hit":
            valid_hits.append(trial)

        if result is not None and "rows" in result:
            certs.append({
                "id": trial.key, "status": status,
                "core_conflicts": [
                    {
                        "wrap": [wrap[i], [x, y]],
                        "witness": [aligned[j], [u, v]],
                    }
                    for i, (x, y) in enumerate(arrows)
                    for j, (u, v) in enumerate(core)
                    if (x == u) != (y == v)
                ],
                "within_wrap_conflicts": [
                    [wrap[i], wrap[j]]
                    for i, j in combinations(range(len(arrows)), 2)
                    if (arrows[i][0] == arrows[j][0]) != (arrows[i][1] == arrows[j][1])
                ],
            })

    connected = replay_components(valid_hits)
    best = replay_independence(connected)
    if result is not None:
        assert counts == result["counts"], (counts, result["counts"])
        assert [trial.key for trial in valid_hits] == result["hits"]
        assert best == result["T"]
        assert {frozenset(trial.key for trial in g) for g in connected} == {
            frozenset(group) for group in result["components"]
        }
        if "rows" in result:
            assert [(r["id"], r["status"]) for r in certs] == [
                (r["id"], r["status"]) for r in result["rows"]
            ]
    return counts, best, certs


def replay_components(hits):
    pending = hits.copy()
    components = []
    while pending:
        group = [pending.pop(0)]
        for member in group:
            for other in pending.copy():
                cross = bool(member.boundary & other.boundary)
                aligned = member.pair == other.pair and bool(member.core & other.core)
                if cross or aligned:
                    group.append(other)
                    pending.remove(other)
        components.append(group)
    return components


def replay_independence(groups):
    memberships = [(index, trial) for index, group in enumerate(groups) for trial in group]
    upper = min(len(groups), len({trial.pair for _, trial in memberships}))
    for count in range(upper, 0, -1):
        for rows in combinations(memberships, count):
            if len({index for index, _ in rows}) < count:
                continue
            if len({trial.pair for _, trial in rows}) < count:
                continue
            if all(a.physical.isdisjoint(b.physical) for (_, a), (_, b) in combinations(rows, 2)):
                return count
    return 0
