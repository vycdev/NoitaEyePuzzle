"""Independently replay finished free-origin thresholds with packed masks."""

import json
import random
import resource
import sys
import time
from functools import lru_cache
from itertools import product
from pathlib import Path

from clock import prefix_shuffle
from origins import Budget, PeriodBudget, direct_replay, plant
from screen import ARMS, NOTE, ROOT, digest, read_inputs, utc, write_receipt

SEED = 20264173180
UPPER_WIDTHS = (68, 66, 64, 62)


def pack(lanes, bits):
    field = 0
    for phase, lane in enumerate(lanes):
        field |= lane << (phase * bits)
    return field


def feasible_lanes(packed, guards, ones):
    # The guard prevents borrowing across lanes. Subtracting one clears the
    # guard precisely when that lane had no allowable starts.
    return (((packed | guards) - ones) & guards) == guards


def lane_controls():
    rng = random.Random(SEED)
    for _ in range(2048):
        prime = rng.choice((3, 5, 7, 11, 83))
        period = rng.randrange(2, 12)
        bits = prime + 1
        left = [rng.getrandbits(prime) for _ in range(period)]
        right = [rng.getrandbits(prime) for _ in range(period)]
        guards = pack([1 << prime] * period, bits)
        ones = pack([1] * period, bits)
        assert feasible_lanes(pack(left, bits) & pack(right, bits), guards, ones) == all(
            a & b for a, b in zip(left, right)
        )
    return 2048


def rotate(packed, origin, period, bits):
    shift = origin * bits
    length = period * bits
    return ((packed << shift) | (packed >> (length - shift))) & ((1 << length) - 1)


@lru_cache(maxsize=83)
def literal_masks(width):
    return tuple(sum(1 << start for start in range(83) if (rank - start) % 83 < width)
                 for rank in range(83))


def make_lanes(bodies, period, scale, width):
    masks = literal_masks(width)
    maxbits = (1 << 83) - 1
    columns = []
    for body in bodies:
        phases = [maxbits] * period
        for position, glyph in enumerate(body):
            phases[position % period] &= masks[scale * glyph % 83]
        if not all(phases):
            return None
        columns.append(pack(phases, 84))
    return columns


def support_search(bodies, period, scale, width, budget):
    columns = make_lanes(bodies, period, scale, width)
    if columns is None:
        return None
    bits = 84
    guards = pack([1 << 83] * period, bits)
    ones = pack([1] * period, bits)
    by_length = sorted(range(len(bodies)), key=lambda i: (len(bodies[i]), i), reverse=True)
    order = by_length[1:2] + by_length[:1] + by_length[2:]
    anchor = order[0]
    common = columns[anchor]
    options = []
    for index in order[1:]:
        possible = []
        for origin in range(period):
            budget.tick()
            shifted = rotate(columns[index], origin, period, bits)
            if feasible_lanes(common & shifted, guards, ones):
                possible.append((origin, shifted))
        if not possible:
            return None
        options.append(possible)

    def visit(depth, packed, assignments):
        if depth == len(options):
            return assignments
        for origin, shifted in options[depth]:
            budget.tick()
            updated = packed & shifted
            if feasible_lanes(updated, guards, ones):
                solved = visit(depth + 1, updated, assignments + [origin])
                if solved is not None:
                    return solved
        return None

    found = visit(0, common, [0])
    if found is None:
        return None
    by_body = dict(zip(order, found))
    return [by_body[index] for index in range(len(bodies))]


def toy_search_controls():
    rng = random.Random(SEED + 1)
    count = 0
    for _ in range(48):
        period = rng.randrange(2, 5)
        bodies = [[rng.randrange(83) for _ in range(rng.randint(period, period * 2))]
                  for _ in range(3)]
        scale = rng.randrange(1, 83)
        for width in (15, 30, 45, 60, 75):
            expected = any(direct_replay(bodies, period, scale, (0, *tail), 83, width)
                           for tail in product(range(period), repeat=2))
            found = support_search(bodies, period, scale, width, Budget(10))
            assert expected == (found is not None)
            if found is not None:
                assert direct_replay(bodies, period, scale, found, 83, width)
            count += 1
    return count


