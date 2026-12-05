"""Screen the fixed W364 grid and calibrate all six chart settings."""

import hashlib
import json
import random
import sys
from collections import Counter
from pathlib import Path
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from work.W007.delayed_parity import INPUT, LENGTHS, ORDER, no_doubles, read_eye_bodies

OUT = ROOT / "results/work/W364"
WORD = "REDACTED"
LETTERS = tuple(dict.fromkeys(WORD))
MARKER = 66
MODULUS = 83
ROUNDS = 7
WIDTH = len(WORD)
GRID_END = 1 + ROUNDS * WIDTH
PANELS = range(len(ORDER))
SLOPES = (0, 1, 9)
MENU = tuple((slope, scope) for slope in SLOPES for scope in ("common", "local"))
SEED = 20261203364
NULL_COUNT = 399
CAP = 10_000
TARGET = 6


def corrected_grid(bodies, ranks, slope):
    return tuple(
        tuple(
            tuple((ranks[glyph] - slope * round_no) % MODULUS for glyph in
                  body[1 + WIDTH * round_no:1 + WIDTH * (round_no + 1)])
            for round_no in range(ROUNDS)
        )
        for body in bodies
    )


def describe_cell(coordinate):
    panel, round_no, slot = coordinate
    body = 1 + WIDTH * round_no + slot
    return {
        "panel": ORDER[panel], "round": round_no, "slot": slot,
        "body_cell": body, "raw_index": body + 1,
    }


def conflict(kind, prior, current):
    return {"kind": kind, "prior": describe_cell(prior), "current": describe_cell(current)}


def train(grid, panels):
    forward, inverse = {}, {}
    for panel in panels:
        for round_no in (0, 1):
            for slot, (letter, rank) in enumerate(zip(WORD, grid[panel][round_no])):
                here = (panel, round_no, slot)
                if letter in forward and forward[letter][0] != rank:
                    return None, conflict("forward", forward[letter][1], here)
                if rank in inverse and inverse[rank][0] != letter:
                    return None, conflict("inverse", inverse[rank][1], here)
                forward.setdefault(letter, (rank, here))
                inverse.setdefault(rank, (letter, here))
    assert set(forward) == set(WORD) and len(inverse) == len(forward)
    return (forward, inverse), None


def forecast(grid, panel, first_round, chart):
    forward, inverse = chart
    for round_no in range(first_round, ROUNDS):
        for slot, (letter, rank) in enumerate(zip(WORD, grid[panel][round_no])):
            expected, prior = forward[letter]
            if rank != expected:
                return conflict("forward", prior, (panel, round_no, slot))
            assert inverse[rank][0] == letter
    return None


def evaluate(grid, scope):
    if scope == "common":
        chart, first_training = train(grid, range(3))
        if first_training:
            return {
                "first_training_conflict": first_training, "first_forecast_conflict": None,
                "predicted_columns": [], "columns": {},
            }
        fits = [(chart, None)] * len(ORDER)
    else:
        fits = [train(grid, (panel,)) for panel in PANELS]

    columns = {}
    predicted = []
    for panel, (chart, failure) in enumerate(fits):
        first_round = 2 if scope == "local" or panel < 3 else 0
        missed = None if failure else forecast(grid, panel, first_round, chart)
        if failure is None and missed is None:
            predicted.append(ORDER[panel])
        columns[ORDER[panel]] = {"training": failure, "forecast": missed}
    return {
        "first_training_conflict": next(
            (row["training"] for row in columns.values() if row["training"]), None
        ),
        "first_forecast_conflict": next(
            (row["forecast"] for row in columns.values() if row["forecast"]), None
        ),
        "predicted_columns": predicted,
        "columns": columns,
    }


def packet(bodies, ranks):
    grids = {slope: corrected_grid(bodies, ranks, slope) for slope in SLOPES}
    return {
        setting: evaluate(grids[setting[0]], setting[1]) for setting in MENU
    }


def counts(settings):
    return [len(row["predicted_columns"]) for row in settings.values()]


def fingerprint(word):
    return [word.index(letter) for letter in word]


def wrong_word(rng, used):
    template = fingerprint(WORD)
    for draw in range(1, CAP + 1):
        word = "".join(rng.sample(WORD, WIDTH))
        if (word not in used and no_doubles(word) and word[0] != word[-1]
                and fingerprint(word) != template):
            return word, draw
    raise RuntimeError("Wrong-word draw cap")


def carrier_grid(word, chart, slope):
    return [MARKER] + [
        (chart[letter] + slope * round_no) % MODULUS
        for round_no in range(ROUNDS) for letter in word
    ]


def draw_carrier(rng, decoy, slope):
    for draw in range(1, CAP + 1):
        chart = dict(zip(LETTERS, rng.sample(range(MODULUS), len(LETTERS))))
        exact = carrier_grid(WORD, chart, slope)
        wrong = carrier_grid(decoy, chart, slope)
        if no_doubles(exact) and no_doubles(wrong):
            return exact, wrong, draw
    raise RuntimeError("Carrier chart draw cap")


def paired_control(rng, decoy, slope, scope):
    carriers = [draw_carrier(rng, decoy, slope) for _ in
                range(1 if scope == "common" else len(ORDER))]
    exact, wrong = [], []
    for panel, size in enumerate(LENGTHS):
        left, right, _ = carriers[0 if scope == "common" else panel]
        previous = {left[-1], right[-1]}
        tail = []
        for _ in range(size - GRID_END):
            label = rng.choice([rank for rank in range(MODULUS) if rank not in previous])
            tail.append(label)
            previous = {label}
        exact.append(left + tail)
        wrong.append(right + tail)
    return exact, wrong, [draw for _, _, draw in carriers]


