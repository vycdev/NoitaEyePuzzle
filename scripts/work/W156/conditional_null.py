"""Replay copy counts and preserve each body's entire equality kernel."""

import json
import random
import time
from collections import Counter, defaultdict
from itertools import product

import trial
import replay


COUNT = 199
INVERSE_MIX = {
    ((u + v) % 83, (u + 2 * v) % 83): (u, v)
    for u, v in product(range(83), repeat=2)
}


def kernel(sequence):
    seen = {}
    return tuple(seen.setdefault(value, i) for i, value in enumerate(sequence))


def frequency_groups(raw):
    counts = Counter(raw[1:])
    groups = defaultdict(list)
    pinned = set(raw[1:25])
    for glyph in sorted(counts.keys() - pinned):
        groups[counts[glyph]].append(glyph)
    return dict(sorted(groups.items()))


def relabel(sequences, seed):
    rng = random.Random(seed)
    output = {}
    for name in trial.NAMES:
        raw = sequences[name]
        mapping = {}
        for glyphs in frequency_groups(raw).values():
            images = list(glyphs)
            rng.shuffle(images)
            mapping.update(zip(glyphs, images))
        candidate = raw[:1] + [mapping.get(glyph, glyph) for glyph in raw[1:]]
        assert candidate[:25] == raw[:25] and Counter(candidate[1:]) == Counter(raw[1:])
        assert kernel(candidate[1:]) == kernel(raw[1:]) and trial.no_double(candidate[1:])
        output[name] = candidate
    return output


