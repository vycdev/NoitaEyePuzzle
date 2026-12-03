"""Find and independently certify support bounds near the alphabet frontier."""

import argparse
from itertools import product
import json
from pathlib import Path
import random
import time

from phase import BudgetExpired, checked_pair, finish, literal_support, set_search
from screen import (
    NOTE, OUT, SOURCES, bit_search, body_masks, fixture, load_eyes, popcount, read_finnish,
    read_runes, record, sha, utc,
)

CAPS = (30, 26, 32)


def rotations(table):
    return tuple(table[-offset:] + table[:-offset] for offset in range(len(table)))


def cap_fit(shift, occupied, bound):
    """Stop as soon as one phase would overflow."""
    for old, extra in zip(occupied, shift):
        if popcount(old | extra) > bound:
            return False
    return True


def domain_search(masks, bound, deadline):
    start = time.process_time()
    stats = {"attempts": 0, "nodes": 0, "domain_failures": 0, "memo_hits": 0}
    period = len(masks[0])
    if start >= deadline:
        return finish(start, stats, "unknown")
    if any(popcount(mask) > bound for table in masks for mask in table):
        return finish(start, stats, "absent")
    choices = {}
    for body, table in enumerate(masks[1:], 1):
        unique = {}
        for offset, rotation in enumerate(rotations(table)):
            unique.setdefault(rotation, offset)
        choices[body] = tuple((offset, rotation) for rotation, offset in unique.items())
    degrees = [sum(map(popcount, table)) for table in masks]
    failed = set()
    origins = [0] * len(masks)

    def visit(occupied, available):
        if time.process_time() >= deadline:
            raise BudgetExpired
        stats["nodes"] += 1
        if not available:
            return True
        key = (tuple(available), occupied)
        if key in failed:
            stats["memo_hits"] += 1
            return False
        legal = {}
        mandatory = list(occupied)
        for index, options in available.items():
            kept = []
            for item in options:
                stats["attempts"] += 1
                if cap_fit(item[1], occupied, bound):
                    kept.append(item)
            if not kept:
                stats["domain_failures"] += 1
                failed.add(key)
                return False
            if len(kept) <= 3:
                certain = list(kept[0][1])
                for _, rotation in kept[1:]:
                    certain = [a & b for a, b in zip(certain, rotation)]
                mandatory = [a | b for a, b in zip(mandatory, certain)]
                if any(popcount(mask) > bound for mask in mandatory):
                    stats["domain_failures"] += 1
                    failed.add(key)
                    return False
            legal[index] = kept

        selected = min(legal, key=lambda index: (len(legal[index]), -degrees[index], index))
        options = legal.pop(selected)
        for offset, rotation in options:
            grown = tuple(a | b for a, b in zip(occupied, rotation))
            origins[selected] = offset
            if visit(grown, legal):
                return True
        failed.add(key)
        return False

    try:
        witness = visit(masks[0], choices)
        status = "feasible" if witness else "absent"
    except BudgetExpired:
        witness, status = False, "unknown"
    if time.process_time() >= deadline:
        witness, status = False, "unknown"
    stats["failed_states"] = len(failed)
    return finish(start, stats, status, tuple(origins) if witness else None)


def counts_of(masks, origins):
    period = len(masks[0])
    pooled = [0] * period
    for table, offset in zip(masks, origins):
        for lane, mask in enumerate(table):
            pooled[(lane + offset) % period] |= mask
    return tuple(map(popcount, pooled))


def scout(packet, period, masks, deadline):
    start = time.process_time()
    oriented = tuple(rotations(table) for table in masks)
    rng = random.Random(f"W093|frontier|{period}")
    zero = (0,) * len(packet)
    best = zero
    counts = counts_of(masks, best)
    key = (max(counts), sum(counts), best)
    starts = sweeps = inspected = 0

    def remember(candidate, counts):
        nonlocal counts_best, best, key, inspected
        inspected += 1
        candidate = tuple(candidate)
        score = (max(counts), sum(counts), candidate)
        if score < key:
            key, best, counts_best = score, candidate, counts

    counts_best = counts
    for cap in CAPS:
        initial = [zero, best]
        initial.extend((0, *(rng.randrange(period) for _ in packet[1:])) for _ in range(2))
        for seed in initial:
            if time.process_time() >= deadline:
                break
            starts += 1
            current = list(seed)
            remember(current, counts_of(masks, current))
            for _ in range(5):
                if time.process_time() >= deadline:
                    break
                sweeps += 1
                before = tuple(current)
                for index in range(1, len(current)):
                    if time.process_time() >= deadline:
                        break
                    rest = [0] * period
                    for other, offset in enumerate(current):
                        if other != index:
                            for phase, mask in enumerate(oriented[other][offset]):
                                rest[phase] |= mask
                    candidate = None
                    for offset, table in enumerate(oriented[index]):
                        lane_counts = tuple(popcount(a | b) for a, b in zip(rest, table))
                        current[index] = offset
                        remember(current, lane_counts)
                        cost = sum(max(0, count - cap) ** 2 for count in lane_counts)
                        score = (cost, max(lane_counts), sum(lane_counts), offset)
                        if candidate is None or score < candidate:
                            candidate = score
                    current[index] = candidate[-1]
                if before == tuple(current):
                    break
    assert counts_best == literal_support(packet, period, best)
    return {"origins": best, "support": counts_best, "maximum": max(counts_best),
            "starts": starts, "sweeps": sweeps, "inspected": inspected,
            "cpu_seconds": time.process_time() - start}


