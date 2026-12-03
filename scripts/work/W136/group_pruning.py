"""Pair-domain pruning with direct literal certificates for every exclusion."""

from collections import Counter
from itertools import product
import json
from pathlib import Path
import random
import time

from controls import ALPHABET, PERIOD
from groups import GroupMenu, max_group_size, order_splits, origins_for
from literal import check_roles, physical_bodies, supports
from roles import WIDTH, bits
from run import CPU_LIMIT, NOTE, OUT, compare_witness, digest, earlier_cpu, read, utc
from search import Capped


def wall_limit(deadline):
    if time.process_time() >= deadline:
        raise Capped


def audit_partitions(size):
    all_bodies = (1 << size) - 1
    expected = []
    for anchor in range(1, all_bodies, 2):
        remainder = all_bodies ^ anchor
        earliest = remainder & -remainder
        first = (remainder - 1) & remainder
        while first:
            if first & earliest:
                expected.append((anchor, first, remainder ^ first))
            first = (first - 1) & remainder
    actual = order_splits(size, 3)
    assert sorted(expected) == sorted(actual)
    return actual


class Verified:
    def __init__(self, packet, period, alphabet):
        self.period = period
        self.alphabet = alphabet
        self.mask = (1 << period) - 1
        self.packed = GroupMenu(packet, period, alphabet, False)
        self.literal = GroupMenu(packet, period, alphabet, True)
        assert self.packed.grades == self.literal.grades
        self.engine = self.packed.engine
        self.lanes = self.engine.lanes
        self.pairs = {}
        self.pair_checks = Counter()
        self.direct_checks = Counter()

    def phase(self, placed, phase):
        return set().union(*(self.literal.base[group][(phase - shift) % self.period]
                             for group, shift in placed))

    def channel_q(self, bit):
        return (bit.bit_length() - 8) // WIDTH

    def confirm_failure(self, word, placed, status):
        self.direct_checks[status] += 1
        if status == "capacity":
            assert any(len(self.phase(placed, q)) > self.alphabet for q in range(self.period))
            return
        overlap = word & self.lanes.rotate(word, self.period - 1)
        counts = self.lanes.multiply_counts(overlap)
        high = self.lanes.high_count_bits
        if status == "intersection":
            bad = (counts + self.engine.three_or_more) & high
            assert bad
            q = self.channel_q(bad & -bad)
            assert len(self.phase(placed, q) & self.phase(placed, q + 1)) >= 3
            return
        if status == "two_two":
            doubles = (counts + self.engine.two_or_more) & high
            pairs = doubles & self.lanes.rotate(doubles, self.period - 1)
            for bit in bits(pairs):
                q = self.channel_q(bit)
                middle = self.phase(placed, q + 1)
                left = self.phase(placed, q) & middle
                right = middle & self.phase(placed, q + 2)
                if len(left) == len(right) == 2 and len(left & right) != 1:
                    return
            raise AssertionError("packed two-two rejection needs a literal contradiction")
        observed = [self.phase(placed, q) for q in range(self.period)]
        assert check_roles(observed, self.alphabet)[0] == status

    def checked(self, word, placed):
        status = self.engine.check(word)
        if status != "passes":
            self.confirm_failure(word, placed, status)
        return status

    def allowed(self, left, right, deadline):
        key = left, right
        if key not in self.pairs:
            survived = []
            for shift in range(self.period):
                wall_limit(deadline)
                word = self.packed.base[left] | self.packed.rotated(right, shift)
                result = self.checked(word, ((left, 0), (right, shift)))
                self.pair_checks[result] += 1
                if result == "passes":
                    survived.append(shift)
            self.pairs[key] = self.domain(survived)
            self.pairs[right, left] = self.domain([(-shift) % self.period for shift in survived])
        return self.pairs[key]

    @staticmethod
    def domain(offsets):
        return sum(1 << x for x in offsets), frozenset(offsets)

    def rotate(self, mask, offset):
        return ((mask << offset) | (mask >> (self.period - offset))) & self.mask

    def all_three(self, splits, deadline, first_only):
        counts = Counter()
        witnesses = []
        ways = (self.period - 1) * (self.period - 2)
        try:
            for anchor, left, right in splits:
                wall_limit(deadline)
                counts["partitions"] += 1
                if any(self.packed.grades[group] != "passes" for group in (anchor, left, right)):
                    counts["group_excluded"] += ways
                    continue
                _, first_offsets = self.allowed(anchor, left, deadline)
                second_mask, second_offsets = self.allowed(anchor, right, deadline)
                relative_mask, relative_offsets = self.allowed(left, right, deadline)
                for first in range(1, self.period):
                    wall_limit(deadline)
                    if first not in first_offsets:
                        counts["pair_excluded"] += self.period - 2
                        continue
                    allowed = second_mask & self.rotate(relative_mask, first) & ~(1 | (1 << first))
                    direct = sum(1 << second for second in second_offsets
                                 if second and second != first and (second - first) % self.period in relative_offsets)
                    assert allowed == direct
                    offsets = [bit.bit_length() - 1 for bit in bits(allowed)]
                    counts["pair_excluded"] += self.period - 2 - len(offsets)
                    word = self.packed.base[anchor] | self.packed.rotated(left, first)
                    for second in offsets:
                        placed = ((anchor, 0), (left, first), (right, second))
                        result = self.checked(word | self.packed.rotated(right, second), placed)
                        counts[result] += 1
                        if result == "passes":
                            witnesses.append(origins_for(
                                (anchor, left, right), (0, first, second), self.packed.n
                            ))
                            if first_only:
                                return "witness", counts, witnesses
        except Capped:
            return "capped", counts, witnesses
        assert sum(counts.values()) - counts["partitions"] == len(splits) * ways
        return "exhausted", counts, witnesses

    def extensions(self, fixed_group, deadline, first_only):
        others = [1 << i for i in range(self.packed.n) if not fixed_group & (1 << i)]
        counts = Counter()
        witnesses = []

        def place(index, word, placement):
            if index == len(others):
                origins = origins_for(*zip(*placement), self.packed.n)
                witnesses.append(origins)
                return first_only
            group = others[index]
            mask = self.mask
            for left, shift in placement:
                relative, _ = self.allowed(left, group, deadline)
                mask &= self.rotate(relative, shift)
            for bit in bits(mask):
                wall_limit(deadline)
                shift = bit.bit_length() - 1
                grown = word | self.packed.rotated(group, shift)
                extended = (*placement, (group, shift))
                status = self.checked(grown, extended)
                counts[status] += 1
                if status == "passes" and place(index + 1, grown, extended):
                    return True
            return False

        try:
            others.sort(key=lambda group: (len(self.allowed(fixed_group, group, deadline)[1]), group))
            found = place(0, self.packed.base[fixed_group], ((fixed_group, 0),))
        except Capped:
            return "capped", counts, witnesses
        return "witness" if found else "exhausted", counts, witnesses


