"""Complete the periodic naming screen with anchor and forced early constraints."""

import json
import random
from collections import Counter
from time import perf_counter

from scripts.work.W069.clock_charts import (
    bit_engine,
    canonical_shapes,
    checked,
    compile_geometry,
    direct_engine,
    phase,
    placement_ok,
)
from scripts.work.W069.screen import (
    EARLY,
    STARTS,
    WIDTH,
    contract_digest,
    corpus,
    has_double,
    replace,
    write_receipt,
)


PERIODS = (*range(1, 21), None)
SEED = 20261204169
CAP_SECONDS = 900


def anchored_domains(shape, invocation, bodies, starts, period):
    anchor_glyph = bodies[0][0]
    accept = {s: [(s + offset, alias == invocation) for offset, alias in enumerate(shape)
                  if phase(s + offset, period) == 0] for s in starts}
    return tuple(sum(1 << i for i, s in enumerate(starts)
                     if all((body[t] == anchor_glyph) == equal for t, equal in accept[s]))
                 for body in bodies)


def early_avoidance(shape, invocation, bodies, period, placements):
    established = {(0, invocation, bodies[0][0])}
    established.update((phase(start + offset, period), alias, body[start + offset])
                       for body, start in zip(bodies, placements) for offset, alias in enumerate(shape))
    return not any(all((phase(start + offset, period), alias, body[start + offset]) in established
                       for offset, alias in enumerate(shape)) for body in bodies for start in EARLY)


def invocation_replay(shape, invocation, body, start, period):
    return all((body[0] == body[clock]) == (invocation == alias)
               for clock, alias in enumerate(shape, start) if phase(clock, period) == phase(0, period))


def early_replay(shape, invocation, bodies, period, placements):
    def forced(clock, alias, glyph):
        if phase(clock, period) == 0 and alias == invocation and glyph == bodies[0][0]:
            return True
        for offset, name in enumerate(shape):
            if name != alias:
                continue
            if any(phase(start + offset, period) == phase(clock, period) and row[start + offset] == glyph
                   for row, start in zip(bodies, placements)):
                return True
        return False

    for row in bodies:
        for start in EARLY:
            if all(forced(clock, name, row[clock]) for clock, name in enumerate(shape, start)):
                return False
    return True


def full_placement_replay(shape, invocation, bodies, period, placements):
    return (placement_ok(shape, bodies, placements, period)
            and all(invocation_replay(shape, invocation, body, start, period)
                    for body, start in zip(bodies, placements))
            and early_replay(shape, invocation, bodies, period, placements))


def search(shape, invocation, bodies, starts, period, geometry, check_cap):
    domains = anchored_domains(shape, invocation, bodies, starts, period)
    bit_result = bit_engine(shape, geometry, starts, check_cap, extra_domains=domains,
                            accept=lambda chosen: early_avoidance(shape, invocation, bodies, period, chosen))
    direct_result = direct_engine(shape, bodies, starts, period, check_cap, eligible=lambda i, start:
                                  invocation_replay(shape, invocation, bodies[i], start, period),
                                  accept=lambda chosen: early_replay(shape, invocation, bodies, period, chosen))
    assert (bit_result is None) == (direct_result is None)
    if bit_result is not None:
        assert full_placement_replay(shape, invocation, bodies, period, bit_result)
        assert early_avoidance(shape, invocation, bodies, period, direct_result)
    return bit_result


