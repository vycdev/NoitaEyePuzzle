"""Fresh direct equality-lock positives and matched rival controls for W442."""

import argparse
import json
import random
import time
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from itertools import product

from followups import (DRAWS, SEEDS, Contrasts, alternate_case, collect_reference,
                       construct, primary_counts, tail)
from replay import independent_panels, parse_csv
from screen import DIGITS, MESSAGES, NAMES, RESULTS, load, make_rule, write

N = 24
CAP = 4096


@dataclass(frozen=True)
class Lock:
    a: int
    b: int
    d: int
    e: int
    direction: int

    def serial(self, digit):
        return Lock(self.a, self.b, digit, digit, self.direction)

    def coordinates(self):
        return self.a, self.b


def admissible(lock, by_site, remaining):
    a, b = by_site[lock.a], by_site[lock.b]
    assert a != b
    pool1, pool2 = remaining[a], remaining[b]
    return [(i, j) for i, j in product(range(len(pool1)), range(len(pool2)))
            if pool1[i] != pool2[j] and DIGITS[pool1[i]][lock.d] == DIGITS[pool2[j]][lock.e]]


def pools(panel):
    return ({i: k for k, ix in enumerate(panel.buckets) for i in ix},
            [[panel.labels[i] for i in ix] for ix in panel.buckets])


def disjoint(edges, need, balanced):
    if need == 0:
        return ()
    if len(edges) < need or len({site for e in edges for site in e.coordinates()}) < 2 * need:
        return None

    def place(candidates, remaining, taken, per_direction):
        if not remaining:
            return taken
        if len(candidates) < remaining or len({v for e in candidates for v in e.coordinates()}) < 2 * remaining:
            return None
        if balanced and any(sum(e.direction == d for e in candidates) < need // 2 - per_direction[d]
                            for d in (0, 1)):
            return None
        for i, lock in enumerate(candidates):
            if balanced and per_direction[lock.direction] == need // 2:
                continue
            used = set(lock.coordinates())
            nxt = tuple(e for e in candidates[i + 1:] if used.isdisjoint(e.coordinates()))
            orientation = list(per_direction)
            orientation[lock.direction] += 1
            found = place(nxt, remaining - 1, taken + (lock,), orientation)
            if found is not None:
                return found
        return None

    return place(tuple(edges), need, (), (0, 0))


def horizontal_schedules(layouts, rng, digit):
    schedules = []
    for layout in layouts:
        panel = layout.tape
        index, avail = pools(panel)
        possible = []
        for a, b, orient, codes, _ in layout.horizontal:
            d, e = divmod(codes[0], 3)
            lock = Lock(a, b, d, e, orient)
            if admissible(lock, index, avail) and admissible(lock.serial(digit), index, avail):
                possible.append(lock)
        rng.shuffle(possible)
        four = disjoint(possible, 4, balanced=True)
        if four is None:
            two = disjoint(possible, 2, balanced=True)
        else:
            opposite = next(e for e in four if e.direction != four[0].direction)
            two = (four[0], opposite)
        schedules.append({2: two, 4: four})
    return schedules


def diagonal_schedules(layouts, rng):
    scheduled = []
    for layout in layouts:
        index, avail = pools(layout.half)
        edges = [Lock(a, b, d, e, int(right)) for a, b, d, e, _, right in layout.diagonal]
        possible = [edge for edge in edges if admissible(edge, index, avail)]
        rng.shuffle(possible)
        for k in range(min(6, len(possible)), -1, -1):
            locks = disjoint(possible, k, balanced=False)
            if locks is not None:
                scheduled.append(locks)
                break
    return scheduled


def draw(panel, locks, rng):
    if locks is None:
        return None, 0
    by_site, original = pools(panel)
    pinned = {v for lock in locks for v in lock.coordinates()}
    fill = [[v for v in ix if v not in pinned] for ix in panel.buckets]
    for attempt in range(1, CAP + 1):
        remaining = [v.copy() for v in original]
        tape = panel.labels[:]
        for lock in locks:
            choices = admissible(lock, by_site, remaining)
            if not choices:
                break
            i, j = rng.choice(choices)
            tape[lock.a] = remaining[by_site[lock.a]].pop(i)
            tape[lock.b] = remaining[by_site[lock.b]].pop(j)
        else:
            for locs, values in zip(fill, remaining):
                rng.shuffle(values)
                for loc, value in zip(locs, values):
                    tape[loc] = value
            if all(a != b for a, b in zip(tape, tape[1:])):
                return tape, attempt
    return None, CAP


