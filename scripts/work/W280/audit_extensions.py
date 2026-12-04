"""Independent physical and finite-cost replay for the three W280 follow-ups."""

from __future__ import annotations

import argparse
import json
import random
from collections import Counter
from itertools import accumulate, chain, groupby, product
from pathlib import Path
from time import perf_counter

from extensions import (EXTENDED_LAYOUTS, ORIGINAL_LAYOUTS, PAIR_IDS, PERMUTATIONS, TAG_MASK,
                        UNORDERED_TAGS, common_repertoire, fit_column, measure, row_local)
from fixtures import panel_geometry, plant_panel
from physical import load_eyes, triangles
from run import RESULTS, write_receipt

DISTANCES = tuple(tuple(sum(actual != desired for actual, desired in zip(divmod(tag, 5), divmod(page, 5)))
                        for tag in range(25)) for page in range(25))


def literal_cost_by_cut(tags):
    """Try each page code literally in both segments, using running discrepancy totals."""
    count = len(tags)
    left = [2 * count] * (count + 1)
    right = left.copy()
    for discrepancies in DISTANCES:
        cumulative = tuple(accumulate((discrepancies[tag] for tag in tags), initial=0))
        left = [old if old < new else new for old, new in zip(left, cumulative)]
        total = cumulative[-1]
        right = [old if old < total - prior else total - prior for old, prior in zip(right, cumulative)]
    return tuple(a + b for a, b in zip(left, right))


def split_repertoire(lists):
    """Enumerate all distinct retained-tag unions on each half, without dominance pruning."""
    def half_union(half):
        unions = {frozenset()}
        for choices in half:
            unions = {prior | tags for prior in unions for tags in choices}
        return unions

    middle = len(lists) // 2
    left = half_union(lists[:middle])
    right = half_union(lists[middle:])
    return min(len(a | b) for a in left for b in right)


def physical_pairs(panel):
    geometry = triangles(panel.rows)[1:]
    return tuple(tuple((item["row_pair"], item["coordinates"]) for item in group)
                 for _, group in groupby(geometry, key=lambda item: item["row_pair"]))


def path_digits(panel, positions, permutation):
    return tuple((pair, panel.rows[coords[slot][0]][coords[slot][1]])
                 for pair, coords in positions for slot in permutation)


def physical_tables(panel, pairs):
    positions = tuple(chain.from_iterable(pairs))
    costs = {}
    for permutation in PERMUTATIONS:
        path = path_digits(panel, positions, permutation)
        grouped = {}
        for phase in range(5):
            starts = tuple(range(phase, len(path) - 4, 5))
            groups = tuple(tuple(digit for _, digit in path[start:start + 5]) for start in starts)
            cuts = tuple(range(2, len(starts) - 1))
            seams = tuple(cut for cut in cuts if path[starts[cut] - 1][0] != path[starts[cut]][0])
            grouped[phase] = (groups, (0,) + seams, (0,) + cuts)
        literal_cost_cache = {}
        for layout in EXTENDED_LAYOUTS:
            order, (first, last) = layout
            if order != permutation:
                continue
            by_phase = []
            for phase, (groups, seam, free) in grouped.items():
                tags = tuple(5 * group[first] + group[last] for group in groups)
                if tags not in literal_cost_cache:
                    literal_cost_cache[tags] = literal_cost_by_cut(tags)
                all_costs = literal_cost_cache[tags]
                at_seam = min((all_costs[cut], -len(groups), phase, cut) for cut in seam)
                anywhere = min((all_costs[cut], -len(groups), phase, cut) for cut in free)
                by_phase.append((at_seam, anywhere, frozenset(tags)))
            costs[layout] = by_phase
    return costs


def physical_row_witnesses(panel, pairs):
    report = []
    for pair_index, pair in enumerate(pairs):
        informative = 0
        survivors = []
        for permutation in PERMUTATIONS:
            digits = tuple(digit for _, digit in path_digits(panel, pair, permutation))
            for phase in range(5):
                blocks = [Counter(digits[start:start + 5]) for start in range(phase, len(digits) - 4, 5)]
                if len(blocks) < 2:
                    continue
                informative += 1
                compatible = []
                for tag in UNORDERED_TAGS:
                    demand = Counter(tag)
                    if all(all(block[digit] >= count for digit, count in demand.items()) for block in blocks):
                        compatible.append(tag)
                if compatible:
                    survivors.append((permutation, phase, sum(1 << PAIR_IDS[tag] for tag in compatible)))
        report.append({"row_pair": pair_index, "trigrams": len(pair), "informative_settings": informative,
                       "successful_settings": len(survivors), "witnesses": survivors})
    return tuple(report)


