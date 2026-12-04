"""A predeclared body-disjoint W259 sensitivity check with matched copy plants."""

import argparse
import itertools
import json
import random
import time
from collections import Counter

import replay
import robustness
import screen


TRIMS = (0, 4)
LATER = tuple(range(10, 19))


def arms(rows):
    training = {row: rows[row] for row in range(1, 6)}
    held = [{row: rows[row][trim:len(rows[row]) - trim] for row in LATER} for trim in TRIMS]
    training_bodies = {body for pairs in training.values() for pair in pairs for body, _ in pair}
    for panel in held:
        test_bodies = {body for pairs in panel.values() for pair in pairs for body, _ in pair}
        assert training_bodies.isdisjoint(test_bodies)
    return training, held


def equality_check(rows, packet):
    repeated_rows = 0
    for row in rows.values():
        arrows = {(packet[a][i], packet[b][j]) for (a, i), (b, j) in row}
        if len(arrows) != len({a for a, _ in arrows}) or len(arrows) != len({b for _, b in arrows}):
            return 0
        repeated_rows += len(arrows) < len(row)
    return repeated_rows


def make_copy_packet(rows, components, order, rng, case, single_cycle):
    last_row_cells = set(itertools.chain.from_iterable(rows[18]))
    for attempt in range(1, 129):
        coordinates = {}
        for component in components:
            if single_cycle:
                track, n = 0, 83
            else:
                track = (case // 2) % 2 if not last_row_cells.isdisjoint(component) else rng.randrange(2)
                n = screen.TRACK_SIZE[track]
            site = rng.choice(range(0, n - 1, 2))
            coordinates.update(dict.fromkeys(component, (track, site)))
        offsets = {body: rng.randrange(83) for body in screen.BODIES}
        packet = {}
        for body in screen.BODIES:
            values = []
            for i in range(112):
                default_track = 0 if single_cycle else (i // 6 + case) % 2
                track, site = coordinates.get((body, i), (default_track, 0))
                n = 83 if single_cycle else screen.TRACK_SIZE[track]
                phase = (i + offsets[body] + site + (body == "W4" and i == 56)) % n
                values.append(phase if single_cycle else order[2 * phase + track])
            packet[body] = values
        if any(a == b for values in packet.values() for a, b in zip(values, values[1:])):
            continue
        repeated_rows = equality_check(rows, packet)
        if repeated_rows < 14:
            continue
        return packet, attempt, repeated_rows
    raise RuntimeError(f"case {case} hit the 128-attempt copy packet cap")


def verify_cycle(rows, values, n):
    checked = 0
    for row in rows.values():
        offsets = [(values[b][j] - values[a][i]) % n for (a, i), (b, j) in row]
        for x, y in zip(offsets, offsets[1:]):
            assert min((x - y) % n, (y - x) % n) <= 1
            checked += 1
    assert checked > 0


def supplemental_pass(row):
    return row["accepted"] and row["p"] * len(TRIMS) <= .05


def qualify(rows, training, held, orders, tables):
    controls = []
    components = screen.copy_components(rows)
    for case in range(24):
        chart = case % 2
        rng = random.Random(25905 + case)
        packet, positive_attempts, positive_repeat = make_copy_packet(rows, components, orders[chart], rng, case, False)
        single, single_attempts, single_repeat = make_copy_packet(rows, components, orders[chart], rng, case, True)
        verify_cycle(rows, single, 83)
        rank = {label: rank for rank, label in enumerate(orders[chart])}
        assert {rank[label] % 2 for values in packet.values() for label in values} == {0, 1}
        all_pairs = screen.make_panel(rows)
        all_scores = screen.score(all_pairs, screen.bind(all_pairs, packet), tables[0][chart])
        assert all_scores["breaks"] == 0 and all_scores["jumps"] == 0
        counts = []
        for panel in held:
            positive = screen.experiment((training, panel), packet, tables)
            negative = screen.experiment((training, panel), single, tables)
            assert positive["selected"] == chart and supplemental_pass(positive), (case, positive)
            assert not supplemental_pass(negative), (case, negative)
            counts.append({"positive": positive, "single_cycle": negative})
        controls.append({"seed": 25905 + case, "chart": chart, "positive_attempts": positive_attempts,
                         "single_cycle_attempts": single_attempts, "positive_rows_with_repeat": positive_repeat,
                         "single_cycle_rows_with_repeat": single_repeat, "arms": counts})
    return {"qualified": True, "controls": controls}


def check_replay(record, training, held, cells, orders):
    def positions(chart):
        return {glyph: pos for pos, glyph in enumerate(chart)}

    panels = (training, held)
    expected = [record["training"], record["held_out"]]
    positions_by_chart = list(map(positions, orders))
    for panel, stats in zip(panels, expected):
        independent = [replay.digest(panel, replay.edge_data(panel[0], cells, db)) for db in positions_by_chart]
        assert independent == stats
    assert replay.selected_chart(expected[0]) == record["selected"]
    rng = random.Random(25901)
    for actual in record["null_draws"]:
        names = list(range(83))
        rng.shuffle(names)
        mapped = {cell: names[letter] for cell, letter in cells.items()}
        scores = [replay.digest(training, replay.edge_data(training[0], mapped, db)) for db in positions_by_chart]
        chosen = replay.selected_chart(scores)
        evaluated = replay.edge_data(held[0], mapped, positions_by_chart[chosen])
        ranked = replay.testing_rank(replay.digest(held, evaluated))
        assert [chosen, *ranked] == actual
    exact_at_least = sum(tuple(row[1:]) >= record["rank"] for row in record["null_draws"])
    assert (exact_at_least + 1) / 400 == record["p"]


def subset_census(rows, cells):
    invalid = Counter()
    disjoint = Counter()
    disjoint_invalid = Counter()
    first_invalid = None
    for k in range(len(rows) + 1):
        for chosen in itertools.combinations(rows.keys(), k):
            all_coordinates = [pair for leg in chosen for pair in rows[leg]]
            endpoints = list(itertools.chain.from_iterable(all_coordinates))
            cell_disjoint = len(set(endpoints)) == len(endpoints)
            disjoint[k] += cell_disjoint
            edges = {(cells[left], cells[right]) for left, right in all_coordinates}
            components = robustness.union_partition(edges, range(83))
            weights = list(map(len, components))
            fit = robustness.count_splits(weights, 42)
            independent = robustness.component_weights(robustness.graph_from_edges(edges, range(83)))
            assert set(components) == set(independent) and fit == robustness.count_bin_packing(weights, 42)
            if fit == 0:
                invalid[k] += 1
                disjoint_invalid[k] += cell_disjoint
                if first_invalid is None:
                    first_invalid = {"legs": chosen, **robustness.partition_result(set(all_coordinates), cells)}
    assert sum(1 for _ in itertools.product((False, True), repeat=len(rows))) == 512
    return {"incompatible_by_number_of_legs": [invalid[k] for k in range(10)],
            "cell_disjoint_by_number_of_legs": [disjoint[k] for k in range(10)],
            "cell_disjoint_incompatible_by_number_of_legs": [disjoint_invalid[k] for k in range(10)],
            "smallest_incompatible": first_invalid}


def main():
    started = time.perf_counter()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eye"))
    args = parser.parse_args()
    rows = screen.load_rows()
    training_rows, held_rows = arms(rows)
    training = screen.make_panel(training_rows)
    held = [screen.make_panel(legs) for legs in held_rows]
    orders = screen.chart_orders()
    tables = tuple(screen.rank_tables(orders))
    if args.stage == "controls":
        result = qualify(rows, training, held, orders, tables)
        summary = {"qualified": result["qualified"], "copy_plant_pairs": len(result["controls"])}
    else:
        assert json.loads((screen.RESULTS / "disjoint_controls.json").read_text())["qualified"]
        values = screen.read_csv()
        cells = replay.physical_labels()
        assert all(values[body][index] == label for (body, index), label in cells.items())
        physical_rows = replay.leg_pairs()
        original_training, original_held = arms(physical_rows)
        independent_training = replay.independent_panel(original_training, range(1, 6), set())
        result = []
        summary = []
        for trim, panel, fragments in zip(TRIMS, held, original_held):
            trial = screen.experiment((training, panel), values, tables, save_draws=True)
            independent_held = replay.independent_panel(fragments, LATER, set())
            check_replay(trial, independent_training, independent_held, cells, replay.charts())
            feasibility = robustness.partition_result(independent_held[0], cells)
            census = subset_census(fragments, cells)
            result.append({"trim_at_each_end": trim, "trial": trial, "supplemental_match": supplemental_pass(trial),
                           "whole_arm_feasibility": feasibility, "subset_census": census})
            summary.append({"trim": trim, "selected": trial["selected"], "training": trial["training"],
                            "held_out": trial["held_out"], "p": trial["p"], "null_exposed": trial["null_exposed"],
                            "balanced_partitions": feasibility["balanced_partitions"],
                            "largest_component": feasibility["component_sizes"][0],
                            "incompatible_by_number_of_legs": census["incompatible_by_number_of_legs"],
                            "cell_disjoint_incompatible": sum(census["cell_disjoint_incompatible_by_number_of_legs"]),
                            "minimum_subset": census["smallest_incompatible"]["legs"] if census["smallest_incompatible"] else None})
    (screen.RESULTS / f"disjoint_{args.stage}.json").write_text(json.dumps(result, separators=(",", ":")) + "\n")
    print(json.dumps({"summary": summary, "elapsed_seconds": time.perf_counter() - started}))


if __name__ == "__main__":
    main()
