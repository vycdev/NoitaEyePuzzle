"""Two-way W383 scheduling alternatives, with an independent physical encoder."""

from itertools import groupby, zip_longest
import json
from time import perf_counter

from model import ALPHABET, MODULUS, OUT, PREFIXES, RESULTS, chart_orders, from_rows
from physical_replay import replace_values, split_quinary, synthetic_wire, write_rows_with_digits
from trial import (
    ALPHABET_INDEX, altered_wires, compare_geometry, fit_diagnostics, key_controls,
    label_controls, pin, read_carriers, score, winner, write_json,
)


SCHEDULES = ("carry-canonical", "seam-left", "seam-right")
SETTINGS = tuple((schedule, swapped) for schedule in SCHEDULES for swapped in (False, True))
PLANTS = {
    "EN": "THE MORNING BELL RANG ABOVE THE RIVER. WE LEFT THE BOAT BY THE STONE STEPS "
          "AND FOLLOWED A NARROW ROAD THROUGH THE MARKET TOWARD HOME.",
    "FI": "AAMUN KELLO SOI JOEN YLLÄ. JÄTIMME VENEEN KIVIPORTAIDEN VIEREEN JA "
          "KULJIMME KAPEAA TIETÄ TORIN HALKI KOTIA KOHTI.",
}


def name_of(schedule, swapped):
    return f"{schedule}-{'swapped' if swapped else 'literal'}"


def model_traversal(panel, schedule):
    payload = panel.cells[2:]
    if schedule == "carry-canonical":
        return [list(range(len(payload)))]
    orders = []
    for _, row in groupby(range(len(payload)), key=lambda index: payload[index].pair):
        indexes = list(row)
        left = [i for i in reversed(indexes) if payload[i].side == 0]
        right = [i for i in indexes if payload[i].side == 1]
        if schedule == "seam-right":
            left, right = right, left
        orders.append([i for couple in zip_longest(left, right) for i in couple if i is not None])
    return orders


def physical_traversal(wire, schedule):
    def leftmost(index):
        return min(x for _, x in wire.slots[index].pupils)

    active = range(2, len(wire.slots))
    if schedule == "carry-canonical":
        return [sorted(active, key=lambda i: (wire.slots[i].cell.pair, leftmost(i)))]
    groups = []
    for pair, row in groupby(active, key=lambda i: wire.slots[i].cell.pair):
        midpoint = wire.midpoint_sums[pair] / 2
        hands = [[], []]
        for i in sorted(row, key=lambda i: abs(leftmost(i) - midpoint)):
            hands[int(leftmost(i) >= midpoint)].append(i)
        position = [0, 0]
        cursor = int(schedule == "seam-right")
        route = []
        while position != list(map(len, hands)):
            if position[cursor] < len(hands[cursor]):
                route.append(hands[cursor][position[cursor]])
                position[cursor] += 1
            cursor = 1 - cursor
        groups.append(route)
    return groups


def check_traversals(panel, wire, schedule):
    main = model_traversal(panel, schedule)
    independent = physical_traversal(wire, schedule)
    if main != [[i - 2 for i in region] for region in independent]:
        raise AssertionError("Independent physical ordering disagrees")
    if sorted(i for region in main for i in region) != list(range(len(panel.cells) - 2)):
        raise AssertionError("Traversal drops or duplicates payload positions")
    return main, independent


def decode(panel, ranks, orders, route, labels=None):
    payload = panel.cells[2:]
    plain = [""] * len(payload)
    lookup = [{ALPHABET_INDEX[char]: i for i, char in enumerate(order)} for order in orders]
    for region in route:
        offsets = [0, 0]
        for i in region:
            cell = payload[i]
            value = cell.value if labels is None else labels[cell.value]
            unshifted = (lookup[cell.side][ranks[value]] - offsets[cell.side]) % MODULUS
            plain[i] = ALPHABET[unshifted]
            offsets[1 - cell.side] = (offsets[1 - cell.side] + unshifted + 1) % MODULUS
    return "".join(plain)


def encode(wire, text, bank, charts, traversal):
    values = [slot.cell.value for slot in wire.slots]
    for region in traversal:
        wheels = [list(order) for order in charts]
        for i in region:
            source = ALPHABET.index(text[i - 2])
            side = wire.slots[i].side
            values[i] = bank[ALPHABET.index(wheels[side][source])]
            other = 1 - side
            for _ in range(source + 1):
                wheels[other].append(wheels[other].pop(0))
    return values, write_rows_with_digits(wire.slots, map(split_quinary, values))


def verify(wire, text, bank, charts, traversal):
    values, rows = encode(wire, text, bank, charts, traversal)
    if values != [slot.cell.value for slot in wire.slots] or rows != wire.rows:
        raise AssertionError("Forward rotating disks did not recreate every physical pupil")


