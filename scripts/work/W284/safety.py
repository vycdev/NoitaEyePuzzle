"""Compare the safety statements on one or two physical row pairs."""

import random
from collections import defaultdict
from dataclasses import dataclass
from itertools import chain, cycle, islice, product
from string import ascii_uppercase

from inventory import row_indices
from screen import MODELS, SPANS, digest, load_csv, write_receipt

FIRST, SECOND = SPANS[0][:10], SPANS[0][10:]
TRAVERSALS = ("canonical", "W190")
FORMATS = ("joined", "split")
CONTROL_SEED = 28404
NULL_SEED = 28405
NULL_DRAWS = 199
ATTEMPT_CAP = 10_000
HIT_FLOOR = 4


@dataclass(frozen=True)
class Window:
    panel: str
    row: int
    offsets: tuple
    order: str
    form: str
    first: tuple
    second: tuple
    left: bool

    @property
    def label(self):
        offs = ",".join(map(str, self.offsets))
        return f"{self.panel}/{self.row}/{offs}"


def windows(panels):
    sites = {}
    for order, form in product(TRAVERSALS, FORMATS):
        cells = []
        for panel, source in panels.items():
            rows = row_indices(source)
            if order == "W190":
                rows = [[index for index in row if source[index][1] == "up"] +
                        [index for index in reversed(row) if source[index][1] == "down"]
                        for row in rows]
            for row, path in enumerate(rows):
                if form == "joined":
                    for start in range(len(path) - len(FIRST + SECOND) + 1):
                        left = start == 0 or (row == 0 and start == 1)
                        first = tuple(path[start:start + len(FIRST)])
                        second = tuple(path[start + len(FIRST):start + len(FIRST + SECOND)])
                        cells.append(Window(panel, row, (start,), order, form, first, second, left))
                elif row + 1 < len(rows):
                    later = rows[row + 1]
                    for start, after in product(range(len(path) - len(FIRST) + 1),
                                                range(len(later) - len(SECOND) + 1)):
                        left = (start == 0 or (row == 0 and start == 1)) and after == 0
                        cells.append(Window(panel, row, (start, after), order, form,
                                            tuple(path[start:start + len(FIRST)]),
                                            tuple(later[after:after + len(SECOND)]), left))
        sites[order, form] = cells
    return sites


def declare(panels, sites):
    declared = {}
    for (order, form), layouts in sites.items():
        for model in MODELS:
            data = []
            for window in layouts:
                body = panels[window.panel]
                slots = tuple(body[index][1] if model == "orientation" else "all"
                              for index in window.first + window.second)
                known = set(zip(slots, FIRST))
                predicted = tuple((index, slot, letter)
                                  for index, (slot, letter) in enumerate(zip(slots[len(FIRST):], SECOND))
                                  if (slot, letter) in known)
                floor = len(predicted) >= HIT_FLOOR and len({row[1:] for row in predicted}) >= HIT_FLOOR
                data.append((window, slots, predicted, floor))
            declared[f"{order}/{form}/{model}"] = data
    return declared


def chart(slots, letters, glyphs, established=None):
    known, used = ({}, {}) if established is None else tuple(dict(mapping) for mapping in established)
    for slot, letter, glyph in zip(slots, letters, glyphs):
        binding, inverse = (slot, letter), (slot, glyph)
        if known.get(binding, glyph) != glyph or used.get(inverse, letter) != letter:
            return None
        known[binding] = glyph
        used[inverse] = letter
    return known, used


def summary_template():
    return {"train": 0, "floor_train": 0, "full": 0, "qualifies": 0,
            "left_train": 0, "left_full": 0, "left_qualifies": 0, "max_correct": 0}


def evaluate(declarations, values, target=None):
    summary, exact = {}, {}
    memo = {}
    target_result = None
    for stratum, cases in declarations.items():
        stats = summary_template()
        for window, slots, predictions, floor in cases:
            body = values[window.panel]
            start = slots[:len(FIRST)]
            tag = (window.panel, window.first, start)
            if tag not in memo:
                training = tuple(body[index] for index in window.first)
                memo[tag] = chart(start, FIRST, training)
            fitted = memo[tag]
            if fitted is None:
                continue
            stats["train"] += 1
            stats["left_train"] += window.left
            stats["floor_train"] += floor
            sealed = tuple((index, fitted[0][slot, letter]) for index, slot, letter in predictions)
            observed = tuple(body[index] for index in window.second)
            forecasts = [[index, expected, observed[index]] for index, expected in sealed]
            correct = sum(expected == received for _, expected, received in forecasts)
            final = chart(slots[len(FIRST):], SECOND, observed, fitted)
            full = final is not None
            qualifies = floor and full and correct == len(forecasts)
            stats["max_correct"] = max(stats["max_correct"], correct)
            stats["full"] += full
            stats["left_full"] += full and window.left
            stats["qualifies"] += qualifies
            stats["left_qualifies"] += qualifies and window.left
            key = f"{stratum}/{window.label}"
            if full or target == key:
                detail = {"indices": list(window.first + window.second), "forecasts": forecasts,
                          "qualifies": qualifies, "full": full, "left": window.left}
                if target == key:
                    target_result = detail
                if full:
                    rendered = tuple(final[0][slot, letter] for slot, letter in zip(slots, FIRST + SECOND))
                    assert rendered == tuple(body[index] for index in window.first + window.second)
                    exact[key] = detail
        summary[stratum] = stats
    return {"summary": summary, "exact": exact, "target": target_result}


