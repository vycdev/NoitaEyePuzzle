"""Pack phase supports into one integer and certify additional exact origin cells."""

import json
from pathlib import Path
import random
import time

from frontier import actual_min, protocol, random_packet
from phase import BudgetExpired, finish, literal_support, normalize
from screen import OUT, body_masks, load_eyes, popcount, record, sha, utc


WIDTH = 128
CAPS = (32, 30, 26)


class Lanes:
    """Each lane holds one 128-bit set and its byte-wise population counts."""

    def __init__(self, period):
        self.period = period
        self.lane_starts = sum(1 << (WIDTH * phase) for phase in range(period))
        self.low_bytes = 255 * self.lane_starts
        self.high_count_bits = 128 * self.lane_starts
        self.low_pairs = int.from_bytes(bytes([0x55]) * 16 * period, "little")
        self.low_nibbles = int.from_bytes(bytes([0x33]) * 16 * period, "little")
        self.low_octets = int.from_bytes(bytes([0x0F]) * 16 * period, "little")
        self.ones = int.from_bytes(bytes([1]) * 16, "little")
        self.limit = (1 << (period * WIDTH)) - 1

    def pack(self, masks):
        return sum(mask << (WIDTH * phase) for phase, mask in enumerate(masks))

    def rotate(self, word, offset):
        shift = offset * WIDTH
        return ((word << shift) | (word >> (self.period * WIDTH - shift))) & self.limit

    def octave_counts(self, word):
        word -= (word >> 1) & self.low_pairs
        word = (word & self.low_nibbles) + ((word >> 2) & self.low_nibbles)
        return (word + (word >> 4)) & self.low_octets

    def add_counts(self, word):
        word = self.octave_counts(word)
        word += word >> 8
        word += word >> 16
        word += word >> 32
        word += word >> 64
        return word & self.low_bytes

    def multiply_counts(self, word):
        return ((self.octave_counts(word) * self.ones) >> 120) & self.low_bytes


def search(packet, masks, lanes, cap, deadline, reverse):
    start = time.process_time()
    stats = {"attempts": 0, "memo_hits": 0, "failed_states": 0}
    if start >= deadline:
        return finish(start, stats, "unknown")
    period = lanes.period
    count = lanes.multiply_counts if reverse else lanes.add_counts
    high = lanes.high_count_bits
    bias = (127 - cap) * lanes.lane_starts
    packed = tuple(lanes.pack(table) for table in masks)
    if any((count(word) + bias) & high for word in packed):
        return finish(start, stats, "absent")

    anchor = len(packet) - 1 if reverse else 0
    if reverse:
        order = tuple(range(anchor - 1, -1, -1))
    else:
        order = sorted(range(1, len(packet)), key=lambda index: -sum(map(popcount, masks[index])))
    offsets = reversed(range(period)) if reverse else range(period)
    offsets = tuple(offsets)
    alternatives = []
    for index in order:
        unique = {}
        for shift in offsets:
            unique.setdefault(lanes.rotate(packed[index], shift), shift)
        alternatives.append(tuple(unique.items()))

    failed = set()
    origins = [0] * len(packet)

    def visit(depth, occupied):
        if time.process_time() >= deadline:
            raise BudgetExpired
        if depth == len(order):
            return True
        key = depth, occupied
        if key in failed:
            stats["memo_hits"] += 1
            return False
        for word, offset in alternatives[depth]:
            stats["attempts"] += 1
            grown = occupied | word
            if (count(grown) + bias) & high:
                continue
            origins[order[depth]] = offset
            if visit(depth + 1, grown):
                return True
        failed.add(key)
        return False

    try:
        witness = visit(0, packed[anchor])
        result = "feasible" if witness else "absent"
    except BudgetExpired:
        witness, result = False, "unknown"
    if time.process_time() >= deadline:
        witness, result = False, "unknown"
    stats["failed_states"] = len(failed)
    return finish(start, stats, result, normalize(origins, period) if witness else None)


def arithmetic_oracle(lanes, masks, cap):
    word = lanes.pack(masks)
    literal = tuple(map(popcount, masks))
    expected = lanes.pack(literal)
    assert lanes.add_counts(word) == lanes.multiply_counts(word) == expected
    assert bool((expected + (127 - cap) * lanes.lane_starts) & lanes.high_count_bits) == (
        max(literal) > cap
    )
    for offset in range(lanes.period):
        assert lanes.rotate(word, offset) == lanes.pack(masks[-offset:] + masks[:-offset])


