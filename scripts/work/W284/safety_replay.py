"""Rebuild the safety menu and replay it with first-occurrence signatures."""

import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import chain

from replay import physical_panels, signature
from safety import (FIRST, FORMATS, SECOND, TRAVERSALS, controls, declare, matched_nulls,
                    summary_template, windows)
from screen import MODELS, RESULTS, digest, write_receipt


@dataclass(frozen=True)
class Check:
    panel: str
    before: tuple
    after: tuple
    left: bool
    key: str
    prefix_tracks: tuple
    whole_tracks: tuple
    forecasts: tuple
    floor: bool


def tracks(text, slots):
    sliced = []
    for channel in sorted(set(slots)):
        group = tuple(i for i, slot in enumerate(slots) if slot == channel)
        sliced.append((group, signature(tuple(text[index] for index in group))))
    return tuple(sliced)


def physical_row_paths(members):
    orders = {}
    for panel, triangles in members.items():
        rows = defaultdict(list)
        for index, triangle in enumerate(triangles):
            first_row, first_col = triangle[0]
            row_pair = first_row // 2
            x2 = 2 * first_col + first_row % 2
            rows[row_pair].append((index, x2, first_row % 2))
        paths = {order: [] for order in TRAVERSALS}
        for pair in sorted(rows):
            complete = rows[pair]
            paths["canonical"].append(tuple(index for index, _, _ in sorted(complete)))
            alternate = sorted(complete, key=lambda item: (item[2], item[1] * (-1 if item[2] else 1)))
            paths["W190"].append(tuple(index for index, _, _ in alternate))
        orders[panel] = paths
    return orders


def compile_checks(panels, members):
    orders = physical_row_paths(members)
    declared = {f"{order}/{form}/{model}": []
                for order in TRAVERSALS for form in FORMATS for model in MODELS}
    for panel, choices in orders.items():
        for order, rows in choices.items():
            for pair, row in enumerate(rows):
                for start in range(len(row)):
                    prefix = row[start:start + len(FIRST)]
                    if len(prefix) != len(FIRST):
                        continue
                    left_first = start == 0 or (row[0] == 0 and start == 1)
                    same = row[start + len(FIRST):start + len(FIRST) + len(SECOND)]
                    tails = [("joined", str(start), left_first, same)]
                    if pair + 1 < len(rows):
                        adjacent = rows[pair + 1]
                        tails.extend(("split", f"{start},{after}", left_first and after == 0,
                                      adjacent[after:after + len(SECOND)])
                                     for after in range(len(adjacent)))
                    for form, offsets, left, suffix in tails:
                        if len(suffix) != len(SECOND):
                            continue
                        for model in MODELS:
                            if model == "single":
                                channels = ("one",) * len(FIRST + SECOND)
                            else:
                                channels = tuple(panels[panel][index][1] for index in prefix + suffix)
                            train, held = channels[:len(FIRST)], channels[len(FIRST):]
                            bindings = tuple(zip(FIRST, train))
                            suffix_bindings = tuple(zip(SECOND, held))
                            predictions = tuple((index, bindings.index(binding))
                                                for index, binding in enumerate(suffix_bindings)
                                                if binding in bindings)
                            floor = len(predictions) >= 4 and len({suffix_bindings[index]
                                                                   for index, _ in predictions}) >= 4
                            stratum = f"{order}/{form}/{model}"
                            key = f"{stratum}/{panel}/{pair}/{offsets}"
                            declared[stratum].append(
                                Check(panel, prefix, suffix, left, key, tracks(FIRST, train),
                                      tracks(FIRST + SECOND, channels), predictions, floor))
    return declared


def matches(values, target_tracks):
    return all(signature(tuple(values[index] for index in indices)) == expected
               for indices, expected in target_tracks)


def independent_grade(menu, packet, target=None):
    stats, exact = {}, {}
    target_result = None
    cache = {}
    for group, cases in menu.items():
        totals = summary_template()
        for case in cases:
            row = packet[case.panel]
            key = (case.panel, case.before, case.prefix_tracks)
            if key not in cache:
                before = tuple(row[index] for index in case.before)
                cache[key] = before if matches(before, case.prefix_tracks) else None
            training = cache[key]
            if training is None:
                continue
            totals["train"] += 1
            totals["left_train"] += case.left
            totals["floor_train"] += case.floor
            predicted = [(index, training[source]) for index, source in case.forecasts]
            actual = tuple(row[index] for index in case.after)
            forecast = [[index, expected, actual[index]] for index, expected in predicted]
            hits = sum(expected == received for _, expected, received in forecast)
            full = matches(training + actual, case.whole_tracks)
            qualifies = case.floor and full and hits == len(forecast)
            totals["max_correct"] = max(totals["max_correct"], hits)
            totals["full"] += full
            totals["left_full"] += full and case.left
            totals["qualifies"] += qualifies
            totals["left_qualifies"] += qualifies and case.left
            if full or target == case.key:
                detail = {"indices": list(case.before + case.after), "forecasts": forecast,
                          "qualifies": qualifies, "full": full, "left": case.left}
                if target == case.key:
                    target_result = detail
                if full:
                    exact[case.key] = detail
        stats[group] = totals
    return {"summary": stats, "exact": exact, "target": target_result}


