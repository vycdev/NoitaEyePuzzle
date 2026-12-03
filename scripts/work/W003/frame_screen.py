"""Check literal five-card frames and the conditional sorted-chart selector."""

import csv
import json
import random
from itertools import combinations, permutations
from math import factorial
from pathlib import Path
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
MESSAGES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
WIDTH = 5
DECK_SIZE = 83
SHUFFLES = 199
DEAL_SEED = 2136003
SHUFFLE_SEED = 21360199


def frames_at(body, phase):
    return [
        (start, tuple(body[start : start + WIDTH]))
        for start in range(phase, len(body) - WIDTH + 1, WIDTH)
    ]


def duplicate_scan(frames):
    duplicates = [(start, frame) for start, frame in frames if len(set(frame)) < WIDTH]
    witness = None
    if duplicates:
        start, frame = duplicates[0]
        left, right = next(
            pair for pair in combinations(range(WIDTH), 2) if frame[pair[0]] == frame[pair[1]]
        )
        witness = {
            "body_start": start,
            "glyphs": frame,
            "body_equal_indices": [start + left, start + right],
            "glyph": frame[left],
        }
    return {"frames": len(frames), "duplicate_frames": len(duplicates), "first_duplicate": witness}


def forward_deal(hand):
    """Use Kleber's compressed-deck form for the independent forward control."""
    ordered = sorted(hand)
    hidden_ordinal = sum(ordered) % WIDTH
    hidden = ordered.pop(hidden_ordinal)
    compressed_rank = hidden - sum(card < hidden for card in ordered)
    order = list(permutations(ordered))[compressed_rank // WIDTH]
    return order + (hidden,)


def chart_record(frame, deck_size):
    displayed, hidden = frame[:-1], frame[-1]
    cards = sorted(displayed)
    displayed_sum = sum(cards)
    orders = list(permutations(cards))
    candidates = [
        rank for rank in range(deck_size)
        if rank not in cards and sum(card < rank for card in cards) == (displayed_sum + rank) % WIDTH
    ]
    displayed_rank = orders.index(displayed)
    decoded = candidates[displayed_rank] if displayed_rank < len(candidates) else None
    correct_order = orders[candidates.index(hidden)] if hidden in candidates else None
    return {
        "displayed": displayed,
        "displayed_rank": displayed_rank,
        "hidden": hidden,
        "decoded": decoded,
        "candidates": candidates,
        "correct_order": correct_order,
    }


def shuffle_report(records, seed):
    observed = sum(row["decoded"] == row["hidden"] for row in records)
    rng = random.Random(seed)
    counts = [
        sum(tuple(rng.sample(row["displayed"], WIDTH - 1)) == row["correct_order"] for row in records)
        for _ in range(SHUFFLES)
    ]
    exceedances = sum(count >= observed for count in counts)
    return {
        "seed": seed,
        "observed": observed,
        "shuffle_hits": counts,
        "shuffle_exceedances": exceedances,
        "plus_one_tail": (1 + exceedances) / (1 + SHUFFLES),
    }


def run_controls():
    toy_hand = (11, 15, 20, 24, 29)
    toy = forward_deal(toy_hand)
    toy_record = chart_record(toy, 30)
    assert toy == (11, 24, 20, 15, 29) and toy_record["decoded"] == 29
    rng = random.Random(DEAL_SEED)
    phases = []
    plant_records = []
    for phase in range(WIDTH):
        deck = rng.sample(range(DECK_SIZE), DECK_SIZE)
        frames = [forward_deal(deck[start : start + WIDTH]) for start in range(0, 40, WIDTH)]
        body = deck[40 : 40 + phase] + [card for frame in frames for card in frame] + deck[44:48]
        clean = duplicate_scan(frames_at(body, phase))
        assert clean == {"frames": 8, "duplicate_frames": 0, "first_duplicate": None}
        records = [chart_record(frame, DECK_SIZE) for _, frame in frames_at(body, phase)]
        assert all(record["decoded"] == record["hidden"] for record in records)
        plant_records.extend(records)

        body[phase + 2] = body[phase]
        assert all(a != b for a, b in zip(body, body[1:]))
        injected = duplicate_scan(frames_at(body, phase))
        assert injected["duplicate_frames"] == 1
        assert injected["first_duplicate"]["body_equal_indices"] == [phase, phase + 2]
        phases.append({"phase": phase, "clean": clean, "injected": injected})
    return {
        "toy_hand": toy_hand,
        "toy_chart": toy_record,
        "deal_seed": DEAL_SEED,
        "phases": phases,
        "plant_order_null": shuffle_report(plant_records, SHUFFLE_SEED),
    }


def load_bodies():
    messages = {name: [] for name in MESSAGES}
    with (ROOT / "data/derived/trigrams.csv").open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            values = messages[row["message"]]
            assert int(row["index"]) == len(values)
            values.append(int(row["value"]))
    bodies = {name: values[1:] for name, values in messages.items()}
    assert tuple(map(len, bodies.values())) == LENGTHS
    assert all(body[0] == 66 for body in bodies.values())
    return bodies


def audit_with_json(eye, labels, candidate_bank):
    source = json.loads((ROOT / "data/derived/messages.json").read_text(encoding="utf-8"))["messages"]
    ranks = {glyph: rank for rank, glyph in enumerate(labels)}
    for name in MESSAGES:
        row = eye[name]
        raw = source[name]["values"]
        assert row["body"] == raw[1:] and raw[1] == 66
        for phase, scan in enumerate(row["phases"]):
            starts = range(phase + 1, len(raw) - 4, WIDTH)
            failing = []
            for start in starts:
                for left, right in combinations(range(start, start + WIDTH), 2):
                    if raw[left] == raw[right]:
                        failing.append((start, left, right))
                        break
            assert scan["frames"] == len(starts) and scan["duplicate_frames"] == len(failing)
            if failing:
                start, left, right = failing[0]
                assert scan["first_duplicate"] == {
                    "body_start": start - 1,
                    "glyphs": tuple(raw[start : start + WIDTH]),
                    "body_equal_indices": [left - 1, right - 1],
                    "glyph": raw[left],
                }
            else:
                details = scan["chart"]["frame_details"]
                assert len(starts) == len(details)
                for start, frame in zip(starts, details):
                    displayed = raw[start : start + WIDTH - 1]
                    visible_ranks = [ranks[glyph] for glyph in displayed]
                    permutation_rank = sum(
                        factorial(3 - i) * sum(rank > later for later in visible_ranks[i + 1 :])
                        for i, rank in enumerate(visible_ranks)
                    )
                    complement = [glyph for glyph in labels if glyph not in displayed]
                    candidates = complement[(-sum(visible_ranks)) % WIDTH :: WIDTH]
                    decoded = candidates[permutation_rank] if permutation_rank < len(candidates) else None
                    assert candidate_bank[tuple(sorted(displayed))] == candidates
                    assert frame == {
                        "body_start": start - 1,
                        "displayed": tuple(displayed),
                        "revealed": raw[start + WIDTH - 1],
                        "displayed_rank": permutation_rank,
                        "decoded": decoded,
                    }


def run_eye():
    bodies = load_bodies()
    labels = sorted({glyph for body in bodies.values() for glyph in body})
    assert len(labels) == DECK_SIZE
    ranks = {glyph: rank for rank, glyph in enumerate(labels)}
    candidate_bank = {}
    eye = {}
    for body_index, (name, body) in enumerate(bodies.items()):
        scans = []
        for phase in range(WIDTH):
            frames = frames_at(body, phase)
            scan = {"phase": phase, **duplicate_scan(frames)}
            if scan["duplicate_frames"] == 0:
                records = [chart_record(tuple(ranks[glyph] for glyph in frame), DECK_SIZE)
                           for _, frame in frames]
                order_null = shuffle_report(records, SHUFFLE_SEED + 1 + WIDTH * body_index + phase)
                details = []
                for (start, frame), record in zip(frames, records):
                    display_set = tuple(sorted(frame[:-1]))
                    candidate_bank[display_set] = [labels[rank] for rank in record["candidates"]]
                    decoded = record["decoded"]
                    details.append({
                        "body_start": start,
                        "displayed": frame[:-1],
                        "revealed": frame[-1],
                        "displayed_rank": record["displayed_rank"],
                        "decoded": labels[decoded] if decoded is not None else None,
                    })
                scan["chart"] = {
                    "order_null": order_null,
                    "passes_all": order_null["observed"] == len(frames),
                    "all_pass_tail_adjusted": min(1.0, len(MESSAGES) * WIDTH * 24 ** (-len(frames)))
                    if order_null["observed"] == len(frames) else None,
                    "selector_hits": sum(record["correct_order"] is not None for record in records),
                    "frame_details": details,
                }
            scans.append(scan)
        eye[name] = {"body": body, "phases": scans}
    audit_with_json(eye, labels, candidate_bank)
    for row in eye.values():
        row["length"] = len(row.pop("body"))
    chart = {"labels": labels, "candidates_by_display_set": [
        {"display_set": display_set, "fifths": candidates}
        for display_set, candidates in sorted(candidate_bank.items())
    ]}
    return eye, chart


def main():
    started = perf_counter()
    controls = run_controls()
    eye, chart = run_eye()
    elapsed = perf_counter() - started
    receipt = {
        "controls": controls,
        "eye": eye,
        "sorted_chart": chart,
        "json_pairwise_audit_passed": True,
        "seconds": elapsed,
    }
    (ROOT / "results/work/W003/frame_screen.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(f"Controls and Eye scan passed execution checks in {elapsed:.6f} seconds")


if __name__ == "__main__":
    main()
