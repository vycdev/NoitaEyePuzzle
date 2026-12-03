"""Bound the common additive chart with independent initial body phases."""

import json
import random
import resource
import sys
import time
from functools import lru_cache
from itertools import product
from pathlib import Path

from clock import prefix_shuffle
from replay import all_starts
from screen import (
    ARMS, NOTE, PERIODS, ROOT, WIDTH, digest, no_double, read_inputs, scan,
    summarize, utc, write_receipt,
)

SEED = 20262973180
CONTROL_PERIODS = (65, 69, 73, 77, 82)


class PeriodBudget(Exception):
    """The declared per-period budget elapsed."""


class Budget:
    def __init__(self, seconds):
        self.deadline = time.process_time() + seconds
        self.checks = 0

    def tick(self):
        self.checks += 1
        if self.checks % 128 == 0 and time.process_time() >= self.deadline:
            raise PeriodBudget


def direct_replay(bodies, period, scale, origins, prime, width):
    groups = [set() for _ in range(period)]
    for body, origin in zip(bodies, origins):
        for index, value in enumerate(body):
            groups[(index + origin) % period].add(scale * value % prime)
    return all(all_starts(group, width, prime) for group in groups)


def starts_search(bodies, period, scale, prime, width, budget):
    full = (1 << prime) - 1
    masks = tuple(sum(1 << ((value - i) % prime) for i in range(width)) for value in range(prime))
    charts = []
    for body in bodies:
        spaces = [full] * period
        for position, rank in enumerate(body):
            spaces[position % period] &= masks[scale * rank % prime]
        if not all(spaces):
            return None
        charts.append(tuple(spaces))

    anchor = max(range(len(bodies)), key=lambda index: len(bodies[index]))
    def rotations(chart):
        return [(jump, chart[-jump:] + chart[:-jump]) for jump in range(period)]

    def choose(choices, common, assignments):
        if not choices:
            return dict(assignments)
        filtered = []
        for index, options in choices:
            remaining = []
            for origin, shifted in options:
                budget.tick()
                if all(a & b for a, b in zip(common, shifted)):
                    remaining.append((origin, shifted))
            if not remaining:
                return None
            filtered.append((index, remaining))
        index, options = min(filtered, key=lambda row: len(row[1]))
        rest = [item for item in filtered if item[0] != index]
        for origin, shifted in options:
            child = tuple(a & b for a, b in zip(common, shifted))
            result = choose(rest, child, assignments + [(index, origin)])
            if result is not None:
                return result
        return None

    choices = [(index, rotations(chart)) for index, chart in enumerate(charts) if index != anchor]
    solution = choose(choices, charts[anchor], [(anchor, 0)])
    return None if solution is None else [solution[index] for index in range(len(bodies))]


@lru_cache(maxsize=250000)
def bitset_gap(prime, points):
    if not points:
        return 0
    bit = points & -points
    left = bit.bit_length() - 1
    previous = left
    largest = 0
    points ^= bit
    while points:
        bit = points & -points
        following = bit.bit_length() - 1
        largest = max(largest, following - previous)
        previous = following
        points ^= bit
    return prime + 1 - max(largest, left + prime - previous)


def gap_search(bodies, period, scale, prime, width, budget):
    # This route builds residue sets instead of intervals, and uses a fixed body
    # order. A different anchor removes agreement through the same gauge choice.
    charts = []
    for body in bodies:
        groups = [sum(1 << value for value in {scale * rank % prime for rank in body[j::period]})
                  for j in range(period)]
        if any(bitset_gap(prime, points) > width for points in groups):
            return None
        charts.append(groups)

    descending = sorted(range(len(bodies)), key=lambda i: (len(bodies[i]), i), reverse=True)
    order = descending[1:2] + descending[:1] + descending[2:]
    first = order[0]

    def extend(depth, groups, assignments):
        if depth == len(order):
            return dict(assignments)
        index = order[depth]
        for origin in range(period):
            budget.tick()
            merged = []
            for phase, present in enumerate(groups):
                together = present | charts[index][(phase - origin) % period]
                if together != present and bitset_gap(prime, together) > width:
                    break
                merged.append(together)
            if len(merged) == period:
                candidate = extend(depth + 1, merged, assignments + [(index, origin)])
                if candidate is not None:
                    return candidate
        return None

    solution = extend(1, charts[first], [(first, 0)])
    return None if solution is None else [solution[index] for index in range(len(bodies))]


def tiny_checks(rng):
    output = {"settings": 0, "feasible": 0}
    for prime in (3, 5, 7):
        for _ in range(48):
            local = random.Random(rng.getrandbits(64))
            period = local.randint(2, 4)
            count = local.randint(2, 4)
            bodies = [[local.randrange(prime) for _ in range(local.randrange(period, period * 2 + 1))]
                      for _ in range(count)]
            scale = local.randrange(1, prime)
            for width in range(1, prime + 1):
                expected = any(direct_replay(bodies, period, scale, (0, *tail), prime, width)
                               for tail in product(range(period), repeat=count - 1))
                for search in (starts_search, gap_search):
                    witness = search(bodies, period, scale, prime, width, Budget(9))
                    assert expected == (witness is not None)
                    if witness is not None:
                        assert direct_replay(bodies, period, scale, witness, prime, width)
                output["settings"] += 1
                output["feasible"] += expected
    return output


