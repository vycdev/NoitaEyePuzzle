"""Rebuild each context equality and atlas transport from physical slices."""

from __future__ import annotations

import hashlib
import json
from collections import Counter, defaultdict
from itertools import product
from time import perf_counter

from scripts.work.W437.replay import OUT, canonical, independent_atlas, independent_carrier, independent_verse, load_json


def contexts_by_history(words, memory, word_reset):
    result = []
    history = ""
    for word in words:
        if word_reset:
            history = ""
        for letter in word:
            result.append(history + letter)
            history = (history + letter)[-memory:]
    return tuple(result)


def geometry_and_transport(atlas, bodies, seams, widths):
    q, a, h = widths
    cases = []
    for row in atlas:
        for direction in (0, 1):
            p, s = row["bodies"][direction], row["bodies"][1 - direction]
            p0, p1 = row["coordinates"][direction]
            s0, s1 = row["coordinates"][1 - direction]
            map_back = dict(zip(bodies[s][s0:s1], bodies[p][p0:p1]))
            for qs, hs in product(range(p0, p1), range(s0, s1)):
                if qs + q > len(bodies[p]) or hs + h > len(bodies[s]):
                    continue
                options = (("adjacent", qs + q),
                           ("row_pair", min((actual for actual in seams[p] if actual > qs), default=-1)))
                for layout, ans in options:
                    if ans < qs + q or ans + a > len(bodies[p]):
                        continue
                    name = (row["id"], direction, layout, qs, ans, hs)
                    learned_positions = tuple(range(qs, qs + q)) + tuple(range(ans, ans + a))
                    teacher = tuple(bodies[p][x] for x in learned_positions)
                    wire = tuple(bodies[s][hs:hs + h])
                    cases.append((name, "raw", teacher, wire, learned_positions, None, qs == p0 and hs == s0,
                                  qs - p0, hs - s0))
                    if hs + h <= s1:
                        adjusted = tuple(map_back[rank] for rank in wire)
                        cases.append((name, "transport", teacher, adjusted, learned_positions, p0 + hs - s0,
                                      qs == p0 and hs == s0, qs - p0, hs - s0))
    return cases


def first_equalities(tokens):
    return tuple(tokens.index(token) for token in tokens)


def earliest(ranks, first, offset=0):
    for i in range(offset, len(first)):
        if ranks[i] != ranks[first[i]]:
            return (i - offset, ranks[first[i]], ranks[i])
    return None


def index_contexts(teacher):
    by_type = defaultdict(list)
    for i, token in enumerate(teacher):
        by_type[token].append(i)
    return by_type


def credits(h, earlier, physical, origin):
    return tuple(i for i, token in enumerate(h) if token in earlier and
                 (origin is None or all(physical[k] != origin + i for k in earlier[token])))


def replay_model(cases, q, a, h, expected):
    learned = q + a
    first_teacher = first_equalities(learned)
    first_full = first_equalities(learned + h)
    earlier = index_contexts(learned)
    stats = {arm: {"fits": 0, "anchors": 0, "qualifying": 0, "score": 0}
             for arm in ("raw", "transport")}
    trace = []
    teacher_valid = []
    qualifier_keys = {arm: set() for arm in stats}
    for name, arm, tape, observed, positions, mapped, anchored, *_ in cases:
        conflict = earliest(tape, first_teacher)
        if conflict:
            trace.append((name, arm, "teacher", conflict))
            continue
        teacher_valid.append((tape, observed, positions, mapped))
        conflict = earliest(tape + observed, first_full, len(learned))
        if conflict:
            trace.append((name, arm, "holdout", conflict))
            continue
        credited = credits(h, earlier, positions, mapped)
        kinds = len({h[i] for i in credited})
        trace.append((name, arm, "fit", (credited, kinds)))
        stats[arm]["fits"] += 1
        stats[arm]["anchors"] += anchored
        if kinds >= 3:
            stats[arm]["score"] = max(stats[arm]["score"], len(credited))
            if len(credited) >= 5:
                stats[arm]["qualifying"] += 1
                qualifier_keys[arm].add((name, credited, kinds))
    assert hashlib.sha256(canonical(sorted(trace))).hexdigest() == expected["trace_sha256"]
    for arm, counters in stats.items():
        exp = expected["by_arm"][arm]
        assert all(counters[key] == exp[key] for key in counters)
        assert all((tuple(key), tuple(offsets), kinds) in qualifier_keys[arm]
                   for key, offsets, kinds in exp["first_qualifiers"])
    assert expected["source_opportunities"] == sum(token in earlier for token in h)
    assert expected["source_types"] == len(set(h) & set(earlier))
    return teacher_valid


