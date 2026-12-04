"""Fresh repeated-source calibration for each matched W210 key."""
import argparse
from collections import Counter
from itertools import combinations, permutations
from random import Random
from statistics import median
import time

from main import TRIPLET, match_triplet
from model import (
    BULK, E4, RESULTS, SWAP_COUNTS, W4, WIDTH, digest, draw_base, draw_sources,
    draw_swaps, encode, get, pull_tables, put, read_runes, replace, utc,
)
from observe import GAPS, physical_check, validate_key

SHIFTS = (0, 16)
ARMS = ("exact", "one_edit")
METRICS = ("rejoins", "first_gaps", "gap_xor")
DOSES = (1, 4, 16, 64, 128)
SPLIT = 128
N_BANKS = 2 * SPLIT
EDIT = 15
ROWS = tuple((shift, arm) for shift in SHIFTS for arm in ARMS)
KEYS = tuple(
    f"{dose}/{shift}/{arm}/{metric}"
    for dose in DOSES for shift, arm in ROWS for metric in METRICS
)
EVENTS = tuple((i, i + gap) for gap in GAPS for i in range(WIDTH - gap))
EVENT_BIT = {event: 1 << idx for idx, event in enumerate(EVENTS)}
EDIT_MASK = sum(bit for (i, j), bit in EVENT_BIT.items() if i <= EDIT <= j)
TRIPLET_MASK = sum(1 << k for k in TRIPLET)


def gap_profile(body):
    mask = 0
    first = [0] * WIDTH
    for bit, (i, j) in enumerate(EVENTS):
        if body[i] == body[j]:
            mask |= 1 << bit
            if not first[i]:
                first[i] = j - i
    return mask, first


def independently_grouped(body):
    groups = {}
    for i, glyph in enumerate(body):
        groups.setdefault(glyph, []).append(i)
    mask = 0
    first = [0] * WIDTH
    for positions in groups.values():
        for i, j in combinations(positions, 2):
            bit = EVENT_BIT.get((i, j))
            if bit:
                mask |= bit
                if not first[i]:
                    first[i] = j - i
    return mask, first


def count_bits(value):
    # The repository PATH also supports Python 3.9, which lacks int.bit_count.
    return bin(value).count("1")


def build_panels(runes, bank):
    controls = []
    for source_index in range(DOSES[-1]):
        source_draw = DOSES[-1] * bank + source_index
        plain, donor, _ = draw_sources(runes, "dose", source_draw)
        edit_rng = Random(f"W210/dose/edit/{source_draw}")
        extra = edit_rng.randrange(25)
        if extra >= donor[EDIT]:
            extra += 1
        altered = replace(donor, EDIT, (extra,))
        left = replace(plain[E4], 40, donor)
        right_by_row = []
        first_diff_by_row = []
        for phase, arm in ROWS:
            right = replace(plain[W4], 40 + phase, donor if arm == "exact" else altered)
            # Absolute left index of the first difference in the shifted alignment.
            first = next((i for i in range(40 + WIDTH) if left[i] != right[i + phase]), None)
            right_by_row.append(right)
            first_diff_by_row.append(first)
        controls.append((left, right_by_row, first_diff_by_row))
    return controls


def episode(base, swaps, tables, panel, audit, counters):
    left_plain, right_by_row, first_diff_by_row = panel
    left = encode(base, tables, left_plain)
    if audit:
        physical_check(base, swaps, left_plain, left)
    left_window = left[40:40 + WIDTH]
    left_mask, a = gap_profile(left_window)
    assert (left_mask, a) == independently_grouped(left_window)
    scores = []
    chars = len(left)
    for (phase, arm), right_plain, first_diff in zip(ROWS, right_by_row, first_diff_by_row):
        right = encode(base, tables, right_plain)
        chars += len(right)
        if audit:
            physical_check(base, swaps, right_plain, right)
        right_window = right[40 + phase:40 + phase + WIDTH]
        right_mask, b = gap_profile(right_window)
        assert (right_mask, b) == independently_grouped(right_window)
        difference = left_mask ^ right_mask
        if arm == "exact":
            assert not difference
        else:
            assert difference & ~EDIT_MASK == 0
            counters["edited_windows_with_gap_change"] += bool(difference)
        first_gap = sum(x != y for x, y in zip(a, b) if x and y)
        assert first_gap == len({i for i, (x, y) in enumerate(zip(a, b)) if min(x, y) > 0 and x != y})

        eligible = max(40, first_diff + 1) if first_diff is not None else 40 + WIDTH
        rejoin = sum(left[t] == right[t + phase] for t in range(eligible, 40 + WIDTH))
        earlier_different = False
        replay = 0
        for t, (x, y) in enumerate(zip(left_plain, right_plain[phase:])):
            if t >= 40 + WIDTH:
                break
            if t >= 40 and earlier_different:
                replay += left[t] == right[t + phase]
            earlier_different |= x != y
        assert replay == rejoin and eligible == 40
        scores.extend((rejoin, first_gap, count_bits(difference)))

    counters["carrier_bodies"] += 1 + len(ROWS)
    counters["carrier_characters"] += chars
    if audit:
        counters["physical_bodies"] += 1 + len(ROWS)
        counters["physical_characters"] += chars
    return scores


