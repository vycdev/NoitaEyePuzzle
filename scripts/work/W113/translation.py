"""Cyclic subset classes and an independent search over explicit translates."""

from functools import lru_cache
from itertools import combinations


popcount = getattr(int, "bit_count", lambda mask: bin(mask).count("1"))


def members(mask):
    while mask:
        low_bit = mask & -mask
        yield low_bit.bit_length() - 1
        mask ^= low_bit


def rotate(mask, shift, modulus):
    shift %= modulus
    return ((mask << shift) | (mask >> (modulus - shift))) & ((1 << modulus) - 1)


@lru_cache(maxsize=100_000)
def canonical(subset, modulus):
    """The least sorted translate must send one member to zero."""
    return min(tuple(sorted((value - anchor) % modulus for value in subset))
               for anchor in subset)


@lru_cache(maxsize=1024)
def subset_classes(complement, size, modulus):
    return frozenset(canonical(subset, modulus)
                     for subset in combinations(members(complement), size))


def common_class(complements, size, modulus):
    """Return one class of size k that occurs in every phase, if it exists."""
    ordered = sorted(complements, key=popcount)
    if popcount(ordered[0]) < size:
        return None
    shared = subset_classes(ordered[0], size, modulus)
    for complement in ordered[1:]:
        shared = shared.intersection(subset_classes(complement, size, modulus))
        if not shared:
            return None
    return min(shared)


@lru_cache(maxsize=4096)
def translates(mask, modulus):
    """Compute translates by bit cycling without enumerating any subsets."""
    all_translates = {mask}
    for _ in range(1, modulus):
        mask = ((mask << 1) & ((1 << modulus) - 1)) | (mask >> (modulus - 1))
        all_translates.add(mask)
    return all_translates


def direct_match(complements, size, modulus):
    """Anchor a whole phase and keep all feasible translated intersections."""
    anchor, *others = sorted(complements, key=popcount)
    if popcount(anchor) < size:
        return False
    feasible = {anchor}
    for complement in others[:-1]:
        feasible = {left & right for left in feasible
                    for right in translates(complement, modulus)
                    if popcount(left & right) >= size}
        if not feasible:
            return False
    return any(popcount(left & right) >= size for left in feasible
               for right in translates(others[-1], modulus))


def replay_witness(occupied, pattern, modulus):
    """Reconstruct shifts from a class and verify the occupied unions."""
    omissions = sum(1 << rank for rank in pattern)
    shifts = [next(shift for shift in range(modulus)
                   if not rotate(phase, shift, modulus) & omissions)
              for phase in occupied]
    shifted_union = 0
    for phase, shift in zip(occupied, shifts):
        shifted_union |= rotate(phase, shift, modulus)
    assert not shifted_union & omissions
    return {"omissions": list(pattern), "phase_shifts": shifts,
            "occupied_union_size": popcount(shifted_union),
            "all_omitted_ranks": list(members(((1 << modulus) - 1) ^ shifted_union))}
