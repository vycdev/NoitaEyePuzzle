"""Test W180 on the finite palette and digit-place chart menu."""

import json
import random
import resource
import sys
import time
from functools import lru_cache
from itertools import combinations, permutations, product
from pathlib import Path

from clock import population, prefix_shuffle
from replay import arc_masks
from screen import (
    ARMS, NOTE, PERIODS, ROOT, WIDTH, arc, digest, no_double, read_inputs, utc,
    write_receipt,
)
from structure_controls import relabel_packet

SEED = 20263873180
REPRESENTATIVES = range(1, 42)
ALL = (1 << len(REPRESENTATIVES)) - 1
GLYPHS = range(83)
DIGITS = range(5)


def orientations(value):
    quotient, last = divmod(value, 5)
    first, middle = divmod(quotient, 5)
    return first, middle, last


def sorted_chart(place, palette):
    values = [orientations(glyph) for glyph in GLYPHS]
    ordered = sorted(GLYPHS, key=lambda glyph: tuple(palette[values[glyph][i]] for i in place))
    table = [None] * 83
    for rank, glyph in enumerate(ordered):
        table[glyph] = rank
    return tuple(table)


def enumerated_chart(place, palette):
    table = {}
    inverse_palette = {after: before for before, after in enumerate(palette)}
    for transformed in product(DIGITS, repeat=3):
        original = [0, 0, 0]
        for position, digit in zip(place, transformed):
            original[position] = inverse_palette[digit]
        glyph = int("".join(map(str, original)), 5)
        if glyph < 83:
            table[glyph] = len(table)
    return tuple(table[glyph] for glyph in GLYPHS)


def menu():
    options = []
    for place in permutations(range(3)):
        for palette in permutations(DIGITS):
            ranks = sorted_chart(place, palette)
            assert ranks == enumerated_chart(place, palette)
            options.append(ranks)
    return options


PAIR = tuple(sum(1 << (scale - 1) for scale in REPRESENTATIVES
                 if min((scale * distance) % 83, (-scale * distance) % 83) < WIDTH)
             for distance in GLYPHS)
ALLOWED_STARTS = arc_masks(WIDTH)
STARTS_BY_SCALE = {scale: tuple(ALLOWED_STARTS[(scale * rank) % 83] for rank in GLYPHS)
                   for scale in REPRESENTATIVES}


def primary_data(bodies, period):
    data = []
    for body in bodies:
        groups = [sorted(set(body[phase::period])) for phase in range(period)]
        ordered = sorted(groups, key=len, reverse=True)
        pairs = [pair for group in ordered for pair in combinations(group, 2)]
        many = [group for group in ordered if len(group) > 2]
        data.append((pairs, many))
    return data


def pair_and_triples(body_data, chart):
    pairs, many = body_data
    possible = ALL
    for a, b in pairs:
        possible &= PAIR[(chart[a] - chart[b]) % 83]
        if not possible:
            return 0
    if not many:
        return possible
    admitted = 0
    while possible:
        bit = possible & -possible
        possible ^= bit
        scale = bit.bit_length()
        if all(arc(scale * chart[glyph] % 83 for glyph in group) <= WIDTH for group in many):
            admitted |= bit
    return admitted


def secondary_data(bodies, period):
    data = []
    for body in bodies:
        groups = [set() for _ in range(period)]
        for position, glyph in enumerate(body):
            groups[position % period].add(glyph)
        data.append(sorted((tuple(group) for group in groups if len(group) >= 2),
                           key=lambda group: (-len(group), group)))
    return data


@lru_cache(maxsize=60000)
def starts_phase(values):
    possible = 0
    for scale, starts in STARTS_BY_SCALE.items():
        room = (1 << 83) - 1
        for rank in values:
            room &= starts[rank]
            if not room:
                break
        if room:
            possible |= 1 << (scale - 1)
    return possible


def starts_body(groups, chart):
    possible = ALL
    for group in groups:
        points = sorted(chart[glyph] for glyph in group)
        # Shift the whole phase to start at zero. Arc-start existence is invariant.
        relative = tuple(point - points[0] for point in points)
        possible &= starts_phase(relative)
        if not possible:
            break
    return possible


def shared_pool(bodies, period, chart, scales):
    groups = [set() for _ in range(period)]
    for body in bodies:
        for index, value in enumerate(body):
            groups[index % period].add(chart[value])
    count = 0
    while scales:
        bit = scales & -scales
        scales ^= bit
        scale = bit.bit_length()
        count += all(arc(scale * rank % 83 for rank in group) <= WIDTH for group in groups)
    return count


def classify(bodies, reference, charts, verify):
    rows = []
    for period in PERIODS:
        primary = primary_data(bodies, period)
        secondary = secondary_data(reference, period) if verify else None
        dist = [0] * (len(bodies) + 1)
        common_chart_periods = pooled_chart_periods = common_count = pooled_count = 0
        identity = None
        for index, chart in enumerate(charts):
            local = [pair_and_triples(body, chart) for body in primary]
            if verify:
                assert local == [starts_body(body, chart) for body in secondary], (period, index)
            bodies_passing = sum(bool(mask) for mask in local)
            dist[bodies_passing] += 1
            if index == 0:
                identity = [population(mask) for mask in local]
            if bodies_passing == len(bodies):
                common = ALL
                for mask in local:
                    common &= mask
                pooled = shared_pool(bodies, period, chart, common)
                common_chart_periods += bool(common)
                pooled_chart_periods += bool(pooled)
                common_count += population(common)
                pooled_count += pooled
        rows.append({"period": period, "charts_by_passing_body_count": dist,
                     "common_chart_periods": common_chart_periods,
                     "pooled_chart_periods": pooled_chart_periods,
                     "common_scale_classes": common_count, "pooled_scale_classes": pooled_count,
                     "identity_local_scale_counts": identity})
    return rows


