"""Check at most two occupied circular runs in the W180 alphabet."""

import random
import resource
import sys
import time
from functools import lru_cache
from itertools import combinations
from pathlib import Path

from clock import population, prefix_shuffle
from screen import (
    ARMS, NOTE, PERIODS, SCALES, digest, no_double, read_inputs, utc,
    write_receipt,
)

SEED = 20263273180
CAPS = (22, 30)
PLAIN_RANKS = tuple(range(20)) + tuple(range(41, 51))


@lru_cache(maxsize=None)
def charts(field, width):
    out = [tuple(range(width))]
    for first in range(1, width // 2 + 1):
        second = width - first
        for gap in range(1, field - width):
            if first == second and gap > field - width - gap:
                continue
            out.append(tuple(range(first)) + tuple(range(first + gap, width + gap)))
    return tuple(out)


def bits(values):
    mask = 0
    for value in values:
        mask |= 1 << value
    return mask


def relative(values, field):
    values = tuple(values)
    if not values:
        return ()
    return min(tuple(sorted((value - anchor) % field for value in values)) for anchor in values)


def pair_distances(values, field):
    return bits(min((a - b) % field, (b - a) % field) for a, b in combinations(values, 2))


def paired_support(groups, scale):
    pairs, triples = set(), []
    for group in groups:
        if len(group) < 2:
            continue
        residues = sorted({value * scale % 83 for value in group})
        pairs.update(min((a - b) % 83, (b - a) % 83) for a, b in combinations(residues, 2))
        if len(residues) > 2:
            assert len(residues) == 3
            triples.append(tuple(value - residues[0] for value in residues[1:]))
    return bits(pairs), tuple(triples)


def admits(support, available_pairs, chart):
    needed_pairs, triples = support
    if needed_pairs & ~available_pairs:
        return False
    return all(any((origin + a) % 83 in chart and (origin + b) % 83 in chart
                   for origin in chart) for a, b in triples)


def fold_scale_masks(scale_masks):
    common = scale_masks[0]
    for mask in scale_masks[1:]:
        common &= mask
    return all(scale_masks), common


def producer(bodies, period, alphabet):
    supports = [[paired_support(groups, scale) for scale in SCALES]
                for groups in ([set(body[phase::period]) for phase in range(period)]
                               for body in bodies)]
    result = []
    for values in alphabet:
        available = pair_distances(values, 83)
        chart = set(values)
        masks = [bits(index for index, support in enumerate(body_rows) if admits(support, available, chart))
                 for body_rows in supports]
        result.append(fold_scale_masks(masks))
    return result


@lru_cache(maxsize=60000)
def rotate_back(value, offset):
    return (value >> offset) | ((value & ((1 << offset) - 1)) << (83 - offset))


def replay_menu(bodies, period, alphabet):
    pattern_ids = {(): 0}
    constraints = []
    for body in bodies:
        raw = [set() for _ in range(period)]
        for position, rank in enumerate(body):
            raw[position % period].add(rank)
        rows = []
        for scale in SCALES:
            patterns = {relative({rank * scale % 83 for rank in group}, 83) for group in raw}
            rows.append(bits(pattern_ids.setdefault(pattern, len(pattern_ids)) for pattern in patterns))
        constraints.append(rows)

    result = []
    for values in alphabet:
        chart = bits(values)
        accepted = 0
        for pattern, index in pattern_ids.items():
            origins = (1 << 83) - 1
            for point in pattern:
                origins &= rotate_back(chart, point)
            if origins:
                accepted |= 1 << index
        denied = ~accepted
        masks = [bits(index for index, request in enumerate(rows) if request & denied == 0)
                 for rows in constraints]
        result.append(fold_scale_masks(masks))
    return result


def two_gap(values, field):
    points = sorted(set(values))
    if len(points) < 2:
        return len(points)
    cyclic = points[1:] + [points[0] + field]
    steps = sorted((after - before for before, after in zip(points, cyclic)), reverse=True)
    return field + 2 - steps[0] - steps[1]


def two_split(values, field):
    points = sorted(set(values))
    count = len(points)
    if count < 2:
        return count
    doubled = points + [value + field for value in points]
    return min(doubled[last] - doubled[start] + 1
               + doubled[start + count - 1] - doubled[last + 1] + 1
               for start in range(count) for last in range(start, start + count - 1))


def pooled_width(bodies, physical, period, verify):
    groups = [set().union(*(body[phase::period] for body in bodies)) for phase in range(period)]
    values = []
    if verify:
        direct = [set() for _ in range(period)]
        for body in physical:
            for index, glyph in enumerate(body):
                direct[index % period].add(glyph)
    for scale in SCALES:
        widths = [two_gap((scale * glyph % 83 for glyph in phase), 83) for phase in groups]
        if verify:
            other = [two_split((scale * glyph % 83 for glyph in phase), 83) for phase in direct]
            assert widths == other
        values.append(max(widths))
    return min(values), values


def evaluate(bodies, physical, periods, verify=False):
    results = []
    for period in periods:
        row = {"period": period, "local": {}}
        for cap in CAPS:
            alphabet = charts(83, cap)
            trial = producer(bodies, period, alphabet)
            if verify:
                replay = replay_menu(physical, period, alphabet)
                assert trial == replay, (period, cap)
            independent = sum(compatible for compatible, _ in trial)
            common = sum(population(mask) for _, mask in trial)
            if period >= (max(map(len, bodies)) + 1) // 2:
                assert common >= len(SCALES) and independent >= 1
            row["local"][cap] = {"total_shapes": len(alphabet),
                                 "compatible_independent_shapes": independent,
                                 "compatible_common_shape_scales": common}
        row["pooled_minimum"], _ = pooled_width(bodies, physical, period, verify)
        results.append(row)
    return results


def tiny_control():
    count = 0
    for field in (3, 5, 7):
        letters = range(field)
        circles = [
            [bits((origin + displacement) % field for displacement in range(length))
             for origin in letters] for length in range(field + 1)
        ]
        for width in range(field + 1):
            subsets = list(combinations(letters, width))
            two_run_shapes = {
                relative(values, field) for values in subsets
                if sum((value - 1) % field not in values for value in values) <= 2
            }
            if width:
                generated = [relative(shape, field) for shape in charts(field, width)]
                assert len(set(generated)) == len(generated)
                assert set(generated) == two_run_shapes
            for values in subsets:
                need = bits(values)
                expected = next(total for total in range(field + 1)
                                if any(need & ~(a | b) == 0
                                       for length in range(total + 1)
                                       for a in circles[length] for b in circles[total - length]))
                assert expected == two_gap(values, field) == two_split(values, field)
                count += 1
    chart = tuple(range(21)) + (41,)
    assert pair_distances(chart, 83) == bits(range(1, 42))
    return count


def plant(lengths, period, seed):
    rng = random.Random(seed)
    scale = rng.choice(SCALES)
    inverse = pow(scale, -1, 83)
    key = [66 * scale % 83] + [rng.randrange(83) for _ in range(period - 1)]
    fixed = {0: 0, 2: 0, period + 2: 41}
    bodies = []
    for length in lengths:
        body = []
        for position in range(length):
            phase = position % period
            next_value = fixed.get(position + 1)
            avoid = None if next_value is None else (
                inverse * (next_value + key[(position + 1) % period]) % 83
            )
            options = []
            for plain in [fixed[position]] if position in fixed else PLAIN_RANKS:
                glyph = inverse * (plain + key[phase]) % 83
                if glyph != avoid and (not body or glyph != body[-1]):
                    options.append(glyph)
            body.append(rng.choice(options))
        assert body[0] == 66 and no_double(body)
        assert all((scale * glyph - key[index % period]) % 83 in PLAIN_RANKS
                   for index, glyph in enumerate(body))
        assert (scale * (body[period + 2] - body[2])) % 83 == 41
        bodies.append(body)
    return bodies, scale


def planted_controls(lengths, rng):
    controls = []
    for period in (65, 73, 82):
        for case in range(2):
            seed = rng.getrandbits(64)
            bodies, scale = plant(lengths, period, seed)
            for trim in ARMS.values():
                framed = [body[trim:] for body in bodies]
                alphabet = charts(83, 30)
                norm = relative(PLAIN_RANKS, 83)
                index = next(i for i, shape in enumerate(alphabet) if relative(shape, 83) == norm)
                trial = producer(framed, period, alphabet)
                assert trial == replay_menu(framed, period, alphabet)
                assert trial[index][1] & (1 << (scale - 1))
                _, widths = pooled_width(framed, framed, period, True)
                assert widths[scale - 1] <= 30
            controls.append({"period": period, "case": case, "seed": seed})
    return controls


def main():
    _, hard = resource.getrlimit(resource.RLIMIT_CPU)
    resource.setrlimit(resource.RLIMIT_CPU, (900, hard))
    start, clock = utc(), time.perf_counter()
    note = NOTE.read_text()
    protocol = note.split("### Follow-up — one gap", 1)[1]
    protocol = protocol.split("\n### Follow-up", 1)[0].split("\n## What was run", 1)[0]
    tiny = tiny_control()
    print(f"Tiny labels sets: {tiny}", flush=True)
    rng = random.Random(SEED)
    bodies, physical, _, provenance = read_inputs()
    controls = planted_controls(list(map(len, bodies)), rng)
    nulls = []
    for prefix in (1, 24):
        for case in range(3):
            seed = rng.getrandbits(64)
            packet, proposal = prefix_shuffle(bodies, prefix, seed)
            frames = {}
            for frame, trim in ARMS.items():
                framed = [body[trim:] for body in packet]
                rows = evaluate(framed, framed, PERIODS, verify=case == 0)
                endpoint, _ = pooled_width(framed, framed, max(map(len, framed)), verify=case == 0)
                frames[frame] = {"periods": rows, "endpoint_pooled_minimum": endpoint}
            nulls.append({"case": case, "prefix": prefix, "seed": seed, **proposal, "frames": frames})
            print(f"Finished prefix {prefix} matched two-run control {case}", flush=True)
    frames = {}
    for frame, trim in ARMS.items():
        framed = [body[trim:] for body in bodies]
        replay = [body[trim:] for body in physical]
        rows = evaluate(framed, replay, PERIODS, verify=True)
        period = max(map(len, framed))
        endpoint, widths = pooled_width(framed, replay, period, verify=True)
        frames[frame] = {"periods": rows, "endpoint_period": period,
                         "endpoint_pooled_minimum": endpoint, "endpoint_by_scale": widths}
        print(f"Verified the two-run screens for {frame}", flush=True)
    paths = (Path(__file__), Path(__file__).with_name("screen.py"),
             Path(__file__).with_name("replay.py"), Path(__file__).with_name("clock.py"))
    receipt = {"start_utc": start, "end_utc": utc(), "seed": SEED, "inputs": provenance,
               "python": sys.version.split()[0], "protocol_sha256": digest(protocol.strip().encode()),
               "sources_sha256": {path.name: digest(path.read_bytes()) for path in paths},
               "wall_seconds": round(time.perf_counter() - clock, 3),
               "cpu_seconds": round(time.process_time(), 3),
               "tiny_subsets": tiny, "nulls": nulls, "plants": controls, "eye": frames}
    print(f"Receipt bytes: {write_receipt('split_chart.json', receipt)}")


if __name__ == "__main__":
    main()
