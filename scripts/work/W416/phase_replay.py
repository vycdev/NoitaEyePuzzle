"""Rebuild phase geometry, then replay admissible groups as phase equality masks."""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
from time import perf_counter

from scripts.work.W416 import release_replay
from scripts.work.W416 import replay as audit

CLOCKS = ("physical", "printed", "line")
LIMIT_SECONDS = 900


def admissible(source, raw, physical, seams, atlas):
    solo, linked, _, _ = release_replay.solo_table(source, raw, seams, atlas)
    pairs = []
    for passage, reverse, left, right in linked:
        for a in left:
            for b in right:
                positions = solo[a], solo[b]
                points = [audit.occupied((spans,), physical) for spans in positions]
                if not points[0] & points[1]:
                    tag = passage, reverse, a[2], b[2], a[3], b[3]
                    pairs.append((tag, positions))
    pairs.sort()
    grouped = {clock: defaultdict(list) for clock in CLOCKS}
    for key, spans in pairs:
        signature = []
        for leg in spans:
            stage = []
            serial = 0
            origin = leg[0][1]
            for _, first, last in leg:
                width = last - first
                stage.append((first - origin, serial, width))
                serial += width
            signature.append(stage)
        for i, clock in enumerate(CLOCKS):
            distance = tuple(tuple((a, b, 0)[i] for a, b, _ in leg) for leg in signature)
            grouped[clock][distance].append((key, spans))
    upper = {}
    sectors = {}
    admissible_counts = {}
    for clock in CLOCKS:
        cap = 1 + max(offset + len(source[i][j]) - 1
                      for shape in grouped[clock] for i, leg in enumerate(shape) for j, offset in enumerate(leg))
        upper[clock] = cap
        for period in range(1, cap + 1):
            accepted = []
            for shape, rows in grouped[clock].items():
                code = tuple(tuple(tuple(((begin + j) % period, token) for j, token in enumerate(line))
                                   for begin, line in zip(starts, verse)) for starts, verse in zip(shape, source))
                teacher = frozenset(code[0][0] + code[0][1] + code[1][0] + code[1][1])
                projected = [sum(t in teacher for t in tags[2]) for tags in code]
                if all(n > 3 for n in projected):
                    accepted.extend((key, ((loc[0], code[0]), (loc[1], code[1]))) for key, loc in rows)
            if accepted:
                sectors[clock, period] = sorted(accepted)
                admissible_counts[f"{clock}/{period}"] = len(accepted)
    return upper, sectors, admissible_counts, pairs


@lru_cache(maxsize=None)
def phase_groups(codes):
    groups = defaultdict(list)
    for i, (phase, token) in enumerate(codes):
        groups[phase].append((i, token))
    return groups


def matches(tokens, ranks):
    return [tokens.index(token) for token in tokens] == [ranks.index(rank) for rank in ranks]


def compatible(codes, ranks):
    return all(matches([token for _, token in group], [ranks[i] for i, _ in group])
               for group in phase_groups(codes).values())


def packet_scores(tapes, geometry, physical):
    @lru_cache(maxsize=None)
    def read(spans):
        return tuple(tuple(tapes[p][a:b]) for p, a, b in spans)

    @lru_cache(maxsize=None)
    def verify_solo(spans, codes):
        data = read(spans)
        return compatible(codes[0] + codes[1], data[0] + data[1])

    stages = Counter()
    rows, hits, disjoints = [], [], []
    for (clock, period), pairings in geometry.items():
        local_hits = []
        for key, ((left, codes_a), (right, codes_b)) in pairings:
            if not (verify_solo(left, codes_a[:2]) and verify_solo(right, codes_b[:2])):
                continue
            stages["two_independent_teachers"] += 1
            lhs = read(left)
            rhs = read(right)
            delta = (rhs[0][0] - lhs[0][0]) % audit.BASE
            flat_a = tuple(v for line in lhs[:2] for v in line)
            flat_b = tuple((v + audit.BASE - delta) % audit.BASE for line in rhs[:2] for v in line)
            train_codes = codes_a[0] + codes_a[1] + codes_b[0] + codes_b[1]
            train_ranks = flat_a + flat_b
            handle = clock, period, *key
            if not compatible(train_codes, train_ranks):
                rows.append([handle, "shared_teacher_conflict", delta])
                continue
            stages["shared_teacher_fits"] += 1
            validation = lhs[2], tuple((v - delta) % audit.BASE for v in rhs[2])
            correct = tuple(sum(train_ranks[train_codes.index(tag)] == rank
                                for tag, rank in zip(codes[2], ranks) if tag in train_codes)
                            for codes, ranks in zip((codes_a, codes_b), validation))
            all_codes = train_codes + codes_a[2] + codes_b[2]
            all_ranks = train_ranks + validation[0] + validation[1]
            if not compatible(all_codes, all_ranks):
                rows.append([handle, "holdout_conflict", delta, correct])
                continue
            assert min(correct) >= 4
            stages["full_consistent"] += 1
            cells = audit.occupied((left, right), physical)
            rows.append([handle, "hit", delta, correct])
            hits.append(handle)
            local_hits.append((handle, cells))
        disjoints.extend((a, b) for (a, cells_a), (b, cells_b) in combinations(local_hits, 2)
                         if not cells_a & cells_b)
    return {"counts": stages, "rows": rows, "hits": hits,
            "disjoint_pair": min(disjoints, default=None), "score": int(bool(hits)) + int(bool(disjoints))}