def generate():
    start = time.perf_counter()
    runes = read_runes()
    paths = {part: [] for part in ("train", "observations", "answers")}
    counters = Counter()
    assert len(EVENTS) == len(EVENT_BIT) == 253 and count_bits(EDIT_MASK) == 88
    for bank in range(N_BANKS):
        if time.perf_counter() - start > 3300:
            raise TimeoutError(f"UNKNOWN: W210 dose generation cap after {bank}/{N_BANKS} banks")
        base = draw_base("dose", bank)
        panels = build_panels(runes, bank)
        order = list(SWAP_COUNTS)
        Random(f"W210/dose/order/{bank}").shuffle(order)
        for group, k in enumerate(order):
            swaps, attempts = draw_swaps(base, "dose", bank, k)
            counters["maximum_attempts"] = max(counters["maximum_attempts"], attempts)
            counters["no_double_checks"] += validate_key(base, swaps, k)
            tables = pull_tables(base, swaps)
            nested = [0] * (len(ROWS) * len(METRICS))
            measures = []
            for t, panel in enumerate(panels):
                audit = t < 8 or (t + 1) % 16 == 0
                scores = episode(base, swaps, tables, panel, audit, counters)
                for i, score in enumerate(scores):
                    nested[i] += score
                if t + 1 in DOSES:
                    measures.extend(nested)
            assert len(measures) == len(KEYS)
            opaque = f"{bank:03d}-{group}"
            row = {"id": opaque, "draw": bank, "values": measures}
            if bank < SPLIT:
                paths["train"].append({**row, "k": k})
            else:
                paths["observations"].append(row)
                paths["answers"].append({"id": opaque, "k": k})
        if (bank + 1) % 16 == 0:
            print(f"W210 dose progress {bank + 1}/{N_BANKS} at {utc()}", flush=True)

    for part, rows in paths.items():
        put(BULK / f"dose_{part}.json", rows)
    put(RESULTS / "dose_generation.json", {
        "utc": utc(),
        "seconds": time.perf_counter() - start,
        "counters": dict(counters),
        "partition_rows": {part: len(rows) for part, rows in paths.items()},
        "sha256": {part: digest(BULK / f"dose_{part}.json") for part in paths},
    })


def calibrate():
    started = time.perf_counter()
    train = get(BULK / "dose_train.json")
    holdout = get(BULK / "dose_observations.json")
    intervals = []
    for i in range(len(KEYS)):
        bands = []
        for k in SWAP_COUNTS:
            scores = sorted(row["values"][i] for row in train if row["k"] == k)
            assert len(scores) == SPLIT
            bands.append((scores[6], scores[121]))
        intervals.append(bands)
    predictions = {
        row["id"]: [
            sum(1 << k for k, band in enumerate(bands) if band[0] <= score <= band[1])
            for score, bands in zip(row["values"], intervals)
        ]
        for row in holdout
    }
    target = RESULTS / "dose_seal.json"
    put(target, {"keys": KEYS, "intervals": intervals, "predictions": predictions, "utc": utc(),
                 "input_sha256": {p: digest(BULK / f"dose_{p}.json") for p in ("train", "observations")},
                 "seconds": time.perf_counter() - started})
    print(f"Sealed {len(predictions)} dose prediction rows. SHA-256 {digest(target)}")


def grouped(mode, mask):
    if mode == "full":
        return [k for k in TRIPLET if mask & (1 << k)]
    return [label for label, bits in ((1, 1 << 1), (34, (1 << 3) | (1 << 4))) if mask & bits]


