"""Finite reversible phase charts on the apostrophe-aware W416 source."""

from __future__ import annotations

import json
import random
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, product
from time import perf_counter
from typing import NamedTuple

from scripts.work.W416 import release
from scripts.work.W416 import screen as run

CLOCKS = ("physical", "printed", "line")
CONTROL_SEED = 41620261208
NULL_SEED = 416225324
BUDGET = 15 * 60


class Leg(NamedTuple):
    spans: tuple
    codes: tuple


class Candidate(NamedTuple):
    geometry: tuple
    legs: tuple
    opportunities: tuple


def offsets(clock, spans):
    first_start = spans[0][1]
    printed_start = 0
    values = []
    for _, start, end in spans:
        base = {"physical": start - first_start, "printed": printed_start, "line": 0}[clock]
        values.append(tuple(range(base, base + end - start)))
        printed_start += end - start
    return tuple(values)


def geometries(index):
    rows = []
    for passage, reverse, choices, available, _, _ in index:
        for a, b in product(*choices):
            left, right = available[a], available[b]
            if run.disjoint(left, right):
                rows.append(((passage, reverse, a[2], b[2], a[3], b[3]), (left, right)))
    return sorted(rows)


def support_table(source, geometry):
    types = sorted({t for verse in source for line in verse for t in line})
    numeric = {t: i for i, t in enumerate(types)}
    nt = len(types)

    @lru_cache(maxsize=None)
    def leg_codes(book, clock_values, period):
        return tuple(tuple(nt * (offset % period) + numeric[token] for offset, token in zip(clocks, line))
                     for clocks, line in zip(clock_values, source[book]))

    @lru_cache(maxsize=None)
    def source_sift(a, b):
        taught = set(a[0] + a[1] + b[0] + b[1])
        return tuple(sum(token in taught for token in leg[2]) for leg in (a, b))

    settings, legs, identities, period_caps = {}, [], {}, {}
    for clock in CLOCKS:
        tables = [(key, spans, tuple(offsets(clock, leg) for leg in spans)) for key, spans in geometry]
        cap = 1 + max(value for _, _, clocks in tables for leg in clocks for line in leg for value in line)
        period_caps[clock] = cap
        for period in range(1, cap + 1):
            admitted = []
            for key, spans, clocks in tables:
                codes = tuple(leg_codes(i, values, period) for i, values in enumerate(clocks))
                opportunities = source_sift(*codes)
                if min(opportunities) < run.MIN_FORECAST:
                    continue
                leg_ids = []
                for interval, code in zip(spans, codes):
                    leg = Leg(interval, code)
                    if leg not in identities:
                        identities[leg] = len(legs)
                        legs.append(leg)
                    leg_ids.append(identities[leg])
                admitted.append(Candidate(key, tuple(leg_ids), opportunities))
            if admitted:
                settings[clock, period] = admitted
    return nt, period_caps, settings, legs