def decode_digit(value, index):
    return (value // (5 ** (2 - index))) % 5


def audit(source, tape, schedule, ref, csv):
    # The replay representation is derived from the CSV source, including the mask.
    assert ref.tape == source.labels and ref.mask == source.protected
    assert len({i for e in schedule for i in e.coordinates()}) == 2 * len(schedule)
    assert all(tape[i] == ref.tape[i] for i in ref.mask)
    assert all(a != b for a, b in zip(tape[1:], tape))
    for ix in source.buckets:
        kinds = {csv[i][:2] for i in ix}
        assert len(kinds) == 1
        assert Counter(tape[i] for i in ix) == Counter(ref.tape[i] for i in ix)
    for lock in schedule:
        assert tape[lock.a] != tape[lock.b]
        a = decode_digit(tape[lock.a], lock.d)
        b = decode_digit(tape[lock.b], lock.e)
        assert a == b


def packet(panels, schedules, seed, refs, csv):
    rng = random.Random(seed)
    layouts, evidence = [], []
    for panel, locks, reference in zip(panels, schedules, refs):
        tape, attempts = draw(panel, locks, rng)
        layouts.append(tape)
        if tape is not None:
            audit(panel, tape, locks, reference, csv[panel.name])
        pairs = [] if locks is None else [
            [x.a, x.b, x.d, x.e, x.direction,
             None if tape is None else tape[x.a], None if tape is None else tape[x.b]] for x in locks]
        evidence.append({"panel": panel.name, "status": ("unavailable" if locks is None else
                                                         "capped" if tape is None else "verified"),
                         "attempts": attempts, "locks": pairs})
    return (layouts if all(t is not None for t in layouts) else None), evidence


def judge_horizontal(metric, rule, primary, t):
    rows = metric.totals(t)
    h = list(map(primary_counts, rows))
    selected, x, y = rule.pick(*h)
    p = tail(primary, y)
    return {"selected_rank": selected + 1, "counts": h, "inclusive_tail": float(p),
            "excess_rates": rule.score(h), "call": x > 0 and y > 0 and p <= Fraction(1, 20)}


def run(utc):
    started = time.perf_counter()
    panels = load()
    e = json.loads((RESULTS / "eye.json").read_bytes())
    ref, _ = independent_panels(e)
    csv = parse_csv()
    rows = json.loads(MESSAGES.read_bytes())["messages"]
    layouts = [construct(panel, rows[name]) for panel, name in zip(panels, NAMES)]
    half_panels = [p.half for p in layouts]
    metric = Contrasts(layouts)
    rule = make_rule(panels)
    references = json.loads((RESULTS / "followups.json").read_bytes())["references"]
    base, a = collect_reference(metric, rule, SEEDS[0], False)
    half, b = collect_reference(metric, rule, SEEDS[1], True)
    assert [a, b] == references
    cases = []
    for i in range(N):
        digit = i % 2
        schedule = horizontal_schedules(layouts, random.Random(44215000 + i), digit)
        diag = diagonal_schedules(layouts, random.Random(44215100 + i))
        t, witness = packet(panels, [()] * 9, 44218000 + i, ref, csv)
        assert t is not None
        blind = {"diagnostic": judge_horizontal(metric, rule, base["primary"], t), "witness": witness}
        doses = []
        for d in (2, 4):
            candidate = [p[d] for p in schedule]
            rival = [None if locks is None else tuple(lock.serial(digit) for lock in locks)
                     for locks in candidate]
            arms = []
            for layouts_here, order, seed in ((panels, candidate, 44216000 + 100 * d + i),
                                              (panels, rival, 44217000 + 100 * d + i)):
                t, witness = packet(layouts_here, order, seed, ref, csv)
                diag_h = None if t is None else judge_horizontal(metric, rule, base["primary"], t)
                arms.append({"seed": seed, "diagnostic": diag_h, "witness": witness})
            doses.append({"locks_per_panel": d, "facing": arms[0], "serial": arms[1]})
        diag_rows = []
        for locks, seed in ((diag, 44218100 + i), ([()] * 9, 44218200 + i)):
            t, witness = packet(half_panels, locks, seed, ref, csv)
            diag_d = None if t is None else alternate_case(metric.totals(t), metric, base, half)
            diag_rows.append({"seed": seed, "diagnostic": diag_d, "witness": witness})
        cases.append({"case": i, "serial_digit": digit, "blind": blind, "doses": doses,
                      "diagonal": diag_rows[0], "diagonal_blind": diag_rows[1]})
    results = []
    blind_calls = sum(c["blind"]["diagnostic"]["call"] for c in cases)
    for idx, d in enumerate((2, 4)):
        arms = [c["doses"][idx] for c in cases]
        facing = [arm["facing"]["diagnostic"] for arm in arms]
        serial = [arm["serial"]["diagnostic"] for arm in arms]
        hits = sum(v is not None and v["call"] and v["selected_rank"] == 1 for v in facing)
        rivals = sum(v is not None and v["call"] for v in serial)
        results.append({"dose": d, "facing_calls": hits, "serial_calls": rivals, "blind_calls": blind_calls,
                        "completed_facing": sum(v is not None for v in facing),
                        "completed_serial": sum(v is not None for v in serial),
                        "qualified": hits >= 18 and rivals <= 2 and blind_calls <= 2})
    diag_hits = sum(c["diagonal"]["diagnostic"] is not None and c["diagonal"]["diagnostic"]["diagonal_call"]
                    for c in cases)
    diag_blind = sum(c["diagonal_blind"]["diagnostic"] is not None
                     and c["diagonal_blind"]["diagnostic"]["diagonal_call"] for c in cases)
    diag_summary = {"positive_calls": diag_hits, "blind_calls": diag_blind,
                    "complete_positives": sum(c["diagonal"]["diagnostic"] is not None for c in cases),
                    "qualified": diag_hits >= 18 and diag_blind <= 2}
    write("locked", {"utc": utc, "draws_per_reference": DRAWS, "per_panel_cap": CAP,
                     "references": [a, b], "horizontal_summary": results,
                     "diagonal_summary": diag_summary, "cases": cases}, started)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True)
    run(parser.parse_args().utc)