def tiny(deadline):
    rng = random.Random("W136|group-pruning-tiny")
    trials = Counter()
    for _ in range(48):
        period = rng.randrange(3, 6)
        packet = tuple(tuple(rng.randrange(4) for _ in range(rng.randrange(1, period + 2)))
                       for _ in range(5))
        engine = Verified(packet, period, 3)
        expected = []
        for suffix in product(range(period), repeat=len(packet) - 1):
            labels = (0, *suffix)
            if len(set(labels)) == 3:
                if check_roles(supports(packet, period, labels), 3)[0] == "passes":
                    expected.append(labels)
                trials["three_origin_tuples"] += 1
        status, _, actual = engine.all_three(audit_partitions(len(packet)), deadline, first_only=False)
        assert status == "exhausted" and sorted(actual) == sorted(expected)
        group = rng.choice([sub for sub in range(1, engine.packed.full) if engine.packed.grades[sub] == "passes"])
        unfixed = [i for i in range(len(packet)) if not group & (1 << i)]
        expected = []
        for offsets in product(range(period), repeat=len(unfixed)):
            labels = dict(zip(unfixed, offsets))
            origins = tuple(labels.get(i, 0) for i in range(len(packet)))
            if check_roles(supports(packet, period, origins), 3)[0] == "passes":
                expected.append(origins)
            trials["shared_group_tuples"] += 1
        status, _, actual = engine.extensions(group, deadline, first_only=False)
        assert status == "exhausted" and sorted(actual) == sorted(expected)
        trials["cases"] += 1
        trials.update({f"replay_{k}": value for k, value in engine.direct_checks.items()})
    return dict(trials)


