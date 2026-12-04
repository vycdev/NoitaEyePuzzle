"""Reconstruct the exact scoped corpus slices from physical pupil cells."""

import csv
import json
import re
from collections import Counter, defaultdict
from time import perf_counter, process_time

from replay import pairwise_periods
from screen import ATLAS, INPUT, MESSAGES, OUT, equal_positions, signature, write_report
from solver import check_limit

SIDE = {
    "up": ((0, 0), (0, 1), (1, 0)),
    "down": ((1, 2), (1, 1), (0, 2)),
}


def recover(message):
    groups = defaultdict(dict)
    original = {}
    for eye in message["glyphs"]:
        row, column = eye["row"], eye["col"]
        orientation = eye["orientation"]
        assert eye["x2"] == 2 * column + row % 2
        assert (row, column) not in original and orientation in range(5)
        original[row, column] = orientation
        groups[row // 2, column // 3][row % 2, column % 3] = orientation

    check = {
        (r, c): int(digit)
        for r, line in enumerate(message["rendered_stream"].split("5"))
        for c, digit in enumerate(line)
    }
    assert original == check
    cells = 0
    trigrams = []
    for (row, _), block in sorted(groups.items()):
        untouched = set(block)
        for direction, coordinates in SIDE.items():
            present = set(coordinates) & untouched
            if not present:
                continue
            assert len(present) == 3
            digits = "".join(str(block[cell]) for cell in coordinates)
            trigrams.append((len(trigrams), row, direction, digits, int(digits, 5)))
            untouched.difference_update(present)
            cells += 3
        assert not untouched
    assert cells == len(original)
    return trigrams, cells


def parse_atlas():
    rows = []
    passage_table = ATLAS.read_text(encoding="utf-8").split("## Passage table", 1)[1]
    passage_table = passage_table.split("## Context termination table", 1)[0]
    for line in passage_table.splitlines():
        if line.startswith("| P"):
            _, pid, arms, *_ = line.split("|")
            legs = [(body, int(a), int(b)) for body, a, b in
                    re.findall(r"([EW][1-5])\s+\[(\d+),(\d+)\)", arms)]
            assert len(legs) == 2
            rows.append((pid.strip(), legs))
    assert len(rows) == 18
    return rows


def main():
    before = perf_counter()
    deadline = process_time() + 90
    messages = json.loads(MESSAGES.read_text(encoding="utf-8"))["messages"]
    expected = defaultdict(list)
    with INPUT.open(encoding="utf-8", newline="") as handle:
        for record in csv.DictReader(handle):
            expected[record["message"]].append((int(record["index"]), int(record["row_pair"]),
                                                record["type"], record["digits_base5"], int(record["value"])))
    bodies = {}
    counts = Counter()
    for name in sorted(messages):
        trigrams, pupils = recover(messages[name])
        assert trigrams == expected[name]
        assert [row[-1] for row in trigrams] == messages[name]["values"]
        body = name[0].upper() + name[-1]
        bodies[body] = tuple(row[-1] for row in trigrams[1:])
        counts.update(trigrams=len(trigrams), pupils=pupils, bodies=1)

    catalogue = {}
    for pid, legs in parse_atlas():
        checked = []
        for body, a, b in legs:
            checked.append(bodies[body][a:b])
        assert len(checked[0]) == len(checked[1])
        assert equal_positions(checked[0]) == equal_positions(checked[1])
        catalogue.setdefault(signature(checked[0]), []).append(pid)
        counts["legs"] += 2
        check_limit(deadline)

    primary = json.loads((OUT / "screen.json").read_text(encoding="utf-8"))
    by_signature = {tuple(row["signature"]): row for row in primary["targets"]}
    assert set(catalogue) == set(by_signature)
    for word, passages in catalogue.items():
        target = by_signature[word]
        assert [*dict.fromkeys(leg["passage"] for leg in target["legs"])] == passages
        assert pairwise_periods(word) == tuple(target["periods"])
        counts["full_signatures"] += 1

    joint = json.loads((OUT / "shared_eligible.json").read_text(encoding="utf-8"))
    for entry in joint["layouts"]:
        for instance in entry["instances"]:
            a, b = entry["windows"][0][:2]
            origin = instance["origin"]
            assert instance["intervals"][0] == [origin + a, origin + b]
            text = entry["attempts"][-1]["word"]
            for (a, b, periods), original in zip(entry["windows"], instance["intervals"]):
                assert original == [origin + a, origin + b]
                assert pairwise_periods(bodies[instance["body"]][origin + a:origin + b]) == tuple(periods)
                assert pairwise_periods(text[a:b]) == tuple(periods)
                counts["joint_instance_slices"] += 1
    write_report("physical_audit.json", {"counts": counts, "wall_seconds": perf_counter() - before})
    print(counts)


if __name__ == "__main__":
    main()
