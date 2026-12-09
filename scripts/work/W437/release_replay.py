"""Direct geometry and rank-mask replay for W437's released menus."""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from functools import reduce
from operator import or_
from time import perf_counter

from scripts.work.W437.replay import OUT, annotated, canonical, compare_scores, independent_atlas
from scripts.work.W437.replay import independent_carrier, independent_menu, independent_scores, independent_verse, load_json


def signature(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def physical_releases(catalogue, widths, bodies, seams):
    q, a, h = widths
    counters = Counter()
    geometries = Counter()
    for row in catalogue:
        for i in (0, 1):
            teacher, creator = row["bodies"][i], row["bodies"][1 - i]
            lo, hi = row["coordinates"][i]
            c0, c1 = row["coordinates"][1 - i]
            for h_start in range(c0, c1):
                for q_start in range(lo, hi):
                    native = min((value for value in seams[teacher] if value > q_start), default=None)
                    for a_start in (q_start + q, native):
                        if a_start is None:
                            counters["no_row_start"] += 1
                            continue
                        cells = (range(q_start, q_start + q), range(a_start, a_start + a),
                                 range(h_start, h_start + h))
                        if any(len(bodies[panel]) <= interval[-1]
                               for panel, interval in zip((teacher, teacher, creator), cells)):
                            counters["body_limit"] += 1
                        elif not set(cells[0]).isdisjoint(cells[1]):
                            counters["span_overlap"] += 1
                        else:
                            counters["eligible"] += 1
                            geometries[teacher, q_start, a_start, creator, h_start] += 1
    return counters, geometries


def solo_replay(words, bodies, expected):
    cases = 0
    for mode in ("literal", "repeat"):
        for line_id, split in enumerate(words):
            tokens = annotated("".join(split), mode == "repeat")
            groups = tuple(word for word, text in enumerate(split) for _ in text)
            rows = []
            for panel, tape in bodies.items():
                for start in range(len(tape) - len(tokens) + 1):
                    stop_f = stop_i = stop_w = len(tokens)
                    for end in range(1, len(tokens)):
                        for begin in range(end):
                            same_token = tokens[begin] == tokens[end]
                            same_rank = tape[start + begin] == tape[start + end]
                            if same_token and not same_rank:
                                stop_f = min(stop_f, end)
                            if same_rank and not same_token:
                                stop_i = min(stop_i, end)
                            if same_token != same_rank and groups[begin] == groups[end]:
                                stop_w = min(stop_w, end)
                    rows.append((panel, start, min(stop_f, stop_i), stop_f, stop_i, stop_w))
            assert signature(rows) == expected[f"{mode}:{line_id}"]["trace_sha256"]
            cases += len(rows)
    return cases


def rank_masks(parts, index, line):
    masks = [0] * len(index)
    for token, rank in zip(parts, line):
        masks[index[token]] |= 1 << rank
    return tuple(masks)


def merged(masks):
    union = reduce(or_, masks, 0)
    return union if union == sum(masks) else None


def one_hot(masks):
    return all(not (value & (value - 1)) for value in masks)


def direct_scan(source, bodies, menu):
    rows = {"bijective": [], "homophone": []}
    teacher_counts = dict(teacher_bijective=0, teacher_homophone=0)
    for mode, parts in source.items():
        q, a, h = parts
        types = {token: i for i, token in enumerate(sorted(set(q + a + h)))}
        prior_types = set(q + a)
        glyph_forecasts = [token for token in h if token in prior_types]
        teacher_cache, holdout_cache = {}, {}
        for physical, aliases in menu.items():
            panel, sq, sa, other, sh = physical
            teacher_key = (panel, sq, sa)
            if teacher_key not in teacher_cache:
                teacher_tape = bodies[panel][sq:sq + len(q)] + bodies[panel][sa:sa + len(a)]
                masks = rank_masks(q + a, types, teacher_tape)
                teacher_cache[teacher_key] = masks, merged(masks), one_hot(masks)
            teach, occupancy, bijective = teacher_cache[teacher_key]
            if occupancy is not None:
                teacher_counts["teacher_homophone"] += 1
                teacher_counts["teacher_bijective"] += bijective
            holdout_key = (other, sh)
            if holdout_key not in holdout_cache:
                held_tape = bodies[other][sh:sh + len(h)]
                holdout_cache[holdout_key] = held_tape, rank_masks(h, types, held_tape)
            cipher, held_masks = holdout_cache[holdout_key]
            union = tuple(x | y for x, y in zip(teach, held_masks))
            if merged(union) is None:
                continue
            assert occupancy is not None
            recognized = [token for token, rank in zip(h, cipher) if occupancy & (1 << rank)]
            key = (mode, *physical)
            rows["homophone"].append((key, aliases, len(recognized), len(set(recognized))))
            if one_hot(union):
                rows["bijective"].append((key, aliases, len(glyph_forecasts), len(set(glyph_forecasts))))
    return rows, teacher_counts


def matched_summary(rows, teachers, expected):
    assert teachers == expected["teachers"]
    for law, selected in rows.items():
        exp = expected[law]
        assert signature(sorted(selected)) == exp["fingerprint"]
        assert len(selected) == exp["full"]
        assert sum(count for _, count, _, _ in selected) == exp["full_with_aliases"]
        assert sum(n >= 5 and types >= 3 for _, _, n, types in selected) == exp["qualifying"]
        assert max((n for _, _, n, types in selected if types >= 3), default=0) == exp["score"]


def audit_control(packet, source, bodies):
    mode, panel, q, a, other, h = packet["released_key"]
    lines = source[mode]
    pairs = {tuple(token): ranks for token, ranks in packet["pairs"]}
    left, right = (pairs[tuple(token)] for token in packet["swapped_tokens"])
    swapped = {left[0]: right[0], left[1]: right[1], right[0]: left[0], right[1]: left[1]}
    assert all(len(ranks) == 2 for ranks in pairs.values())
    digits = [rank for ranks in pairs.values() for rank in ranks]
    assert len(digits) == len(set(digits)) and all(rank in range(83) for rank in digits)
    inv = {rank: token for token, ranks in pairs.items() for rank in ranks}
    target_start, target_end = h, h + len(lines[2])
    for arm in ("plant", "twin"):
        selected = packet[arm]
        assert set(bodies) == set(selected)
        for name, tape in selected.items():
            assert len(tape) == len(bodies[name]) and tape[0] == 66
            assert all(x != y for x, y in zip(tape, tape[1:]))
        for i, (body, start) in enumerate(((panel, q), (panel, a), (other, h))):
            observed = selected[body][start:start + len(lines[i])]
            if arm == "twin" and i == 2:
                observed = [swapped.get(rank, rank) for rank in observed]
            assert tuple(inv[rank] for rank in observed) == lines[i]
    for p in bodies:
        for i, (a_rank, b_rank) in enumerate(zip(packet["plant"][p], packet["twin"][p])):
            reference = swapped.get(a_rank, a_rank) if p == other and target_start <= i < target_end else a_rank
            assert b_rank == reference
    earlier = (packet["plant"][panel][q:q + len(lines[0])]
               + packet["plant"][panel][a:a + len(lines[1])])
    recognized = set(earlier) & set(packet["plant"][other][target_start:target_end])
    assert set(left) & recognized and set(right) & recognized


def main():
    began = perf_counter()
    expected = load_json(OUT / "RELEASE.json")
    packet_path = OUT.parents[2] / "generated/work_W437/RELEASE_PACKETS.json"
    packet_data = packet_path.read_bytes()
    assert len(packet_data) == expected["wire_bytes"]
    assert hashlib.sha256(packet_data).hexdigest() == expected["wire_sha256"]
    packets = json.loads(packet_data)
    _, words = independent_verse()
    lines = ["".join(line) for line in words]
    source = {mode: tuple(annotated(line, mode == "repeat") for line in lines) for mode in ("literal", "repeat")}
    bodies, seams, _ = independent_carrier()
    atlas = independent_atlas(bodies)
    counts, menu = physical_releases(atlas, list(map(len, lines)), bodies, seams)
    assert counts == expected["geometry_per_mode"] and len(menu) == expected["unique_geometries_per_mode"]
    solo_count = solo_replay(words, bodies, expected["solo"])
    eye_rows, eye_teachers = direct_scan(source, bodies, menu)
    matched_summary(eye_rows, eye_teachers, expected["eye"])
    metric = expected["eye"]["homophone"]["score"]
    anchors = tuple(independent_menu(atlas, words, bodies, seams))
    anchored_score = sum(row["stage"] == "hit" for row in independent_scores(anchors, lines, bodies))
    positives = twin_calls = 0
    for packet, summary in zip(packets["controls"], expected["controls"]):
        audit_control(packet, source, bodies)
        for arm in ("plant", "twin"):
            rows, teacher = direct_scan(source, packet[arm], menu)
            matched_summary(rows, teacher, summary[arm])
            intended = any(list(key) == packet["released_key"] and n >= 5 and kinds >= 3
                           for key, _, n, kinds in rows["homophone"])
            assert intended == summary[arm]["intended_hit"]
            if arm == "plant":
                positives += intended
            else:
                twin_calls += bool(summary[arm]["homophone"]["qualifying"])
    assert positives == expected["positive"] and twin_calls == expected["twins"]
    assert len(packets["euler"]) == len(expected["primary_null"]) == len(expected["joint_null"]) == 99
    edges = {panel: Counter(zip(tape, tape[1:])) for panel, tape in bodies.items()}
    primary_tail = joint_tail = 1
    for draw, anchored, released in zip(packets["euler"], expected["primary_null"], expected["joint_null"]):
        for panel, tape in draw.items():
            assert len(tape) == len(bodies[panel]) and (tape[0], tape[-1]) == (bodies[panel][0], bodies[panel][-1])
            assert Counter(zip(tape, tape[1:])) == edges[panel] and Counter(tape) == Counter(bodies[panel])
        primary_tail += compare_scores(list(independent_scores(anchors, lines, draw)), anchored) >= anchored_score
        matched_summary(*direct_scan(source, draw, menu), released)
        joint_tail += released["homophone"]["score"] >= metric
    assert [primary_tail, 100] == expected["primary_tail"] and [joint_tail, 100] == expected["joint_tail"]
    receipt = {"solo_windows": solo_count, "expanded_geometries_tested_directly": len(menu) * 2 * 148,
               "positive": positives, "twins": twin_calls, "primary_tail": [primary_tail, 100],
               "joint_tail": [joint_tail, 100], "wall_seconds": perf_counter() - began}
    (OUT / "RELEASE_REPLAY.json").write_bytes(canonical(receipt) + b"\n")
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