def main():
    begin = time.process_time()
    start_utc = utc()
    wall = time.perf_counter()
    previous_cpu = earlier_cpu() + read("groups_attempt")["cpu_seconds_charged"]
    for stage in ("beam", "activation", "residue_null", "groups", "sharing_null", "source_counts"):
        previous_cpu += read(stage)["cpu_seconds"]
    deadline = begin + min(360, CPU_LIMIT - previous_cpu - 2)
    data = {"tiny": tiny(deadline)}
    packet = physical_bodies()
    engine = Verified(packet, PERIOD, ALPHABET)
    state = read("groups")
    lower, upper = state["minimum_distinct_origins"]
    three_deadline = min(time.process_time() + 260, deadline)
    splits = audit_partitions(len(packet))
    status, counts, witnesses = engine.all_three(splits, three_deadline, first_only=True)
    witness = compare_witness(packet, engine.engine, witnesses[0]) if witnesses else None
    if witness:
        assert witness["status"] == "passes" and len(set(witness["origins"])) == 3
        upper = 3
    elif status == "exhausted":
        lower = 4
    data["minimum_distinct_origins"] = [lower, upper]
    data["three_origins"] = {
        "status": status, "counts": counts, "witness": witness,
        "nominal_tuples": len(splits) * 82 * 81,
    }

    shared = state["common_subsets"]
    best = shared["best_complete_witness"]
    ceiling = shared["maximum_subset_size"]
    rows = []
    caps = []
    share_deadline = min(time.process_time() + 100, deadline)
    for size in (6, 5):
        groups = [mask for mask in range(1, engine.packed.full + 1)
                  if bin(mask).count("1") == size and engine.packed.grades[mask] == "passes"]
        statuses = []
        for group in groups:
            status, counts, witnesses = engine.extensions(group, share_deadline, first_only=True)
            rows.append({"target_size": size, "group": group, "status": status, "counts": counts})
            statuses.append(status)
            if witnesses:
                origins = tuple((shift - witnesses[0][0]) % PERIOD for shift in witnesses[0])
                best = compare_witness(packet, engine.engine, origins)
                assert best["status"] == "passes"
                break
        if "capped" in statuses:
            caps.append(size)
        if "witness" in statuses:
            break
        if size == ceiling and "capped" not in statuses:
            ceiling -= 1
    data["largest_shared_group"] = {
        "bracket": [max_group_size(best["origins"]), ceiling],
        "witness": best, "extensions": rows, "capped_sizes": caps,
    }
    data["pair_checks"] = engine.pair_checks
    data["literal_rejection_checks"] = engine.direct_checks
    protocol = NOTE.read_text().split("### Follow-up G")[1].split("\n##", 1)[0].strip()
    cpu = time.process_time() - begin
    assert cpu < 360.5 and previous_cpu + cpu < CPU_LIMIT
    data.update(
        protocol_sha256=digest(protocol.encode()), script_sha256=digest(Path(__file__).read_bytes()),
        cpu_seconds=cpu, previous_cpu_seconds=previous_cpu,
        start_utc=start_utc, end_utc=utc(), wall_seconds=time.perf_counter() - wall,
    )
    output = OUT / "group_pruning.json"
    assert not output.exists()
    output.write_text(json.dumps(data, separators=(",", ":"), sort_keys=True) + "\n")
    print("verified group pruning", data["minimum_distinct_origins"], data["largest_shared_group"]["bracket"],
          data["start_utc"], data["end_utc"], round(cpu, 3), flush=True)


if __name__ == "__main__":
    main()