def stratified_histogram(panels, packet):
    counters = {}
    for panel, cells in panels.items():
        bins = defaultdict(Counter)
        for index, (pair, orientation, _, _) in enumerate(cells):
            key = (index,) if index < 2 else (pair, orientation)
            bins[key][packet[panel][index]] += 1
        assert all(value != next_glyph for value, next_glyph in zip(packet[panel], packet[panel][1:]))
        counters[panel] = bins
    return counters


def main():
    receipt = json.loads((RESULTS / "safety.json").read_text())
    panels, members = physical_panels()
    initial = {panel: tuple(cell[3] for cell in cells) for panel, cells in panels.items()}
    menu = compile_checks(panels, members)
    direct = {group: [len(items), sum(item.left for item in items),
                      sum(item.floor for item in items), sum(item.left and item.floor for item in items)]
              for group, items in menu.items()}
    assert direct == receipt["geometry"]["declared"]
    assert receipt["geometry"]["distinct_paths"] == len({
        (case.panel, case.before + case.after) for case in chain.from_iterable(menu.values())
    })
    expected_cases = {case.key: case for case in chain.from_iterable(menu.values())}
    eye = independent_grade(menu, initial)
    assert eye == receipt["eye"]
    primary = declare(panels, windows(panels))
    for group, cases in primary.items():
        for window, slots, predictions, floor in cases:
            candidate = expected_cases[f"{group}/{window.label}"]
            assert tuple(window.first) == candidate.before and tuple(window.second) == candidate.after
            assert window.left == candidate.left and floor == candidate.floor
            boundaries = tuple(zip(FIRST, slots))
            pairs = tuple((index, boundaries.index((letter, slot))) for index, slot, letter in predictions)
            assert pairs == candidate.forecasts
    control_count = 0
    for expected, (target, supplied, faulted, charts, coordinate) in zip(receipt["controls"],
                                                                        controls(primary, initial)):
        assert expected["target"] == target and charts == expected["charts"]
        case = expected_cases[target]
        assert coordinate == expected["fault_coordinate"]
        for panel, body in supplied.items():
            assert not any(a == b for a, b in zip(body, body[1:]))
            assert not any(a == b for a, b in zip(faulted[panel], faulted[panel][1:]))
            assert body[:2] == faulted[panel][:2] == initial[panel][:2]
        differences = [(panel, index) for panel in supplied
                       for index, (a, b) in enumerate(zip(supplied[panel], faulted[panel])) if a != b]
        assert differences == [(case.panel, coordinate)]
        recovered = []
        for index in case.before + case.after:
            chart_name = panels[case.panel][index][1] if "/orientation/" in target else "all"
            original = supplied[case.panel][index]
            letters = [letter for letter, glyph in charts[chart_name].items() if glyph == original]
            assert len(letters) == 1
            recovered.append(letters[0])
        assert "".join(recovered) == FIRST + SECOND
        assert independent_grade(menu, supplied, target) == expected["positive"]
        assert independent_grade(menu, faulted, target) == expected["fault"]
        control_count += 1
    assert control_count == len(receipt["controls"]) == 16
    histogram = stratified_histogram(panels, initial)
    replayed = 0
    nulled = []
    for expected, (packet, attempts) in zip(receipt["null"], matched_nulls(panels, initial)):
        assert attempts == expected["attempts"]
        assert stratified_histogram(panels, packet) == histogram
        result = independent_grade(menu, packet)
        assert expected["summary"] == result["summary"] and expected["digest"] == digest(result)
        count = sum(item["qualifies"] for item in result["summary"].values())
        assert count == expected["score"]
        nulled.append(count)
        replayed += 1
    assert replayed == len(receipt["null"])
    tail = None
    if receipt["cap"] is None:
        assert replayed == 199
        observed = sum(row["qualifies"] for row in eye["summary"].values())
        tail = [1 + sum(count >= observed for count in nulled), len(nulled) + 1]
        assert receipt["tail"] == tail
    write_receipt("safety_replay.json", {
        "declarations": len(expected_cases), "eyes_equal": True, "null_packets": replayed,
        "positive_and_fault_packets": 2 * control_count, "tail": tail,
        "checked_physical_starts": direct,
    })
    print({"replayed_declarations": len(expected_cases), "null_packets": replayed, "tail": tail})


if __name__ == "__main__":
    main()
