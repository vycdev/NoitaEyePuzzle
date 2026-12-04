"""W258 follow-up: independent chart, free-alias and all-start coverage."""

from collections import Counter, defaultdict
import json
from random import Random
import time

import replay
import screen


TRAINING = (tuple(range(14)), tuple(range(10)) + tuple(range(13, 17)))
SUFFIX_STARTS = (14, 17)


def repeat_pairs(sequence):
    seen = defaultdict(list)
    pairs = set()
    for index, value in enumerate(sequence):
        pairs.update((previous, index) for previous in seen[value])
        seen[value].append(index)
    return pairs


def blocks(sequence):
    groups = defaultdict(set)
    for position, value in enumerate(sequence):
        groups[value].add(position)
    return {frozenset(group) for group in groups.values()}


def source_data(text, training, suffix_start):
    tags = screen.tags_for(text, "occurrence")
    assert tags == tuple((letter, text[:pos].count(letter) % 2) for pos, letter in enumerate(text))
    forecasts = tuple(
        (next((i for i in training if tags[i] == tag), None), index)
        for index, tag in enumerate(tags) if index >= suffix_start
    )
    forecasts = tuple((ref, site) for ref, site in forecasts if ref is not None)
    trained_tags = tuple(tags[index] for index in training)
    return {
        "text": text,
        "training": training,
        "forecasts": forecasts,
        "tags": tags,
        "pairs": repeat_pairs(tags),
        "train_pairs": repeat_pairs(trained_tags),
        "blocks": blocks(tags),
        "train_blocks": blocks(trained_tags),
        "max_aliases": max(Counter(text).values()),
    }


def window_data(values, training):
    trained = tuple(values[index] for index in training)
    return values, repeat_pairs(values), repeat_pairs(trained), blocks(values), blocks(trained)


def scan(window, source):
    values, pairs, train_pairs, glyph_blocks, train_blocks = window
    training = train_pairs == source["train_pairs"]
    full = pairs == source["pairs"]
    assert training == (train_blocks == source["train_blocks"])
    assert full == (glyph_blocks == source["blocks"])
    forecast = training and all(values[a] == values[b] for a, b in source["forecasts"])
    collision = next(((a, b) for a, b in sorted(pairs) if source["text"][a] != source["text"][b]), None)
    letters = defaultdict(set)
    for letter, glyph in zip(source["text"], values):
        letters[letter].add(glyph)
    capacity = None if collision else max(map(len, letters.values()))
    alias_sets = [
        {source["text"][index] for index in group}
        for group in glyph_blocks
    ]
    if any(len(group) > 1 for group in alias_sets):
        assert collision is not None
    else:
        assert capacity == max(Counter(next(iter(group)) for group in alias_sets).values())
    if capacity is not None:
        assert 1 <= capacity <= source["max_aliases"]
    return training, forecast, full, capacity, collision


def body_windows(bodies, width, training):
    return {
        (body, start): window_data(tuple(values[start:start + width]), training)
        for body, values in bodies.items()
        for start in range(len(values) - width + 1)
    }


def scan_counts(results):
    return {
        "starts": len(results),
        "training": sum(row[0] for row in results.values()),
        "forecasts_match": sum(row[1] for row in results.values()),
        "alternating_exact": sum(row[2] for row in results.values()),
        "capacity_histogram": dict(Counter(row[3] if row[3] is not None else "cross_letter_collision"
                                           for row in results.values())),
    }


def by_body(results):
    return {body: scan_counts({coord: row for coord, row in results.items() if coord[0] == body})
            for body in screen.BODIES}


