"""Re-run the all-origins comparison under complete-trigram randomization."""

import csv
import itertools
import json
import random
import time
from collections import Counter
from pathlib import Path

import historical
import replay
import row_match as primary


MAX_PROPOSALS = 2048


def movable_slots(values, owners, depths, atlas):
    # Every regular row-1 cell comes from one of the first row pair's trigrams.
    first_pair_lengths = {p: max(raw for raw, _ in owners[p]) + 1 for p in primary.PANELS}
    groups = {}
    for p in primary.PANELS:
        end = first_pair_lengths[p]
        assert end < len(values[p])
        fixed = {0, end - 1}
        for pair, depth in depths.items():
            if p in pair:
                fixed.update(range(depth + 2))
        for _, left, start, stop, right, start2, stop2 in atlas:
            if p == left:
                fixed.update(range(start + 1, stop + 1))
            if p == right:
                fixed.update(range(start2 + 1, stop2 + 1))
        groups[p] = [[i for i in range(parity, end, 2) if i not in fixed] for parity in (0, 1)]
    return first_pair_lengths, groups


def accepted(candidate):
    return all(x != y for x, y in zip(candidate, candidate[1:]))


def draw_trigrams(values, end, groups, draw, panel):
    rng = random.Random(f"W330:triangles:{draw}:{panel}")
    for attempt in range(1, MAX_PROPOSALS + 1):
        candidate = list(values[:end])
        for group in groups:
            assigned = [values[i] for i in group]
            rng.shuffle(assigned)
            for i, glyph in zip(group, assigned):
                candidate[i] = glyph
        if accepted(candidate):
            return candidate, attempt
    raise TimeoutError(f"{panel} draw {draw} exceeded {MAX_PROPOSALS} adjacency proposals")


def replay_draw(digits, groups, draw, panel):
    rng = random.Random(f"W330:triangles:{draw}:{panel}")
    groups_by_type = [tuple(groups[side]) for side in ("up", "down")]
    for attempt in range(1, MAX_PROPOSALS + 1):
        proposal = digits.copy()
        for group in groups_by_type:
            for k in range(len(group) - 1, 0, -1):
                i, j = group[k], group[rng.randrange(k + 1)]
                proposal[i], proposal[j] = proposal[j], proposal[i]
        if not any(proposal[i] == proposal[i - 1] for i in range(1, len(proposal))):
            return proposal, attempt
    raise TimeoutError(f"Replay exhausted for {panel} draw {draw}")


def base_five(value):
    first, rest = divmod(value, 25)
    second, third = divmod(rest, 5)
    return f"{first}{second}{third}"


def csv_first_pair():
    by_name = dict(zip(primary.NAMES, primary.PANELS))
    first = {p: [] for p in primary.PANELS}
    orientation = {p: [] for p in primary.PANELS}
    with primary.CSV.open(newline="") as stream:
        for record in csv.DictReader(stream):
            if record["row_pair"] == "0":
                p = by_name[record["message"]]
                assert int(record["index"]) == len(first[p])
                first[p].append(record["digits_base5"])
                orientation[p].append(record["type"])
    return first, orientation


def control():
    toy = [10, 20, 30, 40, 20, 50]
    groups = [[2, 4], [1, 3]]
    legal = set()
    for left, right in itertools.product(itertools.permutations([2, 4]), itertools.permutations([1, 3])):
        candidate = [10, toy[right[0]], toy[left[0]], toy[right[1]], toy[left[1]], 50]
        if accepted(candidate):
            legal.add(tuple(candidate))
    brute = {p for p in itertools.permutations(toy) if p[0] == 10 and p[-1] == 50
             and sorted(p[::2]) == sorted(toy[::2]) and sorted(p[1::2]) == sorted(toy[1::2])
             and not any(p[i] == p[i - 1] for i in range(1, len(p)))}
    assert legal == brute and 0 < len(legal) < 4
    encoded = [base_five(v) for v in toy]
    seen = set()
    for draw in range(32):
        values, attempts = draw_trigrams(toy, 6, groups, draw, "toy")
        digits, replay_attempts = replay_draw(encoded, dict(up=groups[0], down=groups[1]), draw, "toy")
        assert list(map(base_five, values)) == digits and attempts == replay_attempts
        seen.add(tuple(values))
    assert seen == legal
    return dict(possible=4, legal=len(legal), checked_draws=32)


