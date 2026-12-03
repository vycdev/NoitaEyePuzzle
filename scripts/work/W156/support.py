"""Use repeated projected labels to bound out-of-support plaintext."""

import json
import random
import time
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product

import projective
import replay
import trial


SUPPORTS = (trial.HEAD, trial.HEAD + "0123456789.,;:!?'-\"()/")
P = 83


@lru_cache(maxsize=32_768)
def missing(times, step, allowed, size):
    support = set(allowed)
    votes = [0] * size
    for t in times:
        for letter in allowed:
            votes[(letter + step * t) % size] += 1
    result = len(times) - max(votes)
    independent = min(sum((r - step * t) % size not in support for t in times) for r in range(size))
    assert result == independent
    return result


def tiny_controls():
    cases = 0
    for width in range(4):
        for times in product(range(5), repeat=width):
            for mask, sign in product(range(32), (1, -1)):
                allowed = tuple(rank for rank in range(5) if mask >> rank & 1)
                missing(times, sign, allowed, 5)
                cases += 1
    assert missing((0, 3), 1, (0, 1), 7) == 1
    return cases


def grouped_clocks(ranks, origin, direction):
    groups = defaultdict(list)
    for t, i in enumerate(range(origin, len(ranks) - 1, 2)):
        rank = projective.project(ranks[i:i + 2], direction)
        groups[rank].append(t)
    return dict(groups)


def lane_bound(ranks, origin, direction, steps, allowed):
    groups = grouped_clocks(ranks, origin, direction)
    return sum(missing(tuple(times), steps, allowed, P) for times in groups.values())


def plant_checks():
    master = random.Random(trial.MASTER_SEED)
    for _ in range(39 + 199 + 8 + 8):
        master.getrandbits(64)
    records = []
    for characters, slope, mixed in product(SUPPORTS, (1, -1), (False, True)):
        seed = master.getrandbits(64)
        rng = random.Random(seed)
        allowed = tuple(sorted(trial.ALPHABET.index(x) for x in characters))
        strips = (list(range(P)), list(range(P)))
        for strip in strips:
            rng.shuffle(strip)
        matrix = ((1, 1), (1, 2)) if mixed else ((1, 0), (0, 1))
        directions = projective.inverse_directions(matrix)
        eligible = 0
        for index, length in enumerate(trial.plants.LENGTHS):
            origin = index % 2
            phase = rng.randrange(P)
            body = [rng.choice(allowed) for _ in range(length)]
            cipher = body[:origin]
            for t, i in enumerate(range(origin, length - 1, 2)):
                u = strips[0][(body[i] + t + phase) % P]
                v = strips[1][(body[i + 1] + slope * t + phase) % P]
                cipher.extend((a * u + b * v) % P for a, b in matrix)
            eligible += len(cipher) - origin
            if len(cipher) < length:
                cipher.append(body[-1])
            slots = trial.triangles(replay.synthetic_rows(cipher))
            numbers = [slot["value"] for slot in slots]
            assert numbers == cipher
            assert lane_bound(numbers, origin, directions[0], 1, allowed) == 0
            assert lane_bound(numbers, origin, directions[1], slope, allowed) == 0
        records.append({"seed": seed, "support": len(allowed), "slope": slope, "matrix": matrix,
                        "eligible": eligible})
    return records


def study(ranks, independent, allowed, slope):
    local = {}
    for name in trial.NAMES:
        for origin, d in product((0, 1), range(84)):
            primary = grouped_clocks(ranks[name], origin, d)
            # Physical readback builds its groups by directly copying every qualifying clock.
            raw = independent[name]
            a, b = projective.DIRECTIONS[d]
            expected = defaultdict(list)
            for t in range((len(raw) - origin) // 2):
                c, e = raw[origin + 2 * t:origin + 2 * t + 2]
                expected[(a * c + b * e) % P].append(t)
            assert primary == dict(expected)
            local[name, origin, d] = tuple(
                sum(missing(tuple(times), step, allowed, P) for times in primary.values())
                for step in (1, slope)
            )
    scores = {}
    per_body = {}
    for a, b in sorted(projective.PAIR_MENU):
        per_body[a, b] = [
            min(local[name, origin, a][0] + local[name, origin, b][1] for origin in (0, 1))
            for name in trial.NAMES
        ]
        scores[a, b] = sum(per_body[a, b])
    literal = projective.inverse_directions(((1, 1), (1, 2)))

    def summary(menu):
        hist = Counter(scores[setting] for setting in menu)
        best = min(hist)
        return {"bound": best, "number_of_minimizers": hist[best],
                "histogram": dict(sorted(hist.items()))}

    return {
        "support_size": len(allowed), "slope": slope,
        "all": summary(projective.PAIR_MENU),
        "mixed": summary(projective.PAIR_MENU - projective.AXIS_PAIRS),
        "w156": {"bound": scores[literal], "body_bounds": per_body[literal]},
        "axes": [{"directions": pair, "bound": scores[pair]} for pair in sorted(projective.AXIS_PAIRS)],
    }


def main():
    started = trial.utc()
    timer = time.perf_counter()
    tiny = tiny_controls()
    plants = plant_checks()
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
    results = []
    for characters, slope in product(SUPPORTS, (1, -1)):
        allowed = tuple(sorted(trial.ALPHABET.index(letter) for letter in characters))
        results.append(study(ranks, physical_ranks, allowed, slope))
    lengths = [len(body) for body in ranks.values()]
    receipt = {
        "started_utc": started, "complete_utc": trial.utc(),
        "runtime_seconds": time.perf_counter() - timer,
        "command": "python3 -B scripts/work/W156/support.py",
        "tiny_controls": tiny, "disjoint_clock_control": 1, "plants": plants,
        "minimum_eligible_source_cells": sum(2 * ((n - 1) // 2) for n in lengths),
        "maximum_eligible_source_cells": sum(2 * (n // 2) for n in lengths),
        "supports": SUPPORTS, "matrix_count_per_slope": len(projective.PAIR_MENU), "eye": results,
    }
    trial.save_json(trial.RESULTS / "support.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key not in {"eye", "plants"}}, indent=2))
    for row in results:
        print(row["support_size"], row["slope"], row["all"]["bound"], row["mixed"]["bound"], row["w156"])


if __name__ == "__main__":
    main()