def controls(check_cap):
    bodies = ((30, 31, 32, 41, 42, 30, 31, 32, 43), (30, 44, 45, 46, 47, 48, 30, 31, 32))
    shape = (0, 1, 2)
    starts = (5, 6)
    for period in (1, None):
        expected = period is None
        assert placement_ok(shape, bodies, starts, period)
        assert early_avoidance(shape, 0, bodies, period, starts) == expected
        assert early_replay(shape, 0, bodies, period, starts) == expected
        geometry = compile_geometry(bodies, starts, len(shape), period)
        assert (search(shape, 0, bodies, starts, period, geometry, check_cap) is not None) == expected

    rng = random.Random(SEED)
    periods = (1, 2, 5, 6, 7, 9, 13, 16, 20, None)
    shapes = canonical_shapes(WIDTH)
    repeat_free = [partition for partition in shapes if not has_double(partition)]
    planted = []
    for case in range(16):
        period = periods[case % len(periods)]
        shape = rng.choice(repeat_free if period == 1 else shapes)
        distinct = max(shape) + 1
        invocation = distinct if case % 2 == 0 else shape[0]
        starts = ()
        while len(set(starts)) < 2:
            starts = tuple(rng.choice(STARTS) for _ in range(9))
        for attempt in range(1, 257):
            check_cap()
            charts = [rng.sample(range(83), 83) for _ in range(25 if period is None else period)]
            source = [(invocation,) + tuple(rng.randrange(distinct + 1, 83) for _ in range(4))
                      + tuple(rng.randrange(83) for _ in range(20)) for _ in starts]
            planted_sources = [replace(body, start, shape) for body, start in zip(source, starts)]
            bodies = [tuple(charts[phase(t, period)][label] for t, label in enumerate(body))
                      for body in planted_sources]
            if not any(has_double(body) for body in bodies):
                break
        else:
            raise RuntimeError("could not generate a repeat-free anchored plant")
        assert len({body[0] for body in bodies}) == 1
        assert all(not any(body[s:s + WIDTH] == shape for s in EARLY) for body in planted_sources)
        assert full_placement_replay(shape, invocation, bodies, period, starts)
        assert early_avoidance(shape, invocation, bodies, period, starts)
        geometry = compile_geometry(bodies, STARTS, WIDTH, period)
        assert search(shape, invocation, bodies, STARTS, period, geometry, check_cap) is not None
        planted.append({"case": case, "period": period, "shape": shape, "anchor_alias": invocation,
                        "starts": starts, "proposals": attempt})
    return {"seed": SEED, "planted": planted, "forced_early": "rejected",
            "unforced_early_same_glyphs": "feasible"}


def grade_period(period, bodies, geometry, coarse, check_cap):
    counts = Counter()
    extensions = 0
    examples = {}
    for shape in coarse:
        check_cap()
        distinct = max(shape) + 1
        viable_anchor_uses = 0
        for invocation in range(distinct + 1):
            witness = search(shape, invocation, bodies, STARTS, period, geometry, check_cap)
            if witness is not None:
                viable_anchor_uses += 1
                examples.setdefault(distinct, {"shape": shape, "anchor_alias": invocation, "starts": witness})
        if viable_anchor_uses:
            counts[distinct] += 1
            extensions += viable_anchor_uses
    return {"period": period, "clause_only": len(coarse), "compatible": sum(counts.values()),
            "anchor_extensions": extensions, "by_distinct_symbols": dict(sorted(counts.items())),
            "examples": examples}


def main():
    started = perf_counter()

    def check_cap():
        if perf_counter() - started > CAP_SECONDS:
            raise TimeoutError("W069 complete-period analysis reached its fixed time cap")

    protocol = contract_digest("Follow-up E fixed before running: complete the periodic-chart bounds")
    control = None
    results = []
    status = "complete"
    try:
        control = controls(check_cap)
        rows, _ = corpus()
        bodies = tuple(row[1:] for row in rows)
        assert len({body[0] for body in bodies}) == 1
        shapes = canonical_shapes(WIDTH)
        assert sum(len(set(shape)) + 1 for shape in shapes) == 877
        cached = None
        for period in PERIODS:
            if period is not None and period < 16:
                geometry = compile_geometry(bodies, STARTS, WIDTH, period)
                coarse = [shape for shape in shapes if checked(shape, geometry, bodies, STARTS,
                                                              period, check_cap) is not None]
            else:
                if cached is None:
                    geometry = compile_geometry(bodies, STARTS, WIDTH, None)
                    coarse = [shape for shape in shapes if checked(shape, geometry, bodies, STARTS,
                                                                  None, check_cap) is not None]
                    cached = geometry, coarse
                geometry, coarse = cached
            results.append(grade_period(period, bodies, geometry, coarse, check_cap))
    except TimeoutError:
        status = "time_capped"

    receipt = {"contract_sha256": protocol, "status": status, "settings": {"periods": PERIODS,
               "clause_partitions_per_period": 203, "anchor_extensions_per_period_before_pruning": 877,
               "width": WIDTH, "starts_inclusive": [STARTS.start, STARTS.stop - 1],
               "time_cap_seconds": CAP_SECONDS}, "controls": control, "results": results,
               "runtime_seconds": perf_counter() - started}
    write_receipt("periodic_extent.json", receipt)
    print(json.dumps({"status": status, "compatible": [[r["period"], r["compatible"]] for r in results],
                      "seconds": receipt["runtime_seconds"]}))


if __name__ == "__main__":
    main()
