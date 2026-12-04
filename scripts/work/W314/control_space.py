"""Follow-up H. Exact or bounded raw acceptance of tight Euler controls."""

import itertools
import math
import signal
import sys
import time
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache

from clock import (
    BULK, OUT, ROOT, controls, frame, frame_audit, gear, legacy_protocol, rng_for,
)
from source_capacity import Capped, expire

with legacy_protocol(frame):
    sys.path.insert(0, str(ROOT / "scripts/work/W295"))
    try:
        from work.W295.euler_space import count_trails
    finally:
        sys.path.pop(0)

BODY_SECONDS = 3
BODY_STATES = 30_000
TOTAL_SECONDS = 750
DRAWS = 128
THRESHOLD = (frame.MUTABLE["euler48tail12"] + 3) // 4


class BodyCap(Exception):
    pass


def forward_distribution(original):
    started = time.process_time()
    counts = frame_audit.edge_counts(original)
    outgoing = defaultdict(list)
    offset = 0
    packed = 0
    for (left, right), n in sorted(counts.items()):
        width = n.bit_length()
        unit = 1 << offset
        field = ((1 << width) - 1) << offset
        outgoing[left].append((right, unit, field))
        packed |= n << offset
        offset += width
    visits = 0

    @lru_cache(maxsize=None)
    def visit(t, current, remaining):
        nonlocal visits
        if t == len(original) - 1:
            return {0: 1} if current == original[-1] and remaining == 0 else {}
        visits += 1
        if visits > BODY_STATES:
            raise BodyCap("state-cap")
        if visits % 128 == 0 and time.process_time() - started > BODY_SECONDS:
            raise BodyCap("cpu-cap")
        histogram = Counter()
        for rank, unit, mask in outgoing[current]:
            if remaining & mask:
                moved = int(rank != original[t + 1])
                for distance, multiplicity in visit(t + 1, rank, remaining - unit).items():
                    histogram[distance + moved] += multiplicity
        return histogram

    status = "complete"
    result = None
    try:
        result = visit(0, original[0], packed)
    except BodyCap as cap:
        status = str(cap)
    finally:
        visit.cache_clear()
    return result, {"states": visits, "status": status, "cpu_seconds": time.process_time() - started}


def backward_distribution(original):
    began = time.process_time()
    edge_counts = Counter(zip(original, original[1:]))
    edges = tuple(sorted(edge_counts))
    uses = tuple(edge_counts[edge] for edge in edges)
    preceding = defaultdict(list)
    for index, (left, right) in enumerate(edges):
        preceding[right].append((left, index))
    seen = 0

    @lru_cache(maxsize=None)
    def visit(t, current, remaining):
        nonlocal seen
        if t == 0:
            return {0: 1} if current == original[0] and not any(remaining) else {}
        seen += 1
        if seen > BODY_STATES:
            raise BodyCap("state-cap")
        if seen % 128 == 0 and time.process_time() - began > BODY_SECONDS:
            raise BodyCap("cpu-cap")
        results = defaultdict(int)
        for previous, index in preceding[current]:
            if remaining[index]:
                reduced = remaining[:index] + (remaining[index] - 1,) + remaining[index + 1:]
                change = int(previous != original[t - 1])
                costs = visit(t - 1, previous, reduced)
                for distance, multiplicity in costs.items():
                    results[distance + change] += multiplicity
        return results

    status = "complete"
    result = None
    try:
        result = visit(len(original) - 1, original[-1], uses)
    except BodyCap as cap:
        status = str(cap)
    finally:
        visit.cache_clear()
    return result, {"states": seen, "status": status, "cpu_seconds": time.process_time() - began}


def tiny_check():
    compared = 0
    for length in range(1, 9):
        groups = defaultdict(list)
        for word in itertools.product(range(3), repeat=length):
            if frame_audit.no_double(word):
                signature = (word[0], word[-1], tuple(sorted(frame_audit.edge_counts(word).items())))
                groups[signature].append(word)
        for alternatives in groups.values():
            for word in alternatives:
                direct = Counter(sum(a != b for a, b in zip(word, peer)) for peer in alternatives)
                fwd, _ = forward_distribution(word)
                rev, _ = backward_distribution(word)
                assert direct == fwd == rev and count_trails(word) == len(alternatives)
                compared += 1
    return compared


def convolve(parts):
    result = {0: 1}
    for histogram in parts:
        new = Counter()
        for summit, old in result.items():
            for difference, count in histogram.items():
                new[summit + difference] += old * count
        result = new
    return result


