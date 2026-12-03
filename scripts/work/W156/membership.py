"""Exhaust keyword membership sets matched in size and maximum rank."""

import json
import time
from collections import Counter
from itertools import combinations, product

import trial
import replay
from keyword_order import CLOCKS, directions_from_pairs, score


def memberships(word):
    used = tuple(sorted({trial.ALPHABET.index(letter) for letter in word}))
    maximum = used[-1]
    return used, [members + (maximum,) for members in combinations(range(maximum), len(used) - 1)]


def inverse_strip(prefix):
    strip = list(prefix) + [rank for rank in range(83) if rank not in prefix]
    inverse = [0] * 83
    for index, rank in enumerate(strip):
        inverse[rank] = index
    return inverse


def physical_columns(physical, chart, masks):
    pair_specs = set()
    for _, left, a, right, b, width, _ in masks:
        for i in replay.independently_eligible(
            (left, a), (right, b), width, (len(physical[left][2]) - 1, len(physical[right][2]) - 1)
        ):
            pair_specs.add(tuple(sorted(((left, a + i), (right, b + i)))))
    columns = {(a, b): [] for a, b in product(range(2), repeat=2)}
    for pair in sorted(pair_specs):
        sides = []
        for name, position in pair:
            clock, lane = divmod(position, 2)
            slots = physical[name][1]
            raw = (slots[2 * clock + 1]["value"], slots[2 * clock + 2]["value"])
            c, d = (chart.index(value) for value in raw)
            unmixed = ((2 * c - d) % 83, (d - c) % 83)
            sides.append((lane, clock, slots[0]["value"], unmixed[lane]))
        first, second = sides
        columns[first[0], second[0]].append((first[1:], second[1:]))
    return columns


def grid(inverses, columns, slope, frame_phase):
    a, b = inverses
    slopes = (1, slope)

    def offset(inverse, data, lane):
        clock, frame, symbol = data
        return (inverse[symbol] - slopes[lane] * clock - frame_phase * frame) % 83

    same = [
        [sum(offset(variant, first, lane) == offset(variant, second, lane)
             for first, second in columns[lane, lane]) for variant in inverses[lane]]
        for lane in range(2)
    ]
    masks = ([0] * len(a), [0] * len(b))
    bit = 0
    for lane in range(2):
        for event in columns[lane, 1 - lane]:
            comparable = event if lane == 0 else event[::-1]
            values = [[offset(variant, feature, index) for variant in inverses[index]]
                      for index, feature in enumerate(comparable)]
            shared = sorted(set(values[0]) & set(values[1]))
            positions = {value: 1 << (bit + i) for i, value in enumerate(shared)}
            bit += len(positions)
            for index in range(2):
                for variant, value in enumerate(values[index]):
                    masks[index][variant] |= positions.get(value, 0)

    # Distinct bits represent distinct (coordinate, required rank) events.
    # The intersection counts exactly the cross-lane exact matches.
    return [[sa + sb + bin(ma & mb).count("1") for sb, mb in zip(same[1], masks[1])]
            for sa, ma in zip(same[0], masks[0])]


def main():
    started = trial.utc()
    timer = time.perf_counter()
    primary = json.loads((trial.RESULTS / "trial.json").read_text(encoding="utf-8"))
    order = json.loads((trial.RESULTS / "keyword_order.json").read_text(encoding="utf-8"))
    csv_bytes, json_bytes = trial.CSV.read_bytes(), trial.JSON.read_bytes()
    for path, data in ((trial.CSV, csv_bytes), (trial.JSON, json_bytes)):
        assert trial.digest(data) == primary["inputs_sha256"][str(path.relative_to(trial.ROOT))]
    sequences = trial.read_eye(csv_bytes)
    physical = replay.read_physical(csv_bytes, json_bytes)
    masks, chart = primary["copy_windows"], primary["chart"]
    direct = directions_from_pairs(sequences, masks, chart)
    columns = physical_columns(physical, chart, masks)
    assert sum(map(len, columns.values())) == len(direct)
    literal_identity = ([list(range(83))],) * 2
    groups = []
    for words in trial.WORDS:
        membership_axes = [memberships(word) for word in words]
        actual_index = tuple(menu.index(key) for key, menu in membership_axes)
        shape = tuple(len(menu) for _, menu in membership_axes)
        inverses = tuple([inverse_strip(prefix) for prefix in menu] for _, menu in membership_axes)
        actual_order = [tuple(dict.fromkeys(trial.ALPHABET.index(x) for x in word)) for word in words]
        ordered_literal = tuple([inverse_strip(key)] for key in actual_order)
        maximum_by_pair = [[0] * shape[1] for _ in range(shape[0])]
        checked = 0
        actual_counts = []
        for slope, by_frame in CLOCKS:
            counts = grid(inverses, columns, slope, by_frame)
            maximum_by_pair = [[max(a, b) for a, b in zip(previous, current)]
                               for previous, current in zip(maximum_by_pair, counts)]
            actual_counts.append(counts[actual_index[0]][actual_index[1]])
            samples = [
                (0, 1, size - 2, size - 1, actual)
                for size, actual in zip(shape, actual_index)
            ]
            for i, j in product(*samples):
                assert counts[i][j] == len(score(
                    (inverses[0][i], inverses[1][j]), slope, by_frame, direct
                ))
                checked += 1
            clock = f"{slope:+d} {'frame' if by_frame else 'zero'}"
            assert grid(literal_identity, columns, slope, by_frame)[0][0] == order["ascending_counts"][clock]
            label = trial.Setting(words, slope, by_frame).label
            known = next(row["matches"] for row in primary["eye"] if row["setting"] == label)
            assert grid(ordered_literal, columns, slope, by_frame)[0][0] == known
        counts = Counter(value for row in maximum_by_pair for value in row)
        total = sum(counts.values())
        groups.append({
            "words": words, "actual_memberships": [key for key, _ in membership_axes],
            "membership_counts": shape, "ordered_pairs": total,
            "actual_ascending_counts": actual_counts,
            "actual_ascending_tail": [sum(n for v, n in counts.items() if v >= max(actual_counts)), total],
            "count_below_original_eye_maximum": sum(n for v, n in counts.items() if v < primary["eye_maximum"]),
            "maxima_histogram": dict(sorted(counts.items())), "direct_replays": checked,
        })
    a, b = groups
    total = a["ordered_pairs"] * b["ordered_pairs"]
    below = a["count_below_original_eye_maximum"] * b["count_below_original_eye_maximum"]
    receipt = {
        "started_utc": started, "complete_utc": trial.utc(),
        "runtime_seconds": time.perf_counter() - timer,
        "command": "python3 -B scripts/work/W156/membership.py",
        "groups": groups, "eye": primary["eye_maximum"],
        "joint_tail_inclusive": [total - below, total],
    }
    trial.save_json(trial.RESULTS / "membership.json", receipt)
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