def experiment(bodies, period, width, limit):
    budget = Budget(limit)
    clock = time.process_time()
    status = "exhausted"
    try:
        for scale in range(1, 42):
            witness = support_search(bodies, period, scale, width, budget)
            if witness is not None:
                assert direct_replay(bodies, period, scale, witness, 83, width)
                status = "support"
                break
    except PeriodBudget:
        status = "capped"
    return {"width": width, "status": status, "checks": budget.checks,
            "cpu_seconds": round(time.process_time() - clock, 3)}


def prove_prior(bodies, rows, seek_upper):
    output = []
    for row in rows:
        period = row["period"]
        negatives = [width for width, allowed in row["thresholds"] if not allowed]
        previous_lower, upper = row["certified_bounds"]
        prior = None
        if negatives:
            prior = experiment(bodies, period, max(negatives), 10)
            assert prior["status"] in ("capped", "exhausted")
            if prior["status"] == "exhausted":
                previous_lower = max(previous_lower, prior["width"] + 1)
        new = []
        if seek_upper and period in (77, 82):
            for width in UPPER_WIDTHS:
                if width < upper:
                    trial = experiment(bodies, period, width, 7)
                    new.append(trial)
                    if trial["status"] == "support":
                        upper = width
        output.append({"period": period, "threshold_replay": prior,
                       "upper_bound_trials": new, "verified_bounds": [previous_lower, upper]})
    return output


def main():
    _, hard = resource.getrlimit(resource.RLIMIT_CPU)
    resource.setrlimit(resource.RLIMIT_CPU, (700, hard))
    start, clock = utc(), time.perf_counter()
    note = NOTE.read_text()
    protocol = note.split("### Follow-up — replay the completed free-origin", 1)[1]
    protocol = protocol.split("\n### Follow-up", 1)[0].split("\n## What was run", 1)[0]
    tiny = {"lane": lane_controls(), "complete_search": toy_search_controls()}
    _, bodies, _, provenance = read_inputs()
    original_bytes = (ROOT / "results/work/W180/origins.json").read_bytes()
    archived = json.loads(original_bytes)
    lengths = list(map(len, bodies))
    for control in archived["plants"]:
        period = control["period"]
        packet, scale, _ = plant(lengths, period, control["seed"])
        for trim in ARMS.values():
            trimmed = [body[trim:] for body in packet]
            witness = support_search(trimmed, period, scale, 30, Budget(10))
            assert witness is not None and direct_replay(trimmed, period, scale, witness, 83, 30)
    nulls = []
    for control in archived["nulls"]:
        packet, proposal = prefix_shuffle(bodies, control["prefix"], control["seed"])
        assert all(control[key] == value for key, value in proposal.items())
        frames = {name: prove_prior([body[trim:] for body in packet], control["frames"][name], False)
                  for name, trim in ARMS.items()}
        nulls.append({"prefix": control["prefix"], "frames": frames})
        print(f"Finished prefix {control['prefix']} packed-origin threshold control", flush=True)

    eye = {}
    for name, trim in ARMS.items():
        eye[name] = prove_prior([body[trim:] for body in bodies], archived["eye"][name], True)
        print(f"Finished packed-origin thresholds for {name}", flush=True)

    paths = (Path(__file__), Path(__file__).with_name("origins.py"),
             Path(__file__).with_name("screen.py"), Path(__file__).with_name("replay.py"))
    receipt = {"start_utc": start, "end_utc": utc(), "seed": SEED, "inputs": provenance,
               "python": sys.version.split()[0], "original_origins_sha256": digest(original_bytes),
               "protocol_sha256": digest(protocol.strip().encode()),
               "sources_sha256": {path.name: digest(path.read_bytes()) for path in paths},
               "wall_seconds": round(time.perf_counter() - clock, 3),
               "cpu_seconds": round(time.process_time(), 3),
               "tiny": tiny, "plants_replayed": len(archived["plants"]), "nulls": nulls, "eye": eye}
    print(f"Receipt bytes: {write_receipt('origins_packed.json', receipt)}")


if __name__ == "__main__":
    main()