def plant_checks():
    bank = list(range(MODULUS))
    ranks = {number: number for number in bank}
    checks = []
    for lang, plain in PLANTS.items():
        initial = (15, 22, 23, 24) if lang == "EN" else (17, 26, 19, 20)
        lengths = initial + (len(plain) + 2 - sum(initial),)
        blank = synthetic_wire(lengths)
        for schedule, swapped in SETTINGS:
            charts = chart_orders(PREFIXES, swapped)
            route = physical_traversal(blank, schedule)
            values, rows = encode(blank, plain, bank, charts, route)
            wire = replace_values(blank, values)
            panel = from_rows(rows)
            compare_geometry(panel, wire)
            order, replay_order = check_traversals(panel, wire, schedule)
            recovered = decode(panel, ranks, charts, order)
            if recovered != plain:
                raise AssertionError("Alternating or carry schedule failed its plant")
            verify(wire, recovered, bank, charts, replay_order)
            pulses = {}
            for hand in (0, 1):
                sequence = replay_order[0]
                k, source = next((k, i) for k, i in enumerate(sequence) if wire.slots[i].side == hand)
                target = next(i for i in sequence[k + 1:] if wire.slots[i].side != hand)
                altered = values.copy()
                old_rank = charts[hand].index(ALPHABET[values[source]])
                altered[source] = ALPHABET.index(charts[hand][(old_rank + 1) % MODULUS])
                pulse_wire = replace_values(wire, altered)
                pulse = decode(from_rows(pulse_wire.rows), ranks, charts, order)
                delta_target = (ALPHABET_INDEX[pulse[target - 2]] - ALPHABET_INDEX[plain[target - 2]]) % MODULUS
                if delta_target != MODULUS - 1 or any(pulse[i - 2] != plain[i - 2] for i in sequence[:k]):
                    raise AssertionError("Pulse affected the past or missed the first opposite-hand cell")
                if hand == 1 and schedule == "carry-canonical":
                    if wire.slots[target].cell.pair != wire.slots[source].cell.pair + 1:
                        raise AssertionError("Carry pulse did not reach the next native pair")
                if hand == 1 and schedule != "carry-canonical" and target >= source:
                    raise AssertionError("Seam pulse did not reach a lower canonical index")
                verify(pulse_wire, pulse, bank, charts, replay_order)
                pulses[hand] = {"raw_source": source, "first_opposite": target, "opposite_delta": -1}
            checks.append({"setting": name_of(schedule, swapped), "language": lang, "shape": lengths,
                           "plaintext": recovered, "pulses": pulses, "wire_cells": len(values)})
    return checks


def evaluate(panels, wires, bank, prefixes, tables, traversal, labels=None):
    ranks = {number: i for i, number in enumerate(bank)}
    outputs = {}
    diagnostics = {}
    for schedule, swapped in SETTINGS:
        key = name_of(schedule, swapped)
        orders = chart_orders(prefixes, swapped)
        texts = {}
        for name, panel in panels.items():
            main, check = traversal[schedule][name]
            text = decode(panel, ranks, orders, main, labels)
            verify(wires[name], text, bank, orders, check)
            texts[name] = text
        outputs[key] = texts
        diagnostics[key] = {"scores": score(texts, tables)}
    return outputs, diagnostics


def primary_packet(primary, mode, old):
    packets = primary[mode]
    return packets[old["draw"] - 1]["plaintext"][old["arm"]]


def main():
    start = perf_counter()
    plants = plant_checks()
    panels, wires, bank = read_carriers()
    tables, _ = fit_diagnostics()
    traversal = {schedule: {name: check_traversals(panel, wires[name], schedule)
                            for name, panel in panels.items()} for schedule in SCHEDULES}
    literals, scores = evaluate(panels, wires, bank, PREFIXES, tables, traversal)
    primary = json.loads((RESULTS / "trial.json").read_bytes())
    old_max = tuple(primary["literal_maximum"])
    new_max = winner(scores)
    joint_max = max(old_max, new_max, key=lambda item: item[0])
    reports = {}
    review = {}
    primary_controls = {
        mode: json.loads((OUT / f"{mode}_controls.json").read_bytes()) for mode in ("key_order", "labels")
    }
    for mode in ("key_order", "labels"):
        previous = primary["comparison"][mode]["maxima"]
        rows = []
        best_score = float("-inf")
        best_text = None
        draws = ((p, None) for p in key_controls()) if mode == "key_order" else (
            (PREFIXES, labels) for labels in label_controls(bank))
        for draw, (prefixes, labels) in enumerate(draws, 1):
            old = previous[draw - 1]
            match = primary_controls[mode][draw - 1]
            if (list(prefixes) != match["prefixes"] or
                (labels is not None and labels != {int(k): v for k, v in match["labels"].items()})):
                raise AssertionError("Control draws no longer match frozen primary draws")
            wires_for_draw = altered_wires(wires, labels) if labels is not None else wires
            texts, metrics = evaluate(panels, wires_for_draw, bank, prefixes, tables, traversal, labels)
            new_best, setting, language = winner(metrics)
            from_primary = old["maximum"] >= new_best
            new = ({"draw": draw, "maximum": new_best, "arm": setting, "language": language}
                   if not from_primary else old)
            rows.append(new)
            if new["maximum"] > best_score:
                best_score = new["maximum"]
                best_text = primary_packet(primary_controls, mode, old) if from_primary else texts[setting]
        if len(rows) != 99:
            raise AssertionError("Secondary menu contains missing draws")
        exceed = sum(row["maximum"] >= joint_max[0] for row in rows)
        reports[mode] = {
            "at_least_observed": exceed, "inclusive_p": (1 + exceed) / 100,
            "winning_draw": max(rows, key=lambda row: row["maximum"]), "maxima": rows,
        }
        review[mode] = best_text
    bulk = OUT / "new_schedules_review.json"
    write_json(bulk, {"literal_packets": literals, "joint_null_winners": review})
    write_json(RESULTS / "new_schedules.json", {
        "plants": plants, "literal_packets": literals, "scores": scores,
        "new_maximum": new_max, "joint_maximum": joint_max, "controls": reports,
        "review": pin(bulk), "wall_seconds": perf_counter() - start,
    })
    print(json.dumps({"new_max": new_max, "joint_max": joint_max,
                      "null_p": {mode: report["inclusive_p"] for mode, report in reports.items()}}))


if __name__ == "__main__":
    main()
