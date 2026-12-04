"""Follow-up E: independent glyph-major replay of the linked two-active projection."""

from collections import Counter
from itertools import product
import json
from pathlib import Path
import random
import time

from run import NOTE, OUT, ROOT, pair_record, read, sha, utc
from rotor import Capped, bits, counts, grade_common, intersections, literal_grade, pair_menu, supports
from plants import ALPHABET, ARMS, LENGTHS, PERIOD, plant
from literal import physical_bodies
from roles import Lanes


class Transposed:
    def __init__(self, packet, period):
        self.period = period
        self.lanes = Lanes(period)
        self.lane_starts = self.lanes.lane_starts
        self.high_count = self.lanes.high_count_bits
        self.two = 126 * self.lane_starts
        self.three = 125 * self.lane_starts
        self.low = tuple(((1 << shift) - 1) * self.lane_starts for shift in range(period + 1))
        tables = []
        for body in packet:
            by_glyph = [0] * period
            by_phase = [0] * period
            for t, glyph in enumerate(body):
                q = t % period
                by_glyph[glyph] |= 1 << q
                by_phase[q] |= 1 << glyph
            a, b = self.lanes.pack(by_glyph), self.lanes.pack(by_phase)
            tables.append(tuple((self.roll(a, q), self.lanes.rotate(b, q)) for q in range(period)))
        self.tables = tuple(tables)

    def roll(self, word, offset):
        nonwrapped = (word & self.low[self.period - offset]) << offset
        wrapped = (word >> (self.period - offset)) & self.low[offset]
        return nonwrapped | wrapped

    @staticmethod
    def merge(first, second):
        return first[0] | second[0], first[1] | second[1]

    def check(self, occupied):
        by_glyph, by_phase = occupied
        overlap = by_glyph & self.roll(by_glyph, self.period - 1)
        previous = self.roll(overlap, 1)
        if overlap & previous & self.roll(previous, 1):
            return "geometry"
        starts = overlap & ~previous
        if (self.lanes.add_counts(starts) + self.two) & self.high_count:
            return "geometry"
        shared = by_phase & self.lanes.rotate(by_phase, self.period - 1)
        if (self.lanes.add_counts(shared) + self.three) & self.high_count:
            return "count"
        return "passes"


def literal_relaxation(observed):
    period = len(observed)
    overlaps = intersections(observed)
    if max(map(len, overlaps)) > 2:
        return False
    for glyph in set().union(*overlaps):
        phases = sorted(q for q, shared in enumerate(overlaps) if glyph in shared)
        if len(phases) > 2 or (len(phases) == 2 and phases[1] - phases[0] not in (1, period - 1)):
            return False
    return True


def size(mask):
    return bin(mask).count("1")


def minimum_tree(engine, pairs, deadline, limit=1):
    """Forward-check binary phase offsets, selecting the smallest current domain."""
    period = engine.period
    full = (1 << period) - 1
    neighbors = {}
    support = Counter()
    for row in pairs:
        left, right = row["bodies"]
        shifts = row["passed"]
        support[left] += len(shifts)
        support[right] += len(shifts)
        for a, b, delta in ((left, right, shifts), (right, left, [(-d) % period for d in shifts])):
            mask = sum(1 << d for d in delta)
            neighbors[a, b] = tuple(((mask << q) | (mask >> (period - q))) & full for q in range(period))

    origins = {0: 0}
    survivors = []
    examined = [Counter() for _ in engine.tables]
    order_counts = [Counter() for _ in engine.tables]
    checked = None

    def visit(occupied, pending):
        nonlocal checked
        if not pending:
            survivors.append([origins[i] for i in range(len(engine.tables))])
            return len(survivors) == limit
        depth = len(origins)
        if not all(pending.values()):
            examined[depth]["empty_domain"] += 1
            return False
        index = min(pending, key=lambda i: (size(pending[i]), support[i], i))
        order_counts[depth][index] += 1
        for bit in bits(pending[index]):
            if time.process_time() >= deadline:
                raise Capped
            origin = bit.bit_length() - 1
            origins[index] = origin
            checked = sorted(origins.items())
            merged = engine.merge(occupied, engine.tables[index][origin])
            grade = engine.check(merged)
            examined[depth][grade] += 1
            if grade == "passes":
                remaining = {i: mask & neighbors[index, i][origin]
                             for i, mask in pending.items() if i != index}
                if visit(merged, remaining):
                    return True
            del origins[index]
        return False

    first = engine.tables[0][0]
    root_grade = engine.check(first)
    examined[0][root_grade] += 1
    try:
        witness_limit = root_grade == "passes" and visit(
            first, {i: neighbors[0, i][0] for i in range(1, len(engine.tables))}
        )
        status = "limit" if witness_limit else "exhausted"
    except Capped:
        status = "capped"
    return {"status": status, "survivors": survivors, "last_partial": checked,
            "counts_by_depth": list(map(dict, examined)), "variable_at_depth": list(map(dict, order_counts))}


