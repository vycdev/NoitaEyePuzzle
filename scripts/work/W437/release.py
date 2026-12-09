"""Released W437 atlas starts, word resets and stationary homophones."""

from __future__ import annotations

import random
from collections import Counter, defaultdict
from time import perf_counter

from scripts.work.W399.screen import digest, read_atlas, write_json
from scripts.work.W416.release import euler_twin
from scripts.work.W437.replay import independent_verse, load_json
from scripts.work.W437.screen import MODES, PACKETS, RANKS, ROOT, canonical_digest
from scripts.work.W437.screen import census, declarations, fill_bodies, read_carrier, repeat_cells, summarize, tokenize


OUT = ROOT / "results/work/W437/RELEASE.json"
WIRE = ROOT / "generated/work_W437/RELEASE_PACKETS.json"
CONTROL_SEED = 43720261210
EULER_SEED = 437225323


def inverse_chart(source, ranks):
    chart = {}
    for token, rank in zip(source, ranks):
        if chart.setdefault(rank, token) != token:
            return None
    return chart


def prefix_both(source, ranks):
    forward, inverse = {}, {}
    prefix_f, prefix_i = len(source), len(source)
    for i, (token, rank) in enumerate(zip(source, ranks)):
        if forward.setdefault(token, rank) != rank:
            prefix_f = min(prefix_f, i)
        if inverse.setdefault(rank, token) != token:
            prefix_i = min(prefix_i, i)
    return prefix_f, prefix_i


def line_census(lines, words, bodies):
    rows = {}
    for mode in MODES:
        for line_id, (line, word_lengths) in enumerate(zip(tokenize(lines, mode), words)):
            key = f"{mode}:{line_id}"
            widths = [len(word) for word in word_lengths]
            results = []
            for panel, body in bodies.items():
                for start in range(len(body) - len(line) + 1):
                    observed = body[start:start + len(line)]
                    forward, inverse = prefix_both(line, observed)
                    reset = 0
                    for width in widths:
                        stop = reset + width
                        inside = min(prefix_both(line[reset:stop], observed[reset:stop]))
                        reset += inside
                        if inside != width:
                            break
                    results.append((panel, start, min(forward, inverse), forward, inverse, reset))
            labels = ("bijective", "forward_only", "inverse_only", "word_reset")
            rows[key] = {"windows": len(results), "trace_sha256": canonical_digest(results),
                         "laws": {law: {"matches": sum(row[i] == len(line) for row in results),
                                         "longest_prefix": max(row[i] for row in results)}
                                  for i, law in enumerate(labels, 2)}}
    return rows


def geometry_census(atlas, bodies, seams, widths):
    q, a, h = widths
    counts = Counter()
    windows = Counter()
    for legs in atlas.values():
        for i in (0, 1):
            (panel, left, right), (other, begin, end) = legs[i], legs[1 - i]
            for question in range(left, right):
                later = next((seam for seam in seams[panel] if seam > question), None)
                for answer in (question + q, later):
                    for heldout in range(begin, end):
                        if answer is None:
                            counts["no_row_start"] += 1
                        elif (question + q > len(bodies[panel]) or answer + a > len(bodies[panel])
                              or heldout + h > len(bodies[other])):
                            counts["body_limit"] += 1
                        elif question + q > answer:
                            counts["span_overlap"] += 1
                        else:
                            counts["eligible"] += 1
                            windows[panel, question, answer, other, heldout] += 1
    return counts, windows


def group_windows(windows):
    by_teacher = defaultdict(list)
    for (panel, q, a, other, h), aliases in sorted(windows.items()):
        by_teacher[panel, q, a, other].append((h, aliases))
    return by_teacher


def joint_census(source, bodies, grouped):
    rows = {"bijective": [], "homophone": []}
    actual = {"teacher_bijective": 0, "teacher_homophone": 0}
    for mode, (q, a, h) in source.items():
        teachers = q + a
        opportunities = sum(token in teachers for token in h)
        opportunity_types = len(set(h) & set(teachers))
        cache = {}
        for (panel, question, answer, other), targets in grouped.items():
            teacher_rank = bodies[panel][question:question + len(q)] + bodies[panel][answer:answer + len(a)]
            teacher = inverse_chart(teachers, teacher_rank)
            if teacher is None:
                continue
            teacher_bijective = len(teacher) == len(set(teacher.values()))
            actual["teacher_homophone"] += len(targets)
            if teacher_bijective:
                actual["teacher_bijective"] += len(targets)
            for heldout, aliases in targets:
                key = (other, heldout)
                if key not in cache:
                    cache[key] = inverse_chart(h, bodies[other][heldout:heldout + len(h)])
                local = cache[key]
                if local is None or any(rank in teacher and teacher[rank] != token for rank, token in local.items()):
                    continue
                held_ranks = bodies[other][heldout:heldout + len(h)]
                exposed = tuple(i for i, rank in enumerate(held_ranks) if rank in teacher)
                types = len({h[i] for i in exposed})
                key = (mode, panel, question, answer, other, heldout)
                rows["homophone"].append((key, aliases, len(exposed), types))
                if teacher_bijective:
                    combined = teacher | local
                    if len(combined) == len(set(combined.values())):
                        rows["bijective"].append((key, aliases, opportunities, opportunity_types))
    return rows, actual


