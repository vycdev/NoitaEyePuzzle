#!/usr/bin/env python3
"""Replay the literal W281 pair with reusable phase-specific charts."""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import product
import json
import random
from time import perf_counter

import inputs
import replay
from restarts import trail
from screen import DECOY_SEED, Frame, N_SHUFFLES, SOURCE, SPACES, decoys, encoding, utc


PERIODS = range(2, 15)
TRAIL_SEED = 20261204283
PLANT_SEED = 281903
OUT = inputs.ROOT / "results/work/W281/periodic.json"


@dataclass(frozen=True)
class Plan:
    period: int
    clock: str
    cut: int
    phases: tuple
    tags: tuple
    head_checks: tuple
    tail_checks: tuple
    forecast: tuple
    forecast_tags: int

    @property
    def eligible(self):
        return len(self.forecast) >= 6 and self.forecast_tags >= 3


def build(tags, cut, gap, period, clock):
    observed_slots = [i + (gap if clock == "physical" and i >= cut else 0)
                      for i in range(len(tags))]
    phases = tuple(slot % period for slot in observed_slots)
    representatives = defaultdict(dict)
    needed_equals = [[], []]
    needed_differs = [[], []]
    forecasts = []
    for i, (tag, phase) in enumerate(zip(tags, phases)):
        bank = representatives[phase]
        segment = int(i >= cut)
        if tag in bank:
            j = bank[tag]
            needed_equals[segment].append((j, i, True))
            if segment and j < cut and tag[0] != " ":
                forecasts.append(i)
        else:
            needed_differs[segment].extend((j, i, False) for j in bank.values())
            bank[tag] = i
    return Plan(period, clock, cut, phases, tags,
                tuple(needed_equals[0] + needed_differs[0]),
                tuple(needed_equals[1] + needed_differs[1]),
                tuple(forecasts), len({tags[i] for i in forecasts}))


def check(glyphs, comparisons):
    for i, j, equal in comparisons:
        if (glyphs[i] == glyphs[j]) != equal:
            return False
    return True


def oracle(tags, cut, observed, slots, period):
    def signature(values):
        return tuple(values.index(value) for value in values)

    head_exact = full_exact = True
    forecasts = []
    for residue in range(period):
        indices = [i for i, slot in enumerate(slots) if slot % period == residue]
        head = sum(i < cut for i in indices)
        tag_pattern = signature([tags[i] for i in indices])
        glyph_pattern = signature([observed[i] for i in indices])
        full_exact &= tag_pattern == glyph_pattern
        head_exact &= tag_pattern[:head] == glyph_pattern[:head]
        forecasts.extend(i for i in indices if i >= cut and tags[i][0] != " "
                         and any(tags[i] == tags[j] for j in indices[:head]))
    return head_exact, full_exact, tuple(sorted(forecasts))


def verify(plan, glyphs, positions, h, exact):
    slots = [pos - positions[0] for pos in positions] if plan.clock == "physical" else range(len(positions))
    assert tuple(slot % plan.period for slot in slots) == plan.phases
    assert oracle(plan.tags, plan.cut, glyphs, slots, plan.period) == (h, exact, plan.forecast)


def tiny_controls():
    cases = 0
    for size in range(2, 6):
        split = size // 2
        for chars in product("AB", repeat=size):
            tags = replay.tags(chars, True)
            for gap, period in product((0, 1), PERIODS):
                frame = Frame("E1", False, 24, gap, split, size - split)
                for clock in (("text", "physical") if gap else ("text",)):
                    plan = build(tags, split, gap, period, clock)
                    for glyphs in product((0, 1), repeat=size):
                        head = check(glyphs, plan.head_checks)
                        exact = head and check(glyphs, plan.tail_checks)
                        verify(plan, glyphs, frame.positions(), head, exact)
                        cases += 1
    return cases


def plant_controls():
    rng = random.Random(PLANT_SEED)
    counts = Counter()
    for spaces, gap, period in product(SPACES, (0, 1), PERIODS):
        tags, cut, tail = encoding(SOURCE, spaces, "tagged")
        for clock in (("text", "physical") if gap else ("text",)):
            plan = build(tags, cut, gap, period, clock)
            frame = Frame("E1", spaces, 24, gap, cut, tail)
            counts["plants"] += 1
            while True:
                phase_tags = dict.fromkeys(zip(plan.phases, tags))
                ranks = {phase: rng.sample(range(83), 83) for phase in range(period)}
                chart = {key: ranks[key[0]].pop() for key in phase_tags}
                glyphs = tuple(chart[key] for key in zip(plan.phases, tags))
                marker = next(g for g in range(83) if g not in (glyphs[cut - 1], glyphs[cut]))
                physical = glyphs[:cut] + (marker,) * gap + glyphs[cut:]
                if all(a != b for a, b in zip(physical, physical[1:])):
                    break
            assert check(glyphs, plan.head_checks) and check(glyphs, plan.tail_checks)
            verify(plan, glyphs, frame.positions(), True, True)
            counts["eligible"] += plan.eligible
            if period == 7:
                counts["seven_eligible"] += plan.eligible

            edited = list(glyphs)
            if plan.forecast:
                k = plan.forecast[0]
                phase = plan.phases[k]
                edited[k] = next(g for g in range(83)
                                 if g not in {glyph for (p, _), glyph in chart.items() if p == phase})
                head = True
            else:
                a, b, _ = plan.head_checks[0]
                edited[b] = (glyphs[a] + 1) % 83 if tags[a] == tags[b] else glyphs[a]
                head = False
            assert check(edited, plan.head_checks) == head
            assert not (head and check(edited, plan.tail_checks))
            verify(plan, edited, frame.positions(), head, False)
            counts["mutations_rejected"] += 1
    assert counts["seven_eligible"] > 0
    return counts