def arithmetic_support(observed, engine):
    phase_word = engine.lanes.pack([sum(1 << g for g in row) for row in observed])
    glyph_word = engine.lanes.pack([sum(1 << q for q, row in enumerate(observed) if g in row)
                                    for g in range(engine.period)])
    return glyph_word, phase_word


def qualify(deadline):
    rng = random.Random("W234|transpose-tiny")
    stats = Counter()
    for period in (5, 7):
        engine = Transposed(((0,),) * 3, period)
        for _ in range(96):
            observed = tuple(set(rng.sample(range(period), rng.randrange(5))) for _ in range(period))
            state = arithmetic_support(observed, engine)
            assert (engine.check(state) == "passes") == literal_relaxation(observed)
            for shift in range(period):
                rolled = observed[-shift:] + observed[:-shift] if shift else observed
                expected = arithmetic_support(rolled, engine)
                assert engine.roll(state[0], shift) == expected[0]
                assert engine.lanes.rotate(state[1], shift) == expected[1]
            stats["tiny_support_tables"] += 1
        for case in range(24):
            packet = tuple(tuple(rng.randrange(period) for _ in range(rng.randrange(2, period + 3)))
                           for _ in range(3 + case % 2))
            engine = Transposed(packet, period)
            pairs = pair_menu(engine, deadline)
            result = minimum_tree(engine, pairs, deadline, limit=period**len(packet))
            expected = set()
            for suffix in product(range(period), repeat=len(packet) - 1):
                origins = (0, *suffix)
                if literal_relaxation(supports(packet, period, origins)):
                    expected.add(origins)
                stats["tiny_origins"] += 1
            assert result["status"] == "exhausted"
            assert {tuple(row) for row in result["survivors"]} == expected
            stats["tiny_trees"] += 1
            stats["tiny_witnesses"] += len(expected)
    observed = ({0, 1}, {0, 1}, set(), set(), set(), set(), {0, 1})
    assert literal_relaxation(observed) and literal_grade(observed, 3, ARMS[2])[0] == "site"
    stats["hall_fixture_passes_relaxation"] += 1

    for number in range(1, 13):
        for kind in ("rotor", "padded"):
            packet, origins, arm, _, _ = plant(kind, number)
            observed = supports(packet, PERIOD, origins)
            assert literal_grade(observed, ALPHABET, ARMS[arm])[0] == "passes"
            assert literal_relaxation(observed)
            stats[f"{kind}_generating_origins_replayed"] += 1
    return dict(stats)


def main():
    out = OUT / "transpose.json"
    assert not out.exists()
    began, wall, started = time.process_time(), time.monotonic(), utc()
    deadline = began + 180
    protocol = NOTE.read_text().split("### Follow-up E", 1)[1].split("\n\n### ", 1)[0].strip()
    result = {"protocol_sha256": sha(protocol.encode()), "code_sha256": sha(Path(__file__).read_bytes())}
    result["qualification"] = qualify(deadline)
    packet = physical_bodies()
    assert tuple(map(len, packet)) == LENGTHS
    engine = Transposed(packet, PERIOD)
    result["common"] = grade_common(engine)
    pairs = pair_menu(engine, deadline)
    exact = read("eyes")["rows"][2]["pairs"]
    for row, prior in zip(pairs, exact):
        assert row["bodies"] == prior["bodies"]
        mask = sum(1 << q for q in row["passed"])
        assert (int(prior["passed"], 16) & ~mask) == 0
    result.update(pairs=pairs, pair_counts=counts(pairs),
                  tree=minimum_tree(engine, pairs, deadline))
    for origins in result["tree"]["survivors"]:
        assert literal_relaxation(supports(packet, PERIOD, origins))
    pair_record(result)
    result.update(start_utc=started, end_utc=utc(), cpu_seconds=time.process_time() - began,
                  elapsed_seconds=time.monotonic() - wall)
    blob = json.dumps(result, sort_keys=True, indent=2) + "\n"
    assert len(blob.encode()) < 2**20
    out.write_text(blob)
    print(out.relative_to(ROOT), result["tree"]["status"],
          round(result["cpu_seconds"], 3), flush=True)


if __name__ == "__main__":
    main()