def joint_summary(rows, actual):
    result = {"teachers": actual}
    for law, compatible in rows.items():
        called = [key for key, _, positions, types in compatible if positions >= 5 and types >= 3]
        result[law] = {"full": len(compatible), "full_with_aliases": sum(count for _, count, _, _ in compatible),
                       "qualifying": len(called), "score": max((n for _, _, n, m in compatible if m >= 3), default=0),
                       "fingerprint": canonical_digest(sorted(compatible))}
    return result


def full_body_pairs(anchored, source, bodies, primary_packets):
    rng = random.Random(CONTROL_SEED)
    geometry = {place.key: place.spans for place in anchored if not place.error}
    sizes = {panel: len(body) for panel, body in bodies.items()}
    for packet in primary_packets:
        kind = tuple(packet["key"])
        spans = geometry[kind]
        lines = source[kind[2]]
        tokens = sorted(set(sum(lines, ())))
        ranks = rng.sample(RANKS, 2 * len(tokens))
        pairs = {token: ranks[2 * i:2 * i + 2] for i, token in enumerate(tokens)}
        visits = Counter()
        pinned = {(panel, 0): 66 for panel in bodies}
        teacher_ranks = set()
        for line_id, ((panel, start, stop), line) in enumerate(zip(spans, lines)):
            for i, token in zip(range(start, stop), line):
                rank = pairs[token][visits[token] % 2]
                visits[token] += 1
                pinned[panel, i] = rank
                if line_id < 2:
                    teacher_ranks.add(rank)
        planted = fill_bodies(sizes, pinned, rng)
        panel, start, stop = spans[2]
        creator = planted[panel][start:stop]
        recognized = sorted({token for token, rank in zip(lines[2], creator) if rank in teacher_ranks})
        for i, left in enumerate(recognized):
            for right in recognized[i + 1:]:
                transposition = dict(zip(pairs[left] + pairs[right], pairs[right] + pairs[left]))
                changed = [transposition.get(rank, rank) for rank in creator]
                if ((start and changed[0] == planted[panel][start - 1])
                        or (stop < sizes[panel] and changed[-1] == planted[panel][stop])):
                    continue
                twin = {name: tape.copy() for name, tape in planted.items()}
                twin[panel][start:stop] = changed
                assert not repeat_cells(planted) and not repeat_cells(twin)
                p, question, _ = spans[0]
                _, answer, _ = spans[1]
                yield {"placement": kind, "released_key": (kind[2], p, question, answer, panel, start),
                       "pairs": sorted(pairs.items()), "swapped_tokens": (left, right), "plant": planted, "twin": twin}
                break
            else:
                continue
            break
        else:
            raise ValueError(f"No admissible swap twin at {kind}")


def main():
    began = perf_counter()
    _, words = independent_verse()
    lines = tuple("".join(line) for line in words)
    source = {mode: tokenize(lines, mode) for mode in MODES}
    bodies, seams = read_carrier()
    atlas = read_atlas()
    anchored = tuple(declarations(lines, atlas, bodies, seams))
    geo, windows = geometry_census(atlas, bodies, seams, tuple(map(len, lines)))
    groups = group_windows(windows)
    solo = line_census(lines, words, bodies)
    eye_rows, eye_teacher = joint_census(source, bodies, groups)
    eye = joint_summary(eye_rows, eye_teacher)
    packets = list(full_body_pairs(anchored, source, bodies, load_json(PACKETS)["controls"]))
    control_scores = []
    for packet in packets:
        record = {"key": packet["released_key"]}
        for arm in ("plant", "twin"):
            rows, teacher = joint_census(source, packet[arm], groups)
            record[arm] = joint_summary(rows, teacher)
            record[arm]["intended_hit"] = any(key == packet["released_key"] and n >= 5 and types >= 3
                                              for key, _, n, types in rows["homophone"])
        control_scores.append(record)
    rng = random.Random(EULER_SEED)
    euler = [{panel: euler_twin(tape, rng) for panel, tape in bodies.items()} for _ in range(99)]
    anchored_scores, released_scores = [], []
    for substitute in euler:
        anchored_scores.append(summarize(census(anchored, lines, substitute)))
        released_scores.append(joint_summary(*joint_census(source, substitute, groups)))
    eye_anchored = len(summarize(census(anchored, lines, bodies))["hit_keys"])
    tail_anchored = 1 + sum(len(item["hit_keys"]) >= eye_anchored for item in anchored_scores)
    tail_released = 1 + sum(item["homophone"]["score"] >= eye["homophone"]["score"] for item in released_scores)
    write_json(WIRE, {"controls": packets, "euler": euler})
    summary = {"geometry_per_mode": geo, "unique_geometries_per_mode": len(windows), "solo": solo,
               "eye": eye, "all_eye_exact_rows": eye_rows, "positive": sum(c["plant"]["intended_hit"] for c in control_scores),
               "twins": sum(bool(c["twin"]["homophone"]["qualifying"]) for c in control_scores),
               "controls": control_scores, "primary_null": anchored_scores, "joint_null": released_scores,
               "primary_tail": [tail_anchored, 100], "joint_tail": [tail_released, 100],
               "distinct_euler": len({canonical_digest(draw) for draw in euler}),
               "control_seed": CONTROL_SEED, "euler_seed": EULER_SEED,
               "wire_sha256": digest(WIRE), "wire_bytes": WIRE.stat().st_size, "wall_seconds": perf_counter() - began}
    write_json(OUT, summary)
    print({key: summary[key] for key in ("geometry_per_mode", "unique_geometries_per_mode", "eye", "positive", "twins",
                                         "primary_tail", "joint_tail", "wall_seconds")})


if __name__ == "__main__":
    main()