def recount_controls(geometry, controls, source, raw, physical, before):
    tag_number = {tag: i for i, tag in enumerate(sorted(set(token for verse in source for line in verse for token in line)))}
    count = len(tag_number)
    available = {(*law, *key): spans for law, rows in geometry.items() for key, spans in rows}
    totals = Counter()
    for packet in controls:
        positive = packet["bodies"]
        negative = packet["wrong"]
        for p in raw:
            for current in (positive[p], negative[p]):
                assert current[0] == 66 and len(current) == len(raw[p])
                assert all(a != b for a, b in zip(current, current[1:]))
        actual_sites = {(p, i) for p in raw for i, (a, b) in enumerate(zip(positive[p], negative[p])) if a != b}
        target_sites = set()
        planted = set()
        physical_used = set()
        for truth in packet["truth"]:
            key = tuple(truth["key"])
            planted.add(key)
            totals[key[0]] += 1
            spans_and_codes = available[key]
            cells = audit.occupied(tuple(spans for spans, _ in spans_and_codes), physical)
            assert not physical_used & cells
            physical_used |= cells
            chart_rows = truth["chart"]
            phases = defaultdict(dict)
            for encoded, glyph in chart_rows:
                i, remainder = divmod(encoded, count)
                assert glyph not in phases[i]
                phases[i][glyph] = remainder
            teacher = {tag for _, lines in spans_and_codes for line in lines[:2] for tag in line}
            for leg, (spans, codes) in enumerate(spans_and_codes):
                p, start, _ = spans[2]
                forecast = min(i for i, tag in enumerate(codes[2]) if tag in teacher)
                target_sites.add((p, start + forecast))
                shift = leg * truth["delta"]
                for (p, start, end), line in zip(spans, codes):
                    for (phase, token), rank in zip(line, positive[p][start:end]):
                        assert phases[phase][(rank - shift) % audit.BASE] == tag_number[token]
        assert target_sites == actual_sites == {tuple(site) for truth in packet["truth"] for site in truth["bad_sites"]}
        assert len(actual_sites) == 4
        expected, broken = packet_scores(positive, geometry, physical), packet_scores(negative, geometry, physical)
        assert audit.canonical(expected) == packet["positive"]
        assert audit.canonical(broken) == packet["negative"]
        passed = expected["score"] == 2 and planted.issubset(expected["hits"])
        assert passed == packet["passed"]
        totals["positive_hits"] += passed
        totals["negative_hits"] += bool(broken["hits"])
        assert perf_counter() - before < LIMIT_SECONDS, "Phase control replay budget exhausted"
    return totals


def main():
    before = perf_counter()
    saved = audit.load_json(audit.RESULTS / "PHASE.json")
    raw, physical, seams = audit.reconstruct()
    atlas = list(audit.atlas_rows(raw))
    source = release_replay.recompute_tags()
    caps, sets, counts, pairs = admissible(source, raw, physical, seams, atlas)
    assert caps == saved["period_caps"] and len(pairs) == saved["geometries"]
    assert counts == saved["supported"] and sum(counts.values()) == saved["supported_sum"]
    actual_eye = packet_scores(raw, sets, physical)
    assert audit.canonical(actual_eye) == saved["eye"]
    controls = audit.load_json(audit.GENERATED / "phase-controls.json")
    calibration = recount_controls(sets, controls, source, raw, physical, before)
    assert (calibration["positive_hits"], calibration["negative_hits"]) == (saved["positives"], saved["negatives"])
    null_stats = Counter()
    signatures = {p: (tape[0], tape[-1], Counter(zip(tape, tape[1:]))) for p, tape in raw.items()}
    for packet in audit.load_json(audit.GENERATED / "phase-nulls.json"):
        simulated = packet["bodies"]
        for p, tape in simulated.items():
            assert (tape[0], tape[-1], Counter(zip(tape, tape[1:]))) == signatures[p]
            assert len(tape) == len(raw[p])
        score = packet_scores(simulated, sets, physical)
        null_stats[score["score"]] += 1
        assert audit.canonical(score) == packet["result"]
        assert perf_counter() - before < LIMIT_SECONDS, "Phase null replay budget exhausted"
    assert audit.canonical(null_stats) == saved["null_scores"]
    assert (1 + sum(n for score, n in null_stats.items() if score >= actual_eye["score"])) / 400 == saved["p_inclusive"]
    report = {
        "period_caps": caps, "logical": len(pairs) * sum(caps.values()), "source_supported": sum(counts.values()),
        "candidate_phase_menus": len(sets), "eye": actual_eye, "controls": calibration, "null_scores": null_stats,
        "runtime_seconds": perf_counter() - before,
    }
    (audit.RESULTS / "PHASE_REPLAY.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in report.items() if key != "eye"}))


if __name__ == "__main__":
    main()
