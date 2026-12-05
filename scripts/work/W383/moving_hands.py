"""Chart-free source compatibility for the two seam orders and self updates."""

from dataclasses import dataclass
from itertools import groupby
from time import perf_counter

from constraints import signature
from model import ALPHABET, MODULUS, PREFIXES, RESULTS, chart_orders, from_rows
from physical_replay import replace_values, synthetic_wire, turn_forward
from schedules import PLANTS, encode, model_traversal, physical_traversal
from trial import ALPHABET_INDEX, edition_halves, read_carriers, write_json


MODES = ("emitter", "seam-left", "seam-right")


@dataclass(frozen=True)
class Relation:
    first: int
    last: int
    span: int
    pulses: tuple
    equal: bool


def main_routes(panel, mode):
    if mode != "emitter":
        return model_traversal(panel, mode)
    payload = panel.cells[2:]
    return [list(row) for _, row in groupby(range(len(payload)), key=lambda i: payload[i].pair)]


def csv_routes(wire, mode):
    if mode != "emitter":
        return physical_traversal(wire, mode)
    return [list(row) for _, row in groupby(range(2, len(wire.slots)), key=lambda i: wire.slots[i].cell.pair)]


def main_relations(panel, mode):
    payload = panel.cells[2:]
    result = []
    for row in main_routes(panel, mode):
        for end, later in enumerate(row):
            hand = payload[later].side
            for start, earlier in enumerate(row[:end]):
                if payload[earlier].side != hand:
                    continue
                keep = tuple(i for i in row[start:end] if (payload[i].side == hand) == (mode == "emitter"))
                result.append(Relation(earlier, later, end - start, keep,
                                       payload[earlier].value == payload[later].value))
    return sorted(result, key=lambda rule: (not rule.equal, rule.span, rule.first, rule.last))


def matching_filter(source, length, rule):
    a, b = rule.first, rule.last
    count = max(0, len(source) - length + 1)
    if len(rule.pulses) == 1:
        p, = rule.pulses
        return [s for s in range(count) if (source[s + b] - source[s + a] + source[s + p] + 1) % MODULUS == 0]
    return [s for s in range(count) if (
        source[s + b] - source[s + a] + sum(source[s + i] + 1 for i in rule.pulses)
    ) % MODULUS == 0]


def equation_matches(source, length, rules):
    if not rules or not rules[0].equal:
        raise ValueError("Exact census needs at least one required repeated label")
    current = matching_filter(source, length, rules[0])
    first_filter = current
    for rule in rules[1:]:
        current = [s for s in current if ((source[s + rule.last] - source[s + rule.first]
                    + sum(source[s + i] + 1 for i in rule.pulses)) % MODULUS == 0) == rule.equal]
        if not current:
            break
    return first_filter, current


def prepare_index_replay(wire, mode):
    encoded = []
    best = None
    guard = None
    for route in csv_routes(wire, mode):
        orders = [(i - 2, wire.slots[i].side) for i in route]
        wanted = tuple(signature([wire.slots[i].cell.value for i in route if wire.slots[i].side == hand])
                       for hand in (0, 1))
        encoded.append((orders, wanted))
        for end, j in enumerate(route):
            target = wire.slots[j]
            for start, i in enumerate(route[:end]):
                previous = wire.slots[i]
                rank = (end - start, i, j)
                if (previous.side == target.side and previous.cell.value == target.cell.value
                    and (best is None or rank < best)):
                    best = rank
                    guard = (i - 2, j - 2, target.side, orders[start:end])
    if guard is None:
        raise ValueError("Independent route found no required repeated label")
    return guard, encoded