def qualification():
    rng = random.Random("W093|packed-arithmetic")
    for _ in range(500):
        period = rng.randrange(2, 33)
        lanes = Lanes(period)
        masks = []
        for _ in range(period):
            for_width = rng.randrange(0, 129)
            masks.append(sum(1 << index for index in rng.sample(range(128), for_width)))
        arithmetic_oracle(lanes, masks, rng.randrange(1, 84))
    for label in (0, 7, 8, 63, 64, 82, 127):
        for cap in (1, 2, 7, 8, 15, 16, 63, 64, 82, 83):
            common = sum(1 << index for index in range(128) if index != label and index < cap)
            arithmetic_oracle(Lanes(3), [1 << label, common, common | (1 << label)], cap)
    # Exact threshold crossings even if the distinguished bit was within the low cap.
    for cap in range(1, 84):
        arithmetic_oracle(Lanes(2), [(1 << cap) - 1, 0], cap)
        arithmetic_oracle(Lanes(2), [(1 << (cap + 1)) - 1, 0], cap)

    rng = random.Random("W093|packed-oracle")
    checks = 0
    for period in range(2, 8):
        for _ in range(22):
            packet = random_packet(rng, 4, 9)
            masks = body_masks(packet, period)
            lanes = Lanes(period)
            actual = actual_min(packet, period)
            for cap in (2, 3, 4):
                target = "feasible" if actual <= cap else "absent"
                for reverse in (False, True):
                    result = search(packet, masks, lanes, cap, float("inf"), reverse)
                    assert result["status"] == target
                    if result["status"] == "feasible":
                        assert max(literal_support(packet, period, result["origins"])) <= cap
                checks += 1
    return {"arithmetic_random": 500, "boundary_checks": 236,
            "tiny_packets": 132, "tiny_cells": checks}


def previous_absences(row, cap):
    return [route for route, detail in row["trials"].get(str(cap), {}).items()
            if isinstance(detail, dict) and detail.get("status") == "absent"]


def refine(packet, old, historical_witness, rotor_seconds):
    start = time.process_time()
    period = old["period"]
    ancestry = old["cpu_seconds"] + rotor_seconds
    deadline = start + 89.5 - ancestry
    masks = body_masks(packet, period)
    lanes = Lanes(period)
    decisions = dict(old["decisions"])
    witness = old["witness"]
    todo = [cap for cap in CAPS if decisions[str(cap)] == "unknown"
            and period < historical_witness[str(cap)]]
    todo.sort(key=lambda cap: (not previous_absences(old, cap), -cap))
    trials = {}
    while todo and time.process_time() < deadline:
        cap = todo[0]
        if decisions[str(cap)] != "unknown":
            todo.pop(0)
            continue
        allowance = (deadline - time.process_time()) / len(todo)
        todo.pop(0)
        cell_deadline = time.process_time() + allowance
        prior = previous_absences(old, cap)
        if prior:
            assert prior == ["set_search"]
        first = search(packet, masks, lanes, cap,
                       cell_deadline if prior else cell_deadline - allowance / 2, False)
        routes = [first]
        if not prior and first["status"] != "feasible":
            routes.append(search(packet, masks, lanes, cap, cell_deadline, True))
        witnesses = []
        for route in routes:
            if route["status"] == "feasible":
                origin = route["origins"]
                support = literal_support(packet, period, origin)
                assert max(support) <= cap
                witnesses.append({"origins": origin, "support": support})
        absences = len(prior) + sum(route["status"] == "absent" for route in routes)
        assert not witnesses or absences == 0
        if witnesses:
            witness = min(witnesses, key=lambda item: max(item["support"]))
            for bound in CAPS:
                if max(witness["support"]) <= bound:
                    assert decisions[str(bound)] != "absent"
                    decisions[str(bound)] = "feasible"
        elif absences >= 2:
            for bound in CAPS:
                if bound <= cap:
                    assert decisions[str(bound)] != "feasible"
                    decisions[str(bound)] = "absent"
        trials[cap] = {"routes": routes, "prior_absences": prior, "status": decisions[str(cap)]}
    elapsed = time.process_time() - start
    assert elapsed + ancestry < 90
    return {"period": period, "decisions": decisions, "witness": witness, "trials": trials,
            "cpu_seconds": elapsed, "combined_cpu_seconds": elapsed + ancestry}


def main():
    start, clock = utc(), time.perf_counter()
    controls = qualification()
    extension = json.loads((OUT / "extension.json").read_text())
    rotor = json.loads((OUT / "rotor.json").read_text())
    packet, inputs = load_eyes()
    assert extension["inputs_sha256"] == rotor["inputs_sha256"] == inputs
    historical_witness = {str(cap): min(row["period"] for row in extension["rows"]
                                        if row["decisions"][str(cap)] == "feasible") for cap in CAPS}
    rotor_seconds = {row["period"]: row["cpu_seconds"] for row in rotor["rows"]}
    rows = []
    for old in extension["rows"]:
        period = old["period"]
        row = refine(packet, old, historical_witness, rotor_seconds[period])
        rows.append(row)
        print(period, row["decisions"], round(row["cpu_seconds"], 3), flush=True)
    data = {"inputs_sha256": inputs, "controls": controls, "rows": rows,
            "first_witness_before_refinement": historical_witness,
            "protocol_sha256": protocol("F"), "script_sha256": sha(Path(__file__).read_bytes())}
    record(OUT / "packed.json", data, start, clock)


if __name__ == "__main__":
    main()
