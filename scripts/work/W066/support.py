"""Screen fixed lore charts for a bounded plaintext inventory without naming it."""

import itertools
import random
import time
from collections import Counter

import replay
from screen import (
    KEYWORDS, LENGTHS, MASTER_SEED, MODULUS, NAMES, NULL_COUNT, PHYSICAL_PATH,
    PRINTED, RESULTS, constrained_shuffle, mixed_ranks, no_double, read_eyes, write_json,
)

CORE_SIZES = (30, 40)
PREFIX = 24
REPLAY_PACKETS = (1, 50, 99)
SHUFFLE_CAP = 10_000
PLANT_SEED = MASTER_SEED + 2_000_000
SCHEDULES = {
    "1929-17": PRINTED["1929-17"],
    "1929-17+3": tuple(step + 3 for step in PRINTED["1929-17"]),
    "1929-17+4": tuple(step + 4 for step in PRINTED["1929-17"]),
    "1930-23": PRINTED["1930-23"],
}


def groups():
    return itertools.product(SCHEDULES, KEYWORDS, (1, -1))


def offsets(steps, phase, length, sign):
    shift = 0
    result = []
    for t in range(length):
        result.append(shift)
        shift = (shift + sign * steps[(phase + t) % len(steps)]) % MODULUS
    return result


def residue_counts(indices, shifts):
    counts = [0] * MODULUS
    for index, shift in zip(indices, shifts):
        counts[(index - shift) % MODULUS] += 1
    return counts


def summary(counts, sizes):
    ranked = sorted(counts, reverse=True)
    return [sum(count > 0 for count in ranked), *(sum(ranked[k:]) for k in sizes)]


def detailed_scan(bodies, chart, verify=None):
    inverse = {
        word: {chart[rank]: j for j, rank in enumerate(mixed_ranks(word))}
        for word in KEYWORDS
    }
    indexed = {word: [[mapping[x] for x in body] for body in bodies]
               for word, mapping in inverse.items()}
    tables = []
    for schedule, word, sign in groups():
        steps = SCHEDULES[schedule]
        by_body = [[] for _ in bodies]
        for phase in range(len(steps)):
            shifts = offsets(steps, phase, max(map(len, bodies)), sign)
            for i, body in enumerate(indexed[word]):
                counts = residue_counts(body, shifts)
                if verify is not None:
                    wheel = replay.mixed_chart(word, chart)
                    replayed = Counter(
                        (wheel.index(glyph) - sign * replay.prefix(steps, t, phase)) % MODULUS
                        for t, glyph in enumerate(verify[i])
                    )
                    assert all(replayed[rank] == n for rank, n in enumerate(counts)), (
                        schedule, word, sign, i, phase
                    )
                by_body[i].append(summary(counts, CORE_SIZES))
        tables.append(by_body)
    return tables


def summarize_groups(tables):
    output = []
    for (schedule, keyword, sign), by_body in zip(groups(), tables):
        per_body = [list(map(min, zip(*phase_stats))) for phase_stats in by_body]
        output.append({
            "schedule": schedule,
            "keyword": keyword,
            "sign": sign,
            "body_minima": dict(zip(NAMES, per_body)),
            "total_omissions": [sum(row[j] for row in per_body) for j in (1, 2)],
        })
    return output


def minima(tables):
    return [min(g["total_omissions"][j] for g in summarize_groups(tables)) for j in (0, 1)]


def positive_controls():
    rng = random.Random(PLANT_SEED)
    chart = [glyph for glyph in range(125) if glyph % 3 != 1][:MODULUS]
    for schedule, keyword, sign in groups():
        steps = SCHEDULES[schedule]
        wheel = replay.mixed_chart(keyword, chart)
        palette = rng.sample(range(MODULUS), CORE_SIZES[0])
        phases = rng.sample(range(len(steps)), len(LENGTHS))
        bodies = []
        for length, phase in zip(LENGTHS, phases):
            reset = rng.randrange(MODULUS)
            plain = list(itertools.islice(itertools.cycle(palette), length))
            physical = [
                wheel[(p + reset + sign * replay.prefix(steps, t, phase)) % MODULUS]
                for t, p in enumerate(plain)
            ]
            shifts = offsets(steps, phase, length, sign)
            counts = residue_counts([wheel.index(glyph) for glyph in physical], shifts)
            expected = Counter((p + reset) % MODULUS for p in plain)
            assert counts == [expected[i] for i in range(MODULUS)]
            bodies.append(physical)
        group_index = list(groups()).index((schedule, keyword, sign))
        observed = detailed_scan(bodies, chart)[group_index]
        assert all(rows[phase] == [30, 0, 0] for rows, phase in zip(observed, phases))