def oracle(panels):
    pairs = tuple(physical_pairs(panel) for panel in panels)
    tables = tuple(physical_tables(panel, panel_pairs) for panel, panel_pairs in zip(panels, pairs))
    costs = {}
    for name, layouts, index in (("A_seam", ORIGINAL_LAYOUTS, 0), ("B_any_cut", ORIGINAL_LAYOUTS, 1),
                                 ("C_any_slots", EXTENDED_LAYOUTS, 1)):
        by_layout = []
        for layout in layouts:
            witnesses = tuple(min(phase[index] for phase in panel[layout]) for panel in tables)
            by_layout.append((sum(row[0] for row in witnesses), sum(row[1] for row in witnesses), layout, witnesses))
        costs[name] = min(by_layout)
    repertoires = []
    for layout in EXTENDED_LAYOUTS:
        tags = tuple(tuple(setting[2] for setting in panel[layout]) for panel in tables)
        repertoires.append((split_repertoire(tags), layout))
    lower_bounds = tuple(min(len(setting[2]) for layout in EXTENDED_LAYOUTS for setting in panel[layout])
                         for panel in tables)
    row_reports = tuple(physical_row_witnesses(panel, panel_pairs) for panel, panel_pairs in zip(panels, pairs))
    row_score = sum(row["successful_settings"] > 0 for rows in row_reports for row in rows)
    return costs, min(repertoires), lower_bounds, row_score, row_reports, tables


