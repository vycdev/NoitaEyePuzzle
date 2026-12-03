"""Enumerate the W180 additive interval bounds without constructing decodes."""

import csv
import hashlib
import io
import json
import random
import subprocess
import sys
import time
from collections import Counter
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES
from latin_homophonic_search import constrained_shuffle
from luna_periodic_interval_verify import arc
from replay import all_starts, physical_bodies, verify_grid

HERE = Path(__file__).resolve().parent
RESULTS = ROOT / "results/work/W180"
NOTE = ROOT / "notes/work/WORK_W180.md"
CSV_PATH = ROOT / "data/derived/trigrams.csv"
JSON_PATH = ROOT / "data/derived/messages.json"
PERIODS = range(65, 83)
SCALES = range(1, 83)
PRODUCTS = {scale: tuple(scale * value % 83 for value in range(83)) for scale in SCALES}
ARMS = {"canonical": 0, "initial_66_removed": 1}
WIDTH = 30
MASTER_SEED = 20261203180
NULLS = 39


def digest(payload):
    return hashlib.sha256(payload).hexdigest()


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def write_receipt(filename, data):
    payload = (json.dumps(data, separators=(",", ":"), ensure_ascii=False) + "\n").encode()
    assert len(payload) < 1024**2
    with (RESULTS / filename).open("xb") as file:
        file.write(payload)
    return len(payload)


def csv_bodies(payload):
    values = {name: [] for name in NAMES}
    for record in csv.DictReader(io.StringIO(payload.decode())):
        cells = values[record["message"]]
        assert int(record["index"]) == len(cells)
        value = int(record["value"])
        assert int(record["digits_base5"], 5) == value
        cells.append(value)
    return [values[name] for name in NAMES]


def read_inputs():
    payloads = {path: path.read_bytes() for path in (CSV_PATH, JSON_PATH)}
    stored = csv_bodies(payloads[CSV_PATH])
    physical = physical_bodies(payloads[JSON_PATH], NAMES)
    assert stored == physical and len(stored) == 9
    canonical = [body[1:] for body in stored]
    assert all(body[0] == 66 and no_double(body) for body in canonical)
    chart = sorted({glyph for body in canonical for glyph in body})
    assert chart == list(range(83))
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    matrices = [[[ranks[glyph] for glyph in body[1:]] for body in source]
                for source in (stored, physical)]
    provenance = {
        str(path.relative_to(ROOT)): {"bytes": len(data), "sha256": digest(data)}
        for path, data in payloads.items()
    }
    return (*matrices, chart, provenance)


def no_double(body):
    return all(a != b for a, b in zip(body, body[1:]))


def phase_groups(body, period):
    return [set(body[start::period]) for start in range(period)]


def worst_width(groups, conversion):
    return max(arc(conversion[value] for value in group) for group in groups)


def scan(bodies, periods=PERIODS):
    groups = {period: [phase_groups(body, period) for body in bodies] for period in periods}
    local = [
        [[worst_width(body, PRODUCTS[scale]) for body in groups[period]] for scale in SCALES]
        for period in periods
    ]
    pooled = []
    for period in periods:
        pooled_groups = [set().union(*phase) for phase in zip(*groups[period])]
        pooled.append([worst_width(pooled_groups, PRODUCTS[scale]) for scale in SCALES])
    return local, pooled


def summarize(local, pooled, periods=PERIODS):
    table = []
    for period, matrix, shared in zip(periods, local, pooled):
        body_minima = list(map(min, zip(*matrix)))
        limits = [max(body_minima), min(map(max, matrix)), min(shared)]
        assert limits == sorted(limits)
        counts = [
            [sum(width <= WIDTH for width in column) for column in zip(*matrix)],
            sum(max(row) <= WIDTH for row in matrix),
            sum(width <= WIDTH for width in shared),
        ]
        table.append({"period": period, "minima": limits, "body_minima": body_minima,
                      "surviving_scale_counts": counts})
    return table


def generic_gap(values, prime):
    values = sorted(set(values))
    if not values:
        return 0
    wrapped = values[1:] + [values[0] + prime]
    return prime + 1 - max(b - a for a, b in zip(values, wrapped))


def interval_controls():
    counts = {}
    for prime in (3, 5, 7, 11, 13, 17):
        count = 0
        for size in range(4):
            for subset in combinations(range(prime), size):
                for scale in range(1, prime):
                    values = [(scale * value) % prime for value in subset]
                    expected = next(width for width in range(prime + 1)
                                    if all_starts(values, width, prime))
                    assert generic_gap(values, prime) == expected
                    count += 1
        counts[prime] = count
    boundaries = [((), 0), ((82,), 1), ((82, 0), 2), ((79, 25), 30),
                  ((79, 26), 31), ((0, 28, 56), 56), (tuple(range(83)), 83)]
    for values, expected in boundaries:
        assert arc(values) == expected
        assert all_starts(values, expected, 83)
        assert not expected or not all_starts(values, expected - 1, 83)
    assert all(all_starts(pair, WIDTH, 83) for pair in combinations((0, 28, 56), 2))
    return {"small_prime_counts": counts, "large_boundaries": len(boundaries)}


