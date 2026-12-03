"""First branching order, with W093's packed phase support arithmetic."""

import sys
from pathlib import Path
from time import process_time

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "W093"))
from packed import Lanes, popcount


def masks(body, period, seam=0, delta=0):
    support = [0] * period
    for position, glyph in enumerate(body):
        phase = (position + (delta if position >= seam else 0)) % period
        support[phase] |= 1 << glyph
    return support


def search(packet, period, cap, affected, options, start, deadline):
    lanes = Lanes(period)
    bias = (127 - cap) * lanes.lane_starts
    origins = [0] * len(packet)
    unaffected = [index for index in range(len(packet)) if index != affected]
    anchor, *others = unaffected
    regular = [lanes.pack(masks(body, period)) for body in packet]
    order = sorted(others, key=lambda index: -popcount(regular[index]))
    stats = dict(nodes=0, placements=0, leaves=0, memo_hits=0, memo_states=0, final_trials=0)

    def over_cap(word):
        return bool((lanes.add_counts(word) + bias) & lanes.high_count_bits)

    def rotations(word):
        unique = {}
        for offset in range(period):
            unique.setdefault(lanes.rotate(word, offset), offset)
        return tuple(unique.items())

    choices = [rotations(regular[body]) for body in order]
    solution = {}
    pending = {}
    for index, (seam, delta) in enumerate(options):
        word = 0 if seam < 0 else lanes.pack(masks(packet[affected], period, seam, delta))
        if not over_cap(word):
            pending[index] = rotations(word)
    memo = [set() for _ in range(len(order) + 1)]

    def visit(depth, occupied):
        if process_time() >= deadline:
            raise TimeoutError
        stats["nodes"] += 1
        if occupied in memo[depth]:
            stats["memo_hits"] += 1
            return
        if stats["memo_states"] < 100_000:
            memo[depth].add(occupied)
            stats["memo_states"] += 1
        if depth == len(order):
            stats["leaves"] += 1
            for index, alternatives in pending.items():
                for word, offset in alternatives:
                    stats["final_trials"] += 1
                    if not over_cap(occupied | word):
                        origins[affected] = offset
                        solution[index] = [(value - origins[0]) % period for value in origins]
                        break
            for index in solution.keys() & pending.keys():
                del pending[index]
            return
        for word, offset in choices[depth]:
            stats["placements"] += 1
            grown = occupied | word
            if not over_cap(grown):
                origins[order[depth]] = offset
                visit(depth + 1, grown)
                if not pending:
                    return

    exhaustive = True
    try:
        if pending and not any(over_cap(regular[body]) for body in unaffected):
            visit(0, regular[anchor])
    except TimeoutError:
        exhaustive = False
    return {
        "options": [
            {"status": "feasible", "origins": solution[index]} if index in solution else
            {"status": "absent" if exhaustive or index not in pending else "unknown"}
            for index in range(len(options))
        ],
        "stats": stats,
        "cpu_seconds": process_time() - start,
    }
