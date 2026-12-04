"""Check the six-label necessary condition for a common 40-rank repertoire."""

import argparse
import random
import subprocess
import time
from collections import Counter, defaultdict
from itertools import permutations

import independent
from copies import ORIGINS, qualify_origins
from framing import extract_geometry, rendered_rows
from no_doubles import COUNTER, read_counter, supports
from screen import RESULTS, WIDTH, dump, pin, read_inputs, read_protocol, utc

TARGET = 40
SEED = 20272203224


def anchors(support):
    return sorted(support, key=lambda glyph: (-len(support[glyph]), glyph))[:6]


def execute(binary, mode, jobs):
    rows = []
    for width, target, sets in jobs:
        rows.append(f"{width} {target} {len(sets)}")
        rows.extend(" ".join(map(str, (len(values), *sorted(values)))) for values in sets)
    packet = "\n".join(rows) + "\n"
    try:
        result = subprocess.run([str(binary), mode], input=packet, capture_output=True,
                                text=True, check=True, timeout=300)
        output = result.stdout
    except subprocess.TimeoutExpired as failure:
        output = (failure.stdout or b"").decode("ascii")
        output = output.rsplit("\n", 1)[0] if not output.endswith("\n") else output
    counts = [tuple(map(int, row.split())) for row in output.splitlines()]
    assert all(len(item) == 2 and item[0] in (0, 1, 2) and 0 <= item[1] <= 20_000_000 for item in counts)
    assert len(counts) <= len(jobs)
    return counts + [(2, None)] * (len(jobs) - len(counts))


def exhaustive(sets, width, target):
    for offsets in permutations(range(1, width), len(sets) - 1):
        union = {(value + offset) % width for support, offset in zip(sets, (0, *offsets)) for value in support}
        if len(union) <= target:
            return 1
    return 0


def qualify(binary):
    rng = random.Random(SEED)
    jobs = [(width, rng.randrange(width + 1), [set(rng.sample(range(width), rng.randrange(width + 1))) for _ in range(6)])
            for width in (7, 8) for _ in range(128)]
    expected = [exhaustive(sets, width, target) for width, target, sets in jobs]
    chart = rng.sample(range(WIDTH), WIDTH)
    lengths = (98, 102, 117, 101, 136, 123, 118, 119, 113)
    for sign, h, k in rng.sample(ORIGINS, 16):
        start = rng.randrange(WIDTH)
        palette = [(start + rank) % WIDTH for rank in range(TARGET)]
        phases = [independent.displacement(t, 1, sign, h, k) for t in range(max(lengths))]
        cycle_ranks = list(palette)
        rng.shuffle(cycle_ranks)
        raw = [[124] + [chart[(cycle_ranks[t % TARGET] + phases[t]) % WIDTH] for t in range(length)]
               for length in lengths]
        mapping = supports(raw, phases, 0)
        assert all((chart.index(glyph) + residue) % WIDTH in palette
                   for glyph, active in mapping.items() for residue in active)
        jobs.append((WIDTH, TARGET, [mapping[glyph] for glyph in anchors(mapping)]))
    expected += [1] * 16
    for mode in ("union", "absence"):
        assert [code for code, _ in execute(binary, mode, jobs)] == expected, mode
    return {"exhaustive_small_cases": 256, "full_known_palette_controls": 16}


def replay_supports(panels, phases):
    occur = defaultdict(set)
    for panel in panels:
        physical = extract_geometry(rendered_rows(panel))
        for cell, glyph in enumerate(physical[1:]):
            occur[glyph].add(cell)
    return {glyph: {(-phases[i]) % WIDTH for i in cells} for glyph, cells in occur.items()}


def run():
    started = utc()
    timer = time.perf_counter()
    protocol = read_protocol(b"### Follow-up 11 ")
    binary = read_counter()
    controls = qualify(binary)
    _, raw, panels, inputs = read_inputs()
    phase_table = qualify_origins(max(map(len, raw)) - 1)
    primary, replay, records = [], [], []
    for (sign, h, k), phase in phase_table.items():
        mapping = supports(raw, phase, 0)
        direct = [independent.displacement(t, 1, sign, h, k) for t in range(len(phase))]
        reference = replay_supports(panels, direct)
        assert reference == mapping
        names = anchors(mapping)
        primary.append((WIDTH, TARGET, [mapping[glyph] for glyph in names]))
        replay.append((WIDTH, TARGET, [reference[glyph] for glyph in names]))
        records.append({"origin": [sign, h, k], "labels": names})
    forward = execute(binary, "union", primary)
    alternate = execute(binary, "absence", replay)
    for record, (a, a_steps), (b, b_steps) in zip(records, forward, alternate):
        assert a == b or 2 in (a, b)
        record["union"] = [a, a_steps]
        record["absence"] = [b, b_steps]
        record["outcome"] = {0: "rejected", 1: "subset_compatible"}[a] if a == b and a < 2 else "UNKNOWN: cap"
    print(dump(RESULTS / "palette.json", {"started": started, "ended": utc(), "seconds": time.perf_counter() - timer,
               "protocol": pin(protocol), "inputs": inputs, "counter_source": pin(COUNTER.read_bytes()),
               "controls": controls, "target": TARGET, "outcomes": dict(Counter(row["outcome"] for row in records)),
               "by_sign": {sign: dict(Counter(row["outcome"] for row in records if row["origin"][0] == sign))
                           for sign in (1, -1)}, "origins": records}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("run",))
    parser.parse_args()
    run()
