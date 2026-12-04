"""Verify alphabet-count and shared-opening constraints for the W261 routes."""

from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path
from random import Random
import signal
from time import perf_counter

from indicator import indicator_null
import replay
from trial import (
    BULK, KEYS, NULL_COUNT, PANELS, PREFIX, PROSE, RESULT, RUN_CAP, SEED, decode_alphabet,
    menu, pin, protocol_digest, read_eye, route, shuffle_packet, utc, write,
)

REPERTOIRES = (PROSE, PROSE + ".,!?\"'-:;", PROSE + ".,!?\"'-:;" + "abcdefghijklmno")
RANK_BUDGETS = (30, 39, 54, 68)
GROUPS = (
    ("all", tuple(range(9)), 2),
    ("E1,W1,E2", (0, 1, 2), 24),
    ("E4,W4,E5", (6, 7, 8), 20),
)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def outside_floor(counts, budget):
    ordered = sorted(counts, reverse=True)
    return sum(ordered[budget:])


def rank_floor_by_layers(counts, budget):
    # A largest-k sum has one term per selected column of each histogram layer.
    kept = sum(min(budget, sum(count >= level for count in counts))
               for level in range(1, max(counts, default=0) + 1))
    return sum(counts) - kept


def min_outside(counts, budget):
    direct = outside_floor(counts, budget)
    assert direct == rank_floor_by_layers(counts, budget)
    return direct


def verify_histogram_rule():
    cases = 0
    for counts in product(range(4), repeat=5):
        for budget in range(6):
            brute = min(sum(counts) - sum(selected) for selected in combinations(counts, budget))
            assert min_outside(counts, budget) == brute
            cases += 1
    assert min_outside(tuple(Counter([2, 3, 2, 3]).values()), 2) == 0
    assert min_outside(tuple(Counter([4, 3, 2, 3]).values()), 2) == 1
    return cases


def check_histograms(raw, frame_count, chart, output):
    counts = [Counter(row[frame_count:]) for row in raw]
    widths = {}
    literal = {}
    for setting, text in zip(menu(), output["eyes"]):
        alphabet = decode_alphabet(setting.key, setting.mixed)
        assert alphabet == replay.chart_letters(setting.key, setting.mixed)
        cell_counts = [
            [sum(hist[glyph] for glyph, letter in zip(chart, alphabet) if letter in repertoire)
             for repertoire in REPERTOIRES]
            for hist in counts
        ]
        assert all(cell_counts == other for other in literal.values())
        literal[setting.label] = cell_counts
        for candidate in [text] + [draw["texts"][len(literal) - 1] for draw in output["nulls"]]:
            assert cell_counts == [
                [sum(letter in repertoire for letter in body) for repertoire in REPERTOIRES]
                for body in candidate
            ]
    for budget in RANK_BUDGETS:
        widths[budget] = {
            "panel": [min_outside(tuple(hist.values()), budget) for hist in counts],
            "pair": [
                {"panels": [PANELS[i], PANELS[j]],
                 "outside": min_outside(tuple((counts[i] + counts[j]).values()), budget)}
                for i, j in combinations(range(len(counts)), 2)
            ],
            "pooled": min_outside(tuple(sum(counts, Counter()).values()), budget),
        }
    return {
        "body_label_support": [len(hist) for hist in counts],
        "pooled_label_support": len(sum(counts, Counter())),
        "literal_cell_counts_by_panel": next(iter(literal.values())),
        "literal_repertoire_checks": len(menu()) * (1 + len(output["nulls"])) * len(counts) * len(REPERTOIRES),
        "arbitrary_bijection_outside_counts": widths,
    }


def source_destinations(length, setting):
    if setting.arm == "identity":
        return list(range(length))
    destinations = list(range(length))
    width = len(setting.key)
    full_rows, remainder = divmod(length, width)
    heights = [full_rows + (col < remainder) for col in range(width)]
    for key in setting.passes:
        contributions = []
        for column, letter in enumerate(key):
            earlier_groups = sum(heights[j] for j, char in enumerate(key) if char < letter)
            ties_before = [j for j in range(column) if key[j] == letter]
            if setting.arm == "tied":
                contributions.append((earlier_groups + len(ties_before), key.count(letter)))
            else:
                contributions.append((earlier_groups + sum(heights[j] for j in ties_before), 1))
        destinations = [
            contributions[column][0] + row * contributions[column][1]
            for row, column in (divmod(index, width) for index in destinations)
        ]
    return destinations


def checked_maps(lengths, setting):
    maps = [source_destinations(length, setting) for length in lengths]
    for size, positions in zip(lengths, maps):
        orders = route(size, setting.passes, setting.arm)
        assert all(positions[position] == index for index, position in enumerate(orders))
        assert [positions[source] for source in replay.grid_encode(
            list(range(size)), setting.passes, setting.arm)] == list(range(size))
    return maps


