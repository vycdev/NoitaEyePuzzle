"""Forward enumeration for raw pupil substitutions in carried walk states."""

from collections import defaultdict
from itertools import combinations
from typing import NamedTuple

ARMS = ("fixed", "pinned", "raw_center")
DIRECTIONS = ((0, 0), (0, 1), (1, 0), (0, -1), (-1, 0))


class Repair(NamedTuple):
    edited_panel: int
    edited_start: int
    target_panel: int
    target_start: int
    position: int
    replacement: int
    steps: str


def transitions(arm):
    if arm == "fixed":
        return (tuple((raw, 0) for raw in range(5)),)
    rows = []
    for state in range(5):
        # After r mapped-center events, q is 1+...+r modulo 5.
        offset = (state * (state + 1) // 2 if arm == "pinned" else state) % 5
        row = []
        for raw in range(5):
            step = (raw + offset) % 5
            trigger = step == 0 if arm == "pinned" else raw == 0
            row.append((step, (state + 1) % 5 if trigger else state))
        rows.append(tuple(row))
    return tuple(rows)


TABLES = {arm: transitions(arm) for arm in ARMS}


def timeline(raw, transitions):
    steps = []
    states = [0]
    for pupil in raw:
        step, state = transitions[states[-1]][pupil]
        steps.append(step)
        states.append(state)
    return steps, states


def pack(digits):
    code = 0
    for digit in digits:
        code = (code << 3) | digit
    return code


def unpack(code, width):
    return "".join(str((code >> shift) & 7) for shift in range(3 * (width - 1), -1, -3))


def net_displacement(steps):
    dx = dy = 0
    for step in steps:
        x, y = DIRECTIONS[step]
        dx += x
        dy += y
    return dx, dy


def variants(raw, states, original, start, width, transitions):
    """Emit every local raw edit, replaying the suffix if the edit changes state."""
    end = start + width
    for index in range(start, end):
        original_raw = raw[index]
        initial_state = states[index]
        original_state = states[index + 1]
        shift = 3 * (end - index - 1)
        prefix = original >> (shift + 3)
        suffix = original & ((1 << shift) - 1)
        for replacement, (step, state) in enumerate(transitions[initial_state]):
            if replacement == original_raw:
                continue
            changed = (prefix << 3) | step
            if state == original_state:
                # The actual suffix follows the already replayed state trajectory.
                changed = (changed << shift) | suffix
            else:
                for following in range(index + 1, end):
                    step, state = transitions[state][raw[following]]
                    changed = (changed << 3) | step
            yield index - start, replacement, changed


def scan(tapes, starts, width, arm):
    """Join one-edited strings to unedited, nonclosed strings in other panels."""
    table = TABLES[arm]
    traces = []
    candidates = []
    by_code = defaultdict(list)
    for panel, (tape, positions) in enumerate(zip(tapes, starts)):
        raw = tuple(map(int, tape))
        steps, states = timeline(raw, table)
        traces.append("".join(map(str, steps)))
        for start in positions:
            piece = steps[start:start + width]
            code = pack(piece)
            candidates.append((panel, raw, states, start, code))
            if net_displacement(piece) != (0, 0):
                by_code[code].append((panel, start))

    exact = sorted((left_panel, left_start, right_panel, right_start, unpack(code, width))
                   for code, hits in by_code.items()
                   for (left_panel, left_start), (right_panel, right_start) in combinations(hits, 2)
                   if left_panel != right_panel)
    repairs = []
    for panel, raw, states, start, original in candidates:
        for index, replacement, edited in variants(raw, states, original, start, width, table):
            for target_panel, target_start in by_code.get(edited, ()):
                if panel != target_panel and original != edited:
                    repairs.append(Repair(panel, start, target_panel, target_start,
                                          index, replacement, unpack(edited, width)))
    return sorted(repairs), exact, traces


def panel_pairs(repairs):
    return {tuple(sorted((hit.edited_panel, hit.target_panel))) for hit in repairs}


def disjoint_pairs(pairs):
    """Return one deterministic maximum matching on the small panel graph."""
    pairs = tuple(sorted(pairs))

    def search(index, used):
        if index == len(pairs):
            return ()
        edge = pairs[index]
        skip = search(index + 1, used)
        if used.intersection(edge):
            return skip
        take = (edge,) + search(index + 1, used.union(edge))
        return take if len(take) >= len(skip) else skip

    return search(0, set())
