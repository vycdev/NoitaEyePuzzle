"""Exact catalogue feasibility for cropped three-row coordinate blocks."""

from dataclasses import dataclass
from functools import cache
from itertools import product
from time import process_time


def count_bits(mask):
    return bin(mask).count("1")


class Capped(Exception):
    """The aggregate process CPU budget has expired."""


class Budget:
    def __init__(self, seconds):
        self.started = process_time()
        self.seconds = seconds

    def elapsed(self):
        return process_time() - self.started

    def check(self):
        if self.elapsed() >= self.seconds:
            raise Capped


@dataclass(frozen=True)
class Offset:
    phase: int
    complete: int
    forced: int
    partial: tuple[int, ...]


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit
        mask ^= bit


@cache
def domain(pattern, radix):
    choices = (range(radix) if digit is None else (digit,) for digit in pattern)
    return sum(1 << ((a * radix + b) * radix + c) for a, b, c in product(*choices))


def project(digits, width, phase, radix=5):
    span = 3 * width
    complete = boundary = 0
    partial = set()
    for block in range(0, phase + len(digits), span):
        start = block - phase
        stop = start + span
        if start >= 0 and stop <= len(digits):
            rows = (
                digits[start + row * width:start + (row + 1) * width]
                for row in range(3)
            )
            for a, b, c in zip(*rows):
                complete |= 1 << ((a * radix + b) * radix + c)
            continue

        for column in range(width):
            indices = (start + column + row * width for row in range(3))
            pattern = tuple(digits[i] if 0 <= i < len(digits) else None for i in indices)
            known = sum(digit is not None for digit in pattern)
            if known == 3:
                boundary |= domain(pattern, radix)
            elif known:
                partial.add(domain(pattern, radix))
    return Offset(phase, complete, complete | boundary, tuple(sorted(partial)))


def untied_domains(partial, forced):
    # A smaller surviving domain makes each domain containing it redundant.
    uncovered = sorted({d for d in partial if not d & forced}, key=lambda d: (count_bits(d), d))
    minimal = []
    for domain_mask in uncovered:
        if all(d & domain_mask != d for d in minimal):
            minimal.append(domain_mask)
    return tuple(minimal)


def disjoint_count(domains):
    used = count = 0
    for domain_mask in domains:
        if not domain_mask & used:
            count += 1
            used |= domain_mask
    return count


def complete_catalogue(uncovered, slots, budget, counts):
    """Find a minimum-cap hitting set for the remaining boundary domains."""

    @cache
    def visit(needed, available):
        budget.check()
        counts["completion_nodes"] += 1
        if not needed:
            return 0
        if disjoint_count(needed) > available:
            return None
        # Candidates with the same residual obligations are interchangeable.
        branches = {}
        for word in bits(needed[0]):
            rest = tuple(d for d in needed if not d & word)
            branches.setdefault(rest, word)
        for rest, word in sorted(branches.items(), key=lambda entry: (len(entry[0]), entry[1])):
            found = visit(rest, available - 1)
            if found is not None:
                return found | word
        return None

    return visit(uncovered, slots)


def solve(offsets_by_body, cap, budget):
    """Return one joint phase/catalogue witness, or an exact rejection."""
    counts = dict(offset_nodes=0, union_prunes=0, domain_prunes=0, completion_nodes=0)
    full_ok = [[candidate for candidate in body if count_bits(candidate.complete) <= cap]
               for body in offsets_by_body]
    forced_ok = [[candidate for candidate in body if count_bits(candidate.forced) <= cap]
                 for body in full_ok]
    counts["complete_survivors"] = [len(body) for body in full_ok]
    counts["forced_survivors"] = [len(body) for body in forced_ok]
    if not all(forced_ok):
        return None, counts

    order = sorted(range(len(forced_ok)), key=lambda i: (len(forced_ok[i]), i))
    phases = [0] * len(forced_ok)

    def branch(depth, forced, missing):
        budget.check()
        counts["offset_nodes"] += 1
        if depth == len(order):
            extras = complete_catalogue(missing, cap - count_bits(forced), budget, counts)
            if extras is None:
                return None
            catalogue = [word.bit_length() - 1 for word in bits(forced | extras)]
            return {"phases": phases[:], "catalogue": catalogue or [0]}

        body_index = order[depth]
        for candidate in forced_ok[body_index]:
            union = forced | candidate.forced
            slots = cap - count_bits(union)
            if slots < 0:
                counts["union_prunes"] += 1
                continue
            # Keep all unsatisfied domains for exact branching at a leaf. Later
            # forced words may cover them, so use the lower bound on the final
            # catalogue's capacity, even before choosing the remaining phases.
            uncovered = untied_domains(missing + candidate.partial, union)
            if disjoint_count(uncovered) > slots:
                counts["domain_prunes"] += 1
                continue
            phases[body_index] = candidate.phase
            witness = branch(depth + 1, union, uncovered)
            if witness is not None:
                return witness
        return None

    return branch(0, 0, ()), counts
