"""Find the exact two-chart agreement ceiling after discarding all cell order."""

import json
import random
from collections import Counter
from time import perf_counter

from screen import DIRECTORY, MENU, PLANT_CELL, QUOTE, load_eyes

PROFILE_CAP = 1_000_000
TINY_SEED = 78006


def capacities(tokens):
    return tuple(sorted(Counter(tokens).values()))


def profiles(counts, limits):
    """Keep the largest singleton count for every non-singleton histogram."""
    maximum_size = len(limits) + 1
    states = {(0,) * len(limits): 0}
    for capacity in counts:
        options = {}
        for large in range(min(capacity, maximum_size) + 1):
            for small in range(min(large, capacity - large) + 1):
                heavy = tuple((small == size) + (large == size) for size in range(2, maximum_size + 1))
                singletons = (small == 1) + (large == 1)
                options[heavy] = max(singletons, options.get(heavy, 0))
        following = {}
        for heavy, ones in states.items():
            for increments, new_ones in options.items():
                updated = tuple(a + b for a, b in zip(heavy, increments))
                if all(n <= limit for n, limit in zip(updated, limits)):
                    following[updated] = max(ones + new_ones, following.get(updated, 0))
                    if len(following) > PROFILE_CAP:
                        raise RuntimeError("two-chart count profile exceeded its state cap")
        states = following
    return states


def count_ceiling(letters, glyphs):
    left, right = capacities(letters), capacities(glyphs)
    maximum_size = min(max(left), max(right))
    limits = [
        min(sum(min(2, count // size) for count in side) for side in (left, right))
        for size in range(2, maximum_size + 1)
    ]
    left_profiles, right_profiles = (profiles(side, limits) for side in (left, right))
    common = left_profiles.keys() & right_profiles.keys()
    retained = max(
        min(left_profiles[heavy], right_profiles[heavy])
        + sum(size * count for size, count in enumerate(heavy, 2))
        for heavy in common
    )
    return {
        "retained": retained, "omitted_from_each": len(letters) - retained,
        "profile_sizes": [len(left_profiles), len(right_profiles)],
        "common_heavy_profiles": len(common),
    }


def saturated_control(letters, glyphs):
    pairs = Counter(zip(letters, glyphs))
    for column, tokens in enumerate((letters, glyphs)):
        grouped = {token: [count for pair, count in pairs.items() if pair[column] == token] for token in set(tokens)}
        assert all(len(grouped[token]) <= 2 and sum(grouped[token]) == count
                   for token, count in Counter(tokens).items())
    return {"retained": len(letters), "omitted_from_each": 0, "full_pair_types": len(pairs)}


def main():
    started = perf_counter()
    primary = json.loads((DIRECTORY / "screen.json").read_text(encoding="utf-8"))
    schedule = json.loads((DIRECTORY / "schedule.json").read_text(encoding="utf-8"))
    name, start = PLANT_CELL
    alternating = primary["plant_bodies"][name][start:start + len(QUOTE)]
    slip = schedule["slip_plant_target_body"][start:start + len(QUOTE)]
    controls = {"alternating": saturated_control(QUOTE, alternating), "slip": saturated_control(QUOTE, slip)}
    assert all(result["retained"] == len(QUOTE) for result in controls.values())
    fixed_tiny = [("AAAAAAAA", list(range(8))), ("ABCDEFGH", [0] * 8), ("AAAABBBB", [0, 1, 2, 3] * 2)]
    tiny = [count_ceiling(letters, glyphs)["retained"] for letters, glyphs in fixed_tiny]
    assert tiny == [2, 2, 8]
    rng = random.Random(TINY_SEED)
    for _ in range(256):
        length = rng.randint(2, 8)
        letters = [rng.randrange(4) for _ in range(length)]
        glyphs = [rng.randrange(4) for _ in range(length)]
        tiny.append(count_ceiling(letters, glyphs)["retained"])

    eyes = load_eyes()
    assert [(row["body"], row["start"]) for row in schedule["eye"]] == MENU
    rows = []
    for (name, start), schedule_row in zip(MENU, schedule["eye"]):
        window = eyes[name][start:start + len(QUOTE)]
        ceiling = count_ceiling(QUOTE, window)
        gain = ceiling["retained"] - schedule_row["full"]["retained"]
        assert gain >= 0
        rows.append({"body": name, "start": start, **ceiling, "gain_over_fixed_pairing": gain})

    result = {
        "eye": rows, "controls": controls, "tiny_seed": TINY_SEED, "tiny_retained": tiny,
        "runtime_seconds": perf_counter() - started,
    }
    (DIRECTORY / "counts.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "eye_windows": len(rows), "controls": len(controls), "tiny_cases": len(tiny),
        "range_retained": [min(row["retained"] for row in rows), max(row["retained"] for row in rows)],
        "runtime_seconds": result["runtime_seconds"],
    }, indent=2))


if __name__ == "__main__":
    main()
