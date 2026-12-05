"""Simultaneous class counts and independent literal replay on native rows."""

import sys
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W359"))

from framing import ANCHOR, LABELS, indexed, indexed_scan, uninterrupted
from late_replay import transition
from shadow import exact_signed

PHASE_ORDER = (0, 2, 1)
GEN = ROOT / "generated/work_W374"
RESULTS = ROOT / "results/work/W374"


def tapes(packet, phase, cutoff, independent=False):
    frame = indexed_scan if independent else indexed
    return uninterrupted(frame(packet, phase, cutoff), "free")


def one_hot(bits):
    return [bits, *((-a, -b) for a, b in combinations(bits, 2))]


def encode(rows, labels=LABELS, anchor=ANCHOR):
    """Use one-hot glyphs and states, with one- and two-triplet equalities."""
    flags = {g: tuple(range(3 * i + 1, 3 * i + 4)) for i, g in enumerate(labels)}
    top = 3 * len(flags)
    clauses = [clause for bits in flags.values() for clause in one_hot(bits)]
    clauses.extend(tuple(bits[c] for bits in flags.values()) for c in range(3))
    clauses.append((flags[anchor][0],))
    states = {}
    for key, row in rows.items():
        state = []
        for _ in range(len(row) + 1):
            bits = (top + 1, top + 2, top + 3)
            top += 3
            clauses.extend(one_hot(bits))
            state.append(bits)
        states[key] = state
        for width in (1, 2):
            for i in range(len(row) - width + 1):
                glyphs = [g for _, triple in row[i:i + width] for g in triple]
                for c in range(3):
                    slots = [*(flags[g][c] for g in glyphs), state[i + width][c], -state[i][c]]
                    clauses.extend(exact_signed(slots, width + 1))
    return list(dict.fromkeys(clauses)), top, flags, states


def independent_base(rows, labels=LABELS, anchor=ANCHOR):
    """Generate forbidden slot subsets scanning the independently rebuilt row tapes."""
    glyph_index = {g: i for i, g in enumerate(labels)}
    capacity = range(3)
    clauses = [(3 * glyph_index[anchor] + 1,)]
    for c in capacity:
        clauses.append(tuple(3 * i + 1 + c for i in range(len(labels))))
    next_block = len(labels)
    for row in rows.values():
        for end, (_, triplet) in enumerate(row, start=1):
            for length in range(1, min(2, end) + 1):
                words = (triplet,) if length == 1 else (row[end - 2][1], triplet)
                for c in capacity:
                    out = 3 * (next_block + end) + c + 1
                    incoming = 3 * (next_block + end - length) + c + 1
                    slots = (*(3 * glyph_index[g] + c + 1 for word in words for g in word),
                             out, -incoming)
                    upper = length + 1
                    lower = len(slots) - upper
                    for selection in combinations(slots, upper + 1):
                        clauses.append(tuple(dict.fromkeys(-v for v in selection)))
                    for selection in combinations(slots, lower + 1):
                        clauses.append(tuple(dict.fromkeys(selection)))
        next_block += len(row) + 1
    for block in range(next_block):
        a, b, c = (3 * block + 1, 3 * block + 2, 3 * block + 3)
        clauses.extend(((a, b, c), (-b, -a), (-c, -a), (-c, -b)))
    return list(dict.fromkeys(clauses)), 3 * next_block


def clause_set(clauses):
    return {frozenset(clause) for clause in clauses}


def replay(rows, chart, paths, labels=LABELS, anchor=ANCHOR):
    if set(chart) != set(labels) or set(chart.values()) != {0, 1, 2} or chart[anchor] != 0:
        raise ValueError("invalid anchored three-class chart")
    if set(rows) != set(paths):
        raise ValueError("state tapes do not cover the same physical rows")
    profiles = [0, 0]
    for key, row in rows.items():
        states = paths[key]
        if len(states) != len(row) + 1 or not set(states) <= {0, 1, 2}:
            raise ValueError(f"invalid state history at {key}")
        for (start, triple), before, after in zip(row, states[:-1], states[1:], strict=True):
            if transition(triple, chart, before) != after:
                raise ValueError(f"profile violation at {key}, raw {start}")
            profiles[int(before != after)] += 1
    return {"unchanged": profiles[0], "changed": profiles[1]}


def decode(model, flags, states):
    positive = {literal for literal in model if literal > 0}

    def color(bits):
        c, = (c for c, v in enumerate(bits) if v in positive)
        return c

    return {"chart": {g: color(bits) for g, bits in flags.items()},
            "states": {key: [color(bits) for bits in path] for key, path in states.items()}}


def literal_possible(rows, chart):
    """Enumerate all three possible entrances independently in every native row."""
    if set(chart.values()) != {0, 1, 2}:
        return False
    for row in rows.values():
        reachable = {0, 1, 2}
        for _, triple in row:
            reachable = {out for before in reachable if (out := transition(triple, chart, before)) is not None}
        if not reachable:
            return False
    return True


def restrict_paths(old_rows, rows, paths):
    """Restrict a row witness to exact trailing tapes, retaining the new entrance."""
    restricted = {}
    for key, row in rows.items():
        original = old_rows[key]
        dropped = len(original) - len(row)
        if dropped < 0 or original[dropped:] != row:
            raise ValueError(f"not a literal suffix at {key}")
        restricted[key] = paths[key][dropped:]
    return restricted
