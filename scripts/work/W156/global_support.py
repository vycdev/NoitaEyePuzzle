"""Couple the support bound across bodies under the fixed reset policies."""

import json
import random
import time
from collections import Counter, defaultdict
from itertools import product

import projective
import replay
import support
import trial


P = 83
CLOCKS = tuple(product((0, 1), (1, -1), (False, True)))


def collect(ranks, frames, origin, step, by_frame, direction):
    seen = defaultdict(list)
    for name in trial.NAMES:
        phase = frames[name] % P if by_frame else 0
        values = ranks[name]
        for t, i in enumerate(range(origin, len(values) - 1, 2)):
            rank = projective.project(values[i:i + 2], direction)
            seen[rank].append((step * t + phase) % P)
    return {rank: sorted(times) for rank, times in seen.items()}


def independently_collect(ranks, frames, origin, step, by_frame, direction):
    a, b = projective.DIRECTIONS[direction]
    clocks = defaultdict(Counter)
    for name, body in ranks.items():
        length = (len(body) - origin) // 2
        left = body[origin:origin + 2 * length:2]
        right = body[origin + 1:origin + 2 * length:2]
        for t, (c, d) in enumerate(zip(left, right)):
            clocks[(a * c + b * d) % P][(step * t + by_frame * frames[name]) % P] += 1
    return {rank: sorted(counter.elements()) for rank, counter in clocks.items()}


def cost(groups, allowed):
    return sum(support.missing(tuple(times), 1, allowed, P) for times in groups.values())


def build_plant(seed, origin, slope, by_frame):
    allowed = tuple(sorted(trial.ALPHABET.index(x) for x in support.SUPPORTS[1]))
    frames = dict(zip(trial.NAMES, trial.plants.FRAMES))
    rng = random.Random(seed)
    matrix = ((1, 1), (1, 2))
    directions = projective.inverse_directions(matrix)
    strips = (list(range(P)), list(range(P)))
    for strip in strips:
        rng.shuffle(strip)
    ranks, physical = {}, {}
    for name, length in zip(trial.NAMES, trial.plants.LENGTHS):
        phase = frames[name] if by_frame else 0
        body = [rng.choice(allowed) for _ in range(length)]
        cipher = body[:origin]
        for t, i in enumerate(range(origin, length - 1, 2)):
            lanes = (
                strips[0][(body[i] + t + phase) % P],
                strips[1][(body[i + 1] + slope * t + phase) % P],
            )
            cipher.extend(sum(a * b for a, b in zip(row, lanes)) % P for row in matrix)
        if len(cipher) < length:
            cipher.append(body[-1])
        ranks[name] = cipher
        physical[name] = [cell["value"] for cell in trial.triangles(replay.synthetic_rows(cipher))]
    return ranks, physical, frames, directions, allowed


def plant_checks():
    master = random.Random(trial.MASTER_SEED)
    for _ in range(39 + 199 + 8 + 8 + 8):
        master.getrandbits(64)
    records = []
    for origin, slope, by_frame in CLOCKS:
        seed = master.getrandbits(64)
        ranks, physical, frames, directions, allowed = build_plant(seed, origin, slope, by_frame)
        for lane, direction in enumerate(directions):
            step = (1, slope)[lane]
            groups = collect(ranks, frames, origin, step, by_frame, direction)
            assert groups == independently_collect(physical, frames, origin, step, by_frame, direction)
            assert cost(groups, allowed) == 0
        records.append({"seed": seed, "origin": origin, "slope": slope, "frame_phase": by_frame})
    return records


def study(ranks, physical, frames, clock, supports):
    origin, slope, by_frame = clock
    costs = {len(alphabet): ([], []) for alphabet in supports}
    for lane, direction in product(range(2), range(84)):
        step = (1, slope)[lane]
        groups = collect(ranks, frames, origin, step, by_frame, direction)
        assert groups == independently_collect(physical, frames, origin, step, by_frame, direction)
        for allowed in supports:
            costs[len(allowed)][lane].append(cost(groups, allowed))
    literal = projective.inverse_directions(((1, 1), (1, 2)))
    output = []
    for alphabet, (a, b) in costs.items():
        by_pair = {(i, j): a[i] + b[j] for i, j in projective.PAIR_MENU}
        all_hist = Counter(by_pair.values())
        mixed_hist = Counter(by_pair[pair] for pair in projective.PAIR_MENU - projective.AXIS_PAIRS)
        output.append({
            "support_size": alphabet, "any": min(all_hist), "genuinely_mixed": min(mixed_hist),
            "w156": by_pair[literal],
            "histogram_any": dict(sorted(all_hist.items())),
            "histogram_mixed": dict(sorted(mixed_hist.items())),
        })
    return {
        "origin": origin, "slope": slope, "frame_phase": by_frame,
        "eligible": sum(2 * ((len(values) - origin) // 2) for values in ranks.values()),
        "support": output,
    }


def main():
    started = trial.utc()
    timer = time.perf_counter()
    planted = plant_checks()
    primary = json.loads((trial.RESULTS / "trial.json").read_text(encoding="utf-8"))
    csv_bytes, json_bytes = trial.CSV.read_bytes(), trial.JSON.read_bytes()
    for path, data in ((trial.CSV, csv_bytes), (trial.JSON, json_bytes)):
        assert trial.digest(data) == primary["inputs_sha256"][str(path.relative_to(trial.ROOT))]
    sequences = trial.read_eye(csv_bytes)
    physical = replay.read_physical(csv_bytes, json_bytes)
    chart = primary["chart"]
    ranks = {name: [chart.index(x) for x in values[1:]] for name, values in sequences.items()}
    physical_ranks = {
        name: [chart.index(slot["value"]) for slot in slots[1:]]
        for name, (_, slots, _) in physical.items()
    }
    frames = {name: values[0] for name, values in sequences.items()}
    supports = [tuple(sorted(trial.ALPHABET.index(x) for x in alphabet)) for alphabet in support.SUPPORTS]
    results = [study(ranks, physical_ranks, frames, clock, supports) for clock in CLOCKS]
    receipt = {
        "started_utc": started, "complete_utc": trial.utc(),
        "runtime_seconds": time.perf_counter() - timer,
        "command": "python3 -B scripts/work/W156/global_support.py",
        "planted": planted, "directions_per_clock": 6972, "eye": results,
    }
    trial.save_json(trial.RESULTS / "global_support.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key != "eye"}, indent=2))
    for row in results:
        print(row["origin"], row["slope"], row["frame_phase"], row["eligible"],
              [(x["support_size"], x["any"], x["genuinely_mixed"], x["w156"]) for x in row["support"]])


if __name__ == "__main__":
    main()
