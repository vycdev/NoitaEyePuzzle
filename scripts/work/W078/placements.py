"""Use a two-output-per-letter certificate at every full fixed-quote placement."""

import json
import random
import re
from collections import Counter
from itertools import combinations
from string import ascii_uppercase
from time import perf_counter

from replay import PIECES, physical_bodies, replay_window
from screen import DIRECTORY, GLYPHS, MENU, PLANT_CELL, PLANT_SEED, QUOTE, SPLIT, load_eyes, no_doubles


def bound(counts, frequencies):
    capacity = sum(count for _, count in counts.most_common(2))
    omitted = sum(max(0, count - capacity) for count in frequencies.values())
    return capacity, omitted


def rolling(body, quote):
    width = len(quote)
    if len(body) < width:
        return []
    frequencies = Counter(quote)
    counts = Counter(body[:width])
    results = [bound(counts, frequencies)]
    for stop in range(width, len(body)):
        outgoing = body[stop - width]
        counts[outgoing] -= 1
        if counts[outgoing] == 0:
            del counts[outgoing]
        counts[body[stop]] += 1
        results.append(bound(counts, frequencies))
    return results


def direct(window, quote):
    frequencies = list(Counter(window).values()) + [0]
    capacity = max(sum(pair) for pair in combinations(frequencies, 2))
    covered = sum(min(total, capacity) for total in Counter(quote).values())
    return capacity, len(quote) - covered


def moved_plant(primary):
    name, previous = PLANT_CELL
    target_start = 14
    encoded = primary["plant_bodies"][name][previous:previous + len(QUOTE)]
    rng = random.Random(78007)
    body = []
    for i in range(primary["lengths"][name]):
        relative = i - target_start
        if 0 <= relative < len(encoded):
            body.append(encoded[relative])
        else:
            forbidden = set(body[-1:])
            if relative == -1:
                forbidden.add(encoded[0])
            body.append(rng.choice([glyph for glyph in GLYPHS if glyph not in forbidden]))
    assert no_doubles(body)
    rng = random.Random(PLANT_SEED)
    for _ in range(primary["plant_metadata"]["attempt"]):
        charts = [dict(zip(ascii_uppercase, rng.sample(GLYPHS, len(ascii_uppercase)))) for _ in range(2)]
    exchanged = charts[::-1]
    regenerated = [exchanged[(target_start + i) % 2][letter] for i, letter in enumerate(QUOTE)]
    assert regenerated == encoded == body[target_start:target_start + len(QUOTE)]
    assert replay_window(QUOTE, encoded, target_start, SPLIT)["qualifies"]
    return body, target_start


def main():
    started = perf_counter()
    primary = json.loads((DIRECTORY / "screen.json").read_text(encoding="utf-8"))
    assert rolling(list(range(8)), "AAAAAAAA") == [(2, 6)]
    assert direct(list(range(8)), "AAAAAAAA") == (2, 6)
    plant, plant_start = moved_plant(primary)
    plant_window = plant[plant_start:plant_start + len(QUOTE)]
    control = rolling(plant, QUOTE)[plant_start]
    assert direct(plant_window, QUOTE) == control and control[1] == 0

    numeric = load_eyes()
    physical = physical_bodies()
    literal = "".join(re.sub("[^A-Z]", "", piece.upper()) for piece in PIECES)
    assert QUOTE == literal and numeric == physical
    rows = []
    for name, body in numeric.items():
        for start, (capacity, omitted) in enumerate(rolling(body, QUOTE)):
            window = physical[name][start:start + len(literal)]
            assert direct(window, literal) == (capacity, omitted)
            rows.append({"body": name, "start": start, "top_two_glyph_counts": capacity,
                         "at_least_omitted": omitted})
    assert len(rows) == 90
    expanded = [row for row in rows if (row["body"], row["start"]) not in MENU]
    assert len(expanded) == 78
    minimum = min(row["at_least_omitted"] for row in rows)
    result = {
        "eye": rows, "additional_windows": len(expanded), "minimum_omissions": minimum,
        "maximum_omission_bound": max(row["at_least_omitted"] for row in rows),
        "minimum_bound_new_windows": min(row["at_least_omitted"] for row in expanded),
        "compatible_with_bound": sum(row["at_least_omitted"] == 0 for row in rows),
        "moved_plant": {"seed": 78007, "body": "E3", "start": plant_start,
                        "top_two_glyph_counts": control[0], "at_least_omitted": control[1]},
        "tiny_bound": 6, "runtime_seconds": perf_counter() - started,
    }
    (DIRECTORY / "placements.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "eye"}, indent=2))


if __name__ == "__main__":
    main()
