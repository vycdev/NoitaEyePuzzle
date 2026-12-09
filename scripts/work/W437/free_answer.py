"""Remove all answer-start restrictions, with complementary inverse-chart traversals."""

from __future__ import annotations

import hashlib
import json
from collections import Counter, defaultdict
from itertools import product
from time import perf_counter

from scripts.work.W437.replay import OUT, annotated, canonical, independent_atlas, independent_carrier
from scripts.work.W437.replay import independent_verse, load_json
from scripts.work.W437.release import WIRE, inverse_chart
from scripts.work.W437.release_replay import merged, rank_masks


def pair_catalogue(atlas, bodies, seams, sizes):
    q, a, h = sizes
    grouped = defaultdict(Counter)
    answer_starts = {}
    next_after_line = {}
    for row in atlas:
        for direction in (0, 1):
            teacher, creator = row["bodies"][direction], row["bodies"][1 - direction]
            q0, q1 = row["coordinates"][direction]
            h0, h1 = row["coordinates"][1 - direction]
            for question in range(q0, min(q1, len(bodies[teacher]) - q + 1)):
                key = (teacher, question)
                if key not in answer_starts:
                    legal = [left for left in range(len(bodies[teacher]) - a + 1)
                             if left + a <= question or left >= question + q]
                    answer_starts[key] = legal
                    next_after_line[key] = min((seam for seam in seams[teacher] if seam >= question + q), default=None)
                for heldout in range(h0, min(h1, len(bodies[creator]) - h + 1)):
                    grouped[key][creator, heldout] += 1
    return grouped, answer_starts, next_after_line


def geometry_summary(grouped, options, row_after):
    pairs = sum(len(targets) for targets in grouped.values())
    logical_pairs = sum(sum(targets.values()) for targets in grouped.values())
    logical = sum(len(options[key]) * sum(targets.values()) for key, targets in grouped.items())
    unique = sum(len(options[key]) * len(targets) for key, targets in grouped.items())
    legal_after = sum(sum(targets.values()) for key, targets in grouped.items() if row_after[key] in options[key])
    return {"unique_pairs_per_mode": pairs, "logical_pairs_per_mode": logical_pairs,
            "unique_triplets_per_mode": unique, "logical_triplets_per_mode": logical,
            "logical_first_row_after_question_per_mode": legal_after}


def same_inverse(first, second):
    if first is None or second is None:
        return None
    if any(rank in first and first[rank] != token for rank, token in second.items()):
        return None
    return first | second


def recognition(tokens, trial, known):
    learned = tuple(token for token, rank in zip(tokens, trial) if rank in known)
    return len(learned), len(set(learned))


def scan_from_pair(source, bodies, grouped, options, row_after):
    seen_pairs = Counter()
    exact = []
    for mode, (q, a, h) in source.items():
        solo_answer = {}
        solo_creator = {}
        for (panel, question), targets in grouped.items():
            tape = bodies[panel]
            fit_q = inverse_chart(q, tape[question:question + len(q)])
            if fit_q is None:
                continue
            for (other, held), aliases in targets.items():
                position = (other, held)
                if position not in solo_creator:
                    cipher = bodies[other][held:held + len(h)]
                    solo_creator[position] = cipher, inverse_chart(h, cipher)
                observed, fit_h = solo_creator[position]
                prefit = same_inverse(fit_q, fit_h)
                if prefit is None:
                    continue
                seen_pairs[mode, "unique"] += 1
                seen_pairs[mode, "logical"] += aliases
                for answer in options[panel, question]:
                    key = (panel, answer)
                    if key not in solo_answer:
                        solo_answer[key] = inverse_chart(a, tape[answer:answer + len(a)])
                    fit_a = solo_answer[key]
                    full = same_inverse(prefit, fit_a)
                    if full is None:
                        continue
                    n, m = recognition(h, observed, fit_q | fit_a)
                    exact.append(((mode, panel, question, answer, other, held), aliases, n, m,
                                  answer == row_after[panel, question], answer < question))
    return exact, sorted(seen_pairs.items())