def label_mode(mode, assignment):
    if mode == "full":
        return assignment
    return tuple(1 if k == 1 else 34 for k in assignment)


def build_matching(triplet_ids, reference):
    moves = tuple(permutations(TRIPLET))
    matches = {}
    for mode in ("full", "pooled"):
        possible_outcomes = {p: label_mode(mode, p) for p in moves}
        for i, key in enumerate(KEYS):
            candidates = {}
            for draw, ids in enumerate(triplet_ids):
                row = [grouped(mode, reference[opaque][i] & TRIPLET_MASK) for opaque in ids]
                valid = {move for move, outcome in possible_outcomes.items() if match_triplet(row, outcome)}
                if valid:
                    candidates[draw] = valid
            matches[(mode, key)] = candidates
    return matches, moves


def compare_ranges(triplet_ids, reference, i, j):
    metrics = Counter()
    for draw in triplet_ids:
        for opaque in draw:
            x, y = reference[opaque][i], reference[opaque][j]
            if not (x and y):
                metrics["empty"] += 1
            elif x == y:
                metrics["same"] += 1
            elif x & y:
                metrics["overlap"] += 1
            else:
                metrics["disjoint"] += 1
    return dict(metrics)


def evaluate(checksum):
    start = time.perf_counter()
    sealed_path = RESULTS / "dose_seal.json"
    assert digest(sealed_path) == checksum
    sealed = get(sealed_path)
    for part, expected in sealed["input_sha256"].items():
        assert digest(BULK / f"dose_{part}.json") == expected
    generation = get(RESULTS / "dose_generation.json")
    assert generation["sha256"]["answers"] == digest(BULK / "dose_answers.json")
    klass = {row["id"]: row["k"] for row in get(BULK / "dose_answers.json")}
    keyed = {(row["draw"], klass[row["id"]]): row for row in get(BULK / "dose_observations.json")}
    draws = range(SPLIT, N_BANKS)
    inferred = sealed["predictions"]
    triplet_ids = [[keyed[draw, k]["id"] for k in TRIPLET] for draw in draws]
    matching, moves = build_matching(triplet_ids, inferred)
    performance = {
        (mode, key): sum(TRIPLET in true_candidates for true_candidates in rows.values())
        for (mode, key), rows in matching.items()
    }
    rng = Random("W210/dose/label-null")
    maxima = Counter()
    for _ in range(1999):
        labels = rng.choices(moves, k=SPLIT)
        top = max(sum(labels[draw] in moves for draw, moves in rows.items())
                  for rows in matching.values())
        maxima[top] += 1
    summaries = {}
    for i, key in enumerate(KEYS):
        summaries[key] = {}
        for k in SWAP_COUNTS:
            samples = [keyed[draw, k] for draw in draws]
            values = [row["values"][i] for row in samples]
            bands = [inferred[row["id"]][i] for row in samples]
            summaries[key][k] = {
                "minimum": min(values), "maximum": max(values), "median": median(values),
                "mean": sum(values) / len(values),
                "true_covered": sum(bool(band & (1 << k)) for band in bands),
            }
    comparisons = {}
    for dose in DOSES:
        for shift, arm in ROWS:
            hit = f"{dose}/{shift}/{arm}/rejoins"
            for metric in METRICS[1:]:
                gap = f"{dose}/{shift}/{arm}/{metric}"
                if min(performance["full", hit], performance["full", gap]) >= 96:
                    comparisons[gap] = compare_ranges(triplet_ids, inferred, KEYS.index(hit), KEYS.index(gap))
    put(RESULTS / "dose_results.json", {
        "utc": utc(), "sealed_sha256": checksum,
        "seconds": time.perf_counter() - start,
        "label_null_max_histogram": dict(maxima),
        "triplet_successes": {f"{mode}/{key}": score for (mode, key), score in performance.items()},
        "adjusted_tail": {
            f"{mode}/{key}": (1 + sum(n for largest, n in maxima.items() if largest >= score)) / 2000
            for (mode, key), score in performance.items()
        },
        "heldout_scores": summaries,
        "powered_range_comparisons": comparisons,
    })
    for mode in ("full", "pooled"):
        print(mode, "maximum successful triplets:", max(s for (m, _), s in performance.items() if m == mode))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "calibrate", "evaluate"))
    parser.add_argument("--seal")
    args = parser.parse_args()
    if args.stage == "generate":
        generate()
    elif args.stage == "calibrate":
        calibrate()
    else:
        evaluate(args.seal)
