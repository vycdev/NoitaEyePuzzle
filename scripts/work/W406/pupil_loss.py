"""Compare compacted and fixed-coordinate losses around the quoted E1 gap."""

import json
from collections import Counter
from itertools import combinations, combinations_with_replacement, product
from math import prod
from time import perf_counter

from audit import triangles
from replay import BASE5, RECEIPTS, deletion_paths, pack_rows, quote_bytes, source_data


def physical_triangles(rows):
    return triangles([list(map(int, row)) for row in rows])


def mask(row, top, bottom):
    return {(r, c) for r, start in ((row, top), (row + 1, bottom))
            for c in range(start, start + 3)}


def compact(row, start):
    return row[:start] + row[start + 3:]


def retained_values(tiles, removed):
    surviving = []
    for triangle, values in tiles:
        covered = triangle & removed
        if not covered:
            surviving.append(values)
        elif covered != triangle:
            return None
    return surviving


def replay_patches(rows, original):
    """Derive each coordinate's triangle from its row parity and column residue."""
    starts = []
    owners = {}
    offset = 0
    for r in range(0, len(rows), 2):
        starts.append(offset)
        for i in (r, r + 1):
            down_residues = (2,) if i % 2 == 0 else (1, 2)
            for c in range(len(rows[i])):
                owners[i, c] = offset + 2 * (c // 3) + (c % 3 in down_residues)
        offset += len(pack_rows(rows[r:r + 2]))
    assert offset == len(original)
    assert Counter(owners.values()) == {i: 3 for i in range(len(original))}

    def replay(r, top, bottom, removed):
        pair = [compact(rows[r], top), compact(rows[r + 1], bottom)]
        position = starts[r // 2]
        end = starts[r // 2 + 1] if r + 2 < len(rows) else len(original)
        compacted = original[:position] + pack_rows(pair) + original[end:]
        blocked = {owners[coordinate] for coordinate in removed}
        fixed = [v for i, v in enumerate(original) if i not in blocked] if len(blocked) == 2 else None
        return compacted, fixed

    return replay


def patch_results(rows, original):
    layout = physical_triangles(rows)
    tiles = [(set(map(tuple, t["coordinates"])), t["value"]) for t in layout]
    assert [v for _, v in tiles] == original
    replay = replay_patches(rows, original)
    for r in range(0, len(rows), 2):
        for top, bottom in product(range(len(rows[r]) - 2), range(len(rows[r + 1]) - 2)):
            removed = mask(r, top, bottom)
            compacted_rows = rows.copy()
            compacted_rows[r] = compact(rows[r], top)
            compacted_rows[r + 1] = compact(rows[r + 1], bottom)
            compacted = [t["value"] for t in physical_triangles(compacted_rows)]
            fixed = retained_values(tiles, removed)
            assert (compacted, fixed) == replay(r, top, bottom, removed)
            assert len(compacted) == len(original) - 2
            yield r, top, bottom, removed, compacted, fixed


def encode(values):
    return bytes(v + 32 for v in values)


def evaluate(rows, original, quote):
    counts = {
        scope: {"patches": 0, "fixed_coordinate_eligible": 0, "compacted_matches": 0,
                "fixed_coordinate_matches": 0}
        for scope in ("all", "contiguous_x2")
    }
    matches = []
    for r, top, bottom, removed, compacted, fixed in patch_results(rows, original):
        x2 = sorted(2 * col + row % 2 for row, col in removed)
        contiguous = x2[-1] - x2[0] == 5
        compacted_exact = encode(compacted) == quote
        fixed_exact = fixed is not None and encode(fixed) == quote
        scopes = ("all", "contiguous_x2") if contiguous else ("all",)
        for scope in scopes:
            record = counts[scope]
            record["patches"] += 1
            record["fixed_coordinate_eligible"] += fixed is not None
            record["compacted_matches"] += compacted_exact
            record["fixed_coordinate_matches"] += fixed_exact
        if compacted_exact or fixed_exact:
            matches.append({
                "row_pair": r // 2,
                "start_columns_upper_lower": [top, bottom],
                "deleted_coordinates": sorted(removed),
                "x2": x2,
                "compacted_exact": compacted_exact,
                "fixed_coordinate_exact": fixed_exact,
            })
    return {"counts": counts, "matches": matches}


def verify_controls():
    rows = ["012340", "432104"]
    original = pack_rows(rows)
    control = {}
    for _, top, bottom, _, compacted, fixed in patch_results(rows, original):
        if top == bottom and top in (0, 1):
            control[top] = {"compacted": compacted, "fixed_coordinates": fixed}
    assert control[0]["compacted"] == control[0]["fixed_coordinates"] == original[2:]
    assert control[1]["fixed_coordinates"] is None and len(control[1]["compacted"]) == 2
    for column, observed in control.items():
        assert unpack_pair(observed["compacted"]) == [compact(r, column) for r in rows]
    return control


def unpack_pair(values):
    rows = [[], []]
    for i, value in enumerate(values):
        a, b, c = BASE5[value]
        if i % 2:
            rows[0].append(c)
            rows[1].extend((b, a))
        else:
            rows[0].extend((a, b))
            rows[1].append(c)
    return ["".join(row) for row in rows]


def remove_offsets(row, offsets):
    return "".join(pupil for i, pupil in enumerate(row) if i not in offsets)


def row_witnesses(row, target):
    difference = len(row) - len(target)
    if difference < 0:
        return []
    witnesses = [
        offsets for offsets in combinations(range(len(row)), difference)
        if remove_offsets(row, offsets) == target
    ]
    assert witnesses == deletion_paths(row, target)
    return witnesses


def arbitrary_loss(rows, original, quote):
    pair_values = [pack_rows(rows[r:r + 2]) for r in range(0, len(rows), 2)]
    assert [v for pair in pair_values for v in pair] == original
    assert [r for pair in pair_values for r in unpack_pair(pair)] == rows
    target_values = [b - 32 for b in quote]
    records = []
    witnesses_by_allocation = []
    for lost_at in combinations_with_replacement(range(len(pair_values)), 2):
        cursor = 0
        compacted_rows = []
        for pair, values in enumerate(pair_values):
            end = cursor + len(values) - lost_at.count(pair)
            segment = target_values[cursor:end]
            restored_rows = unpack_pair(segment)
            assert pack_rows(restored_rows) == segment
            compacted_rows.extend(restored_rows)
            cursor = end
        assert cursor == len(target_values)
        by_row = [row_witnesses(r, t) for r, t in zip(rows, compacted_rows)]
        counts = [len(paths) for paths in by_row]
        witness_count = prod(counts)
        records.append({"lost_pair_indices": lost_at, "witness_counts_by_row": counts,
                        "complete_witnesses": witness_count})
        if witness_count:
            witnesses_by_allocation.append(by_row)

    total = sum(row["complete_witnesses"] for row in records)
    assert total > 0
    original_digits = "".join(rows)
    quote_digits = "".join(BASE5[v] for v in target_values)
    deleted_counts = [original_digits.count(d) - quote_digits.count(d) for d in "01234"]
    possible = set()
    required_per_allocation = []
    checked = 0
    for allocation in witnesses_by_allocation:
        required = set()
        for row, paths in enumerate(allocation):
            offset_sets = [set(path) for path in paths]
            possible.update((row, i) for i in set.union(*offset_sets))
            required.update((row, i) for i in set.intersection(*offset_sets))
        required_per_allocation.append(required)
        complete_witnesses = product(*allocation) if total <= 4096 else [next(product(*allocation))]
        for offsets in complete_witnesses:
            compacted_rows = [remove_offsets(r, p) for r, p in zip(rows, offsets)]
            digits = "".join(rows[r][c] for r, chosen in enumerate(offsets) for c in chosen)
            assert [digits.count(d) for d in "01234"] == deleted_counts
            assert pack_rows(compacted_rows) == target_values
            assert [t["value"] for t in physical_triangles(compacted_rows)] == target_values
            checked += 1
    return {
        "allocations": records,
        "complete_witnesses": total,
        "repacked_witnesses": checked,
        "required_coordinates": sorted(set.intersection(*required_per_allocation)),
        "possible_coordinates": sorted(possible),
        "removed_direction_vector": deleted_counts,
    }


def main():
    started = perf_counter()
    controls = verify_controls()
    physical, wire = source_data()
    rows, original, quote = physical["east1"], wire["east1"], quote_bytes()
    assert len(original) == len(quote) + 2
    result = {
        "carrier": "east1/raw", "controls": controls,
        **evaluate(rows, original, quote),
        "arbitrary_six_pupil_compaction": arbitrary_loss(rows, original, quote),
        "elapsed_seconds": perf_counter() - started,
    }
    (RECEIPTS / "pupil_loss.json").write_text(json.dumps(result, indent=2) + "\n", encoding="ascii")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
