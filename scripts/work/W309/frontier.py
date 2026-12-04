"""Closing bound with freely placed disjoint blocks and common tail depths."""

import itertools
from collections import Counter, defaultdict

from replay import ORDER, TEST, catalogue, covered_at, reconstruct, utc
from screen import read_cores, read_csv, masks_for, write_json


def enumerate_from_coordinates(flat, native, ranges, with_atlas):
    row_counts = Counter()
    witnesses = []
    tail_bank = defaultdict(lambda: defaultdict(list))
    for panel in ORDER:
        for row, chunk in itertools.groupby(native[panel], key=lambda record: record[1]):
            positions = [pos for pos, _, _ in chunk]
            starting_cells = [
                i for i in positions[:-1]
                if not covered_at(i, ranges[panel], True, with_atlas)
                and not covered_at(i + 1, ranges[panel], True, with_atlas)
            ]
            placements = [(a, b) for a, b in itertools.combinations(starting_cells, 2) if b - a >= 2]
            early_late = bool(starting_cells and starting_cells[-1] - starting_cells[0] >= 2)
            assert bool(placements) == early_late
            row_counts[panel] += early_late
            if early_late:
                witnesses.append((panel, row, starting_cells[0], starting_cells[-1]))
            for start in starting_cells:
                from_tail = positions[-1] - start - 1
                group = flat[panel][start:start + 2]
                tail_bank[from_tail][group].append((panel, row, start))
    return row_counts, witnesses, tail_bank


def independent_from_rows(panels, masks):
    support = Counter()
    grouped = Counter()
    for panel in ORDER:
        for row in panels[panel]:
            starts = []
            for back in range(len(row.cells) - 1):
                start = len(row.cells) - 2 - back
                if row.start + start not in masks[panel] and row.start + start + 1 not in masks[panel]:
                    grouped[back, row.cells[start:start + 2]] += 1
                    starts.append(start)
            support[panel] += bool(starts and max(starts) - min(starts) >= 2)
    return support, grouped


def main():
    start = utc()
    flat, native, _ = reconstruct()
    ranges = catalogue()
    panels, cores = read_csv(), read_cores()
    arms = {}
    for mask, with_atlas in (("both", True), ("opening", False)):
        rows, sites, bank = enumerate_from_coordinates(flat, native, ranges, with_atlas)
        check_rows, check_groups = independent_from_rows(panels, masks_for(cores, atlas=with_atlas))
        counts = {(back, group): len(records) for back, groups in bank.items() for group, records in groups.items()}
        assert rows == check_rows and counts == check_groups
        repeated = []
        for back, grouped in sorted(bank.items()):
            for group, positions in sorted(grouped.items()):
                if len(positions) >= 3:
                    repeated.append((back, group, positions))
        arms[mask] = {
            "rows_by_panel": dict(rows), "fixed_holdout_row_ceiling": sum(rows[p] for p in TEST),
            "placement_witnesses": sites,
            "depths": [
                {"depth": back, "tail_occurrences": sum(map(len, groups.values())),
                 "max_row_multiplicity": max(map(len, groups.values()))}
                for back, groups in sorted(bank.items())
            ],
            "max_row_multiplicity": max(counts.values()), "triple_tail_candidates": repeated,
        }
    write_json("frontier.json", {"start_utc": start, "end_utc": utc(), "arms": arms})
    print({mask: (arm["fixed_holdout_row_ceiling"], arm["max_row_multiplicity"], len(arm["triple_tail_candidates"]))
           for mask, arm in arms.items()})


if __name__ == "__main__":
    main()