def menus(frames, source):
    lengths = {(f.spaces, f.gap, f.cut, f.tail_length) for f in frames}
    menus = {}
    for spaces, gap, cut, tail in lengths:
        tags, h, t = encoding(source, spaces, "tagged")
        assert (h, t) == (cut, tail)
        menus[spaces, gap] = [
            build(tags, cut, gap, period, clock) for period in PERIODS
            for clock in (("text", "physical") if gap else ("text",))
        ]
    return menus


def score(frames, packets, plans, *, audit=False):
    counts = defaultdict(Counter)
    hits = []
    for frame in frames:
        body = packets[frame.panel]
        glyphs = body[frame.start:frame.seam] + body[frame.tail_start:frame.tail_start + frame.tail_length]
        positions = frame.positions() if audit else ()
        for plan in plans[frame.spaces, frame.gap]:
            count = counts[plan.period]
            count["evaluated"] += 1
            count["eligible"] += plan.eligible
            h = check(glyphs, plan.head_checks)
            exact = h and check(glyphs, plan.tail_checks)
            count["head_exact"] += h
            count["pair_exact"] += exact
            count["qualified"] += exact and plan.eligible
            if audit or exact:
                verify(plan, glyphs, positions or frame.positions(), h, exact)
            if exact:
                hits.append({
                    "panel": frame.panel, "start": frame.start, "gap": frame.gap,
                    "spaces": frame.spaces, "period": plan.period, "clock": plan.clock,
                    "forecast_cells": len(plan.forecast), "forecast_tags": plan.forecast_tags,
                    "qualified": plan.eligible,
                })
    return dict(counts), hits


def aggregates(counts):
    result = Counter()
    for row in counts.values():
        result.update(row)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preflight", action="store_true", help="run only target-free sanity checks")
    args = parser.parse_args()
    started = utc()
    clock = perf_counter()
    tiny = tiny_controls()
    plants = plant_controls()
    if args.preflight:
        print(f"W281 periodic preflight passed {tiny} tiny checks and {plants['plants']} plants", utc())
        return
    receipts, messages, atlas, physical = inputs.load()
    _, checked, _ = replay.coordinates(messages, atlas)
    assert physical == checked
    bodies = {p: tuple(cell["value"] for cell in cells) for p, cells in checked.items()}
    frames = []
    for panel, body in bodies.items():
        for spaces in SPACES:
            _, h, t = encoding(SOURCE, spaces, "tagged")
            for gap in (0, 1):
                frames.extend(Frame(panel, spaces, i, gap, h, t)
                              for i in range(inputs.MASK, len(body) - h - t - gap + 1))
    plans = menus(frames, SOURCE)
    eye_counts, eye_hits = score(frames, bodies, plans, audit=True)
    eye_total = aggregates(eye_counts)

    source_null = []
    for source, _ in decoys(random.Random(DECOY_SEED)):
        counts, _ = score(frames, bodies, menus(frames, source))
        source_null.append(aggregates(counts))
    trail_null = []
    rng = random.Random(TRAIL_SEED)
    for _ in range(N_SHUFFLES):
        draw = {p: trail(body, rng) for p, body in bodies.items()}
        counts, _ = score(frames, draw, plans)
        trail_null.append(aggregates(counts))
    tails = {label: (1 + sum(r["qualified"] >= eye_total["qualified"] for r in results))
             / (len(results) + 1)
             for label, results in (("source", source_null), ("trail", trail_null))}
    report = {
        "started_utc": started, "ended_utc": utc(), "wall_seconds": perf_counter() - clock,
        "inputs": receipts, "tiny_checks": tiny, "plants": plants, "plant_seed": PLANT_SEED,
        "per_period": eye_counts, "eye_total": eye_total, "exact_hits": eye_hits,
        "source_null": source_null, "source_seed": DECOY_SEED,
        "trail_null": trail_null, "trail_seed": TRAIL_SEED, "tails": tails,
    }
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in ("tiny_checks", "plants", "eye_total", "tails",
                                                   "wall_seconds")}, indent=2))


if __name__ == "__main__":
    main()

