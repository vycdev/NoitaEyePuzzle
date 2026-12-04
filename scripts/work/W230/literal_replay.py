"""Verify the wider literal scan using slice groups and a reverse recurrence."""

import json
from collections import Counter, defaultdict
from itertools import combinations
from random import Random
from time import perf_counter

from replay import independent_atlas, physical_bodies, redraw
from screen import ORDER, OUTPUT, qualification_case, write_receipt

OPENING = 24
SUPPORT = (1, 3, 8, 9)


def partition(bodies, start, width):
    row_classes = defaultdict(set)
    for i, body in enumerate(bodies):
        row_classes[body[start:start + width]].add(i)
    return row_classes


def group_counts(left, right):
    total = moved = 0
    for row in left.keys() & right.keys():
        src, dest = left[row], right[row]
        ways = min(len(src), len(dest))
        total += ways
        # A complete rectangular bipartite graph minus a partial diagonal
        # saturates its smaller side except for the one-edge identity graph.
        if not (len(src) == len(dest) == 1 and src == dest):
            moved += ways
    return total, moved


def lookup_envelope(bodies, offsets):
    last = min(map(len, bodies))
    counts = {arm: defaultdict(Counter) for arm in ("all", "atlas", "absent")}
    fields = [f"{kind}_{k}" for kind in ("rows", "moved") for k in SUPPORT] + ["strict_exact"]
    for width in range(1, last - OPENING):
        windows = {s: partition(bodies, s, width) for s in range(OPENING, last - width + 1)}
        found = False
        for s, t in combinations(windows, 2):
            full, moved = group_counts(windows[s], windows[t])
            if not full:
                continue
            found = True
            arm = "atlas" if t - s in offsets else "absent"
            for counts_for_mode in (counts[arm], counts["all"]):
                for k in SUPPORT:
                    if full >= k:
                        counts_for_mode[f"rows_{k}"][str(width)] += 1
                    if moved >= k:
                        counts_for_mode[f"moved_{k}"][str(width)] += 1
                if full == 9 and moved >= 3 and len(windows[s]) >= 7:
                    counts_for_mode["strict_exact"][str(width)] += 1
        if not found:
            break
    return {arm: {field: dict(receipt[field]) for field in fields} for arm, receipt in counts.items()}


def jitter_recurrence(bodies):
    counts = {scope: (0, set()) for scope in ("within_track", "cross_track_shifted", "cross_track_same_start")}
    cells = 0
    for i, left in enumerate(bodies):
        for j in range(i, len(bodies)):
            right = bodies[j]
            following = [0] * (len(right) + 1)
            for s in range(len(left) - 1, OPENING - 1, -1):
                current = [0] * (len(right) + 1)
                low = s + 1 if i == j else OPENING
                for t in range(len(right) - 1, low - 1, -1):
                    cells += 1
                    if left[s] != right[t]:
                        continue
                    span = 1 + following[t + 1]
                    current[t] = span
                    scope = ("within_track" if i == j else
                             "cross_track_shifted" if s != t else "cross_track_same_start")
                    width, hits = counts[scope]
                    x = (s, t, i, j) if s <= t else (t, s, j, i)
                    if span > width:
                        counts[scope] = (span, {x})
                    elif span == width:
                        hits.add(x)
                following = current
    return counts, cells


def three_moved(bodies, width):
    if width == 0:
        return True
    nodes = defaultdict(list)
    bound = min(map(len, bodies)) - width + 1
    for i, body in enumerate(bodies):
        for s in range(OPENING, bound):
            nodes[body[s:s + width]].append((s, i))
    edges = defaultdict(list)
    for track_set in nodes.values():
        for (s, i), (t, j) in combinations(sorted(track_set), 2):
            if s != t and i != j:
                edges[s, t].append((i, j))
    for candidates in edges.values():
        for triple in combinations(candidates, 3):
            if len({i for i, _ in triple}) == len({j for _, j in triple}) == 3:
                return True
    return False


def rotation_replay(bodies, case):
    rng = Random(f"W230|rotation|{case}")
    shifts, packet = [], []
    for body in bodies:
        post = body[OPENING:]
        full = post + post
        options = {}
        for r in range(len(post)):
            checked = body[:OPENING] + full[r:r + len(post)]
            if all(a != b for a, b in zip(checked, checked[1:])):
                options[r] = checked
        shift = rng.choice(list(options))
        shifts.append(shift)
        packet.append(options[shift])
    return tuple(packet), shifts


def main():
    began = perf_counter()
    receipt = json.loads((OUTPUT / "literal.json").read_text())
    bodies = physical_bodies()
    offsets = {abs(t - s) for _, _, s, _, _, t, _ in independent_atlas()}
    assert receipt["profiles"] == lookup_envelope(bodies, offsets)
    for case in range(24):
        target, (packet, *_) = qualification_case(case)
        s, t = target["starts"]
        counts = group_counts(partition(packet, s, 25), partition(packet, t, 25))
        assert counts == (9, sum(i != j for i, j in enumerate(target["mapping"])))
        assert three_moved(packet, 25)
    jitter, cells = jitter_recurrence(bodies)
    for scope, (width, witnesses) in jitter.items():
        observed = receipt["jitter"][scope]
        assert observed["width"] == width
        seen = set()
        for witness in observed["witnesses"]:
            s, t = witness["starts"]
            i, j = map(ORDER.index, witness["tracks"])
            seen.add((s, t, i, j))
            assert tuple(witness["ranks"]) == bodies[i][s:s + width] == bodies[j][t:t + width]
            assert s + width == len(bodies[i]) or t + width == len(bodies[j]) or bodies[i][s + width] != bodies[j][t + width]
        assert seen == witnesses
    outcomes = {}
    for arm, regenerate in (("histogram", redraw), ("rotation", rotation_replay)):
        scores = []
        for case, (width, choices) in enumerate(receipt["draws"][arm]):
            packet, repeat = regenerate(bodies, case)
            assert choices == repeat
            assert three_moved(packet, width) and not three_moved(packet, width + 1)
            scores.append(width)
        observed = receipt["observed_moved_3"]
        count = 1 + sum(score >= observed for score in scores)
        assert receipt["tails"][arm]["numerator"] == count
        assert receipt["tails"][arm]["denominator"] == 1 + len(scores)
        outcomes[arm] = len(scores)
    write_receipt("literal_replay.json", {
        "common_envelope_reconstructed": True, "jitter_finite_pairs_checked": cells,
        "jitter_witnesses_reconstructed": sum(len(values[1]) for values in jitter.values()),
        "exact_plants_replayed": 24, "null_draws_replayed": outcomes,
        "elapsed_seconds": perf_counter() - began,
    })


if __name__ == "__main__":
    main()