def main():
    start, wall, cpu = primary.now(), time.monotonic(), time.process_time()
    calibration = control()
    expect = json.loads((primary.RESULT / "primary.json").read_text())
    rows, canonical, owners, _ = replay.reconstruct()
    depths, masks, edges, _ = replay.replay_geometry(canonical, owners)
    atlas = primary.parse_atlas()
    lengths, groups = movable_slots(canonical, owners, depths, atlas)
    prepared = replay.diagonals(rows, masks, edges)

    layout = json.loads(primary.JSON.read_text())["messages"]
    grid, coordinate_owners = historical.csv_grid(layout)
    digits, orientations = csv_first_pair()
    replay_groups = {}
    for p in primary.PANELS:
        fork = {d + 1 for pair, d in depths.items() if p in pair}
        immutable = {0, len(digits[p]) - 1} | fork | set(range(max(fork)))
        immutable.update(raw for raw in range(len(digits[p])) for row in atlas
                         if ((p == row[1] and row[2] <= raw - 1 < row[3])
                             or (p == row[4] and row[5] <= raw - 1 < row[6])))
        replay_groups[p] = {tag: [i for i, kind in enumerate(orientations[p])
                                  if kind == tag and i not in immutable]
                            for tag in ("up", "down")}
        assert list(replay_groups[p].values()) == groups[p]
        assert digits[p] == list(map(base_five, canonical[p][:lengths[p]]))

    _, _, _, _, _, weights = primary.geometry(
        rows, {p: values[1:] for p, values in canonical.items()},
        {p: dict(enumerate(entries)) for p, entries in owners.items()}, atlas)
    sums = {pair: primary.cumulative_weights(table) for pair, table in weights.items()}
    draw_scores, proposal_counts, distinct = [], Counter(), set()
    for draw in range(primary.DRAWS):
        packet = {}
        for p in primary.PANELS:
            end = lengths[p]
            candidate, attempts = draw_trigrams(canonical[p], end, groups[p], draw, p)
            checked, replay_attempts = replay_draw(digits[p], replay_groups[p], draw, p)
            assert attempts == replay_attempts
            assert list(map(base_five, candidate)) == checked
            assert candidate[-1] == canonical[p][end - 1] != canonical[p][end]
            for slots in groups[p]:
                assert Counter(candidate[i] for i in slots) == Counter(canonical[p][i] for i in slots)
            first = "".join(base_five(candidate[raw])[slot] for raw, slot in owners[p])
            other = []
            for col in range(len(grid[p][1])):
                raw, slot = coordinate_owners[p][1, col]
                other.append(checked[raw][slot])
            assert first == "".join(other)
            assert Counter(first) == Counter(rows[p])
            assert all(first[col] == rows[p][col] for col in masks[p])
            packet[p] = first
            proposal_counts[attempts] += 1
        distinct.add(tuple(packet[p] for p in primary.PANELS))
        maximum, origin, _ = primary.score(packet, sums)
        verify_maximum, verify_origin, _ = replay.score(packet, prepared)
        assert [verify_maximum, *verify_origin] == [maximum, *origin]
        draw_scores.append([maximum, *origin])

    maximum, origin, _ = replay.score(rows, prepared)
    assert maximum == expect["maximum_residual"] and origin == expect["nominated"]["lengths"]
    tail = [1 + sum(row[0] >= maximum for row in draw_scores), primary.DRAWS + 1]
    result = dict(
        start_utc=start, end_utc=primary.now(), cpu_seconds=time.process_time() - cpu,
        wall_seconds=time.monotonic() - wall,
        control=calibration, verify_draws=primary.DRAWS, distinct_row_packets=len(distinct),
        prepared_groups=groups, proposals_by_panel_draw=proposal_counts,
        menu_per_draw=expect["menu_size"], max_residual=maximum, adjusted_tail=tail,
        maxima_histogram=Counter(row[0] for row in draw_scores),
        null_scores=draw_scores,
        inputs=[primary.file_info(path) for path in
                (primary.CSV, primary.JSON, primary.ATLAS, primary.RESULT / "primary.json")],
        scripts=[primary.file_info(path) for path in
                 (Path(__file__).resolve(), Path(replay.__file__), Path(primary.__file__),
                  Path(historical.__file__))])
    primary.save("triangle_null.json", result)
    print("Triangle null", result["maxima_histogram"], tail, "seconds", result["wall_seconds"])


if __name__ == "__main__":
    main()
