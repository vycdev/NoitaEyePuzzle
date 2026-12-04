"""Rebuild physical trigrams and independently replay all W284 decisions."""

import hashlib
import json
import sys
from collections import Counter, defaultdict
from itertools import chain
from string import ascii_uppercase

from screen import (MODELS, NAMES, RESULTS, ROOT, SPANS, TRAIN_END, WIDTHS, digest,
                    load_csv, null_counts, plants, qualifying, shuffled_spans,
                    write_receipt)

sys.path.insert(0, str(ROOT / "scripts"))
from corpus import triangles

JSON_PATH = ROOT / "data/derived/messages.json"


def physical_panels():
    source = json.loads(JSON_PATH.read_bytes())["messages"]
    panels = {name: [] for name in NAMES}
    memberships = {}
    for engine_name, message in source.items():
        name = engine_name[0].upper() + engine_name[-1]
        bins = defaultdict(dict)
        grid = {}
        for pupil in message["glyphs"]:
            row, col, x2 = (pupil[key] for key in ("row", "col", "x2"))
            assert x2 == 2 * col + row % 2
            assert (row, col) not in grid
            grid[row, col] = pupil["orientation"]
            pair, triangle = row // 2, x2 // 3
            assert x2 % 3 not in bins[pair, triangle]
            bins[pair, triangle][x2 % 3] = (row, col, pupil["orientation"])
        assert grid == {(row, col): code for row, line in enumerate(message["rows"])
                        for col, code in enumerate(line)}
        coords = []
        for pair, column in sorted(bins):
            occupants = bins[pair, column]
            assert set(occupants) == {0, 1, 2}
            ordered = [occupants[offset] for offset in range(3)]
            assert ordered[0][0] == ordered[2][0]
            assert {site[0] for site in ordered} == {2 * pair, 2 * pair + 1}
            if ordered[0][0] % 2 == 0:
                orientation, order = "up", (0, 2, 1)
            else:
                orientation, order = "down", (2, 0, 1)
            digits = "".join(str(ordered[index][2]) for index in order)
            coords.append(tuple(ordered[index][:2] for index in order))
            panels[name].append((pair, orientation, digits, int(digits, 5)))
        reference = triangles(message["rows"])
        assert [tuple(map(tuple, trigram["coordinates"])) for trigram in reference] == coords
        assert reference == message["trigrams"]
        assert [cell[3] for cell in panels[name]] == message["values"]
        memberships[name] = coords
    return panels, memberships


def physical_menu(panels):
    proposed = []
    paths = {"row": {}, "packed": {}}
    for name in NAMES:
        cells = panels[name]
        by_row = [[index for index, cell in enumerate(cells) if cell[0] == row]
                  for row in range(cells[-1][0] + 1)]
        for row, first_row in enumerate(by_row[:-2]):
            first_options = (first_row, first_row[1:]) if first_row[0] == 0 else (first_row,)
            for skip, first in enumerate(first_options):
                group = (first, by_row[row + 1], by_row[row + 2])
                starts = [row_cells[0] for row_cells in group]
                capacities = list(map(len, group))
                proposed.append({"panel": name, "pair": row, "skip": skip,
                                 "starts": starts, "capacities": capacities})
                label = f"{name}/{row}/{skip}"
                spans = [row_cells[:width] for row_cells, width in zip(group, WIDTHS)]
                if list(map(len, spans)) == list(WIDTHS):
                    paths["row"][label] = tuple(chain.from_iterable(spans))
                packed = tuple(range(starts[0], min(starts[0] + sum(WIDTHS), len(cells))))
                if len(packed) == sum(WIDTHS):
                    paths["packed"][label] = packed
    return proposed, paths


def signature(items):
    return tuple(items.index(item) for item in items)


def mismatch(letters, glyphs, channels):
    unequal = False
    for channel in set(channels):
        track_letters = tuple(value for value, slot in zip(letters, channels) if slot == channel)
        track_glyphs = tuple(value for value, slot in zip(glyphs, channels) if slot == channel)
        unequal |= signature(track_letters) != signature(track_glyphs)
    if not unequal:
        return None
    for right in range(len(letters)):
        for left in range(right):
            if (channels[left] == channels[right]
                    and (letters[left] == letters[right]) != (glyphs[left] == glyphs[right])):
                return [left, right]
    raise AssertionError("different canonical signatures without a mismatching pair")


def grade(spans, channels, train, reveal):
    letters = "".join(spans)
    prefix_slots = channels[:TRAIN_END]
    before = mismatch(letters[:TRAIN_END], train, prefix_slots)
    predictions = []
    if before is None:
        train_bindings = list(zip(prefix_slots, letters[:TRAIN_END]))
        for index, (channel, letter) in enumerate(zip(channels[TRAIN_END:], spans[-1])):
            if (channel, letter) in train_bindings:
                first = train_bindings.index((channel, letter))
                predictions.append([index, channel, letter, train[first]])
    suffix = reveal()
    full = train + suffix
    conflict = mismatch(letters, full, channels)
    forecasts = [prediction + [suffix[prediction[0]]] for prediction in predictions]
    bindings = len({(slot, letter) for _, slot, letter, _ in predictions})
    hits = sum(expected == observed for _, _, _, expected, observed in forecasts)
    start = 0
    per_span = []
    for span in spans:
        end = start + len(span)
        per_span.append(mismatch(span, full[start:end], channels[start:end]))
        start = end
    return {"first_conflict": conflict, "train_exact": before is None, "full_exact": conflict is None,
            "span_conflicts": per_span, "forecasts": forecasts, "bindings": bindings,
            "correct": hits, "qualifies": conflict is None and len(forecasts) >= 8 and bindings >= 4
                                     and len(forecasts) == hits}


