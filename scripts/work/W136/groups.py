"""Exact and bounded origin-sharing menus for the linked clock."""

import argparse
from collections import Counter
from itertools import permutations, product
import json
from pathlib import Path
import random
import time

from controls import ALPHABET, PERIOD
from literal import Literal, describe, physical_bodies, supports
from roles import Packed
from run import CPU_LIMIT, NOTE, OUT, compare_witness, digest, earlier_cpu, read, utc
from search import Capped


LAB_ORIGINS = (51, 51, 31, 47, 0, 0, 2, 47, 24)


def partitions(size, count):
    """Order groups by their first natural-order member, with E1 in group zero."""
    for suffix in product(range(count), repeat=size - 1):
        labels = (0, *suffix)
        if tuple(dict.fromkeys(labels)) != tuple(range(count)):
            continue
        yield tuple(sum(1 << i for i, label in enumerate(labels) if label == group)
                    for group in range(count))


def origins_for(groups, offsets, body_count):
    result = [-1] * body_count
    for group, origin in zip(groups, offsets):
        for i in range(body_count):
            if group & (1 << i):
                result[i] = origin
    assert -1 not in result
    return tuple(result)


class GroupMenu:
    def __init__(self, packet, period, alphabet, use_literal):
        self.period = period
        self.packet = packet
        self.use_literal = use_literal
        self.engine = (Literal if use_literal else Packed)(packet, period, alphabet)
        self.n = len(packet)
        self.full = (1 << self.n) - 1
        self.base = [None] * (self.full + 1)
        self.grades = [None] * (self.full + 1)
        self.rotations = {}
        self.base[0] = tuple(frozenset() for _ in range(period)) if use_literal else 0
        for group in range(1, self.full + 1):
            if use_literal:
                bodies = tuple(body for i, body in enumerate(packet) if group & (1 << i))
                placement = supports(bodies, period, (0,) * len(bodies))
            else:
                member = group & -group
                body = member.bit_length() - 1
                placement = self.base[group ^ member] | self.engine.tables[body][0]
            self.base[group] = placement
            self.grades[group] = self.engine.check(placement)

    def rotated(self, group, offset):
        key = group, offset
        if key not in self.rotations:
            word = self.base[group]
            if self.use_literal:
                self.rotations[key] = word[-offset:] + word[:-offset]
            else:
                self.rotations[key] = self.engine.lanes.rotate(word, offset)
        return self.rotations[key]

    def search(self, groups, deadline, first_only):
        visited = Counter()
        witnesses = []
        ways = len(groups[0])
        available = self.period - 1
        for split in groups:
            visited["partitions_considered"] += 1
            if time.process_time() >= deadline:
                return "capped", visited, witnesses
            if any(self.grades[group] != "passes" for group in split):
                visited["bad_partition"] += 1
                continue
            anchor = self.base[split[0]]
            if ways == 2:
                for shift in range(1, self.period):
                    word = self.engine.merge(anchor, self.rotated(split[1], shift))
                    grade = self.engine.check(word)
                    visited[grade] += 1
                    if grade == "passes":
                        witnesses.append(origins_for(split, (0, shift), self.n))
                        if first_only:
                            return "witness", visited, witnesses
                continue
            for first in range(1, self.period):
                if time.process_time() >= deadline:
                    return "capped", visited, witnesses
                partial = self.engine.merge(anchor, self.rotated(split[1], first))
                if self.engine.check(partial) != "passes":
                    visited["bad_prefix"] += available - 1
                    continue
                for second in range(1, self.period):
                    if first == second:
                        continue
                    word = self.engine.merge(partial, self.rotated(split[2], second))
                    grade = self.engine.check(word)
                    visited[grade] += 1
                    if grade == "passes":
                        witnesses.append(origins_for(split, (0, first, second), self.n))
                        if first_only:
                            return "witness", visited, witnesses
        return "exhausted", visited, witnesses

    def extend(self, group, deadline):
        assert self.grades[group] == "passes"
        unplaced = [i for i in range(self.n) if not group & (1 << i)]
        unplaced.sort(key=lambda i: (-len(self.packet[i]), i))
        origins = [0] * self.n
        grades = Counter()

        def place(index, occupied):
            if index == len(unplaced):
                return True
            body = unplaced[index]
            for offset, word in enumerate(self.engine.tables[body]):
                if time.process_time() >= deadline:
                    raise Capped
                combined = self.engine.merge(occupied, word)
                grade = self.engine.check(combined)
                grades[grade] += 1
                origins[body] = offset
                if grade == "passes" and place(index + 1, combined):
                    return True
            return False

        try:
            passed = place(0, self.base[group])
        except Capped:
            return {"group": group, "status": "capped", "counts": dict(grades)}
        return {
            "group": group, "status": "witness" if passed else "exhausted", "counts": dict(grades),
            "origins": tuple((origin - origins[0]) % self.period for origin in origins) if passed else None,
        }


def order_splits(body_count, count):
    return sorted(partitions(body_count, count),
                  key=lambda split: (-max(bin(mask).count("1") for mask in split), split))


