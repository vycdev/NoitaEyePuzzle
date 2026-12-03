"""Independent W086 replay, using physical cells and explicit outcome enumeration."""

import csv
import json
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from math import prod
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
OUTPUT = ROOT / "results/work/W086"
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import load


def physical_panels():
    messages = load()
    panels = {}
    csv_replay = []
    for name in ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"):
        message = messages[name]
        tiles = defaultdict(list)
        rows = message["rows"]
        assert len(rows) % 2 == 0
        for row, values in enumerate(rows):
            for column, pupil in enumerate(values):
                assert 0 <= pupil <= 4
                parity = row % 2
                slot = column % 3
                down = slot >= (1 if parity else 2)
                tiles[row // 2, column // 3, down].append((row, column, pupil))
        cells = []
        for index, ((pair, col_group, down), group) in enumerate(sorted(tiles.items())):
            r, c = 2 * pair, 3 * col_group
            points = sorted(group, reverse=down)
            coordinates = [[row, col] for row, col, _ in points]
            expected = [[r + 1, c + 2], [r + 1, c + 1], [r, c + 2]] if down else [[r, c], [r, c + 1], [r + 1, c]]
            assert coordinates == expected
            a, b, d = (pupil for _, _, pupil in points)
            value = (5 * a + b) * 5 + d
            digits = f"{a}{b}{d}"
            orientation = "down" if down else "up"
            declared = message["trigrams"][index]
            assert declared["coordinates"] == coordinates and declared["digits"] == [a, b, d]
            assert declared["row_pair"] == pair and declared["value"] == message["values"][index] == value
            assert declared["type"] == orientation and declared["index"] == index
            csv_replay.append([name, str(index), str(pair), orientation, digits, str(value)])
            cells.append((pair, orientation, digits, value))
        assert len(cells) == len(message["trigrams"]) == len(message["values"])
        assert 3 * len(cells) == sum(map(len, rows))
        panels[name] = cells
    with (ROOT / "data/derived/trigrams.csv").open(newline="", encoding="utf-8") as handle:
        header, *all_records = csv.reader(handle)
    assert header == ["message", "index", "row_pair", "type", "digits_base5", "value"]
    assert all_records == csv_replay
    return panels


def binary_replay(hit_sizes, observed, receipt):
    chances = [Fraction(hits, size) for hits, size in hit_sizes]
    weights = [0] * (len(chances) + 1)
    for mask in product((False, True), repeat=len(chances)):
        weights[sum(mask)] += prod(p if hit else (1 - p) for p, hit in zip(chances, mask))
    denominator = prod(size for _, size in hit_sizes)
    assert receipt["null_coefficients"] == [weight * denominator for weight in weights]
    tail = receipt["exact_upper_tail"]
    assert observed == receipt["observed_hits"]
    assert Fraction(tail["numerator"], tail["denominator"]) == sum(weights[observed:])
    assert denominator == tail["denominator"]


def uniform(cell):
    return cell[3] % 31 == 0


def primary_replay(panels, receipt, cutoff, match_row_end=False):
    pools = []
    observed = 0
    for (name, cells), row in zip(panels.items(), receipt["panels"]):
        assert name == row["panel"] and cells[-1][1] == row["terminal_orientation"]
        assert cells[-1][2:] == (row["terminal_digits"], row["terminal_value"])
        row_last = {cell[0]: index for index, cell in enumerate(cells)}
        eligible = {index for index in range(cutoff, len(cells)) if cells[index][1] == cells[-1][1]}
        if match_row_end:
            eligible.intersection_update(row_last.values())
        marker_indices = {index for index in eligible if uniform(cells[index])}
        assert row["members"] == [[index, cells[index][2]] for index in sorted(marker_indices)]
        assert row["pool_size"] == len(eligible) and row["member_count"] == len(marker_indices)
        observed += len(cells) - 1 in marker_indices
        pools.append((len(marker_indices), len(eligible)))
    binary_replay(pools, observed, receipt)
    assert receipt["passes"] == (observed >= 4 and receipt["exact_upper_tail"]["p"] <= .05)


def independent_category_totals(panels, family):
    outputs = []
    for cells in panels.values():
        if family == "pair":
            classes = {3: 0, 5: 1, 6: 2}

            def pick(glyph):
                observed = Counter(glyph[2])
                mask = sum(1 << position for position, pupil in enumerate(glyph[2]) if observed[pupil] == 2)
                return classes.get(mask, 3)

            pool = [pick(cell) for cell in cells[25:] if cell[1] == cells[-1][1]]
        else:
            coded = "".join("U" if cell[1] == "up" else "D" for cell in cells)
            terminals = [end for end in range(32, len(cells)) if coded[end - 7:end + 1] == coded[-8:]]
            members = {index for index, cell in enumerate(cells) if uniform(cell)}
            groups = ((1, 0), (3, 2), (7, 4))
            pool = [next((cat for cat, (hi, lo) in enumerate(groups)
                          if members.intersection(range(end - hi, end - lo + 1))), 3) for end in terminals]
        outputs.append(([pool.count(i) for i in range(4)], pool[-1]))
    return outputs


def joint_replay(receipt, family):
    pools = [row["pool_category_counts"] for row in receipt["panels"]]
    observed_categories = [row["terminal_category"] for row in receipt["panels"]]
    ranks = ((0,), (1,), (2,)) if family == "pair" else ((0,), (0, 1), (0, 1, 2))

    def scores(selection):
        counts = Counter(selection)
        return tuple(sum(counts[cat] for cat in relevant) for relevant in ranks)

    tally = Counter()
    for selection in product(range(4), repeat=len(pools)):
        ways = prod(pool[cat] for pool, cat in zip(pools, selection))
        if ways:
            tally[scores(selection)] += ways
    assert dict(tally) == {tuple(score): weight for score, weight in receipt["joint_null"]}
    denominator = sum(tally.values())
    assert denominator == prod(map(sum, pools))
    tails = [[sum(weight for counts, weight in tally.items() if counts[axis] >= hits)
              for hits in range(len(pools) + 1)] for axis in range(3)]
    for axis, (hits, row) in enumerate(zip(scores(observed_categories), receipt["settings"])):
        cutoff = tails[axis][hits]
        assert row["observed_hits"] == hits
        assert row["marginal_tail"]["numerator"] == cutoff
        assert row["marginal_tail"]["denominator"] == denominator
        adjusted = sum(weight for counts, weight in tally.items()
                       if min((tails[i][count] for i, count in enumerate(counts) if count >= 4),
                              default=denominator + 1) <= cutoff)
        if hits >= 4:
            assert row["joint_tail_with_hit_bar"]["numerator"] == adjusted
            assert row["joint_tail_with_hit_bar"]["denominator"] == denominator
        else:
            assert row["joint_tail_with_hit_bar"] is None
        assert row["passes"] == (hits >= 4 and 40 * adjusted <= denominator)


def row_replay(panels, receipt):
    counts = []
    observed = 0
    for (name, cells), row in zip(panels.items(), receipt["panels"]):
        assert name == row["panel"]
        first = {}
        for index in reversed(range(len(cells))):
            first[cells[index][0]] = index
        final_start = first[cells[-1][0]]
        final_width = len(cells) - final_start
        assert final_start == row["final_pair_start"] and final_width == row["final_pair_width"]
        reference = [cell[1] for cell in cells[final_start:]]
        pool = {}
        for pair, start in sorted(first.items()):
            indices = list(range(start, start + final_width))
            if start >= 25 and all(index < len(cells) and cells[index][0] == pair for index in indices):
                if [cells[index][1] for index in indices] == reference:
                    pool[start] = [[index, cells[index][2]] for index in indices if uniform(cells[index])]
        assert pool == {entry["start"]: entry["members"] for entry in row["pool"]}
        assert pool.keys() == {first[entry["row_pair"]] for entry in row["pool"]}
        counts.append((sum(map(bool, pool.values())), len(pool)))
        observed += bool(pool[final_start])
    binary_replay(counts, observed, receipt)


def trailer_bound_replay(panels, receipt):
    counts = Counter()
    nearest = []
    for name, cells in panels.items():
        indices = [index for index in range(25, len(cells)) if uniform(cells[index])]
        counts.update(len(cells) - 1 - index for index in indices)
        expected = receipt["nearest"][name]
        if indices:
            index = indices[-1]
            offset = len(cells) - 1 - index
            nearest.append(offset)
            assert expected == {"offset": offset, "index": index, "digits": cells[index][2]}
        else:
            assert expected is None
    assert len(receipt["shared_counts"]) == receipt["shared_offset_menu_size"] == max(map(len, panels.values())) - 25
    assert receipt["shared_counts"] == [counts[index] for index in range(receipt["shared_offset_menu_size"])]
    maximum = max(receipt["shared_counts"])
    assert receipt["shared_maximum_hits"] == maximum
    assert receipt["shared_offsets_at_maximum"] == [i for i, count in enumerate(receipt["shared_counts"]) if count == maximum]
    assert receipt["independent_first_four"] == (sorted(nearest)[3] if len(nearest) >= 4 else None)
    assert receipt["independent_all_nine"] == (max(nearest) if len(nearest) == 9 else None)


def main():
    start = perf_counter()
    terminal, followups, geometry = (json.loads((OUTPUT / file).read_text(encoding="utf-8"))
                                     for file in ("terminal.json", "followups.json", "geometry.json"))
    panels = physical_panels()
    uniform_members = Counter(cell[3] for cells in panels.values() for cell in cells if uniform(cell))
    assert terminal["class_full_histogram"] == {str(key): value for key, value in uniform_members.items()}
    primary_replay(panels, terminal["primary"], 25)
    primary_replay(panels, terminal["diagnostic_index_24_included"], 24)
    primary_replay(panels, terminal["diagnostic_row_pair_edges"], 25, match_row_end=True)
    row_replay(panels, geometry["closing_row"])
    trailer_bound_replay(panels, geometry["tail_feasibility"])
    for family in ("trailer", "pair"):
        receipt = followups[family]
        panels_from_receipt = [(row["pool_category_counts"], row["terminal_category"]) for row in receipt["panels"]]
        assert independent_category_totals(panels, family) == panels_from_receipt
        joint_replay(receipt, family)
    for receipt in followups["trailer_controls"].values():
        joint_replay(receipt, "trailer")
    for control in followups["pair_controls"].values():
        for kind in ("terminal", "middle"):
            joint_replay(control[kind], "pair")
    binaries = list(terminal["controls"].values()) + list(geometry["row_controls"].values())
    for i, receipt in enumerate(binaries):
        fields = ("member_count", "pool_size") if i < 3 else ("marker_count", "pool_size")
        binary_replay([(row[fields[0]], row[fields[1]]) for row in receipt["panels"]],
                      receipt["observed_hits"], receipt)
    result = {"physical_triangles_and_csv_cells": sum(map(len, panels.values())),
              "physical_pupils": 3 * sum(map(len, panels.values())),
              "binary_distributions_checked": 9, "binary_masks_per_distribution": 2 ** 9,
              "joint_distributions_checked": 10, "joint_selections_per_distribution": 4 ** 9,
              "trailer_offsets_checked": geometry["tail_feasibility"]["shared_offset_menu_size"],
              "elapsed_seconds": perf_counter() - start}
    (OUTPUT / "replay.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