def impose(lines, ranks, nt, shift, learned, reverse):
    for line, observed in zip(lines, ranks):
        for code, rank in zip(line, observed):
            glyph = (rank - shift) % run.RANKS
            location = (code // nt) * run.RANKS + glyph
            if learned.get(code, glyph) != glyph or reverse.get(location, code) != code:
                return False
            learned[code] = glyph
            reverse[location] = code
    return True


def evaluate(bodies, settings, legs, nt):
    @lru_cache(maxsize=None)
    def read(spans):
        return tuple(tuple(bodies[p][a:b]) for p, a, b in spans)

    @lru_cache(maxsize=None)
    def solo_teacher(i):
        leg = legs[i]
        return impose(leg.codes[:2], read(leg.spans)[:2], nt, 0, {}, {})

    counts = Counter()
    hits = defaultdict(list)
    accepted = []
    for (clock, period), candidates in settings.items():
        for candidate in candidates:
            a, b = candidate.legs
            if not (solo_teacher(a) and solo_teacher(b)):
                continue
            counts["two_independent_teachers"] += 1
            lhs, rhs = legs[a], legs[b]
            left, right = read(lhs.spans), read(rhs.spans)
            shift = (right[0][0] - left[0][0]) % run.RANKS
            chart, reverse = {}, {}
            assert impose(lhs.codes[:2], left[:2], nt, 0, chart, reverse)
            key = (clock, period, *candidate.geometry)
            if not impose(rhs.codes[:2], right[:2], nt, shift, chart, reverse):
                accepted.append([key, "shared_teacher_conflict", shift])
                continue
            counts["shared_teacher_fits"] += 1
            correct = tuple(sum(chart.get(code) == (rank - delta) % run.RANKS
                                for code, rank in zip(leg.codes[2], observed[2]))
                            for leg, observed, delta in ((lhs, left, 0), (rhs, right, shift)))
            if not (impose(lhs.codes[2:], left[2:], nt, 0, chart, reverse)
                    and impose(rhs.codes[2:], right[2:], nt, shift, chart, reverse)):
                accepted.append([key, "holdout_conflict", shift, correct])
                continue
            counts["full_consistent"] += 1
            assert correct == candidate.opportunities
            for leg, ranks, delta in ((lhs, left, 0), (rhs, right, shift)):
                assert tuple(tuple((chart[code] + delta) % run.RANKS for code in line) for line in leg.codes) == ranks
            accepted.append([key, "hit", shift, correct])
            hits[clock, period].append((key, lhs.spans + rhs.spans))
    witnesses = [(a, b) for entries in hits.values() for (a, left), (b, right) in combinations(entries, 2)
                 if run.disjoint(left, right)]
    return {"counts": counts, "rows": accepted, "hits": [key for group in hits.values() for key, _ in group],
            "disjoint_pair": min(witnesses, default=None), "score": int(bool(hits)) + int(bool(witnesses))}


def no_forced_repeats(candidate, legs):
    for i in candidate.legs:
        leg = legs[i]
        cells = [(position, token) for (_, a, b), line in zip(leg.spans, leg.codes)
                 for position, token in zip(range(a, b), line)]
        if any(b == a + 1 and x == y for (a, x), (b, y) in zip(cells, cells[1:])):
            return False
    return True


def design_groups(settings, legs, rng):
    groups = {}
    for clock in CLOCKS:
        offerings = []
        for (law, period), available in settings.items():
            if law != clock:
                continue
            legal = [entry for entry in available if no_forced_repeats(entry, legs)]
            rng.shuffle(legal)
            match = next(((a, b) for a, b in combinations(legal, 2)
                          if run.disjoint(sum((legs[i].spans for i in a.legs), ()),
                                          sum((legs[i].spans for i in b.legs), ()))), None)
            if match:
                offerings.append((clock, period, match))
        rng.shuffle(offerings)
        if offerings:
            groups[clock] = offerings
    return groups


def make_packet(design, legs, lengths, nt, rng):
    clock, period, group = design
    for _ in range(1000):
        pinned = {(p, 0): 66 for p in lengths}
        truth = []
        for candidate in group:
            tables = defaultdict(set)
            for i in candidate.legs:
                for line in legs[i].codes:
                    for code in line:
                        tables[code // nt].add(code)
            chart = {}
            for codes in tables.values():
                chart.update(zip(sorted(codes), rng.sample(range(run.RANKS), len(codes))))
            delta = rng.randrange(run.RANKS)
            conflicts = {}
            teacher = {code for i in candidate.legs for line in legs[i].codes[:2] for code in line}
            for i, shift in zip(candidate.legs, (0, delta)):
                leg = legs[i]
                for line, (panel, a, b) in zip(leg.codes, leg.spans):
                    for position, code in zip(range(a, b), line):
                        address = (panel, position)
                        rank = (chart[code] + shift) % run.RANKS
                        if address in pinned and pinned[address] != rank:
                            conflicts[address] = rank
                        pinned[address] = rank
            if not conflicts:
                bad_sites = []
                for i in candidate.legs:
                    leg = legs[i]
                    panel, a, _ = leg.spans[2]
                    j = next(index for index, code in enumerate(leg.codes[2]) if code in teacher)
                    bad_sites.append((panel, a + j))
                truth.append({"key": (clock, period, *candidate.geometry),
                              "chart": sorted(chart.items()), "delta": delta, "bad_sites": bad_sites})
        if len(truth) == len(group) and not any(pinned.get((p, i + 1)) == rank for (p, i), rank in pinned.items()):
            break
    else:
        raise ValueError("Phase control was not drawable under no-double geometry")
    bodies, wrong = {}, {}
    for p, length in lengths.items():
        body = []
        for i in range(length):
            if (p, i) in pinned:
                body.append(pinned[p, i])
            else:
                excluded = {body[-1], pinned.get((p, i + 1))}
                body.append(rng.choice([rank for rank in range(run.RANKS) if rank not in excluded]))
        bodies[p], wrong[p] = body, body.copy()
    for entry in truth:
        for p, i in entry["bad_sites"]:
            excluded = set(wrong[p][i - 1:i + 2])
            wrong[p][i] = rng.choice([rank for rank in range(run.RANKS) if rank not in excluded])
    return bodies, wrong, truth


def control_census(settings, legs, nt, lengths, before):
    rng = random.Random(CONTROL_SEED)
    by_clock = design_groups(settings, legs, rng)
    clocks = tuple(by_clock)
    if not clocks:
        return {}, []
    packets = []
    for i in range(24):
        clock = clocks[i % len(clocks)]
        offerings = by_clock[clock]
        design = offerings[(i // len(clocks)) % len(offerings)]
        bodies, wrong, truth = make_packet(design, legs, lengths, nt, rng)
        positive = evaluate(bodies, settings, legs, nt)
        negative = evaluate(wrong, settings, legs, nt)
        passed = positive["score"] == 2 and {t["key"] for t in truth} <= set(positive["hits"])
        packets.append({"bodies": bodies, "wrong": wrong, "truth": truth, "positive": positive,
                        "negative": negative, "passed": passed})
        assert perf_counter() - before < BUDGET, "Phase control budget exhausted"
    return {clock: len(sets) for clock, sets in by_clock.items()}, packets


def main():
    before = perf_counter()
    source, _ = release.alternate_verse()
    bodies, seams = run.read_carrier()
    atlas = run.read_atlas()
    geometry = geometries(list(release.geometry_index(source, atlas, bodies, seams)))
    nt, caps, settings, legs = support_table(source, geometry)
    supported = {f"{law}/{period}": len(menu) for (law, period), menu in settings.items()}
    eye = evaluate(bodies, settings, legs, nt)
    designs, controls = control_census(settings, legs, nt, {p: len(tape) for p, tape in bodies.items()}, before)
    rng = random.Random(NULL_SEED)
    nulls = []
    for _ in range(399):
        twin = {p: release.euler_twin(tape, rng) for p, tape in bodies.items()}
        nulls.append({"bodies": twin, "result": evaluate(twin, settings, legs, nt)})
        assert perf_counter() - before < BUDGET, "Phase null budget exhausted"
    paths = (run.GENERATED / "phase-controls.json", run.GENERATED / "phase-nulls.json")
    for path, packets in zip(paths, (controls, nulls)):
        run.write_json(path, packets)
    tail = (1 + sum(n["result"]["score"] >= eye["score"] for n in nulls)) / 400
    result = {
        "geometries": len(geometry), "period_caps": caps, "logical": len(geometry) * sum(caps.values()),
        "supported": supported, "supported_sum": sum(supported.values()), "leg_patterns": len(legs),
        "eye": eye, "control_designs": designs, "positives": sum(p["passed"] for p in controls),
        "negatives": sum(bool(p["negative"]["hits"]) for p in controls),
        "null_scores": dict(Counter(n["result"]["score"] for n in nulls)), "p_inclusive": tail,
        "bulk": {path.name: {"sha256": run.digest(path), "bytes": path.stat().st_size} for path in paths},
        "runtime_seconds": perf_counter() - before,
    }
    run.write_json(run.RESULTS / "PHASE.json", result)
    headline = {key: value for key, value in result.items() if key not in ("supported", "eye")}
    headline["eye"] = {key: value for key, value in eye.items() if key != "rows"}
    print(json.dumps(headline, indent=2))


if __name__ == "__main__":
    main()