def plant(lengths, period, seed):
    rng = random.Random(seed)
    scale = rng.randrange(1, 83)
    inverse = pow(scale, -1, 83)
    origins = rng.sample(range(period), len(lengths))
    key = [rng.randrange(83) for _ in range(period)]
    for origin in origins:
        key[origin] = (66 * scale - rng.randrange(WIDTH)) % 83
    bodies = []
    for length, origin in zip(lengths, origins):
        body = [66]
        for index in range(1, length):
            offset = key[(index + origin) % period]
            glyphs = [(inverse * (plain + offset)) % 83 for plain in range(WIDTH)]
            body.append(rng.choice([glyph for glyph in glyphs if glyph != body[-1]]))
        assert no_double(body)
        assert all((scale * glyph - key[(index + origin) % period]) % 83 < WIDTH
                   for index, glyph in enumerate(body))
        bodies.append(body)
    return bodies, scale, origins


def plant_checks(lengths, rng):
    output = []
    for period in (65, 73, 82):
        for case in range(2):
            seed = rng.getrandbits(64)
            bodies, scale, origins = plant(lengths, period, seed)
            for trim in ARMS.values():
                framed = [body[trim:] for body in bodies]
                assert direct_replay(framed, period, scale, [o + trim for o in origins], 83, WIDTH)
                for search in (starts_search, gap_search):
                    witness = search(framed, period, scale, 83, WIDTH, Budget(9))
                    assert witness is not None and direct_replay(framed, period, scale, witness, 83, WIDTH)
            output.append({"period": period, "case": case, "seed": seed})
    return output


def first_support(search, bodies, period, width, budget):
    for scale in range(1, 42):
        witness = search(bodies, period, scale, 83, width, budget)
        if witness is not None:
            return scale, witness
    return None


def bracket(bodies, physical, period, local, pooled):
    clock = time.process_time()
    budget = Budget(9)
    lower = min(map(max, local))
    upper = min(pooled)
    best = (pooled.index(upper) + 1, [0] * len(bodies))
    initial = [lower, upper]
    searches = []
    stage = "primary"
    try:
        # Keep some of the per-period budget for the independent lower check.
        while lower < upper:
            width = (lower + upper) // 2
            witness = first_support(starts_search, bodies, period, width, budget)
            searches.append([width, witness is not None])
            if witness is None:
                lower = width + 1
            else:
                upper, best = width, witness
        stage = "independent"
        assert first_support(gap_search, physical, period, upper - 1, budget) is None
        checked_lower = upper
    except PeriodBudget:
        checked_lower = initial[0]
    assert direct_replay(physical, period, best[0], best[1], 83, upper)
    return {"period": period, "initial_bounds": initial, "certified_bounds": [checked_lower, upper],
            "primary_lower": lower, "capped_at": None if checked_lower == upper else stage,
            "thresholds": searches, "rotation_checks": budget.checks,
            "cpu_seconds": round(time.process_time() - clock, 3)}


def main():
    _, hard = resource.getrlimit(resource.RLIMIT_CPU)
    resource.setrlimit(resource.RLIMIT_CPU, (600, hard))
    start, clock = utc(), time.perf_counter()
    note = NOTE.read_text()
    protocol = note.split("### Follow-up — shared chart", 1)[1]
    protocol = protocol.split("\n### Follow-up", 1)[0].split("\n## What was run", 1)[0]
    rng = random.Random(SEED)
    tiny = tiny_checks(rng)
    print(f"Tiny widths: {tiny}", flush=True)
    bodies, physical, _, provenance = read_inputs()
    controls = plant_checks(list(map(len, bodies)), rng)
    nulls = []
    for prefix in (1, 24):
        seed = rng.getrandbits(64)
        packet, proposal = prefix_shuffle(bodies, prefix, seed)
        frames = {}
        for frame, trim in ARMS.items():
            framed = [body[trim:] for body in packet]
            local, pooled = scan(framed, CONTROL_PERIODS)
            frames[frame] = [bracket(framed, framed, p, a, b)
                             for p, a, b in zip(CONTROL_PERIODS, local, pooled)]
        nulls.append({"prefix": prefix, "seed": seed, **proposal, "frames": frames})
        print(f"Finished prefix {prefix} matched origins control", flush=True)

    original_bytes = (ROOT / "results/work/W180/intervals.json").read_bytes()
    baseline = json.loads(original_bytes)["eye"]
    results = {}
    for frame, trim in ARMS.items():
        framed = [body[trim:] for body in bodies]
        replay = [body[trim:] for body in physical]
        row = baseline[frame]
        results[frame] = [
            bracket(framed, replay, p, local, pooled)
            for p, local, pooled in zip(PERIODS, row["local_by_period_scale_body"],
                                       row["pooled_by_period_scale"])
        ]
        print(f"Finished independently verified origin trials for {frame}", flush=True)

    paths = (Path(__file__), Path(__file__).with_name("screen.py"),
             Path(__file__).with_name("replay.py"), Path(__file__).with_name("clock.py"))
    receipt = {"start_utc": start, "end_utc": utc(), "seed": SEED, "inputs": provenance,
               "python": sys.version.split()[0], "baseline_sha256": digest(original_bytes),
               "protocol_sha256": digest(protocol.strip().encode()),
               "sources_sha256": {path.name: digest(path.read_bytes()) for path in paths},
               "wall_seconds": round(time.perf_counter() - clock, 3),
               "cpu_seconds": round(time.process_time(), 3),
               "tiny": tiny, "nulls": nulls, "plants": controls, "eye": results}
    print(f"Receipt bytes: {write_receipt('origins.json', receipt)}")


if __name__ == "__main__":
    main()