def tiny_subset_control():
    palettes = [list(itertools.combinations(range(7), k)) for k in range(1, 8)]
    for stream in itertools.product(range(7), repeat=4):
        counts = [stream.count(i) for i in range(7)]
        expected = [min(sum(x not in subset for x in stream) for subset in choices)
                    for choices in palettes]
        assert summary(counts, range(1, 8)) == [len(set(stream)), *expected]
    return 7**4


def prefix_null(bodies, seed):
    rng = random.Random(seed)
    packet, attempts = [], []
    for body in bodies:
        prefix, suffix = body[:PREFIX], body[PREFIX:]
        for draw in range(1, SHUFFLE_CAP + 1):
            reordered = rng.sample(suffix, len(suffix))
            if no_double([prefix[-1], *reordered]):
                packet.append(prefix + reordered)
                attempts.append(draw)
                break
        else:
            raise RuntimeError("Suffix permutation budget exceeded")
    return packet, attempts


def null_results(bodies, chart, seed_stream, preserve_prefix):
    rows = []
    for packet_id in range(1, NULL_COUNT + 1):
        seed = seed_stream.getrandbits(64)
        make_packet = prefix_null if preserve_prefix else constrained_shuffle
        packet, draws = make_packet(bodies, seed)
        assert all(Counter(src) == Counter(trial) and no_double(trial)
                   for src, trial in zip(bodies, packet))
        if preserve_prefix:
            assert all(src[:PREFIX] == trial[:PREFIX] for src, trial in zip(bodies, packet))
        scores = detailed_scan(packet, chart, verify=packet if packet_id in REPLAY_PACKETS else None)
        rows.append({"seed": seed, "draws": draws, "minimum_omissions": minima(scores)})
    return rows


def main():
    start = time.perf_counter()
    positive_controls()
    tiny = tiny_subset_control()
    eyes, _, chart = read_eyes()
    physical = replay.physical_panels(PHYSICAL_PATH)
    bodies = list(eyes.values())
    eye_scan = detailed_scan(bodies, chart, verify=[physical[name][1:] for name in NAMES])
    eye_minima = minima(eye_scan)
    seed_stream = random.Random(MASTER_SEED)
    nulls = {
        "histogram_no_double": null_results(bodies, chart, seed_stream, False),
        "prefix24_histogram_no_double": null_results(bodies, chart, seed_stream, True),
    }
    tails = {kind: [1 + sum(row["minimum_omissions"][0] <= eye_minima[0] for row in rows),
                    1 + len(rows)] for kind, rows in nulls.items()}
    receipt = {
        "command": "python3 -B scripts/work/W066/support.py",
        "sizes": CORE_SIZES, "schedules": SCHEDULES, "signs": [1, -1],
        "seed": MASTER_SEED, "positive_seed": PLANT_SEED, "prefix_length": PREFIX,
        "positive_packets": len(list(groups())), "exhaustive_tiny_cases": tiny,
        "groups": summarize_groups(eye_scan), "eye_best_omissions": eye_minima,
        "null_records": nulls, "inclusive_lower_tail_size_30": tails,
        "phase_checks_per_body": sum(len(SCHEDULES[g[0]]) for g in groups()),
        "replay_packet_ids_in_each_null": REPLAY_PACKETS,
        "elapsed_seconds": time.perf_counter() - start,
    }
    write_json(RESULTS / "support.json", receipt)
    print(f"Eye minimum omissions at sizes 30 and 40: {eye_minima}")
    print(f"Inclusive size-30 tails: {tails}")


if __name__ == "__main__":
    main()