def replay(panels, paths, values, spans):
    records = {mode: {} for mode in paths}
    for mode, layouts in paths.items():
        for label, coords in layouts.items():
            panel = label.split("/")[0]
            for model in MODELS:
                channels = tuple(panels[panel][index][1] if model == "orientation" else "all"
                                 for index in coords)
                training = tuple(values[panel][index] for index in coords[:TRAIN_END])

                def reveal():
                    return tuple(values[panel][index] for index in coords[TRAIN_END:])

                records[mode][f"{label}/{model}"] = grade(spans, channels, training, reveal)
    return records


def run():
    from screen import build_menu

    receipt = json.loads((RESULTS / "screen.json").read_text())
    panels, members = physical_panels()
    assert panels == load_csv()
    proposed, paths = physical_menu(panels)
    assert proposed == receipt["proposed"]
    assert {mode: list(options) for mode, options in paths.items()} == receipt["menus"]
    assert sum(case["capacities"] == list(WIDTHS) for case in proposed) == receipt["exact_width_count"]
    eyes = {name: tuple(cell[3] for cell in source) for name, source in panels.items()}
    eye = replay(panels, paths, eyes, SPANS)
    assert eye == receipt["eye"]
    _, plant_menu = build_menu(panels)
    verified = []
    for number, layout, model, positive, negative, charts in plants(panels, plant_menu):
        control = receipt["controls"][number]
        assert charts == control["chart"]
        good = replay(panels, paths, positive, SPANS)
        displaced = replay(panels, paths, negative, SPANS)
        assert digest(good) == control["positive_digest"]
        assert digest(displaced) == control["displaced_digest"]
        label = layout.label
        path = paths["row"][label]
        decoded = []
        for index in path:
            chart_name = panels[layout.panel][index][1] if model == "orientation" else "all"
            chart = charts[chart_name]
            matches = [letter for letter in ascii_uppercase
                       if chart[letter] == positive[layout.panel][index]]
            assert len(matches) == 1
            decoded.append(matches[0])
        assert "".join(decoded) == "".join(SPANS)
        for panel in NAMES:
            for row in {cell[0] for cell in panels[panel]}:
                indices = [index for index, cell in enumerate(panels[panel]) if cell[0] == row]
                assert Counter(positive[panel][index] for index in indices) == Counter(
                    negative[panel][index] for index in indices)
        suffix_path = path[TRAIN_END:]
        assert list(positive[layout.panel][suffix_path[0]:suffix_path[-1] + 1]) == list(
            negative[layout.panel][suffix_path[0] + 1:suffix_path[-1] + 2])
        assert good["row"][control["key"]] == control["positive"]
        assert displaced["row"][control["key"]] == control["displaced"]
        assert not qualifying(displaced)["row"]
        verified.append({"key": control["key"], "read_text": " ".join(SPANS)})
    draws = []
    for expected, spans in zip(receipt["shuffles"], shuffled_spans()):
        assert list(spans) == expected["spans"]
        scores = replay(panels, paths, eyes, spans)
        assert digest(scores) == expected["digest"]
        assert null_counts(scores) == expected["counts"]
        draws.append(len(qualifying(scores)["row"]))
    observed = len(qualifying(eye)["row"])
    tail = [1 + sum(count >= observed for count in draws), len(draws) + 1]
    assert receipt["inclusive_tail"] == tail and len(draws) == 199
    write_receipt("replay.json", {
        "input_sha256": hashlib.sha256(JSON_PATH.read_bytes()).hexdigest(),
        "checked_triangles": sum(map(len, members.values())),
        "checked_native_pupils": 3 * sum(map(len, members.values())),
        "row_pair_widths": {name: list(Counter(cell[0] for cell in cells).values())
                            for name, cells in panels.items()},
        "physical_starts": [
            {"panel": case["panel"], "row_pair": case["pair"], "skip": case["skip"],
             "starts": case["starts"], "start_pupils": [members[case["panel"]][index]
                                                      for index in case["starts"]]}
            for case in proposed
        ],
        "eye_chart_decisions": sum(map(len, eye.values())),
        "control_chart_decisions": 2 * len(verified) * sum(map(len, eye.values())),
        "null_chart_decisions": len(draws) * sum(map(len, eye.values())),
        "independent_tail": tail,
        "verified_plants": verified,
    })
    print({"physical_pupils": 3 * sum(map(len, members.values())),
           "replayed_plants": len(verified), "replayed_draws": len(draws), "tail": tail})


if __name__ == "__main__":
    run()