def control_checks():
    from replay import verify

    rng = random.Random(SEED)
    ranks = {rank: rank for rank in range(MODULUS)}
    used = set()
    rows = []
    for index, (slope, scope) in enumerate(MENU):
        for _ in range(4):
            decoy, word_draws = wrong_word(rng, used)
            used.add(decoy)
            assert Counter(decoy) == Counter(WORD)
            left, right, chart_draws = paired_control(rng, decoy, slope, scope)
            for a, b in zip(left, right):
                assert a[0] == b[0] == MARKER and no_doubles(a) and no_doubles(b)
                assert Counter(a) == Counter(b)
            first, second = packet(left, ranks), packet(right, ranks)
            verify(left, tuple(ranks), first)
            verify(right, tuple(ranks), second)
            a, b = counts(first), counts(second)
            rows.append({
                "setting": index, "wrong_word": decoy, "wrong_word_draws": word_draws,
                "chart_draws": chart_draws, "exact_counts": a, "wrong_counts": b,
                "exact_call": a[index] >= TARGET, "wrong_call": b[index] >= TARGET,
            })
    return rows, forced_checks(ranks)


def forced_checks(ranks):
    from replay import verify

    rng = random.Random(SEED + 1)
    base = paired_control(rng, "REDEACTD", 0, "common")[0]
    fixtures = (
        ("split_E", 0, 0, 6, 12, "first_training_conflict", "forward"),
        ("split_D", 0, 1, 7, 12, "first_training_conflict", "forward"),
        ("merge_A_with_R", 0, 0, 3, 0, "first_training_conflict", "inverse"),
        ("untouched_last_D", 8, 6, 7, 12, "first_forecast_conflict", "forward"),
    )
    results = packet(base, ranks)
    assert counts(results)[0:2] == [9, 9]
    reports = []
    for name, panel, round_no, slot, replacement, stage, kind in fixtures:
        trained_rank = base[panel][1 + replacement] if replacement < WIDTH else next(
            rank for rank in ranks if rank not in base[panel][:1 + WIDTH]
        )
        changed = [body.copy() for body in base]
        changed[panel][1 + WIDTH * round_no + slot] = trained_rank
        assert all(map(no_doubles, changed))
        results = packet(changed, ranks)
        verify(changed, tuple(ranks), results)
        for mode in ("common", "local"):
            witness = results[0, mode][stage]
            assert witness["kind"] == kind
            assert witness["current"] == describe_cell((panel, round_no, slot))
        reports.append({"case": name, "common": results[0, "common"][stage],
                        "local": results[0, "local"][stage]})
    return reports


def suffix_shuffle(bodies, seed):
    """Apply W019's suffix rejection sampler with the W364 marker cutoff."""
    rng = random.Random(seed)
    packet_bodies, attempts = [], []
    for body in bodies:
        tail = list(body[1:])
        for draw in range(1, CAP + 1):
            rng.shuffle(tail)
            if tail[0] != body[0] and no_doubles(tail):
                packet_bodies.append((body[0], *tail))
                attempts.append(draw)
                break
        else:
            raise RuntimeError("No-double suffix shuffle draw cap")
    return packet_bodies, attempts


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run():
    from replay import JSON_INPUT, physical_bodies, verify

    t0 = perf_counter()
    control_rows, forced = control_checks()
    control_seconds = perf_counter() - t0
    positive = sum(row["exact_call"] for row in control_rows)
    negative = sum(row["wrong_call"] for row in control_rows)

    bodies = read_eye_bodies()
    physical = physical_bodies()
    assert physical == bodies
    labels = tuple(sorted({glyph for body in bodies for glyph in body}))
    ranks = {value: rank for rank, value in enumerate(labels)}
    t1 = perf_counter()
    eye = packet(bodies, ranks)
    word_conflicts = verify(physical, labels, eye)
    eye_score = max(counts(eye))
    null_rows = []
    rng = random.Random(SEED)
    histograms = [Counter(body) for body in bodies]
    for _ in range(NULL_COUNT):
        seed = rng.getrandbits(64)
        shuffled, attempts = suffix_shuffle(bodies, seed)
        assert [Counter(body) for body in shuffled] == histograms
        assert all(body[0] == MARKER and no_doubles(body) for body in shuffled)
        settings = packet(shuffled, ranks)
        verify(shuffled, labels, settings)
        null_rows.append({"seed": seed, "draws": attempts, "counts": counts(settings)})
    tail_count = 1 + sum(max(row["counts"]) >= eye_score for row in null_rows)
    tail = tail_count / (NULL_COUNT + 1)
    if positive < 18 or negative > 2:
        verdict = "UNCLEAR"
    elif eye_score < TARGET:
        verdict = "NOTHING"
    else:
        verdict = "SIGNAL" if tail <= .05 else "UNCLEAR"
    result = {
        "input_sha256": {str(path.relative_to(ROOT)): sha256(path)
                         for path in (INPUT, JSON_INPUT)},
        "order": ORDER, "body_lengths": LENGTHS, "ascending_labels": labels,
        "menu": MENU, "seed": SEED, "positive_calls": positive, "wrong_calls": negative,
        "controls": control_rows, "forced_checks": forced, "controls_seconds": control_seconds,
        "eye_by_setting": list(eye.values()), "eye_score": eye_score,
        "eye_word_conflicts": word_conflicts,
        "nulls": null_rows, "tail_count_inclusive": tail_count, "tail": tail,
        "eye_and_null_seconds": perf_counter() - t1, "verdict": verdict,
    }
    return result


if __name__ == "__main__":
    receipt = run()
    (OUT / "screen.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print({key: receipt[key] for key in ("positive_calls", "wrong_calls", "eye_score",
                                          "tail", "verdict", "eye_and_null_seconds")})