def qualify_extensions():
    sequence_checks = 0
    for length in range(1, 7):
        for tags in product((0, 1, 5, 6), repeat=length):
            first = fit_column(tuple(tag // 5 for tag in tags))
            second = fit_column(tuple(tag % 5 for tag in tags))
            assert tuple(a + b for a, b in zip(first, second)) == literal_cost_by_cut(tags)
            sequence_checks += 1

    rng = random.Random(280226016)
    repertoire_cases = 32
    for case in range(repertoire_cases):
        tags = [[frozenset(rng.sample(range(25), 3 + (case + phase) % 12)) for phase in range(5)]
                for _ in range(4)]
        missing = [tuple(TAG_MASK ^ sum(1 << tag for tag in values) for values in panel) for panel in tags]
        observed, mask, phases = common_repertoire(missing)
        brute = min(len(frozenset.union(*choice)) for choice in product(*tags))
        assert observed == split_repertoire(tags) == brute
        selected = frozenset.union(*(panel[phase] for panel, phase in zip(tags, phases)))
        assert observed == len(selected) and mask == TAG_MASK ^ sum(1 << tag for tag in selected)

    rotating, split = [], []
    for phase in range(5):
        geometry = panel_geometry((26,))
        tail_count = (78 - phase) % 5
        group_count = (78 - phase) // 5
        blocks = []
        for group in range(group_count):
            filler = (0, 2, 4)[group % 3]
            block = [filler] * 3 + ([1, 3] if group % 2 else [3, 1])
            shift = group % 5
            blocks.extend(block[shift:] + block[:shift])
        plant = plant_panel(geometry, False, (0,) * phase + tuple(blocks) + (4,) * tail_count)
        negative = plant_panel(geometry, False, (0,) * 39 + (4,) * 39)
        rotating.append(plant)
        split.append(negative)
        expected_mask = 1 << PAIR_IDS[(1, 3)]
        for panel in (plant, negative):
            result = row_local(panel, keep_details=True)
            assert tuple(result) == physical_row_witnesses(panel, physical_pairs(panel))
        assert any(p == (0, 1, 2) and q == phase and mask == expected_mask
                   for p, q, mask in row_local(plant, True)[0]["witnesses"])
        assert not row_local(negative, True)[0]["witnesses"]

    supplied_pages = []
    perturbation_checks = 0
    for phase in range(5):
        geometry = panel_geometry((26, 26))
        count, tail_count = divmod(156 - phase, 5)
        tags = (1,) * (count // 2) + (17,) * (count - count // 2)
        groups = [(*divmod(tag, 5), *(rng.randrange(5) for _ in range(3))) for tag in tags]
        pupils = (3,) * phase + tuple(chain.from_iterable(groups)) + (2,) * tail_count
        supplied_pages.append(plant_panel(geometry, False, pupils))
        changed = list(pupils)
        changed[phase + 10] = (changed[phase + 10] + 1) % 5
        mutated = plant_panel(geometry, False, tuple(changed))
        costs = physical_tables(mutated, physical_pairs(mutated))[((0, 1, 2), (0, 1))]
        assert costs[phase][1] == (1, -count, phase, count // 2)
        perturbation_checks += 1
    expected = measure(supplied_pages, keep_details=True)
    replay_cost, replay_repertoire, _, _, _, _ = oracle(supplied_pages)
    assert replay_cost == expected["edit_menus"] and replay_cost["C_any_slots"][0] == 0
    assert replay_repertoire == expected["repertoire"][:2] and replay_repertoire[0] <= 2
    return {"exhaustive_binary_tag_sequences": sequence_checks, "repertoire_enumerations": repertoire_cases,
            "rotating_tag_rows": len(rotating), "incompatible_rows": len(split),
            "supplied_page_panels": len(supplied_pages), "one_pupil_mutations": perturbation_checks}


def compare_observed(panels, observed):
    edit, repertoire, bounds, row_score, row_reports, tables = oracle(panels)
    assert json.dumps(edit) == json.dumps(observed["edit_menus"])
    assert json.dumps(repertoire) == json.dumps(observed["repertoire"][:2])
    assert list(bounds) == observed["single_panel_minimum"]
    assert row_score == observed["metrics"][2]
    assert json.dumps(row_reports) == json.dumps(observed["rows"])
    size, (permutation, slots), absent, phases = observed["repertoire"]
    layout = (tuple(permutation), tuple(slots))
    used = frozenset.union(*(table[layout][phase][2] for table, phase in zip(tables, phases)))
    assert len(used) == size and absent == TAG_MASK ^ sum(1 << tag for tag in used)
    return [edit["C_any_slots"][0], repertoire[0], row_score]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--qualification-only", action="store_true")
    parser.add_argument("--output", type=Path, default=RESULTS)
    args = parser.parse_args()
    qualification = qualify_extensions()
    print(json.dumps(qualification), flush=True)
    if args.qualification_only:
        write_receipt("extensions_qualification.json", qualification, args.output)
        return

    from run_extensions import shuffled_sheets

    start = perf_counter()
    source = json.loads((args.output / "extensions.json").read_text(encoding="utf-8"))
    panels, input_hashes = load_eyes()
    assert input_hashes == source["input_sha256"]
    observed = compare_observed(panels, source["observed"])
    ranks = [1, 1, 1]
    for index, (draw, attempts) in enumerate(shuffled_sheets(panels), 1):
        edit, repertoire, _, row_score, _, _ = oracle(draw)
        metrics = [edit["C_any_slots"][0], repertoire[0], row_score]
        expected = source["null_draws"][index - 1]
        assert metrics == expected["metrics"] and list(attempts) == expected["attempts"]
        assert [edit["A_seam"][0], edit["B_any_cut"][0]] == [expected["edit_a"], expected["edit_b"]]
        ranks[0] += metrics[0] <= observed[0]
        ranks[1] += metrics[1] <= observed[1]
        ranks[2] += metrics[2] >= observed[2]
        if index % 40 == 0:
            print(f"Replayed {index} null sheets in {perf_counter() - start:.1f}s", flush=True)
    denominator = len(source["null_draws"]) + 1
    assert [rank / denominator for rank in ranks] == source["tails"]
    receipt = {"qualification": qualification, "eye_metrics": observed, "draws_replayed": denominator - 1,
               "inclusive_rank_numerators": ranks, "inclusive_rank_denominator": denominator}
    write_receipt("extensions_replay.json", receipt, args.output)
    print(f"Independent replay completed in {perf_counter() - start:.3f}s.")


if __name__ == "__main__":
    main()
