"""Check phase-dependent clause compatibility without estimating any Eye charts."""

import json
import random
from collections import Counter
from functools import lru_cache
from itertools import chain, combinations, product
from time import perf_counter

from scripts.work.W069.screen import (
    PROPOSAL_CAP,
    SHUFFLED,
    STARTS,
    WIDTH,
    clock_null,
    contract_digest,
    corpus,
    has_double,
    replace,
    write_receipt,
)


PERIODS = (1, 2, 3, 4, 5, 6, None)
CONTROL_SEED = 20261203969
INVARIANCE_SEED = 20261204069
CAP_SECONDS = 480


def canonical_shapes(width):
    def extend(prefix, aliases):
        if len(prefix) == width:
            yield prefix
            return
        for symbol in range(aliases + 1):
            yield from extend(prefix + (symbol,), max(aliases, symbol + 1))

    return tuple(extend((), 0))


def phase(clock, period):
    return clock if period is None else clock % period


def compile_geometry(bodies, starts, width, period):
    bits = [[0] * width for _ in range(width)]
    for k, (a, b) in enumerate(combinations(range(width), 2)):
        bits[a][b] = bits[b][a] = 1 << k
    overlaps = {(s, t): tuple((a, b, bits[a][b]) for a in range(width) for b in range(width)
                             if phase(s + a, period) == phase(t + b, period))
                for s in starts for t in starts}

    def requirements(left, right, s, t):
        eq = ne = 0
        for a, b, bit in overlaps[s, t]:
            if left[s + a] == right[t + b]:
                eq |= bit
            elif bit:
                ne |= bit
            else:
                return None
        return None if eq & ne else (eq, ne)

    single = tuple(tuple(requirements(body, body, s, s) for s in starts) for body in bodies)
    paired = {(i, j): tuple(tuple(requirements(bodies[i], bodies[j], s, t) for t in starts) for s in starts)
              for i, j in combinations(range(len(bodies)), 2)}
    return single, paired