def reference_score(teacher_tapes, q, a, h):
    earlier = index_contexts(q + a)
    if len(set(h) & set(earlier)) < 3:
        return 0
    templated = first_equalities(q + a + h)
    score = 0
    for train, test, positions, mapped in teacher_tapes:
        combined = train + test
        if earliest(combined, templated, len(train)):
            continue
        eligible = credits(h, earlier, positions, mapped)
        if len(eligible) > score and len({h[i] for i in eligible}) >= 3:
            score = len(eligible)
    return score


def shared_word(cases, words, expected):
    def printed_position(parts):
        text = " ".join(parts)
        return len(text[:text.index("SILMÄT")].replace(" ", ""))

    q, h = printed_position(words[0]), printed_position(words[2])
    reports = {arm: Counter() for arm in ("raw", "transport")}
    for _, arm, tape, observed, _, _, anchored, p_delta, s_delta in cases:
        report = reports[arm]
        report["anchored"] += anchored
        report["released"] += 1
        match = all(left == right for left, right in zip(tape[q:q + 6], observed[h:h + 6]))
        if match:
            report["same_offset" if q + p_delta == h + s_delta else "different_offset"] += 1
            report["anchored_match"] += anchored
    for arm, counters in reports.items():
        for key in ("anchored", "released", "same_offset", "different_offset", "anchored_match"):
            assert counters[key] == expected[arm][key]
    return reports


def replay_controls(models, packets):
    assert len(models) == len(packets)
    pass_count = bad_count = 0
    for packet in packets:
        q, a, h = models[packet["model"]]
        chart = dict(packet["chart"])
        first, second = packet["first"], packet["second"]
        assert set(chart) == set(q + a + h) and set(packet["permutation"]) == set(range(83))
        assert second[3:103] == [packet["permutation"][value] for value in first[3:103]]
        train = tuple(first[3:3 + len(q)] + first[26:26 + len(a)])
        assert train == tuple(map(chart.__getitem__, q + a))
        location_map = dict(zip(second[3:103], first[3:103]))
        for arm, observed in (("raw", tuple(first[63:63 + len(h)])),
                              ("transport", tuple(location_map[value] for value in second[63:63 + len(h)]))):
            assert observed == tuple(map(chart.__getitem__, h))
            same_context = first_equalities(q + a + h)
            assert earliest(train + observed, same_context) is None
            pass_count += 1
            modified = [i for name, i in packet["changed"] if name == arm]
            if modified:
                (i,) = modified
                perturbed = list(observed)
                perturbed[i] = (perturbed[i] + 1) % 83
                assert earliest(train + tuple(perturbed), same_context, len(train))[0] == i
                bad_count += 1
    # All four common contexts are over their own teacher sites only when mapped.
    test = ("A", "B", "C", "D")
    mapping = index_contexts(test + ("E", "F", "G", "H"))
    length = range(3, 11)
    assert credits(test, mapping, length, 3) == ()
    assert credits(test, mapping, length, None) == (0, 1, 2, 3)
    return pass_count, bad_count


def main():
    began = perf_counter()
    expected = load_json(OUT / "CONTEXT.json")
    _, words = independent_verse()
    bodies, seams, _ = independent_carrier()
    atlas = independent_atlas(bodies)
    cases = geometry_and_transport(atlas, bodies, seams, [sum(map(len, line)) for line in words])
    assert len(cases) == expected["modes"]
    word_report = shared_word(cases, words, expected["word"])
    models = {f"{reset}:{k}": tuple(contexts_by_history(line, k, reset == "word") for line in words)
              for reset, k in product(("line", "word"), range(1, 6))}
    valid = {name: replay_model(cases, *parts, expected["models"][name]) for name, parts in models.items()}
    controls, corruptions = replay_controls(models, expected["controls"])
    null_scores = []
    assert len(expected["null"]) == 99
    for draw in expected["null"]:
        maximum = 0
        for model, (q, a, h) in models.items():
            candidate = draw["holdouts"][model]
            assert set(candidate) == set(h) and first_equalities(candidate) == first_equalities(h)
            assert [x in q + a for x in candidate] == [x in q + a for x in h]
            score = reference_score(valid[model], q, a, tuple(candidate))
            assert score == draw["maxima"][model]
            maximum = max(maximum, score)
        assert maximum == draw["score"]
        null_scores.append(maximum)
    tail = [1 + sum(score >= expected["eye_score"] for score in null_scores), 100]
    assert tail == expected["tail"]
    receipt = {"eye_declarations": len(cases) * len(models), "word": word_report, "controls": controls,
               "corruptions": corruptions, "null_scores": dict(Counter(null_scores)), "tail": tail,
               "wall_seconds": perf_counter() - began}
    (OUT / "CONTEXT_REPLAY.json").write_bytes(canonical(receipt) + b"\n")
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
