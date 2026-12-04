"""Certify lower bounds using whole-row glyph inventories."""

import json
import random
from collections import Counter
from itertools import combinations
from math import prod

from screen import RESULTS, SPANS, build_menu, load_csv, plants

ARMS = {
    "three": SPANS,
    "four": (SPANS[0][:10], SPANS[0][10:], *SPANS[1:]),
}
STATE_CAP = 1_000_000
TINY_DRAWS = 256
TINY_SEED = 28403


def row_indices(cells):
    rows = [[] for _ in range(cells[-1][0] + 1)]
    for index, cell in enumerate(cells):
        rows[cell[0]].append(index)
    return rows


def cases(panels, spans):
    for name, cells in panels.items():
        sources = row_indices(cells)
        for rows in combinations(range(len(sources)), len(spans)):
            for skip in ((0, 1) if rows[0] == 0 else (0,)):
                paths = [sources[row][:] for row in rows]
                paths[0] = paths[0][skip:]
                label = f"{name}/" + ",".join(map(str, rows)) + f"/{skip}"
                yield label, name, paths


def profiles(inventories):
    counts = [Counter(row) for row in inventories]
    return {glyph: tuple(counter[glyph] for counter in counts)
            for glyph in sorted(set().union(*counts))}


def demands(spans):
    counts = [Counter(span) for span in spans]
    return {letter: tuple(counter[letter] for counter in counts)
            for letter in sorted(set().union(*counts))}


def capped_add(left, right, cap):
    return tuple(min(demand, first + second) for first, second, demand in zip(left, right, cap))


def cover(glyphs, target):
    """Keep the fewest glyphs that reach each capped row-count vector."""
    assert prod(count + 1 for count in target) <= STATE_CAP
    states = {(0,) * len(target): ()}
    for glyph, profile in glyphs.items():
        staged = {}
        for before, picked in states.items():
            after = capped_add(before, profile, target)
            if after == before:
                continue
            trial = picked + (glyph,)
            incumbent = staged.get(after, states.get(after))
            if incumbent is None or len(trial) < len(incumbent):
                staged[after] = trial
        states.update(staged)
    two = max((sum(covered), picked) for covered, picked in states.items() if len(picked) <= 2)
    minimum = states[target]
    return {"minimum": list(minimum), "deficit": sum(target) - two[0], "best_two": list(two[1])}


def evaluate(inventories, spans):
    glyphs = profiles(inventories)
    letters = demands(spans)
    distinct = {demand: cover(glyphs, demand) for demand in set(letters.values())}
    by_letter = {letter: distinct[demand] for letter, demand in letters.items()}
    local_ceiling = [sum(sorted(Counter(row).values(), reverse=True)[:2]) for row in inventories]
    reset_deficit = sum(max(0, want - ceiling) for demand in letters.values()
                        for want, ceiling in zip(demand, local_ceiling))
    return {
        "letters": by_letter,
        "minimum_worst": max(len(item["minimum"]) for item in by_letter.values()),
        "sum_deficit": sum(item["deficit"] for item in by_letter.values()),
        "row_reset_deficit": reset_deficit,
    }


def tiny_cases():
    yield {1: (1, 0), 2: (1, 1), 3: (1, 1), 4: (0, 1)}, (3, 3)
    yield {1: (1, 0), 2: (1, 1), 3: (1, 1), 4: (0, 1)}, (2, 2)
    rng = random.Random(TINY_SEED)
    for _ in range(TINY_DRAWS):
        rows, size = rng.randint(2, 4), rng.randint(3, 8)
        capacities = {glyph: tuple(rng.randrange(4) for _ in range(rows))
                      for glyph in range(size)}
        available = tuple(map(sum, zip(*capacities.values())))
        target = [rng.randint(0, min(6, count)) for count in available]
        if not any(target):
            first = next((index for index, count in enumerate(available) if count), None)
            if first is None:
                capacities[0] = (1,) + capacities[0][1:]
                first = 0
            target[first] = 1
        yield capacities, tuple(target)


def summary(rows):
    fitted = [entry for entry in rows.values() if entry["fit"]]
    minima = Counter(entry["count_test"]["minimum_worst"] for entry in fitted)
    deficits = [entry["count_test"]["sum_deficit"] for entry in fitted]
    return {
        "proposed": len(rows), "fit": len(fitted),
        "minimum_choice_histogram": dict(sorted(minima.items())),
        "deficit_range": [min(deficits), max(deficits)] if deficits else None,
        "row_reset_obstructions": sum(entry["count_test"]["row_reset_deficit"] > 0
                                      for entry in fitted),
        "e_deficit_count": sum(entry["count_test"]["letters"]["E"]["deficit"] > 0
                               for entry in fitted),
    }


def main():
    panels = load_csv()
    values = {name: tuple(cell[3] for cell in cells) for name, cells in panels.items()}
    arms = {}
    for arm, spans in ARMS.items():
        rows = {}
        for label, name, paths in cases(panels, spans):
            widths = list(map(len, paths))
            fit = all(width >= len(span) for width, span in zip(widths, spans))
            entry = {"widths": widths, "fit": fit}
            if fit:
                inventories = [[values[name][index] for index in path] for path in paths]
                entry["count_test"] = evaluate(inventories, spans)
            rows[label] = entry
        arms[arm] = {"spans": spans, "cases": rows, "summary": summary(rows)}
    _, menu = build_menu(panels)
    controls = []
    for _, layout, model, positive, negative, _ in plants(panels, menu):
        paths = row_indices(panels[layout.panel])[layout.pair:layout.pair + len(SPANS)]
        paths[0] = paths[0][layout.skip:]
        inventories = [[positive[layout.panel][index] for index in path] for path in paths]
        displaced = [[negative[layout.panel][index] for index in path] for path in paths]
        assert profiles(inventories) == profiles(displaced)
        grade = evaluate(inventories, SPANS)
        assert grade["sum_deficit"] == 0 and grade["row_reset_deficit"] == 0
        assert grade["minimum_worst"] <= (2 if model == "orientation" else 1)
        controls.append({"key": f"{layout.label}/{model}", "test": grade})
    tiny = [cover(glyphs, target) for glyphs, target in tiny_cases()]
    assert len(tiny[0]["minimum"]) == 4 and tiny[0]["deficit"] == 2
    assert len(tiny[1]["minimum"]) == 2 and tiny[1]["deficit"] == 0
    result = {"arms": arms, "controls": controls, "tiny": tiny, "tiny_seed": TINY_SEED}
    (RESULTS / "inventory.json").write_text(json.dumps(result, separators=(",", ":")) + "\n")
    print({arm: record["summary"] for arm, record in arms.items()})


if __name__ == "__main__":
    main()