def bit_indices(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def bit_engine(shape, geometry, starts, check_cap, extra_domains=None, accept=None):
    single, paired = geometry
    equal = sum(1 << k for k, (a, b) in enumerate(combinations(shape, 2)) if a == b)

    def fits(requirement):
        return requirement is not None and equal & requirement[0] == requirement[0] and not equal & requirement[1]

    domains = [sum(1 << i for i, req in enumerate(row) if fits(req)) for row in single]
    if extra_domains is not None:
        domains = [base & extra for base, extra in zip(domains, extra_domains)]
    if not all(domains):
        return None
    allowed = {}
    for (i, j), grid in paired.items():
        left = [0] * len(starts)
        right = [0] * len(starts)
        for a in bit_indices(domains[i]):
            for b in bit_indices(domains[j]):
                if fits(grid[a][b]):
                    left[a] |= 1 << b
                    right[b] |= 1 << a
        allowed[i, j] = left
        allowed[j, i] = right

    def visit(remaining):
        check_cap()
        changed = True
        while changed:
            changed = False
            for (i, j), adjacent in allowed.items():
                prior = remaining[i]
                kept = sum(1 << a for a in bit_indices(prior) if adjacent[a] & remaining[j])
                if not kept:
                    return None
                if kept != prior:
                    remaining[i] = kept
                    changed = True

        undecided = [i for i, mask in enumerate(remaining) if mask & (mask - 1)]
        if not undecided:
            chosen = tuple(starts[mask.bit_length() - 1] for mask in remaining)
            if len(set(chosen)) > 1 and (accept is None or accept(chosen)):
                return chosen
            return None
        i = min(undecided, key=lambda index: (bin(remaining[index]).count("1"), index))
        for a in bit_indices(remaining[i]):
            narrowed = remaining.copy()
            narrowed[i] = 1 << a
            witness = visit(narrowed)
            if witness is not None:
                return witness
        return None

    return visit(domains)


def direct_engine(shape, bodies, starts, period, check_cap, eligible=None, accept=None):
    def cells(body, start):
        offsets = enumerate(shape)
        return tuple((phase(start + offset, period), symbol, body[start + offset])
                     for offset, symbol in offsets)

    sites = [{start: cells(body, start) for start in starts} for body in bodies]

    def agrees(left, right):
        return (left[0] != right[0]) or ((left[1] == right[1]) == (left[2] == right[2]))

    @lru_cache(maxsize=None)
    def compatible(i, s, j, t):
        return all(agrees(a, b) for a in sites[i][s] for b in sites[j][t])

    remaining = {i: tuple(s for s in starts if compatible(i, s, i, s) and
                          (eligible is None or eligible(i, s))) for i in range(len(bodies))}
    chosen = {}

    def visit(domains):
        check_cap()
        if not domains:
            ordered = tuple(chosen[i] for i in range(len(bodies)))
            if len(set(ordered)) > 1 and (accept is None or accept(ordered)):
                return ordered
            return None
        i = min(domains, key=lambda j: (len(domains[j]), -j))
        for s in reversed(domains[i]):
            next_domains = {j: tuple(t for t in options if compatible(i, s, j, t))
                            for j, options in domains.items() if j != i}
            if all(next_domains.values()):
                chosen[i] = s
                witness = visit(next_domains)
                if witness is not None:
                    return witness
                del chosen[i]
        return None

    return visit(remaining)


def placement_ok(shape, bodies, placements, period):
    if len(set(placements)) < 2:
        return False
    groups = {}
    for body, start in zip(bodies, placements):
        for offset, alias in enumerate(shape):
            clock = start + offset
            groups.setdefault(phase(clock, period), []).append((alias, body[clock]))
    return all((a == b) == (x == y) for group in groups.values() for (a, x), (b, y) in combinations(group, 2))


def checked(shape, geometry, bodies, starts, period, check_cap):
    bit = bit_engine(shape, geometry, starts, check_cap)
    direct = direct_engine(shape, bodies, starts, period, check_cap)
    assert (bit is None) == (direct is None)
    if bit is not None:
        assert placement_ok(shape, bodies, bit, period) and placement_ok(shape, bodies, direct, period)
    return bit


def controls(check_cap):
    rng = random.Random(CONTROL_SEED)
    brute_decisions = 0
    for case in range(24):
        width = 3 + case % 2
        bodies = []
        for _ in range(3):
            body = [0]
            while len(body) < 7:
                glyph = rng.randrange(7)
                if glyph != body[-1]:
                    body.append(glyph)
            bodies.append(body)
        starts = range(1, 4)
        calendars = tuple(product(starts, repeat=len(bodies)))
        for period in (1, 2, 3, 4, None):
            rules = compile_geometry(bodies, starts, width, period)
            for shape in canonical_shapes(width):
                truth = any(placement_ok(shape, bodies, order, period) for order in calendars)
                assert (checked(shape, rules, bodies, starts, period, check_cap) is not None) == truth
                brute_decisions += 1

    disjoint = [(0,) + tuple(range(20 * i + 1, 20 * i + 7)) for i in range(3)]
    negative_decisions = 0
    for period in PERIODS:
        rules = compile_geometry(disjoint, range(1, 3), 3, period)
        for shape in canonical_shapes(3):
            assert checked(shape, rules, disjoint, range(1, 3), period, check_cap) is None
            negative_decisions += 1

    planted = []
    for case in range(16):
        period = PERIODS[1:][case % 6]
        shape = rng.choice(canonical_shapes(WIDTH))
        starts = ()
        while len(set(starts)) < 2:
            starts = tuple(rng.choice(STARTS) for _ in range(9))
        for tries in range(1, 257):
            check_cap()
            charts = [rng.sample(range(83), 83) for _ in range(25 if period is None else period)]
            labels = [tuple([0] + [rng.randrange(83) for _ in range(24)]) for _ in starts]
            plain = [replace(body, start, tuple(alias + 1 for alias in shape))
                     for body, start in zip(labels, starts)]
            bodies = [tuple(charts[phase(t, period)][label] for t, label in enumerate(body)) for body in plain]
            if not any(has_double(body) for body in bodies):
                break
        else:
            raise RuntimeError("could not generate repeat-free planted packet")
        assert placement_ok(shape, bodies, starts, period)
        geometry = compile_geometry(bodies, STARTS, WIDTH, period)
        assert checked(shape, geometry, bodies, STARTS, period, check_cap) is not None
        planted.append({"period": period, "shape": shape, "starts": starts, "proposals": tries})
    return {"seed": CONTROL_SEED, "brute_decisions": brute_decisions, "pigeonhole_decisions": negative_decisions,
            "plants": planted}


def main():
    started = perf_counter()

    def check_cap():
        if perf_counter() - started > CAP_SECONDS:
            raise TimeoutError("W069 clock-chart analysis reached its fixed time cap")

    heading = "Follow-up D fixed before running: clock-dependent naming and its testability"
    protocol = contract_digest(heading)
    control = None
    outcomes = []
    invariant = []
    status = "complete"
    try:
        control = controls(check_cap)
        rows, _ = corpus()
        labels = sorted(set(chain.from_iterable(rows)))
        bodies = tuple(row[1:] for row in rows)
        shapes = canonical_shapes(WIDTH)
        assert len(shapes) == 203 and len(set(shapes)) == 203
        for period in PERIODS:
            geometry = compile_geometry(bodies, STARTS, WIDTH, period)
            counts = Counter()
            examples = {}
            for shape in shapes:
                check_cap()
                sites = checked(shape, geometry, bodies, STARTS, period, check_cap)
                if sites is not None:
                    distinct = len(set(shape))
                    counts[distinct] += 1
                    examples.setdefault(distinct, {"shape": shape, "starts": sites})
            outcomes.append({"period": period, "compatible": sum(counts.values()),
                             "by_distinct_symbols": dict(sorted(counts.items())), "examples": examples})

        original = compile_geometry(bodies, STARTS, WIDTH, None)
        packets = clock_null(rows, labels, SHUFFLED, random.Random(INVARIANCE_SEED), 24, PROPOSAL_CAP)
        for proposal, packet in packets:
            check_cap()
            assert original == compile_geometry(tuple(row[1:] for row in packet), STARTS, WIDTH, None)
            invariant.append(proposal)
        if len(invariant) != 24:
            status = "invariance_null_capped"
    except TimeoutError:
        status = "time_capped"

    receipt = {"contract_sha256": protocol, "status": status, "settings": {"periods": PERIODS,
               "canonical_shapes": 203, "width": WIDTH, "starts_inclusive": [STARTS.start, STARTS.stop - 1],
               "time_cap_seconds": CAP_SECONDS, "invariance_seed": INVARIANCE_SEED, "invariance_draws": 24},
               "controls": control, "results": outcomes, "invariance_accepted_proposals": invariant,
               "runtime_seconds": perf_counter() - started}
    write_receipt("clock_charts.json", receipt)
    print(json.dumps({"status": status, "compatible": [[r["period"], r["compatible"]] for r in outcomes],
                      "invariance_replay": len(invariant), "seconds": receipt["runtime_seconds"]}))


if __name__ == "__main__":
    main()