def openings(bodies, positions, index_group, span):
    leading_conflict, prefix_conflict = None, None
    for slot in range(span):
        for i, j in combinations(index_group, 2):
            left, right = positions[i][slot], positions[j][slot]
            x, y = bodies[i][left], bodies[j][right]
            if x == y:
                continue
            conflict = {"plaintext_index": slot, "panels": [PANELS[i], PANELS[j]],
                        "ciphertext_body_indices": [left, right], "glyphs": [x, y]}
            if leading_conflict is None:
                leading_conflict = conflict
            if left < PREFIX and right < PREFIX and prefix_conflict is None:
                prefix_conflict = conflict
        if leading_conflict is not None and prefix_conflict is not None:
            break
    return {"span": span, "first_mismatch": leading_conflict, "frozen_prefix_mismatch": prefix_conflict}


def verify_openings(lengths, setting, positions, frame_count):
    rng = Random(SEED + 200_000)
    source = [list(range(24)) + [rng.randrange(24, 83) for _ in range(length - 24)]
              for length in lengths]
    bodies = [replay.grid_encode(row, setting.passes, setting.arm) for row in source]
    tested = 0
    for _, indices, standard_span in GROUPS:
        span = standard_span + 1 - frame_count
        assert openings(bodies, positions, indices, span)["first_mismatch"] is None
        new = [list(row) for row in bodies]
        damaged = indices[-1]
        new[damaged][positions[damaged][span - 1]] = 82
        fault = openings(new, positions, indices, span)["first_mismatch"]
        assert fault["plaintext_index"] == span - 1 and fault["glyphs"] == [span - 1, 82]
        tested += 2
    return tested


def opening_check(raw, frame_count, null_receipt):
    sizes = [len(row) - frame_count for row in raw]
    bodies = [row[frame_count:] for row in raw]
    unique = [setting for setting in menu() if not setting.mixed and (
        setting.arm != "identity" or setting.key == KEYS[0])]
    assert len(unique) == 9
    null_bodies = []
    rng = Random(SEED)
    for item in null_receipt["null_packets"]:
        seed = rng.getrandbits(64)
        assert seed == item["seed"]
        null, attempts = (shuffle_packet if frame_count == 1 else indicator_null)(raw, seed)
        assert attempts == item["attempts"]
        null_bodies.append([row[frame_count:] for row in null])
    assert len(null_bodies) == NULL_COUNT
    results = {}
    controls = 0
    for setting in unique:
        positions = checked_maps(sizes, setting)
        controls += verify_openings(sizes, setting, positions, frame_count)
        rows = {}
        for group, indices, standard_span in GROUPS:
            span = standard_span + 1 - frame_count
            observed = openings(bodies, positions, indices, span)
            nulls = [openings(null, positions, indices, span) for null in null_bodies]
            observed["null_opening_matches"] = sum(row["first_mismatch"] is None for row in nulls)
            observed["null_prefix_witnesses"] = sum(row["frozen_prefix_mismatch"] is not None for row in nulls)
            rows[group] = observed
        results[setting.label] = rows
    return {"source_coordinate_checks": sum(sizes) * len(unique), "synthetic_checks": controls, "routes": results}


def main():
    signal.alarm(RUN_CAP)
    started_utc, started = utc(), perf_counter()
    tiny = verify_histogram_rule()
    raw, chart = read_eye()
    histograms, opening_frames = {}, {}
    for name, frame_count, receipt_file, output_file in (
        ("canonical", 1, "screen.json", "outputs.json"),
        ("external_indicator", 2, "indicator.json", "indicator_outputs.json"),
    ):
        screen_receipt = load(RESULT / receipt_file)
        path = BULK / output_file
        assert pin(path) == screen_receipt["outputs"]
        histograms[name] = check_histograms(raw, frame_count, chart, load(path))
        opening_frames[name] = opening_check(raw, frame_count, screen_receipt)
    receipt = write(RESULT / "certificates.json", {
        "start_utc": started_utc, "end_utc": utc(), "wall_seconds": perf_counter() - started,
        "script": pin(Path(__file__)), "command": "python3 -B scripts/work/W261/certificates.py",
        "inventory_protocol_sha256": protocol_digest(
            "### Follow-up 1 — Character inventories under any within-body route",
            "### Follow-up 2 — Shared openings and a third route implementation",
        ),
        "opening_protocol_sha256": protocol_digest(
            "### Follow-up 2 — Shared openings and a third route implementation",
            "### Follow-up 3 — Bilingual prose and matched scrambled words with no doubles",
        ),
        "tiny_histogram_checks": tiny, "literal_repertoires": REPERTOIRES,
        "histograms": histograms, "openings": opening_frames,
    })
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