def tiny(deadline):
    rng = random.Random("W136|groups-tiny")
    trials = 0
    for _ in range(32):
        period = rng.randrange(3, 6)
        packet = tuple(tuple(rng.randrange(4) for _ in range(rng.randrange(2, period + 2)))
                       for _ in range(5))
        packed = GroupMenu(packet, period, 3, False)
        literal = GroupMenu(packet, period, 3, True)
        assert packed.grades == literal.grades
        for count in (2, 3):
            splits = order_splits(len(packet), count)
            menu = [origins_for(split, (0, *offsets), len(packet))
                    for split in splits for offsets in permutations(range(1, period), count - 1)]
            expected = []
            nominal = []
            for suffix in product(range(period), repeat=len(packet) - 1):
                origins = (0, *suffix)
                if len(set(origins)) != count:
                    continue
                nominal.append(origins)
                if literal.engine.check(supports(packet, period, origins)) == "passes":
                    expected.append(origins)
            assert sorted(menu) == sorted(nominal)
            for route in (packed, literal):
                status, _, witnesses = route.search(splits, deadline, first_only=False)
                assert status == "exhausted" and sorted(witnesses) == sorted(expected)
            trials += len(nominal)
    return {"cases": 32, "menu_tuples": trials}


def max_group_size(origins):
    return max(Counter(origins).values())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--census-only", action="store_true")
    args = parser.parse_args()
    begin = time.process_time()
    start_utc = utc()
    wall = time.perf_counter()
    previous_cpu = earlier_cpu()
    for stage in ("beam", "activation", "residue_null"):
        if (OUT / f"{stage}.json").exists():
            previous_cpu += read(stage)["cpu_seconds"]
    if (OUT / "groups_attempt.json").exists():
        previous_cpu += read("groups_attempt")["cpu_seconds_charged"]
    allowance = 15 if args.census_only else 240
    deadline = begin + min(allowance, CPU_LIMIT - previous_cpu - 1) - 1
    data = {"tiny": tiny(deadline)}
    packet = physical_bodies()
    packed = GroupMenu(packet, PERIOD, ALPHABET, False)
    literal = GroupMenu(packet, PERIOD, ALPHABET, True)
    assert packed.grades == literal.grades
    data["lab_origins"] = compare_witness(
        packet, packed.engine, tuple((origin - LAB_ORIGINS[0]) % PERIOD for origin in LAB_ORIGINS)
    )
    histogram = {}
    accepted = []
    for group in range(1, packed.full + 1):
        size = bin(group).count("1")
        status = packed.grades[group]
        histogram.setdefault(size, Counter())[status] += 1
        if status == "passes":
            accepted.append((size, group))
    upper = max(size for size, _ in accepted)
    choices = [group for size, group in accepted if size == upper]
    placements = read("eyes")["tree"]["survivors"]
    best = max(placements, key=max_group_size)
    extended = []
    extend_deadline = min(time.process_time() + 80, deadline)
    for group in choices:
        if args.census_only or max_group_size(best) == upper or time.process_time() >= extend_deadline:
            break
        trial = packed.extend(group, min(time.process_time() + 6, extend_deadline))
        extended.append(trial)
        if trial["status"] == "witness":
            best = trial["origins"]
    data["common_subsets"] = {
        "histogram": histogram, "maximum_subset_size": upper, "largest_passing_masks": choices,
        "extension": extended, "largest_complete_group": max_group_size(best),
        "best_complete_witness": compare_witness(packet, packed.engine, best),
    }

    two = order_splits(packed.n, 2)
    pa, ca, wa = packed.search(two, deadline, first_only=False)
    pb, cb, wb = literal.search(two, deadline, first_only=False)
    assert pa == pb == "exhausted" and ca == cb and wa == wb
    assert len(two) * 82 == ca["bad_partition"] * 82 + sum(
        v for k, v in ca.items() if k not in ("bad_partition", "partitions_considered")
    )
    min_upper = min(placements, key=lambda row: len(set(row)))
    lower = 1 if packed.grades[packed.full] == "passes" else 2
    data["two_origins"] = {
        "partitions": len(two), "nominal_tuples": len(two) * 82, "counts": dict(ca),
        "witness_count": len(wa), "first_witness": compare_witness(packet, packed.engine, wa[0]) if wa else None,
    }
    if wa:
        min_upper = wa[0]
    else:
        lower = max(lower, 3)
    if not wa and len(set(min_upper)) > 3 and not args.census_only:
        three = order_splits(packed.n, 3)
        half = time.process_time() + (deadline - time.process_time()) / 2
        pa, ca, wa = packed.search(three, half, first_only=True)
        if wa:
            min_upper = wa[0]
            pb, cb, wb = "literal witness replay", None, []
        else:
            pb, cb, wb = literal.search(three, deadline, first_only=True)
            if wb:
                min_upper = wb[0]
            elif pa == pb == "exhausted":
                lower = 4
        data["three_origins"] = {
            "partitions": len(three), "nominal_tuples": len(three) * 82 * 81,
            "primary": {"status": pa, "counts": ca}, "replay": {"status": pb, "counts": cb},
        }
    data["minimum_distinct_origins"] = [lower, len(set(min_upper))]
    data["minimum_witness"] = compare_witness(packet, packed.engine, min_upper)
    protocol = NOTE.read_text().split("### Follow-up D")[1].split("\n##", 1)[0].strip()
    cpu = time.process_time() - begin
    assert cpu < allowance and previous_cpu + cpu < CPU_LIMIT
    data.update(
        protocol_sha256=digest(protocol.encode()), script_sha256=digest(Path(__file__).read_bytes()),
        cpu_seconds=cpu, previous_cpu_seconds=previous_cpu, census_only=args.census_only,
        start_utc=start_utc, end_utc=utc(), wall_seconds=time.perf_counter() - wall,
    )
    output = OUT / "groups.json"
    assert not output.exists()
    output.write_text(json.dumps(data, separators=(",", ":"), sort_keys=True) + "\n")
    print("groups", data["minimum_distinct_origins"], upper, max_group_size(best),
          data["start_utc"], data["end_utc"], round(cpu, 3), flush=True)


if __name__ == "__main__":
    main()