def plant_packet(period, arm, lengths, seed):
    rng = random.Random(seed)
    shared = arm == "shared"
    if shared:
        scales = [rng.choice(SCALES)] * len(lengths)
    else:
        scale_classes = rng.sample(range(1, 42), len(lengths))
        scales = [rng.choice((scale, 83 - scale)) for scale in scale_classes]
    keys = []
    for scale in scales[:1] if shared else scales:
        keys.append([(66 * scale - 29) % 83] + [rng.randrange(83) for _ in range(period - 1)])
    if shared:
        keys *= len(lengths)

    bodies = []
    fixed = {0: 29, 2: 0, period: 0, period + 2: 29}
    for length, scale, key in zip(lengths, scales, keys):
        inverse = pow(scale, -1, 83)
        plaintext, body = [], []
        for position in range(length):
            phase = position % period
            next_fixed = fixed.get(position + 1)
            next_glyph = None if next_fixed is None else (
                inverse * (next_fixed + key[(position + 1) % period]) % 83
            )
            options = []
            for value in [fixed[position]] if position in fixed else range(WIDTH):
                glyph = inverse * (value + key[phase]) % 83
                if glyph != next_glyph and (not body or glyph != body[-1]):
                    options.append((value, glyph))
            value, glyph = rng.choice(options)
            plaintext.append(value)
            body.append(glyph)
        assert body[0] == 66 and no_double(body)
        assert all((scale * glyph - key[i % period]) % 83 == plaintext[i]
                   for i, glyph in enumerate(body))
        bodies.append(body)
    return bodies, scales


def plant_controls(lengths, rng):
    checks = []
    for period in (65, 73, 82):
        for arm in ("shared", "independent"):
            for case in range(2):
                seed = rng.getrandbits(64)
                bodies, scales = plant_packet(period, arm, lengths, seed)
                cases = {}
                for framing, trim in ARMS.items():
                    framed = [body[trim:] for body in bodies]
                    local, pooled = scan(framed, (period,))
                    assert all(local[0][scale - 1][body] == WIDTH
                               for body, scale in enumerate(scales))
                    if arm == "shared":
                        assert pooled[0][scales[0] - 1] == WIDTH
                    cases[framing] = summarize(local, pooled, (period,))[0]["minima"]
                checks.append({"period": period, "arm": arm, "case": case,
                               "seed": seed, "scope_minima": cases})
    return checks


def matched_packet(bodies, seed):
    tails = [body[1:] for body in bodies]
    rng = random.Random(seed)
    for proposal in range(1, 101):
        proposal_seed = rng.getrandbits(64)
        shuffled, attempts = constrained_shuffle(tails, proposal_seed)
        if all(body[0] != 66 for body in shuffled):
            packet = [[66] + body for body in shuffled]
            assert all(Counter(original) == Counter(new) and no_double(new)
                       for original, new in zip(bodies, packet))
            return packet, proposal, proposal_seed, attempts
    raise RuntimeError(f"No valid matched packet for seed {seed}")


def null_controls(bodies, rng):
    nulls = []
    for case in range(NULLS):
        seed = rng.getrandbits(64)
        packet, proposal, proposal_seed, attempts = matched_packet(bodies, seed)
        minima = {}
        for framing, trim in ARMS.items():
            local, pooled = scan([body[trim:] for body in packet])
            table = summarize(local, pooled)
            minima[framing] = [row["minima"] for row in table]
        nulls.append({"case": case, "seed": seed, "proposal": proposal,
                      "proposal_seed": proposal_seed, "body_attempts": attempts,
                      "minima_by_period": minima})
    return nulls


def main():
    start, clock = utc(), time.perf_counter()
    protocol = NOTE.read_text().split("## Test as fixed before running\n", 1)[1]
    protocol = protocol.split("\n### Follow-up", 1)[0].split("\n## What was run", 1)[0]
    sources = (HERE / "screen.py", HERE / "replay.py",
               ROOT / "scripts/corpus.py", ROOT / "scripts/latin_homophonic_search.py",
               ROOT / "scripts/luna_periodic_interval_verify.py")
    receipt = {"start_utc": start, "python": sys.version.split()[0],
               "sources_sha256": {str(path.relative_to(ROOT)): digest(path.read_bytes())
                                  for path in sources},
               "protocol_sha256": digest(protocol.strip().encode()),
               "periods": list(PERIODS), "scales": list(SCALES), "width": WIDTH,
               "body_names": NAMES, "master_seed": MASTER_SEED}
    rng = random.Random(MASTER_SEED)
    receipt["interval_controls"] = interval_controls()
    bodies, physical, chart, provenance = read_inputs()
    receipt.update(chart=chart, body_lengths=list(map(len, bodies)), inputs=provenance)
    receipt["plants"] = plant_controls(receipt["body_lengths"], rng)
    receipt["shuffles"] = null_controls(bodies, rng)
    print(f"Finished {len(receipt['plants'])} plants and {NULLS} matched packets", flush=True)

    receipt["eye"] = {}
    for arm, trim in ARMS.items():
        local, pooled = scan([body[trim:] for body in bodies])
        certificate = verify_grid([body[trim:] for body in physical], PERIODS, local, pooled)
        summary = summarize(local, pooled)
        receipt["eye"][arm] = {"summary": summary, "local_by_period_scale_body": local,
                               "pooled_by_period_scale": pooled, "independent": certificate}
        print(arm, [[row["period"], *row["minima"]] for row in summary], flush=True)

    receipt["end_utc"] = utc()
    receipt["wall_seconds"] = round(time.perf_counter() - clock, 3)
    print(f"Receipt bytes: {write_receipt('intervals.json', receipt)}")


if __name__ == "__main__":
    main()