def keep_moving(histogram, rigid):
    return histogram if rigid else {d: n for d, n in histogram.items() if d > 0}


def inspect(packet, ticket):
    originals = [body[47:-11] for body in packet]
    lows, highs, metrics, exact, counts = [], [], {}, [], []
    for name, body in zip(gear.BODIES, originals):
        total = count_trails(body)
        has_alternative = total > 1
        assert controls.alternative_exists(body) == frame_audit.alternate_by_root(body) == has_alternative
        forward, first = forward_distribution(body)
        backward, second = backward_distribution(body)
        both_exact = forward is not None and backward is not None
        if both_exact:
            assert forward == backward and sum(forward.values()) == total and forward[0] == 1
            floor = ceiling = keep_moving(forward, not has_alternative)
            exact.append(forward)
        elif has_alternative:
            floor, ceiling = {2: total - 1}, {len(body) - 2: total - 1}
            exact.append(None)
        else:
            floor = ceiling = {0: 1}
            exact.append(floor)
        metrics[name] = {
            "raw_distinct_trails": total, "forward": first, "backward": second,
            "histogram": dict(sorted(forward.items())) if both_exact else None,
        }
        lows.append(floor)
        highs.append(ceiling)
        counts.append(total)
    low_bins, high_bins = convolve(lows), convolve(highs)
    denominator = math.prod(counts)
    total_movable = math.prod(max(1, count - 1) for count in counts)
    assert sum(low_bins.values()) == sum(high_bins.values()) == total_movable
    lower = sum(n for distance, n in low_bins.items() if distance >= THRESHOLD)
    upper = sum(n for distance, n in high_bins.items() if distance >= THRESHOLD)
    assert 0 <= lower <= upper <= denominator

    rng = rng_for("control-space", ticket, "first-draw")
    samplers = [controls.EulerSampler(trail) for trail in originals]
    draws = Counter()
    accepted, sampler_caps = 0, 0
    for _ in range(DRAWS):
        try:
            simulated = [sampler.draw(rng) for sampler in samplers]
        except RuntimeError as err:
            if "Wilson walk step cap" not in str(err):
                raise
            sampler_caps += 1
            continue
        moved = [sum(a != b for a, b in zip(old, new))
                 for old, new in zip(originals, simulated)]
        assert all(hist is None or hist[d] for hist, d in zip(exact, moved))
        if all(d > 0 for space, d in zip(counts, moved) if space > 1):
            largest = sum(moved)
            draws[largest] += 1
            accepted += largest >= THRESHOLD
    p_min, p_max = Fraction(lower, denominator), Fraction(upper, denominator)
    assert p_max > 0 or accepted == 0
    assert p_min < 1 or accepted == DRAWS - sampler_caps
    return {
        "bodies": metrics,
        "two_direction_exact_bodies": sum(r["histogram"] is not None for r in metrics.values()),
        "raw_acceptance_lower": str(p_min), "raw_acceptance_upper": str(p_max),
        "approx_probability_interval": [float(p_min), float(p_max)],
        "implied_log10_rejection_cap_upper": (
            256 * (math.log10(denominator - lower) - math.log10(denominator))
            if lower < denominator else None
        ),
        "accepted_seeded_first_draws": accepted, "wilson_sampler_caps": sampler_caps,
        "moving_first_draw_density": draws,
    }


def main():
    began = gear.utc()
    starter = time.process_time()
    cases = gear.read(BULK / "tight_euler_cases.json")
    rows = {}
    tiny = 0
    status = "complete"
    old = signal.signal(signal.SIGPROF, expire)
    try:
        signal.setitimer(signal.ITIMER_PROF, TOTAL_SECONDS)
        tiny = tiny_check()
        for ticket, case in sorted(cases.items()):
            if case["cipher"] is None:
                rows[ticket] = {"status": "source-cap"}
                continue
            row = inspect(case["cipher"], ticket)
            rows[ticket] = {"status": "complete", **row}
            print(ticket, row["two_direction_exact_bodies"], row["approx_probability_interval"],
                  row["accepted_seeded_first_draws"], flush=True)
    except Capped:
        status = "aggregate-cap"
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, old)
    gear.write(OUT / "control_space.json", {
        "started": began, "finished": gear.utc(), "cpu_seconds": time.process_time() - starter,
        "status": status, "cpu_cap": TOTAL_SECONDS, "direction_cpu_cap": BODY_SECONDS,
        "direction_state_cap": BODY_STATES, "required_distance": THRESHOLD,
        "tiny_histograms": tiny, "first_draws_per_packet": DRAWS, "rows": rows,
    })


if __name__ == "__main__":
    main()
