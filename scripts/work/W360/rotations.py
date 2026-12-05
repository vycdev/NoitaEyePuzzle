"""Exact repeat costs for local rotations on supplied natural plaintext."""

import json
import random
import time
from dataclasses import dataclass
from functools import lru_cache
from itertools import product, zip_longest

from scripts.work.W337.doubles import BOOKS, load_book, opening_shape, source_shuffle
from scripts.work.W360 import model, oracle, repeats, trial

SEED = model.SEED * 100 + 7
N = 128
CUTOFFS = (0, repeats.CUT)
OPTIONS = tuple(model.Setting("coupled", "row-pair", rotation) for rotation in range(3))
SCOPES = ("shared-row", "independent-row", "independent-block")


@dataclass(frozen=True)
class Unit:
    start: int
    row: int
    emissions: tuple


def row_units(blocks):
    selected, group_start, ordinal = [], None, None
    for block in blocks:
        if block.row != ordinal and selected:
            yield merged(group_start, ordinal, selected)
            selected = []
        if not selected:
            group_start, ordinal = block.start, block.row
        selected.append(block)
    if selected:
        yield merged(group_start, ordinal, selected)


def merged(start, row, blocks):
    return Unit(start, row, tuple(sum((block.emissions[i] for block in blocks), ()) for i in range(3)))


def decoded_units(plain, atlas, ids, chart, encoders, independent=False):
    by_panel = []
    for panel_index, (body, panel, row_ids) in enumerate(zip(plain, atlas, ids)):
        streams = tuple(tuple(encoder.encode(body, encoder.layouts[panel_index])) for encoder in encoders)
        if independent:
            for setting, data in zip(OPTIONS, streams):
                raw = oracle.replay(body, panel[1], setting, chart, 123)
                assert raw == oracle.physical_values(oracle.draw_rows(raw, panel))
                assert raw[2:] == tuple(chart[rank] for rank in data)
        blocks = []
        for indices, _ in encoders[0].layouts[panel_index]:
            left, right = indices[0], indices[-1] + 1
            blocks.append(Unit(left + 1, row_ids[left], tuple(data[left:right] for data in streams)))
        by_panel.append(tuple(blocks))
    rows = tuple(tuple(row_units(blocks)) for blocks in by_panel)
    return {
        "shared-row": (tuple(zip_longest(*rows)),),
        "independent-row": tuple(tuple((unit,) for unit in parts) for parts in rows),
        "independent-block": tuple(tuple((unit,) for unit in parts) for parts in by_panel),
    }


def internal(unit, rotation, cutoff):
    chunk = unit.emissions[rotation]
    start = max(cutoff - unit.start, 0)
    return sum(a == b for a, b in zip(chunk[start:], chunk[start + 1:]))


def seam(before, after, prev_rotation, rotation, cutoff):
    previous = before.emissions[prev_rotation]
    if before.start + len(previous) - 1 < cutoff:
        return 0
    return int(previous[-1] == after.emissions[rotation][0])


def edge_tables(series, cutoff, marker):
    previous = tuple(Unit(0, -1, ((marker,),) * 3) for _ in series[0])
    tables = []
    for now in series:
        internal_cost = [sum(internal(unit, r, cutoff) for unit in now if unit) for r in range(3)]
        transitions = tuple(tuple(internal_cost[r] + sum(
            seam(before, after, prev, r, cutoff)
            for before, after in zip(previous, now) if before and after
        ) for r in range(3)) for prev in range(3))
        tables.append((any(unit.row == 0 for unit in now if unit), transitions))
        previous = now
    return tables


def opt_path(tables, baseline):
    states = {baseline: (0, 0)}
    for locked, transition in tables:
        candidates = (baseline,) if locked else range(3)
        states = {
            r: min((cost[0] + transition[previous][r], cost[1] + (r != baseline))
                   for previous, cost in states.items())
            for r in candidates
        }
    return min(states.values())


def exact_enumerate(tables, baseline):
    possibilities = ((baseline,) if locked else range(3) for locked, _ in tables)

    def cost(path):
        previous = (baseline,) + path
        return (sum(table[before][following] for (_, table), before, following in zip(tables, previous, path)),
                sum(r != baseline for r in path))

    return min(map(cost, product(*possibilities)))


def reverse_cost(tables, baseline):
    @lru_cache(maxsize=None)
    def finish(index, previous):
        if index == len(tables):
            return 0, 0
        pinned, edge = tables[index]
        options = [baseline] if pinned else range(3)
        costs = []
        for r in options:
            suffix_repeats, suffix_departures = finish(index + 1, r)
            costs.append((edge[previous][r] + suffix_repeats, (r != baseline) + suffix_departures))
        return min(costs)
    return finish(0, baseline)


def fixed_cost(tables, rotation):
    return sum(band[rotation][rotation] for _, band in tables)


def aggregate(tables, algorithm):
    options = []
    for baseline in range(3):
        paths = [algorithm(series, baseline) for series in tables]
        options.append((sum(x for x, _ in paths), sum(y for _, y in paths)))
    return min(options)