def draw_control_cases(declarations, rng):
    eligible = {}
    for stratum, cases in declarations.items():
        possible = []
        for window, slots, predictions, floor in cases:
            if not floor or {0, 1}.intersection(window.first + window.second):
                continue
            assigned = dict(zip(window.first + window.second, zip(slots, FIRST + SECOND)))
            if any(assigned[index] == assigned.get(index + 1) for index in assigned):
                continue
            possible.append((window, slots, predictions))
        if possible:
            rng.shuffle(possible)
            eligible[stratum] = iter(possible)
    assert eligible
    for stratum in islice(cycle(eligible), 16):
        yield stratum, next(eligible[stratum])


def controls(declarations, original):
    rng = random.Random(CONTROL_SEED)
    selected = list(draw_control_cases(declarations, rng))
    for stratum, (window, slots, predictions) in selected:
        orientation = stratum.endswith("/orientation")
        alphabet = rng.sample([value for value in range(83) if value != 66], 52 if orientation else 26)
        forward = dict(zip(ascii_uppercase, alphabet[:26]))
        charts = ({"up": forward, "down": dict(zip(ascii_uppercase, alphabet[26:]))}
                  if orientation else {"all": forward})
        encoded = tuple(charts[slot][letter] for slot, letter in zip(slots, FIRST + SECOND))
        picks = dict(zip(window.first + window.second, encoded))
        planted = {}
        for panel, reference in original.items():
            fixed = dict(enumerate(reference[:2]))
            if panel == window.panel:
                fixed.update(picks)
            body = []
            for index in range(len(reference)):
                if index in fixed:
                    body.append(fixed[index])
                else:
                    body.append(rng.choice([value for value in range(83)
                                            if value not in (body[-1], fixed.get(index + 1))]))
            assert all(a != b for a, b in zip(body, body[1:]))
            planted[panel] = tuple(body)
        target_index = window.second[predictions[-1][0]]
        current = planted[window.panel]
        neighbors = current[max(0, target_index - 1):target_index + 2]
        replacement = next(value for value in range(83) if value not in encoded and value not in neighbors)
        fault = dict(planted)
        fault[window.panel] = current[:target_index] + (replacement,) + current[target_index + 1:]
        yield f"{stratum}/{window.label}", planted, fault, charts, target_index


def matched_nulls(panels, initial):
    rng = random.Random(NULL_SEED)
    strata = {}
    for panel, cells in panels.items():
        rows = defaultdict(list)
        for index, (pair, orientation, _, _) in enumerate(cells[2:], start=2):
            rows[pair, orientation].append(index)
        strata[panel] = [rows[key] for key in sorted(rows)]
    for _ in range(NULL_DRAWS):
        packet, attempts = {}, {}
        for panel, prepared in strata.items():
            unshuffled = initial[panel]
            for count in range(1, ATTEMPT_CAP + 1):
                body = list(unshuffled)
                for indices in prepared:
                    glyphs = [unshuffled[index] for index in indices]
                    rng.shuffle(glyphs)
                    for index, glyph in zip(indices, glyphs):
                        body[index] = glyph
                if all(a != b for a, b in zip(body, body[1:])):
                    packet[panel], attempts[panel] = tuple(body), count
                    break
            else:
                raise TimeoutError(f"matched null capped for {panel}")
        yield packet, attempts


def grade_menu(declarations, sites):
    distinct = {(cell.panel, cell.first + cell.second) for cell in chain.from_iterable(sites.values())}
    return {
        "distinct_paths": len(distinct),
        "declared": {stratum: [len(cases), sum(case[0].left for case in cases),
                                sum(case[3] for case in cases),
                                sum(case[0].left and case[3] for case in cases)]
                     for stratum, cases in declarations.items()},
    }


def count_qualifying(stats):
    return sum(row["qualifies"] for row in stats["summary"].values())


def main():
    panels = load_csv()
    initial = {panel: tuple(cell[3] for cell in cells) for panel, cells in panels.items()}
    sites = windows(panels)
    menu = declare(panels, sites)
    observed = evaluate(menu, initial)
    planted_results = []
    for target, positive, fault, charts, changed in controls(menu, initial):
        good = evaluate(menu, positive, target)
        bad = evaluate(menu, fault, target)
        assert good["target"]["qualifies"] and not bad["target"]["qualifies"]
        comparisons = bad["target"]["forecasts"]
        assert sum(expected != actual for _, expected, actual in comparisons) == 1
        planted_results.append({"target": target, "charts": charts, "fault_coordinate": changed,
                                "positive": good, "fault": bad})
    null = []
    capped = None
    try:
        for packet, attempts in matched_nulls(panels, initial):
            scores = evaluate(menu, packet)
            null.append({"score": count_qualifying(scores), "summary": scores["summary"],
                         "attempts": attempts, "digest": digest(scores)})
    except TimeoutError as error:
        capped = str(error)
    observed_count = count_qualifying(observed)
    tail = None if capped else [1 + sum(draw["score"] >= observed_count for draw in null), len(null) + 1]
    declarations = grade_menu(menu, sites)
    write_receipt("safety.json", {
        "spans": [FIRST, SECOND], "seeds": [CONTROL_SEED, NULL_SEED],
        "geometry": declarations, "eye": observed, "controls": planted_results,
        "null": null, "tail": tail, "cap": capped,
    })
    print({"menu": declarations, "eye": observed["summary"], "tail": tail, "cap": capped})


if __name__ == "__main__":
    main()