def compare(packet, period, masks, bound, deadline, route_caps):
    start = time.process_time()
    primary = domain_search(masks, bound, min(deadline, start + route_caps[0]))
    start = time.process_time()
    replay = set_search(packet, period, bound, min(deadline, start + route_caps[1]))
    return checked_pair(packet, period, bound, primary, replay)


def actual_min(packet, period):
    return min(max(literal_support(packet, period, (0, *offsets)))
               for offsets in product(range(period), repeat=len(packet) - 1))


def random_packet(rng, low, high):
    return tuple(tuple(rng.randrange(5) for _ in range(rng.randrange(low, high + 1)))
                 for _ in range(4))


def check_tiny():
    rng = random.Random("W093|frontier-oracle")
    successes = 0
    for period in range(2, 7):
        for _ in range(36):
            packet = random_packet(rng, 4, 9)
            masks = body_masks(packet, period)
            minimum = actual_min(packet, period)
            guess = scout(packet, period, masks, float("inf"))
            assert minimum <= guess["maximum"]
            for cap in (2, 3, 4):
                result = domain_search(masks, cap, float("inf"))
                if result["status"] == "feasible":
                    assert max(literal_support(packet, period, result["origins"])) <= cap
                assert result["status"] == ("feasible" if minimum <= cap else "absent")
                successes += 1
    return {"packets": 180, "cap_checks": successes}


def check_plants():
    controls = json.loads((OUT / "controls.json").read_text())
    checks = []
    for language, path in SOURCES.items():
        raw = path.read_bytes()
        assert sha(raw) == controls["source_sha256"][language]
        poems = read_runes(raw) if language == "english" else read_finnish(raw)
        for row in controls["pairs"]:
            if row["language"] != language:
                continue
            period, number = row["period_or_lag"], row["number"]
            packets, origins, proposals = fixture(poems, language, period, number)
            packet = packets["phase"]
            assert list(origins) == row["phase_origins"]
            assert json.loads(json.dumps(proposals)) == row["proposals"]
            assert sha(b"".join(packet)) == row["arms"]["phase"]["cipher_sha256"]
            result = domain_search(body_masks(packet, period), 26, time.process_time() + 12)
            assert result["status"] == "feasible" and max(
                literal_support(packet, period, result["origins"])) <= 26
            checks.append({"language": language, "period": period, "number": number,
                           "status": result["status"], "cpu_seconds": result["cpu_seconds"]})
    return checks


def protocol(label):
    note = NOTE.read_text()
    section = next(line for line in note.splitlines() if line.startswith(f"### Follow-up {label} — "))
    block = note.split(section + "\n", 1)[1]
    return sha(block.split("\n### Follow-up", 1)[0].split("\n## Limits", 1)[0].strip().encode())


def historical(packet):
    maxima = {}
    for period in range(1, 33):
        lengths = literal_support(packet[:8], period, (0,) * 8)
        assert tuple(popcount(mask) for mask in regroup(body_masks(packet[:8], period))) == lengths
        maxima[period] = max(lengths)
    expected = {26: [30, 31, 32], 30: [25, 26, 28, 29, 30, 31, 32]}
    observed = {cap: [p for p, count in maxima.items() if count <= cap] for cap in expected}
    return {"maxima": maxima, "historical_lists": expected, "observed_lists": observed}


def regroup(tables):
    combined = [0] * len(tables[0])
    for table in tables:
        for index, mask in enumerate(table):
            combined[index] |= mask
    return combined


def wider_period(packet, period):
    start = time.process_time()
    deadline = start + 87
    masks = body_masks(packet, period)
    common = literal_support(packet, period, (0,) * len(packet))
    assert tuple(map(popcount, regroup(masks))) == common
    seed = scout(packet, period, masks, start + 5)
    upper = seed["maximum"]
    lower = 1
    trials = {}
    witness = {"origins": seed["origins"], "support": seed["support"]}
    for cap in CAPS:
        if lower <= cap < upper:
            result = compare(packet, period, masks, cap, deadline, (12, 15))
            trials[cap] = result
            if result["status"] == "feasible":
                best = min(result["witnesses"], key=lambda item: max(item["support"]))
                upper, witness = max(best["support"]), best
            if result["status"] == "absent":
                lower = cap + 1
    decisions = {cap: "feasible" if upper <= cap else "absent" if lower > cap else "unknown"
                 for cap in CAPS}
    return {"period": period, "lower": lower, "upper": upper, "witness": witness,
            "common_support": common, "scout": seed, "trials": trials, "decisions": decisions,
            "cpu_seconds": time.process_time() - start}


def extend():
    start, clock = utc(), time.perf_counter()
    calibration = {"tiny": check_tiny(), "plants": check_plants()}
    baseline = json.loads((OUT / "eyes.json").read_text())
    packet, inputs = load_eyes()
    assert baseline["inputs_sha256"] == inputs
    history = historical(packet)
    rows = []
    for period in range(17, 33):
        row = wider_period(packet, period)
        rows.append(row)
        print(period, max(row["common_support"]), [row["lower"], row["upper"]], row["decisions"],
              round(row["cpu_seconds"], 3), flush=True)
    data = {"inputs_sha256": inputs, "controls": calibration, "historical": history, "rows": rows,
            "protocol_sha256": protocol("A"), "script_sha256": sha(Path(__file__).read_bytes())}
    record(OUT / "extension.json", data, start, clock)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("extend",))
    parser.parse_args()
    extend()


if __name__ == "__main__":
    main()