def tiny_checks(rng):
    for _ in range(128):
        strands = []
        for i in range(rng.randrange(1, 4)):
            segments, first = [], 1
            for j in range(rng.randrange(1, 6)):
                length = rng.randrange(1, 5)
                options = tuple(tuple(rng.randrange(5) for _ in range(length)) for _ in range(3))
                segments.append((Unit(first, j, options),))
                first += length
            strands.append(segments)
        tables = [edge_tables(series, rng.randrange(4), 2) for series in strands]
        assert aggregate(tables, opt_path) == aggregate(tables, exact_enumerate)
        assert aggregate(tables, opt_path) == aggregate(tables, reverse_cost)
    fault = ((Unit(1, 0, ((2, 2),) * 3),), (Unit(3, 1, ((2,),) * 3),))
    assert aggregate([edge_tables(fault, 0, 2)], opt_path) == (3, 0)


def source_packet(text, intervals, shape, lengths):
    cards = []
    for index, (first, last) in enumerate(intervals):
        common = max(shape[index], default=1)
        prefix = cards[shape[index].index(common)][:common] if index else "_"
        card = prefix + text[first:last]
        assert len(card) == lengths[index]
        cards.append(card)
    assert opening_shape(cards) == shape
    return tuple(cards)


def measure(numeric, atlas, rows, chart, encoders, marker, independently, fixed):
    units = decoded_units(numeric, atlas, rows, chart, encoders, independently)
    summary = {}
    for cutoff in CUTOFFS:
        for scope, parallel_series in units.items():
            tables = [edge_tables(series, cutoff, marker) for series in parallel_series]
            result = aggregate(tables, opt_path)
            if cutoff == repeats.CUT and fixed is not None and scope == "shared-row":
                assert [fixed_cost(tables[0], r) for r in range(3)] == fixed
            if independently:
                other = reverse_cost if scope == "independent-block" else exact_enumerate
                assert result == aggregate(tables, other)
            summary[f"{scope}/{cutoff}"] = result
    return summary


def summarize(results):
    entries = {}
    for scope in results[0]:
        all_costs = [x[scope] for x in results]
        repeats_alone = sorted(a for a, _ in all_costs)
        departures_at_zero = sorted(b for a, b in all_costs if not a)
        entries[scope] = {
            "zero_packets": len(departures_at_zero),
            "repeat_range_and_median": [repeats_alone[0], repeats_alone[len(repeats_alone) // 2],
                                        repeats_alone[-1]],
            "zero_departure_range_and_median": (
                [departures_at_zero[0], departures_at_zero[len(departures_at_zero) // 2], departures_at_zero[-1]]
                if departures_at_zero else None
            ),
        }
    return entries


def main():
    before, cpu = time.monotonic(), time.process_time()
    tiny_checks(random.Random(SEED + 1))
    raw, atlas, chart, rows, _ = trial.eye_input()
    lengths = [len(body) - 1 for body in raw]
    marker = chart.index(model.MARKER)
    shape = opening_shape(tuple(body[1:] for body in raw))
    encoders = tuple(repeats.Encoder(rows, spec) for spec in OPTIONS)
    fixed_ids = [model.MENU.index(setting) for setting in OPTIONS]
    result = {}
    rng = random.Random(SEED)
    for name, path, first, last in BOOKS:
        text, metadata = load_book(path, first, last)
        filename = name.lower().replace(" ", "_") + "_repeats.json"
        saved = json.loads((model.GENERATED / filename).read_text(encoding="utf-8"))
        cohorts = {"natural": [], "shuffled": []}
        for i, record in enumerate(saved[:N]):
            assert record["case"] == i + 1
            natural = source_packet(text, record["intervals"], shape, lengths)
            chosen = [sum(record["natural"][slot]) for slot in fixed_ids]
            shuffled = source_shuffle(natural, rng)
            for arm, source, fixed in (("natural", natural, chosen), ("shuffled", shuffled, None)):
                cohorts[arm].append(measure(repeats.ranks(source), atlas, rows, chart, encoders,
                                            marker, i in (0, N - 1), fixed))
            if time.process_time() - cpu > 900:
                raise TimeoutError("Rotation calibration CPU cap")
        result[name] = {"data": metadata, **{arm: summarize(values) for arm, values in cohorts.items()}}
        print(name, {arm: {k: v["zero_packets"] for k, v in result[name][arm].items()}
                     for arm in cohorts}, flush=True)
    receipt = {"seed": SEED, "tiny_seed": SEED + 1, "pairs": {0: 1018, 27: 775},
               "tiny_controls": 128, "forced_unavoidable": 1, "packets_per_stratum": N,
               "independently_replayed_packets": 16, "scored": result,
               "seconds": time.monotonic() - before, "cpu_seconds": time.process_time() - cpu}
    trial.write_json(model.RESULTS / "rotations.json", receipt)


if __name__ == "__main__":
    main()
