"""Enumerate W4 move rows using only held moves, supplied sites and known reads."""

import ctypes
from dataclasses import dataclass
from pathlib import Path
import subprocess
from time import process_time

import numpy as np

from ft1578_runtime import ROOT
from wr1784_rule import bans

CAP = 4096
SOURCE = ROOT / "scripts/rg1797_enum.cpp"


def advance(state, row):
    n = len(state)
    return tuple(state[(old + 1) % n] for old in row)


def remember(by_slot, by_glyph, slot, glyph):
    if by_slot.get(slot, glyph) != glyph or by_glyph.get(glyph, slot) != slot:
        return False
    by_slot[slot] = glyph
    by_glyph[glyph] = slot
    return True


def observations(packet, held, target=None):
    """Collect fixed pre-states and following reads up to the next unknown move.

    State entries are reset slots, so an unknown reset does not erase a known
    permutation. A window entry gives the post-target slot read by a later letter.
    """
    n, sites = packet["n"], packet["sites"]
    identity = tuple(range(n))
    by_slot, by_glyph, windows = {}, {}, []
    fixed_reads = conflicts = 0
    for text, glyphs in zip(packet["crib"], packet["ciphertext"], strict=True):
        state = identity
        for i, (letter, glyph) in enumerate(zip(text, glyphs, strict=True)):
            if letter is None:
                break
            fixed_reads += 1
            conflicts += not remember(by_slot, by_glyph, state[sites[letter]], glyph)
            if letter in held:
                state = advance(state, held[letter])
                continue
            if letter == target:
                post = identity
                following = []
                for j in range(i + 1, len(text)):
                    next_letter = text[j]
                    if next_letter is None:
                        break
                    following.append((post[sites[next_letter]], glyphs[j]))
                    if next_letter not in held:
                        break
                    post = advance(post, held[next_letter])
                windows.append((state, following))
            break
    return by_slot, by_glyph, windows, fixed_reads, conflicts


def common_held(packet, selected, target):
    """Keep selected rows in observed-frequency order while fixed reads agree."""
    counts = [0] * packet["a"]
    for body in packet["crib"]:
        for x, y in zip(body, body[1:]):
            if x is not None and y is not None:
                counts[x] += 1
    held = {0: selected[0]} if target != 0 else {}
    # Do not hold a row seen fewer than the mean per-letter opportunity count.
    minimum = sum(counts) // packet["a"]
    for x in sorted(range(1, packet["a"]), key=lambda x: (-counts[x], x)):
        if x == target or counts[x] < minimum:
            continue
        tentative = held | {x: selected[x]}
        if not observations(packet, tentative)[4]:
            held = tentative
    return held


@dataclass
class Problem:
    n: int
    width: int
    allowed: np.ndarray
    states: np.ndarray
    terms: np.ndarray
    detail: dict

    def accepts(self, row):
        """Direct candidate membership, including when an output list truncates."""
        if (self.detail["anchor_conflicts"]
                or sorted(row) != list(range(self.n))
                or sum(i != src for i, src in enumerate(row)) > self.width
                or not all(self.allowed[i, src] for i, src in enumerate(row))):
            return False
        by_slot, by_glyph = {}, {}
        return all(remember(by_slot, by_glyph, int(self.states[window, (row[dest] + 1) % self.n]),
                            int(glyph))
                   for dest, glyph, window in self.terms)


def constraints(packet, held, target):
    assert target not in held
    n, a, sites = (packet[k] for k in ("n", "a", "sites"))
    by_slot, by_glyph, windows, reads, conflicts = observations(packet, held, target)
    allowed = np.ones((n, n), dtype=np.uint8)
    for follower in bans(packet["crib"], packet["ciphertext"], a)[target]:
        allowed[sites[follower], (sites[target] - 1) % n] = 0
    terms = []
    for window, (before, following) in enumerate(windows):
        pulled = tuple(before[(src + 1) % n] for src in range(n))
        for dest, glyph in dict.fromkeys(following):
            if glyph in by_glyph:
                allowed[dest] &= [slot == by_glyph[glyph] for slot in pulled]
            else:
                allowed[dest] &= [slot not in by_slot for slot in pulled]
                terms.append((dest, glyph, window))
    detail = dict(held_rows=sorted(held), fixed_prefix_reads=reads, anchor_conflicts=conflicts,
                  supplied_occurrences=sum(body.count(target) for body in packet["crib"]),
                  fixed_occurrences=len(windows), following_reads=sum(len(tail) for _, tail in windows),
                  occurrences_with_following_read=sum(bool(tail) for _, tail in windows),
                  anchored_glyphs=len(by_glyph))
    return Problem(n, 4 if target else 0, allowed,
                   np.asarray([before for before, _ in windows], dtype=np.intc).reshape((-1, n)),
                   np.asarray(terms, dtype=np.intc).reshape((-1, 3)), detail)


class Enumerator:
    def __init__(self, library):
        self.call = ctypes.CDLL(str(library)).rg1797_rows
        ints = np.ctypeslib.ndpointer(np.intc, flags="C_CONTIGUOUS")
        int_pointer = ctypes.POINTER(ctypes.c_int)
        octets = np.ctypeslib.ndpointer(np.uint8, flags="C_CONTIGUOUS")
        self.call.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int, octets, ints, ints,
                              ctypes.c_int, int_pointer]
        self.call.restype = ctypes.c_int

    def list(self, problem, limit=CAP):
        start = process_time()
        if problem.detail["anchor_conflicts"]:
            count, rows = 0, []
        else:
            out = np.empty((limit, problem.n), dtype=np.intc)
            count = self.call(problem.n, problem.width, limit, problem.allowed, problem.states,
                              problem.terms, len(problem.terms),
                              out.ctypes.data_as(ctypes.POINTER(ctypes.c_int)))
            if count < 0:
                raise ValueError("Invalid W4 enumeration bounds")
            rows = out[:count].tolist() if count <= limit else None
        return rows, dict(**problem.detail, status="TRUNCATED" if rows is None else "COMPLETE",
                          list_size=count if rows is not None else None,
                          list_size_lower_bound=count, cpu_seconds=round(process_time() - start, 6))

    def count(self, problem):
        if problem.detail["anchor_conflicts"]:
            return 0
        # Even the unrestricted 83-card width-four domain fits in a signed int.
        return self.call(problem.n, problem.width, 2**31 - 1, problem.allowed, problem.states,
                         problem.terms, len(problem.terms), None)


def build(path):
    subprocess.run(["clang++", "-O3", "-std=c++17", "-Wall", "-Wextra", "-dynamiclib",
                    str(SOURCE), "-o", str(Path(path))], check=True, timeout=120)


def generate(packet, selected, native):
    """Create one extra rankings file, leaving every original proposal intact."""
    rankings, diagnostics = [], {}
    for x in range(packet["a"]):
        held = common_held(packet, selected, x)
        values, diagnostics[x] = native.list(constraints(packet, held, x))
        rankings.append(values or [])
    return dict(rankings=rankings), diagnostics