def plant(lengths, period, chart, seed):
    rng = random.Random(seed)
    scale = rng.randrange(1, 83)
    inverse = pow(scale, -1, 83)
    glyph_at = {rank: glyph for glyph, rank in enumerate(chart)}
    key = [chart[66] * scale % 83] + [rng.randrange(83) for _ in range(period - 1)]
    bodies = []
    for length in lengths:
        body = [66]
        plain = [0]
        for index in range(1, length):
            choices = [(p, glyph_at[inverse * (p + key[index % period]) % 83]) for p in range(WIDTH)]
            p, glyph = rng.choice([(p, g) for p, g in choices if g != body[-1]])
            plain.append(p)
            body.append(glyph)
        assert no_double(body)
        assert all((scale * chart[glyph] - key[i % period]) % 83 == plain[i]
                   for i, glyph in enumerate(body))
        bodies.append(body)
    return bodies, min(scale, 83 - scale)


def plant_checks(lengths, charts, rng):
    output = []
    for period in (65, 73, 82):
        for case in range(3):
            seed = rng.getrandbits(64)
            chart_id = random.Random(seed).randrange(len(charts))
            chart = charts[chart_id]
            bodies, scale = plant(lengths, period, chart, seed ^ 83)
            target = 1 << (scale - 1)
            for trim in ARMS.values():
                framed = [body[trim:] for body in bodies]
                hits = [pair_and_triples(item, chart) for item in primary_data(framed, period)]
                assert hits == [starts_body(item, chart) for item in secondary_data(framed, period)]
                assert all(mask & target for mask in hits)
                assert shared_pool(framed, period, chart, target) == 1
            output.append({"period": period, "case": case, "seed": seed, "chart_id": chart_id})
    return output


def main():
    _, hard = resource.getrlimit(resource.RLIMIT_CPU)
    resource.setrlimit(resource.RLIMIT_CPU, (900, hard))
    start, clock = utc(), time.perf_counter()
    note = NOTE.read_text()
    protocol = note.split("### Follow-up — physical digit orders", 1)[1]
    protocol = protocol.split("\n### Follow-up", 1)[0].split("\n## What was run", 1)[0]
    rng = random.Random(SEED)
    charts = menu()
    assert charts[0] == tuple(GLYPHS) and len(charts) == 720
    bodies, physical, _, provenance = read_inputs()
    controls = plant_checks(list(map(len, bodies)), charts, rng)
    nulls = []
    for label in ("prefix24_histograms", "global_bijection"):
        for case in range(4):
            seed = rng.getrandbits(64)
            if label == "prefix24_histograms":
                packet, proposal = prefix_shuffle(bodies, 24, seed)
            else:
                packet = relabel_packet(bodies, random.Random(seed))
                proposal = {}
            rows = {}
            for name, trim in ARMS.items():
                framed = [body[trim:] for body in packet]
                rows[name] = classify(framed, framed, charts, verify=case == 0)
            nulls.append({"arm": label, "case": case, "seed": seed, **proposal, "frames": rows})
            print(f"Finished {label} digit-chart control {case}", flush=True)

    original_bytes = (ROOT / "results/work/W180/intervals.json").read_bytes()
    baseline = json.loads(original_bytes)["eye"]
    results = {}
    for frame, trim in ARMS.items():
        framed = [body[trim:] for body in bodies]
        independent = [body[trim:] for body in physical]
        rows = classify(framed, independent, charts, verify=True)
        for actual, expected in zip(rows, baseline[frame]["summary"]):
            first = actual["identity_local_scale_counts"]
            assert [2 * count for count in first] == expected["surviving_scale_counts"][0]
        results[frame] = rows
        print(f"Finished all {len(charts)} charts for {frame}", flush=True)

    paths = (Path(__file__), Path(__file__).with_name("screen.py"), Path(__file__).with_name("replay.py"),
             Path(__file__).with_name("clock.py"), Path(__file__).with_name("structure_controls.py"))
    receipt = {"start_utc": start, "end_utc": utc(), "seed": SEED, "inputs": provenance,
               "python": sys.version.split()[0], "baseline_sha256": digest(original_bytes),
               "protocol_sha256": digest(protocol.strip().encode()),
               "sources_sha256": {path.name: digest(path.read_bytes()) for path in paths},
               "wall_seconds": round(time.perf_counter() - clock, 3),
               "cpu_seconds": round(time.process_time(), 3),
               "charts": len(charts), "unique_charts": len(set(charts)),
               "chart_menu_sha256": digest(b"".join(bytes(chart) for chart in charts)),
               "plants": controls, "nulls": nulls, "eye": results}
    print(f"Receipt bytes: {write_receipt('digit_charts.json', receipt)}")


if __name__ == "__main__":
    main()
