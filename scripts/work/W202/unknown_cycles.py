"""Necessary period certificates for a fixed but unobserved rotation order."""

from collections import Counter, defaultdict
from itertools import permutations
import json
from math import gcd
from random import Random
from time import perf_counter

import replay
from screen import HEAD, LETTERS, MOD, PANELS, RESULTS, TAILS, read_eyes


STARTS = range(25)
GAPS = range(25)
PROFILES = ((83,), (41, 42), (13, 19, 23, 28), (1, 2, 3, 7, 11, 13, 17, 29))


def align(body, start, gap=0, tail=""):
    head_end = start + len(HEAD)
    issue_start = head_end + gap
    assert issue_start + len(tail) <= len(body)
    head = tuple((start + j, body[start + j], letter) for j, letter in enumerate(HEAD))
    issue = tuple((issue_start + j, body[issue_start + j], letter) for j, letter in enumerate(tail))
    return head + issue


def period_components(rows, degree):
    """Each vertex is either a raw symbol or one panel's chart symbol."""
    graph = defaultdict(list)
    for row_id, row in enumerate(rows):
        for time, glyph, letter in row:
            raw, named = (0, glyph), (1, row_id, letter)
            graph[raw].append((named, time))
            graph[named].append((raw, -time))

    visited = set()
    components = []
    for root in sorted(graph):
        if root in visited:
            continue
        offsets = {root: 0}
        pending = [root]
        loop_gcd = 0
        while pending:
            u = pending.pop()
            for v, delta in graph[u]:
                required = offsets[u] + delta
                if v in offsets:
                    loop_gcd = gcd(loop_gcd, required - offsets[v])
                else:
                    offsets[v] = required
                    pending.append(v)
        visited.update(offsets)
        raw = {vertex[1]: x for vertex, x in offsets.items() if vertex[0] == 0}
        names = defaultdict(dict)
        for vertex, shift in offsets.items():
            if vertex[0] == 1:
                names[vertex[1]][vertex[2]] = shift
        domains = [raw.values(), *(symbols.values() for symbols in names.values())]
        periods = tuple(
            n for n in range(1, degree + 1)
            if loop_gcd % n == 0 and all(len({x % n for x in group}) == len(group) for group in domains)
        )
        components.append({"glyphs": tuple(sorted(raw)), "lengths": periods, "loop_gcd": loop_gcd,
                           "glyph_offsets": sorted(raw.items()),
                           "chart_offsets": sorted((p, sorted(values.items())) for p, values in names.items())})
    return components


def merge_replay(rows, degree):
    """Independently eliminate the chart vertices and merge shifted glyph sets."""
    glyphs = {glyph for row in rows for _, glyph, _ in row}
    components = {glyph: {glyph} for glyph in glyphs}
    parent = {glyph: glyph for glyph in glyphs}
    offset = dict.fromkeys(glyphs, 0)
    conflicting_equations = []
    for row in rows:
        first = {}
        for time, glyph, letter in row:
            t0, g0 = first.setdefault(letter, (time, glyph))
            a, b = parent[g0], parent[glyph]
            delta = offset[g0] + t0 - time - offset[glyph]
            if a == b:
                if delta:
                    conflicting_equations.append((glyph, delta))
                continue
            for label in components.pop(b):
                parent[label] = a
                offset[label] += delta
                components[a].add(label)

    discrepancies = defaultdict(list)
    for glyph, delta in conflicting_equations:
        discrepancies[parent[glyph]].append(delta)
    scored = defaultdict(lambda: defaultdict(list))
    for p, row in enumerate(rows):
        for time, glyph, letter in row:
            scored[parent[glyph]][p].append((letter, offset[glyph] + time))

    output = {}
    for root, labels in components.items():
        lengths = []
        for n in range(1, degree + 1):
            if any(delta % n for delta in discrepancies[root]):
                continue
            if len({offset[g] % n for g in labels}) != len(labels):
                continue
            if not all(replay.pairwise_consistent(
                tuple(letter for letter, _ in panel),
                tuple(shift % n for _, shift in panel),
            ) for panel in scored[root].values()):
                continue
            lengths.append(n)
        output[tuple(sorted(labels))] = tuple(lengths)
    return output


def check(rows, degree=MOD):
    components = period_components(rows, degree)
    assert {row["glyphs"]: row["lengths"] for row in components} == merge_replay(rows, degree)
    return components


def passes(components, degree=MOD):
    return (all(degree in item["lengths"] for item in components),
            all(item["lengths"] for item in components))


def supplied_forward(profile, rng):
    shuffled = rng.sample(range(sum(profile)), sum(profile))
    forward = [None] * len(shuffled)
    begin = 0
    for width in profile:
        cycle = shuffled[begin : begin + width]
        for left, right in zip(cycle, cycle[1:] + cycle[:1]):
            forward[left] = right
        begin += width
    return tuple(forward)


def advance(glyph, steps, forward):
    for _ in range(steps):
        glyph = forward[glyph]
    return glyph