def scan_from_teachers(source, bodies, grouped, options, row_after):
    exact, seen_pairs = [], Counter()
    for mode, (q, a, h) in source.items():
        types = {token: index for index, token in enumerate(sorted(set(q + a + h)))}
        answer_masks, creator_masks = {}, {}
        for (panel, qs), targets in grouped.items():
            qt = bodies[panel][qs:qs + len(q)]
            qm = rank_masks(q, types, qt)
            if merged(qm) is None:
                continue
            prepared = []
            for (other, hs), aliases in targets.items():
                creator_key = (other, hs)
                cipher = bodies[other][hs:hs + len(h)]
                if creator_key not in creator_masks:
                    creator_masks[creator_key] = rank_masks(h, types, cipher)
                hm = creator_masks[creator_key]
                if merged(tuple(x | y for x, y in zip(qm, hm))) is not None:
                    seen_pairs[mode, "unique"] += 1
                    seen_pairs[mode, "logical"] += aliases
                prepared.append((other, hs, cipher, hm, aliases))
            for ans in options[panel, qs]:
                key = (panel, ans)
                if key not in answer_masks:
                    answer_masks[key] = rank_masks(a, types, bodies[panel][ans:ans + len(a)])
                am = answer_masks[key]
                teacher = tuple(x | y for x, y in zip(qm, am))
                occupied = merged(teacher)
                if occupied is None:
                    continue
                for other, hs, cipher, hm, aliases in prepared:
                    if merged(tuple(x | y for x, y in zip(teacher, hm))) is None:
                        continue
                    known = [token for token, rank in zip(h, cipher) if occupied & (1 << rank)]
                    physical = (mode, panel, qs, ans, other, hs)
                    exact.append((physical, aliases, len(known), len(set(known)),
                                  ans == row_after[panel, qs], ans < qs))
    return exact, sorted(seen_pairs.items())


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def receipt(rows, pairs):
    qualifies = sorted(key for key, _, n, m, _, _ in rows if n >= 5 and m >= 3)
    return {"exact_triplets": len(rows), "exact_with_aliases": sum(row[1] for row in rows),
            "full_first_row_after_question": sum(row[4] for row in rows),
            "full_answer_before_question": sum(row[5] for row in rows),
            "scorable": len(qualifies), "score": max((n for _, _, n, m, _, _ in rows if m >= 3), default=0),
            "pairs_compatible": pairs, "qualified": qualifies[:12], "trace_sha256": digest(sorted(rows))}


def one_trial(source, trial, grouped, starts, row_after):
    left = scan_from_pair(source, trial, grouped, starts, row_after)
    right = scan_from_teachers(source, trial, grouped, starts, row_after)
    assert sorted(left[0]) == sorted(right[0]) and left[1] == right[1]
    return receipt(*left), left[0]


def main():
    began = perf_counter()
    bodies, seams, _ = independent_carrier()
    atlas = independent_atlas(bodies)
    _, words = independent_verse()
    lines = ["".join(line) for line in words]
    source = {mode: tuple(annotated(line, mode == "repeat") for line in lines) for mode in ("literal", "repeat")}
    grouped, answers, after = pair_catalogue(atlas, bodies, seams, tuple(map(len, lines)))
    geometry = geometry_summary(grouped, answers, after)
    eye, _ = one_trial(source, bodies, grouped, answers, after)
    release = load_json(OUT / "RELEASE.json")
    assert WIRE.stat().st_size == release["wire_bytes"]
    assert hashlib.sha256(WIRE.read_bytes()).hexdigest() == release["wire_sha256"]
    packets = load_json(WIRE)
    controls, nulls = [], []
    for packet in packets["controls"]:
        result = {"key": packet["released_key"]}
        for arm in ("plant", "twin"):
            row, full = one_trial(source, packet[arm], grouped, answers, after)
            row["intended"] = any(list(key) == result["key"] and n >= 5 and m >= 3 for key, _, n, m, _, _ in full)
            result[arm] = row
        controls.append(result)
    for trial in packets["euler"]:
        row, _ = one_trial(source, trial, grouped, answers, after)
        nulls.append(row)
    summary = {"eye": eye, "geometry": geometry, "control_hits": sum(p["plant"]["intended"] for p in controls),
               "twin_hits": sum(bool(p["twin"]["scorable"]) for p in controls),
               "controls": controls, "nulls": nulls,
               "tail": [1 + sum(item["score"] >= eye["score"] for item in nulls), len(nulls) + 1],
               "packages_compared": 1 + 2 * len(controls) + len(nulls), "wall_seconds": perf_counter() - began}
    (OUT / "FREE_ANSWER.json").write_bytes(canonical(summary) + b"\n")
    print(json.dumps({key: summary[key] for key in ("eye", "geometry", "control_hits", "twin_hits", "tail", "wall_seconds")}))


if __name__ == "__main__":
    main()