def check_counts(sequences, chart, windows, summaries, expected_texts):
    """Derive equal cells by a forward-table inverse and arithmetic offsets."""
    coded = {name: [chart.index(value) for value in raw[1:]] for name, raw in sequences.items()}
    match_coordinates = {}
    for setting, summary in zip(trial.MENU, summaries):
        strips = ["".join(dict.fromkeys(word + replay.ALPHABET)) for word in setting.words]
        lane_indices = [[strip.index(character) for character in replay.ALPHABET] for strip in strips]
        cells = {}
        for name, ranks in coded.items():
            stripped = []
            for start in range(0, len(ranks) - 1, 2):
                u, v = INVERSE_MIX[ranks[start], ranks[start + 1]]
                stripped.extend((lane_indices[0][u], lane_indices[1][v]))
            if len(ranks) % 2:
                stripped.append(lane_indices[0][ranks[-1]])
            frame = sequences[name][0] if setting.frame_phase else 0
            offsets = [
                (index - (position // 2) * (setting.slope if position % 2 else 1) - frame) % 83
                for position, index in enumerate(stripped)
            ]
            assert offsets == [replay.ALPHABET.index(x) for x in expected_texts[setting.label][name]]
            cells[name] = offsets
        eligible, matches, exact = set(), set(), []
        for label, left, a, right, b, width, mask in windows:
            independently_eligible = set(replay.independently_eligible(
                (left, a), (right, b), width, (len(cells[left]), len(cells[right]))
            ))
            assert set(mask) == independently_eligible
            count, excluded_count = 0, 0
            for i in range(width):
                matching = cells[left][a + i] == cells[right][b + i]
                if i in independently_eligible:
                    coord = tuple(sorted(((left, a + i), (right, b + i))))
                    eligible.add(coord)
                    if matching:
                        matches.add(coord)
                        count += 1
                else:
                    excluded_count += matching
            if count == len(mask):
                exact.append(label)
            if "windows" in summary:
                record = next(row for row in summary["windows"] if row["id"] == label)
                assert (count, excluded_count) == (record["matches"], record["excluded_edge_matches"])
        assert summary["setting"] == setting.label
        assert summary["matches"] == len(matches) and summary["eligible"] == len(eligible)
        assert summary["exact_windows"] == exact
        match_coordinates[setting.label] = sorted(matches)
    return match_coordinates


def load_outputs(receipt):
    outputs = []
    for artifact in receipt["generated"]:
        data = (trial.ROOT / artifact["path"]).read_bytes()
        assert len(data) == artifact["bytes"] and trial.digest(data) == artifact["sha256"]
        outputs.append(json.loads(data))
    return outputs


def main():
    started = trial.utc()
    timer = time.perf_counter()
    primary = json.loads((trial.RESULTS / "trial.json").read_text(encoding="utf-8"))
    csv_bytes, json_bytes = trial.CSV.read_bytes(), trial.JSON.read_bytes()
    for path, data in ((trial.CSV, csv_bytes), (trial.JSON, json_bytes)):
        assert trial.digest(data) == primary["inputs_sha256"][str(path.relative_to(trial.ROOT))]
    assert trial.digest(trial.ATLAS.read_bytes()) == primary["inputs_sha256"][
        str(trial.ATLAS.relative_to(trial.ROOT))
    ]
    sequences = trial.read_eye(csv_bytes)
    physical = replay.read_physical(csv_bytes, json_bytes)
    chart, masks = primary["chart"], primary["copy_windows"]
    eye_text, original_nulls = load_outputs(primary)
    eye_matches = check_counts(sequences, chart, masks, primary["eye"], eye_text)
    rng = random.Random(trial.MASTER_SEED)
    for positions, record in zip(original_nulls, primary["nulls"]):
        seed = rng.getrandbits(64)
        assert seed == record["seed"]
        values, attempts = trial.histogram_null(sequences, seed)
        assert attempts == record["attempts"]
        check_counts(values, chart, masks, record["settings"], positions)

    records, strongest = [], []
    best = -1
    for index in range(1, COUNT + 1):
        seed = rng.getrandbits(64)
        shuffled = relabel(sequences, seed)
        shuffled_phys = {}
        for name, values in shuffled.items():
            original_rows, slots, _ = physical[name]
            rows = replay.restore(values, original_rows, slots)
            readback = trial.triangles(rows)
            assert [slot["value"] for slot in readback] == values
            shuffled_phys[name] = (rows, readback, values)
        texts, scores = trial.run_menu(shuffled, chart, masks, shuffled_phys)
        check_counts(shuffled, chart, masks, scores, texts)
        maximum = max(score["matches"] for score in scores)
        if maximum > best:
            best, strongest = maximum, []
        if maximum == best:
            strongest.extend(
                {"packet": index, "setting": score["setting"], "texts": texts[score["setting"]]}
                for score in scores if score["matches"] == maximum
            )
        records.append({
            "index": index, "seed": seed, "maximum": maximum,
            "changed_cells": sum(sum(a != b for a, b in zip(shuffled[name], sequences[name]))
                                 for name in trial.NAMES),
            "scores": [[score["matches"], score["exact_windows"]] for score in scores],
        })
    eye = primary["eye_maximum"]
    upper = sum(record["maximum"] >= eye for record in records)
    receipt = {
        "started_utc": started, "complete_utc": trial.utc(),
        "runtime_seconds": time.perf_counter() - timer,
        "command": "python3 -B scripts/work/W156/conditional_null.py",
        "settings": primary["settings"], "seed": trial.MASTER_SEED,
        "skip_initial_draws": trial.NULL_COUNT, "eye": eye,
        "equal_coordinates": eye_matches,
        "rechecked_original_eye_and_null_bodies": (1 + trial.NULL_COUNT) * 8 * 9,
        "new_null_replay_bodies": COUNT * 8 * 9,
        "frequency_group_sizes": {
            name: {frequency: len(group) for frequency, group in frequency_groups(raw).items()}
            for name, raw in sequences.items()
        },
        "null_ge_eye": upper, "rank_plus_one": [upper + 1, COUNT + 1],
        "maximum_histogram": dict(sorted(Counter(record["maximum"] for record in records).items())),
        "nulls": records,
        "strongest_generated": trial.save_json(trial.OUTPUT / "conditional_strongest.json", strongest),
    }
    trial.save_json(trial.RESULTS / "conditional_null.json", receipt)
    print(json.dumps({key: receipt[key] for key in
                      ("started_utc", "complete_utc", "runtime_seconds", "rank_plus_one",
                       "maximum_histogram", "frequency_group_sizes")}, indent=2))


if __name__ == "__main__":
    main()