def scan_pair(positions, results, detailed):
    counts = Counter()
    distinct = defaultdict(set)
    witnesses = []
    for key, legs in positions:
        coords = tuple(map(tuple, legs))
        stats = [result.get(coord) for result, coord in zip(results, coords)]
        counts["menu"] += 1
        if None in stats:
            counts["boundary"] += 1
            continue
        counts["in_bounds"] += 1
        close = []
        for label, flags in (
            ("training", [row[0] for row in stats]),
            ("forecasts_match", [row[1] for row in stats]),
            ("alternating_exact", [row[2] for row in stats]),
            ("free_two_alias", [row[3] is not None and row[3] <= 2 for row in stats]),
            ("unbounded_aliases", [row[3] is not None for row in stats]),
        ):
            if all(flags):
                counts[label] += 1
                distinct[label].add(coords)
                close.append(label)
        if close and detailed:
            witnesses.append({"layout": key, "legs_short_long": legs, "pass": close})
    return {**counts, "distinct_support": {name: len(coords) for name, coords in distinct.items()},
            "witnesses": witnesses}


def examine(banks, positions, texts, detailed=False, training=TRAINING, suffix_starts=SUFFIX_STARTS):
    source_specs = [source_data(text, train, suffix) for text, train, suffix in zip(texts, training, suffix_starts)]
    results = [{coord: scan(window, source) for coord, window in bank.items()}
               for bank, source in zip(banks, source_specs)]
    out = {"all_starts": [scan_counts(result) for result in results],
           "atlas": scan_pair(positions, results, detailed)}
    if detailed:
        out["by_body"] = [by_body(result) for result in results]
        for result, source in zip(results, source_specs):
            collision_examples = []
            compatible = []
            for (name, start), (training, forecasts_match, full, capacity, collision) in result.items():
                if capacity is not None:
                    compatible.append([name, start, capacity, full])
                if collision and len(collision_examples) < 1:
                    a, b = collision
                    collision_examples.append([name, start + a, start + b, source["text"][a], source["text"][b]])
            witness = {"capacity_compatible_starts": compatible, "collision_examples": collision_examples}
            out.setdefault("start_witnesses", []).append(witness)
    return out


def plants(texts):
    plants_path = screen.GENERATED / "plants.json"
    specs = [source_data(text, train, suffix) for text, train, suffix in zip(texts, TRAINING, SUFFIX_STARTS)]
    results = Counter()
    for plant in json.loads(plants_path.read_text()):
        legs = plant["legs_short_long"]
        rename = list(screen.LABELS)
        Random(258500 + plant["case"]).shuffle(rename)
        case = {}
        for arm in ("positive", "renamed_long", "chart_break"):
            leg_rows = []
            for leg, ((body, start), source) in enumerate(zip(legs, specs)):
                maps = plant["control_bodies"] if arm == "chart_break" else plant["bodies"]
                values = maps[body][start:start + len(texts[leg])]
                if arm == "renamed_long" and leg == 1:
                    values = [rename[value] for value in values]
                leg_rows.append(scan(window_data(values, TRAINING[leg]), source))
            results[f"{arm}_alternating_pair"] += all(row[2] for row in leg_rows)
            results[f"{arm}_two_alias_pair"] += all(row[3] is not None and row[3] <= 2 for row in leg_rows)
            case[arm] = leg_rows
        assert case["positive"] == case["renamed_long"]
    assert results["positive_alternating_pair"] == results["renamed_long_alternating_pair"] == 16
    assert results["chart_break_alternating_pair"] == 0
    return dict(results)


def main():
    started = time.monotonic()
    texts = screen.word_pair()
    plant_results = plants(texts)
    bodies = replay.physical()
    banks = [body_windows(bodies, width, train) for width, train in zip(screen.WIDTHS, TRAINING)]
    assert list(map(len, banks)) == [838, 811]
    positions = list(replay.atlas_placements(independent=True))
    assert len(positions) == 900
    eye = examine(banks, positions, texts, True)
    nulls = [examine(banks, positions, screen.word_pair(258300 + draw)) for draw in range(199)]
    screen.dump(screen.RESULTS / "coverage.json", {
        "plants": plant_results,
        "eye": eye,
        "nulls": nulls,
        "seconds": time.monotonic() - started,
    })


if __name__ == "__main__":
    main()
