"""Compare the fixed copy score with ascending strips and prefix-order controls."""

import json
import time
from collections import Counter
from itertools import permutations, product

import trial
import replay
from conditional_null import INVERSE_MIX


CLOCKS = tuple(product((1, -1), (False, True)))


def directions_from_pairs(sequences, windows, chart):
    examples = set()
    for _, left, a, right, b, _, eligible in windows:
        for offset in eligible:
            examples.add(tuple(sorted(((left, a + offset), (right, b + offset)))))
    features = {}
    for first, second in sorted(examples):
        sides = []
        for name, position in (first, second):
            clock, lane = divmod(position, 2)
            raw = sequences[name]
            glyphs = raw[1 + 2 * clock:3 + 2 * clock]
            assert len(glyphs) == 2
            c, d = (chart.index(value) for value in glyphs)
            u, v = INVERSE_MIX[c, d]
            sides.append((lane, clock, raw[0], (u, v)[lane]))
        features[first, second] = sides
    return features


def score(inverse, slope, frame_phase, features):
    clock_slopes = (1, slope)
    matches = []
    for coord, sides in features.items():
        offsets = [
            inverse[lane][value] - clock * clock_slopes[lane] - (frame if frame_phase else 0)
            for lane, clock, frame, value in sides
        ]
        if (offsets[0] - offsets[1]) % 83 == 0:
            matches.append(coord)
    return matches


def independent_pairs(physical, chart, windows, slope, frame_phase, words):
    strips = tuple("".join(dict.fromkeys(word + replay.ALPHABET)) for word in words)
    qualified = set()
    for _, left, a, right, b, width, _ in windows:
        for offset in range(width):
            ranks = []
            eligible = True
            for name, start in ((left, a), (right, b)):
                index = start + offset
                first = index - index % 2
                _, slots, values = physical[name]
                if not (start <= first and first + 1 < start + width and first + 2 < len(slots)):
                    eligible = False
                    break
                c, d = (chart.index(slots[pos]["value"]) for pos in (first + 1, first + 2))
                lane = index % 2
                u, v = (2 * c - d) % 83, (d - c) % 83
                mixed = (u, v)[lane]
                time = first // 2
                phase = values[0] if frame_phase else 0
                ranks.append((strips[lane].index(replay.ALPHABET[mixed]) -
                              time * ((1, slope)[lane]) - phase) % 83)
            if eligible and ranks[0] == ranks[1]:
                qualified.add(tuple(sorted(((left, a + offset), (right, b + offset)))))
    return sorted(qualified)


def main():
    started = trial.utc()
    timer = time.perf_counter()
    primary = json.loads((trial.RESULTS / "trial.json").read_text(encoding="utf-8"))
    conditional = json.loads((trial.RESULTS / "conditional_null.json").read_text(encoding="utf-8"))
    csv_bytes, json_bytes = trial.CSV.read_bytes(), trial.JSON.read_bytes()
    for path, data in ((trial.CSV, csv_bytes), (trial.JSON, json_bytes)):
        assert trial.digest(data) == primary["inputs_sha256"][str(path.relative_to(trial.ROOT))]
    sequences = trial.read_eye(csv_bytes)
    physical = replay.read_physical(csv_bytes, json_bytes)
    masks, chart = primary["copy_windows"], primary["chart"]
    features = directions_from_pairs(sequences, masks, chart)
    assert len(features) == primary["eye"][0]["eligible"]

    ascending = {}
    for slope, use_frame in CLOCKS:
        clock = f"{slope:+d} {'frame' if use_frame else 'zero'}"
        positions = score((list(range(83)), list(range(83))), slope, use_frame, features)
        assert positions == independent_pairs(physical, chart, masks, slope, use_frame, ("", ""))
        ascending[clock] = positions

    menu = []
    for words in trial.WORDS:
        order_axes = [sorted(set(permutations(dict.fromkeys(word)))) for word in words]
        original_positions = {}
        variants = []
        for reordered in product(*order_axes):
            keys = tuple("".join(letters) for letters in reordered)
            _, inverses = trial.strip_arrays(keys)
            counts = []
            for slope, use_frame in CLOCKS:
                coordinates = score(inverses, slope, use_frame, features)
                counts.append(len(coordinates))
                if keys == tuple("".join(dict.fromkeys(word)) for word in words):
                    label = trial.Setting(words, slope, use_frame).label
                    fixed = [tuple(tuple(side) for side in coord)
                             for coord in conditional["equal_coordinates"][label]]
                    assert coordinates == fixed
                    assert coordinates == independent_pairs(physical, chart, masks, slope, use_frame, keys)
                    original_positions[label] = coordinates
            variants.append({"orders": keys, "counts": counts, "maximum": max(counts)})
        assert len(variants) == 144
        menu.append({"words": words, "orders": variants, "literal_positions": original_positions})
    best = primary["eye_maximum"]
    best_setting = next(row["setting"] for row in primary["eye"] if row["matches"] == best)
    clock = best_setting.split(" ", 1)[1]
    original = next(row["literal_positions"][best_setting] for row in menu
                    if best_setting in row["literal_positions"])
    asc = set(ascending[clock])
    overlap = set(original) & asc
    joint_maxima = Counter(
        max(first["maximum"], second["maximum"])
        for first, second in product(menu[0]["orders"], menu[1]["orders"])
    )
    receipt = {
        "started_utc": started, "complete_utc": trial.utc(),
        "runtime_seconds": time.perf_counter() - timer,
        "command": "python3 -B scripts/work/W156/keyword_order.py",
        "clocks": CLOCKS, "ascending_counts": {clock: len(coords) for clock, coords in ascending.items()},
        "primary_best_setting": best_setting, "primary_best_count": best,
        "primary_matches_also_ascending": sorted(overlap),
        "primary_matches_specific_to_literal": [coord for coord in original if coord not in asc],
        "ascending_matches_absent_in_literal": sorted(asc - set(original)),
        "joint_order_maximum_histogram": dict(sorted(joint_maxima.items())),
        "joint_fraction_inclusive": [sum(n for value, n in joint_maxima.items() if value >= best),
                                     sum(joint_maxima.values())],
        "menu": menu,
    }
    trial.save_json(trial.RESULTS / "keyword_order.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key != "menu"}, indent=2))


if __name__ == "__main__":
    main()