def index_replay_matches(source, length, mode, guard, encoded):
    a, b, hand, between = guard
    count = max(0, len(source) - length + 1)
    # Track literal clock steps on the guard interval. Its incoming offset cancels.
    steps = [(i, s if mode == "emitter" else 1 - s) for i, s in between]
    if len(steps) == 1:
        i, target = steps[0]
        first_filter = [start for start in range(count)
                        if source[start + a] == (source[start + b] + (
                            source[start + i] + 1 if target == hand else 0)) % MODULUS]
    else:
        first_filter = []
        for start in range(count):
            shift = [0, 0]
            for i, target in steps:
                shift[target] += source[start + i] + 1
            if source[start + a] == (source[start + b] + shift[hand]) % MODULUS:
                first_filter.append(start)
    accepted = []
    for start in first_filter:
        for orders, wanted in encoded:
            shifts = [0, 0]
            seen = [[], []]
            for i, hand in orders:
                rank = source[start + i]
                seen[hand].append((rank + shifts[hand]) % MODULUS)
                target = hand if mode == "emitter" else 1 - hand
                shifts[target] += rank + 1
            if tuple(map(signature, seen)) != wanted:
                break
        else:
            accepted.append(start)
    return first_filter, accepted


def census(panel, wire, source, mode):
    length = len(panel.cells) - 2
    rules = main_relations(panel, mode)
    guard, encoded = prepare_index_replay(wire, mode)
    if (rules[0].first, rules[0].last) != guard[:2]:
        raise AssertionError("Different routes selected different guard endpoints")
    first, retained = equation_matches(source, length, rules)
    other_first, other_retained = index_replay_matches(source, length, mode, guard, encoded)
    if first != other_first or retained != other_retained:
        raise AssertionError("Rank equation and independent index replay disagree")
    return {
        "windows": max(0, len(source) - length + 1), "guard_matches": len(first),
        "all_matches": len(retained), "guard_processing_span": rules[0].span,
        "required_same": sum(rule.equal for rule in rules), "required_different": sum(not r.equal for r in rules),
    }


def controls():
    checks = []
    for mode in MODES:
        for language, text in PLANTS.items():
            fixture = synthetic_wire((26, 26, 26, len(text) + 2 - 78))
            bank = list(range(MODULUS))
            charts = chart_orders(PREFIXES)
            if mode == "emitter":
                values, rows = turn_forward(fixture, text, charts, bank, ALPHABET, self_update=True)
            else:
                values, rows = encode(fixture, text, bank, charts, csv_routes(fixture, mode))
            plant = replace_values(fixture, values)
            panel = from_rows(rows)
            source = bytes(ALPHABET_INDEX[c] for c in text)
            report = census(panel, plant, source, mode)
            if report["all_matches"] != 1:
                raise AssertionError("Actual supplied-chart forward plant missing from the census")

            relabeled = replace_values(fixture, values[:2] + [(n + 11) % MODULUS for n in values[2:]])
            if census(from_rows(relabeled.rows), relabeled, source, mode) != report:
                raise AssertionError("Cipher glyph renaming changes the chart-free census")

            rule = main_relations(panel, mode)[0]
            source_index = rule.first + 2
            source_cell = panel.cells[source_index]
            used = {c.value for c in panel.cells[2:]
                    if (c.pair, c.side) == (source_cell.pair, source_cell.side)}
            values[source_index] = next(n for n in bank if n not in used)
            perturbed = replace_values(fixture, values)
            adverse = census(from_rows(perturbed.rows), perturbed, source, mode)
            if adverse["all_matches"] != 0:
                raise AssertionError("Breaking the planted repeat left false compatibility")
            checks.append({"schedule": mode, "language": language, "length": len(text),
                           "positive": report, "perturbed": adverse})
    return checks


def main():
    start = perf_counter()
    fixtures = controls()
    panels, wires, _ = read_carriers()
    scans = {}
    for language in ("EN", "FI"):
        _, spaced = edition_halves(language)
        letters = "".join(c for c in spaced if c in ALPHABET[:29])
        for normalization, text in (("spaced", spaced), ("letters", letters)):
            source = bytes(ALPHABET_INDEX[c] for c in text)
            reports = {}
            for mode in MODES:
                figures = {name: census(panel, wires[name], source, mode) for name, panel in panels.items()}
                reports[mode] = figures
                print(language, normalization, mode, sum(row["all_matches"] for row in figures.values()),
                      flush=True)
            scans[f"{language}-{normalization}"] = reports
    write_json(RESULTS / "moving_hands.json",
               {"fixture_controls": fixtures, "census": scans, "wall_seconds": perf_counter() - start})


if __name__ == "__main__":
    main()