def encode_panel(forward, positions, text, rng):
    inverse = tuple(forward.index(glyph) for glyph in range(len(forward)))
    chart = dict(zip(dict.fromkeys(text), rng.sample(range(len(forward)), len(set(text)))))
    return tuple((t, advance(chart[letter], t, inverse), letter) for t, letter in zip(positions, text))


def supplied_controls():
    cases = []
    for k in range(32):
        seed = 20261203602 + k
        rng = Random(seed)
        profile = PROFILES[k % len(PROFILES)]
        forward = supplied_forward(profile, rng)
        start, gap, issue = 7 * k % 25, 11 * k % 25, k % 2
        tail = TAILS[issue]
        end = start + len(HEAD)
        positions = (*range(start, end), *range(end + gap, end + gap + len(tail)))
        points = encode_panel(forward, positions, HEAD + tail, rng)
        body = rng.choices(range(MOD), k=max(136, positions[-1] + 1))
        for time, glyph, _ in points:
            body[time] = glyph
        rows = (align(body, start, gap, tail),)
        assert rows[0] == points
        single, arbitrary = passes(check(rows))
        assert arbitrary and (profile != (MOD,) or single)
        recovered_slots = tuple(advance(glyph, time, forward) for time, glyph, _ in points)
        assert replay.pairwise_consistent(HEAD + tail, recovered_slots)
        cases.append({"seed": seed, "profile": profile, "setting": (start, gap, issue),
                      "single": single, "arbitrary": arbitrary})
    return cases


def exact_toy(points, degree):
    single = arbitrary = False
    text = tuple(letter for _, _, letter in points)
    for forward in permutations(range(degree)):
        slots = tuple(advance(glyph, time, forward) for time, glyph, _ in points)
        if not replay.pairwise_consistent(text, slots):
            continue
        arbitrary = True
        if len({advance(0, t, forward) for t in range(degree)}) == degree:
            single = True
            break
    return single, arbitrary


def toy_controls():
    counts = Counter()
    for k in range(128):
        degree = 2 + k // 2 % 4
        rng = Random(20261203702 + k)
        length = rng.randrange(3, 9)
        positions = sorted(rng.sample(range(17), k=length))
        text = rng.choices(LETTERS[:min(3, degree)], k=length)
        if k % 2 == 0:
            points = encode_panel(supplied_forward((degree,), rng), positions, text, rng)
        else:
            points = tuple(zip(positions, rng.choices(range(degree), k=length), text))
        actual = exact_toy(points, degree)
        filtered = passes(check((points,), degree), degree)
        assert all(not truth or possible for truth, possible in zip(actual, filtered))
        counts[f"{actual} -> {filtered}"] += 1
    witnesses = (
        tuple(zip(range(3), (0, 0, 1), "AAA")),
        tuple(zip(range(4), (0, 1, 0, 1), "AABC")),
    )
    for points in witnesses:
        assert exact_toy(points, 5) == passes(check((points,), 5), 5) == (False, False)
    return dict(counts)


def main():
    clock = perf_counter()
    synthetic = supplied_controls()
    toy = toy_controls()
    eyes, _ = read_eyes()
    head_status, span_status = [Counter(), Counter()], [Counter(), Counter()]
    representative = {}
    by_setting = defaultdict(lambda: [[], []])
    incomplete = [0, 0]
    for panel, body in zip(PANELS, eyes):
        for start in STARTS:
            head = (align(body, start),)
            head_components = check(head)
            head_fits = passes(head_components)
            for arm, fits in enumerate(head_fits):
                head_status[arm]["compatible" if fits else "rejected"] += 1
                if not fits:
                    blocker = next(c for c in head_components
                                   if (MOD not in c["lengths"] if arm == 0 else not c["lengths"]))
                    representative.setdefault(f"issuer_{arm}", {"panel": panel, "start": start, "blocker": blocker})
            for gap in GAPS:
                for issue, tail in enumerate(TAILS):
                    if start + len(HEAD) + gap + len(tail) > len(body):
                        incomplete[issue] += 1
                        continue
                    span = check((align(body, start, gap, tail),)) if head_fits[1] else head_components
                    for arm, (head_ok, span_ok) in enumerate(zip(head_fits, passes(span))):
                        if not head_ok:
                            span_status[arm]["issuer"] += 1
                        elif not span_ok:
                            span_status[arm]["issue"] += 1
                            blocker = next(c for c in span
                                           if (MOD not in c["lengths"] if arm == 0 else not c["lengths"]))
                            representative.setdefault(f"issue_{arm}", {
                                "panel": panel, "start": start, "gap": gap, "issue": issue, "blocker": blocker,
                            })
                        else:
                            span_status[arm]["compatible"] += 1
                            by_setting[start, gap, issue][arm].append(panel)
    result = {"synthetic": synthetic, "toy": toy, "head_status": head_status, "span_status": span_status,
              "incomplete_by_issue": incomplete, "survivors": [[key, value] for key, value in by_setting.items()],
              "representative_certificates": representative, "seconds": perf_counter() - clock}
    (RESULTS / "unknown_cycles.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in ("toy", "head_status", "span_status", "incomplete_by_issue", "seconds")}))
    print("compatible settings:", len(by_setting))


if __name__ == "__main__":
    main()
