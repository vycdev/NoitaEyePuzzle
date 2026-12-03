"""Test free origins and two-arc support on the longest W180 bodies."""

import random
import resource
import sys
import time
from functools import lru_cache
from pathlib import Path

from clock import prefix_shuffle
from screen import ARMS, NOTE, digest, no_double, read_inputs, utc, write_receipt
from split_chart import PLAIN_RANKS, two_split

SEED = 20264473180
PERIODS = (65, 77, 82)
BODY_INDICES = (4, 5, 7, 6)
FIELD = 83


def residue_values(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def translated(mask):
    first = (mask & -mask).bit_length() - 1
    return mask >> first if mask else 0


@lru_cache(maxsize=350000)
def gap_reject(translated_points):
    points = tuple(residue_values(translated_points))
    if len(points) <= 3:
        # Among three points one pair has forward distance at most floor(83/3).
        return False
    largest, second = 0, 0
    before = points[-1] - FIELD
    for point in points:
        step = point - before
        if step >= largest:
            second, largest = largest, step
        elif step > second:
            second = step
        before = point
    return largest + second < FIELD + 2 - 30


@lru_cache(maxsize=250000)
def reject_by_partition(translated_points):
    points = tuple(residue_values(translated_points))
    return two_split(points, FIELD) > 30


def mask_group(values):
    result = 0
    for value in values:
        result |= 1 << value
    return result


def group_data(bodies, period, scale):
    return [tuple(mask_group(scale * r % FIELD for r in body[phase::period])
                  for phase in range(period)) for body in bodies]


def rotation_list(values):
    return [values[-offset:] + values[:-offset] for offset in range(len(values))]


def replay_data(bodies, period, scale):
    collected = []
    for body in bodies:
        possibilities = []
        for origin in range(period):
            values = [0] * period
            for index, value in enumerate(body):
                phase = (index + origin) % period
                values[phase] |= 1 << ((value * scale) % FIELD)
            possibilities.append(values)
        collected.append(possibilities)
    return collected


def first_reject(*phase_rows):
    for phase, masks in enumerate(zip(*phase_rows)):
        union = 0
        for mask in masks:
            union |= mask
        if gap_reject(translated(union)):
            return phase
    return None


def verify_setting(reference, origins, rejecting, period):
    phases = range(period) if rejecting is None else (rejecting,)
    for phase in phases:
        union = 0
        for body_index, origin in enumerate(origins):
            union |= reference[body_index][origin][phase]
        assert reject_by_partition(translated(union)) == (rejecting is not None)


def evaluate(bodies, physical, period, verify):
    triples, expanded, quadruples = 0, 0, 0
    for scale in range(1, 42):
        groups = group_data(bodies, period, scale)
        a, b, c, d = groups[0], *[rotation_list(group) for group in groups[1:]]
        reference = replay_data(physical, period, scale) if verify else None
        for j, b_shifted in enumerate(b):
            joined = tuple(left | right for left, right in zip(a, b_shifted))
            for k, c_shifted in enumerate(c):
                rejection = first_reject(joined, c_shifted)
                if verify:
                    verify_setting(reference, (0, j, k), rejection, period)
                if rejection is not None:
                    continue
                triples += 1
                joined_three = tuple(left | right for left, right in zip(joined, c_shifted))
                for m, d_shifted in enumerate(d):
                    expanded += 1
                    extra_reject = first_reject(joined_three, d_shifted)
                    if verify:
                        verify_setting(reference, (0, j, k, m), extra_reject, period)
                    quadruples += extra_reject is None
    return {"period": period, "triple_menu": 41 * period**2,
            "triple_supports": triples, "quad_menu": expanded, "quad_supports": quadruples}


def plant(lengths, period, seed):
    rng = random.Random(seed)
    scale = rng.randrange(1, 83)
    inverse = pow(scale, -1, FIELD)
    origins = rng.sample(range(period), len(lengths))
    key = [rng.randrange(FIELD) for _ in range(period)]
    for origin in origins:
        key[origin] = (66 * scale - rng.choice(PLAIN_RANKS)) % FIELD
    bodies = []
    for length, origin in zip(lengths, origins):
        body = [66]
        for position in range(1, length):
            offset = key[(position + origin) % period]
            glyphs = [(inverse * (plain + offset)) % FIELD for plain in PLAIN_RANKS]
            body.append(rng.choice([glyph for glyph in glyphs if glyph != body[-1]]))
        assert no_double(body)
        assert all((scale * glyph - key[(position + origin) % period]) % FIELD in PLAIN_RANKS
                   for position, glyph in enumerate(body))
        bodies.append(body)
    return bodies, origins, scale


def planted_controls(lengths, rng):
    receipts = []
    for period in PERIODS:
        for case in range(2):
            seed = rng.getrandbits(64)
            bodies, origins, scale = plant(lengths, period, seed)
            for trim in ARMS.values():
                framed = [body[trim:] for body in bodies]
                group = [rotation_list(row)[(origin + trim) % period]
                         for row, origin in zip(group_data(framed, period, scale), origins)]
                assert first_reject(*group) is None
                reference = replay_data(framed, period, scale)
                verify_setting(reference, [(origin + trim) % period for origin in origins], None, period)
            receipts.append({"period": period, "case": case, "seed": seed})
    return receipts


def run_frames(bodies, physical, verify, label):
    output = {}
    for frame, trim in ARMS.items():
        subset = [bodies[index][trim:] for index in BODY_INDICES]
        replay = [physical[index][trim:] for index in BODY_INDICES]
        rows = []
        for period in PERIODS:
            rows.append(evaluate(subset, replay, period, verify))
            print(f"Finished {label} {frame} period {period}", flush=True)
        output[frame] = rows
    return output


def main():
    _, hard = resource.getrlimit(resource.RLIMIT_CPU)
    resource.setrlimit(resource.RLIMIT_CPU, (720, hard))
    start, clock = utc(), time.perf_counter()
    note = NOTE.read_text()
    protocol = note.split("### Follow-up — combine independent phases", 1)[1]
    protocol = protocol.split("\n### Follow-up", 1)[0].split("\n## What was run", 1)[0]
    rng = random.Random(SEED)
    bodies, physical, _, provenance = read_inputs()
    controls = planted_controls(list(map(len, bodies)), rng)
    nulls = []
    for case in range(2):
        seed = rng.getrandbits(64)
        packet, proposal = prefix_shuffle(bodies, 24, seed)
        nulls.append({"case": case, "seed": seed, **proposal,
                      "frames": run_frames(packet, packet, case == 0, f"null {case}")})
    eye = run_frames(bodies, physical, True, "Eye")
    paths = (Path(__file__), Path(__file__).with_name("split_chart.py"),
             Path(__file__).with_name("screen.py"), Path(__file__).with_name("clock.py"))
    receipt = {"start_utc": start, "end_utc": utc(), "seed": SEED, "inputs": provenance,
               "python": sys.version.split()[0], "protocol_sha256": digest(protocol.strip().encode()),
               "sources_sha256": {path.name: digest(path.read_bytes()) for path in paths},
               "wall_seconds": round(time.perf_counter() - clock, 3),
               "cpu_seconds": round(time.process_time(), 3),
               "body_indices": BODY_INDICES, "plants": controls, "nulls": nulls, "eye": eye}
    print(f"Receipt bytes: {write_receipt('split_origins.json', receipt)}")


if __name__ == "__main__":
    main()
