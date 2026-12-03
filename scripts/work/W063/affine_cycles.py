"""Test cycle and quotient restrictions implied by W005's generated group."""

import itertools
import json
import math
import random
import time
from collections import Counter, defaultdict
from functools import lru_cache

import blocks
import replay
from localize import ORDER, RECEIPTS, shape, shape_shuffle
from run import PASSAGES, all_partial_permutations, assess, positive_controls, w005


PLANT_SEED = 20261203463
NULL_SEED = 20261203563
DEPTH = 4


def primitive_logs(prime):
    for candidate in range(2, prime):
        powers = tuple(pow(candidate, e, prime) for e in range(prime - 1))
        if len(set(powers)) == prime - 1:
            return candidate, {x: e for e, x in enumerate(powers)}, powers
    raise ValueError(f"No primitive root for {prime}")


def multiplicative_order(n, prime):
    return next(e for e in range(1, prime) if pow(n, e, prime) == 1)


def sorted_shape(*parts):
    return tuple(sorted(itertools.chain.from_iterable(parts)))


def analytic_types(slope, bit):
    if not bit:
        if slope == 1:
            options = ((41,), (1,) * 41)
            return {sorted_shape((1,), a, b) for a, b in itertools.product(options, repeat=2)}
        size = multiplicative_order(slope, 41)
        return {sorted_shape((1, 1, 1), (size,) * (80 // size))}
    squared_slope = slope * slope % 41
    if squared_slope == 1:
        return {(1, 82), (1,) + (2,) * 41}
    size = multiplicative_order(squared_slope, 41)
    return {(1, 2) + (2 * size,) * (40 // size)}


def orbit_type(image):
    unseen = set(range(len(image)))
    sizes = []
    while unseen:
        start = unseen.pop()
        x, length = image[start], 1
        while x != start:
            unseen.remove(x)
            x, length = image[x], length + 1
        sizes.append(length)
    return tuple(sorted(sizes))


def audit_group(keys, images):
    root83, log83, powers83 = primitive_logs(83)
    root41, _, powers41 = primitive_logs(41)
    primitive_parameters = {}
    for (n, a), image in zip(keys, images):
        assert image[0] == 0
        shifts = []
        bit = log83[image[1]] % 2
        for side in (0, 1):
            output_side = side ^ bit
            exponent = log83[image[powers83[side]]]
            assert exponent % 2 == output_side
            shift = exponent // 2
            shifts.append(shift)
            assert all(
                image[powers83[side + 2 * t]]
                == powers83[output_side + 2 * ((n * t + shift) % 41)]
                for t in range(41)
            )
        primitive_parameters[n, a] = bit, shifts
    bit, shifts = primitive_parameters[1, 2]
    assert bit == 0 and shifts[0] != 0 and shifts[1] == 0
    swap = next(key for key, (bit, _) in primitive_parameters.items() if key[0] == 1 and bit)
    assert {n for n, _ in primitive_parameters} == set(range(1, 41))

    # Distinct tuples give distinct group elements by evaluating at t=0 and 1.
    catalog = {}
    generated = 0
    for e, slope in enumerate(powers41):
        for bit in (0, 1):
            expected = analytic_types(slope, bit)
            measured = set()
            for shift0, shift1 in itertools.product(range(41), repeat=2):
                image = (0,) + tuple(
                    1 + 41 * (side ^ bit) + (slope * t + shift) % 41
                    for side, shift in enumerate((shift0, shift1)) for t in range(41)
                )
                measured.add(orbit_type(image))
                generated += 1
            assert measured == expected
            catalog[bit, e] = expected
    assert generated == 134480
    assert all(sum(cycle_type) == ORDER for types in catalog.values() for cycle_type in types)
    return catalog, {
        "root83": root83, "root41": root41, "verified_W005_maps": len(keys),
        "one_side_translation": [1, 2], "translation_step": shifts[0],
        "slope_one_swap": swap, "enumerated_group_elements": generated,
        "checked_quotient_cells": len(catalog),
        "cycle_types": len(set.union(*catalog.values())),
    }


def remove_cycles(available, fixed):
    residual = list(available)
    for size in fixed:
        if size not in residual:
            return None
        residual.remove(size)
    return tuple(size for size in residual if size > 1)


@lru_cache(maxsize=100000)
def items_into_cycles(paths, capacities):
    if not paths:
        return True
    if not capacities or paths[-1] > capacities[-1] or sum(paths) > sum(capacities):
        return False
    item = paths[-1]
    for size in set(capacities):
        if size < item:
            continue
        remaining = list(capacities)
        remaining.remove(size)
        if size - item >= 2:
            remaining.append(size - item)
        if items_into_cycles(paths[:-1], tuple(sorted(remaining))):
            return True
    return False


def bin_fills(counts, capacity, index=0):
    if index == len(counts):
        yield ()
        return
    size, quantity = counts[index]
    for fill in range(min(quantity, capacity // size) + 1):
        for tail in bin_fills(counts, capacity - size * fill, index + 1):
            yield (fill,) + tail


@lru_cache(maxsize=100000)
def cycles_for_items(counts, capacities):
    if not counts:
        return True
    if not capacities or counts[-1][0] > capacities[-1]:
        return False
    if sum(length * count for length, count in counts) > sum(capacities):
        return False
    for fill in bin_fills(counts, capacities[-1]):
        remaining = tuple((length, count - used) for (length, count), used in zip(counts, fill)
                          if count != used)
        if cycles_for_items(remaining, capacities[:-1]):
            return True
    return False


@lru_cache(maxsize=100000)
def fits(paths, fixed, available):
    capacities = remove_cycles(available, fixed)
    if capacities is None:
        return False
    primary = items_into_cycles(paths, capacities)
    audit = cycles_for_items(tuple(sorted(Counter(paths).items())), capacities)
    assert primary == audit
    return primary


def toy_pack_oracle():
    types = set()
    completions = defaultdict(set)
    for image in itertools.permutations(range(5)):
        complete_shape = orbit_type(image)
        types.add(complete_shape)
        singletons = tuple(i for i, x in enumerate(image) if x == i)
        for bitset in range(1 << 5):
            arrow = tuple((i, x) for i, x in enumerate(image) if (bitset >> i) & 1)
            for zero in (None,) + singletons:
                completions[arrow, zero].add(complete_shape)
    trials = 0
    for arrow in all_partial_permutations(5):
        paths, cycles = map(tuple, shape(arrow))
        for zero in (None,) + blocks.zero_candidates(5, (arrow,)):
            fixed = ((1,) + cycles) if zero is not None and (zero, zero) not in arrow else cycles
            inferred = {cycle_type for cycle_type in types if fits(paths, fixed, cycle_type)}
            assert inferred == completions[arrow, zero]
            trials += 1
    return trials


def word_tables(packet):
    count = len(packet)
    steps = tuple(step for i in range(1, count + 1) for step in (i, -i))
    maps = {}
    for i, arrow in enumerate(packet, 1):
        maps[i] = dict(arrow)
        maps[-i] = {y: x for x, y in arrow}

    def extend(word, partial):
        if word:
            yield word, partial
        if len(word) == DEPTH:
            return
        for step in steps:
            if not word or step != -word[-1]:
                following = tuple((start, maps[step][x]) for start, x in partial if x in maps[step])
                yield from extend(word + (step,), following)

    for word, partial in extend((), tuple((i, i) for i in range(ORDER))):
        direct = []
        for start in range(ORDER):
            x = start
            for step in word:
                if x not in maps[step]:
                    break
                x = maps[step][x]
            else:
                direct.append((start, x))
        assert tuple(direct) == partial
        exponents = [0] * count
        for step in word:
            exponents[abs(step) - 1] += 1 if step > 0 else -1
        paths, cycles = map(tuple, shape(partial))
        fixed_labels = frozenset(x for x, y in partial if x == y)
        yield word, tuple(exponents), paths, cycles, fixed_labels


def cell_constraints(catalog, tables, zero, mode, cache):
    unrestricted = (1 << 40) - 1
    restrictions = {}
    for _, exponents, paths, cycles, fix_labels in tables:
        bit = sum(b * exponent for b, exponent in zip(mode, exponents)) % 2
        fixed = cycles if zero in fix_labels else (1,) + cycles
        signature = paths, fixed, bit
        if signature not in cache:
            cache[signature] = sum(
                1 << e for e in range(40)
                if any(fits(paths, fixed, cycle_type) for cycle_type in catalog[bit, e])
            )
        allowed = cache[signature]
        if allowed != unrestricted:
            normalized = tuple(exponent % 40 for exponent in exponents)
            restrictions[normalized] = restrictions.get(normalized, unrestricted) & allowed
    return tuple(sorted(restrictions.items(), key=lambda row: (bin(row[1]).count("1"), row[0])))


@lru_cache(maxsize=4096)
def quotient_witness(size, constraints):
    if any(not mask for _, mask in constraints):
        return None
    for assignment in itertools.product(range(40), repeat=size):
        if all((mask >> (sum(a * e for a, e in zip(assignment, powers)) % 40)) & 1
               for powers, mask in constraints):
            return assignment
    return None


@lru_cache(maxsize=4096)
def replay_quotient(size, constraints, root41):
    # Evaluate the laws multiplicatively in F41 in a different search order.
    powers = tuple(pow(root41, e, 41) for e in range(40))
    laws = []
    for word_powers, mask in constraints:
        acceptable = {value for i, value in enumerate(powers) if (mask >> i) & 1}
        if not acceptable:
            return False
        laws.append((tuple({n: pow(n, e, 41) for n in powers} for e in word_powers), acceptable))
    for candidate in itertools.product(range(40, 0, -1), repeat=size):
        if all(math.prod(column[n] for n, column in zip(candidate, columns)) % 41 in acceptable
               for columns, acceptable in laws):
            return True
    return False


def screen(catalog, root41, packet, planted=None):
    cells, _, _ = assess(ORDER, packet)
    viable = [key for key, (_, count) in cells.items() if count]
    if not viable:
        assert planted is None
    tables = tuple(word_tables(packet)) if viable else ()
    outcomes = []
    bottlenecks = set()
    cache = {}
    for zero, mode in viable:
        constraints = cell_constraints(catalog, tables, zero, mode, cache)
        possible = quotient_witness(len(packet), constraints)
        assert (possible is not None) == replay_quotient(len(packet), constraints, root41)
        outcomes.append({"zero": zero, "mode": mode, "retained": possible is not None,
                         "merged_constraints": len(constraints)})
        if possible is None:
            bottlenecks.update((power, mask) for power, mask in constraints if not mask)
        if planted and (zero, mode) == planted[:2]:
            known_slopes = planted[2]
            for _, exponents, paths, cycles, labels in tables:
                bit = sum(b * exponent for b, exponent in zip(mode, exponents)) % 2
                e = sum(a * b for a, b in zip(exponents, known_slopes)) % 40
                fixed = cycles if zero in labels else (1,) + cycles
                assert any(fits(paths, fixed, cycle_type) for cycle_type in catalog[bit, e])
            assert possible is not None
    assert planted is None or planted[:2] in viable
    size = len(packet)
    words = sum(2 * size * (2 * size - 1) ** (k - 1) for k in range(1, DEPTH + 1))
    assert not tables or len(tables) == words
    return {
        "declared_words": words,
        "evaluated_words": len(tables),
        "nonempty_words": sum(bool(paths or cycles) for _, _, paths, cycles, _ in tables),
        "block_cells": len(viable),
        "cycle_quotient_cells": sum(row["retained"] for row in outcomes),
        "cells": outcomes,
        "empty_slope_intersections": sorted(bottlenecks),
    }


def main():
    started = time.perf_counter()
    primary = json.loads((RECEIPTS / "block_invariant.json").read_text())
    local = json.loads((RECEIPTS / "localize.json").read_text())
    packet, _, _ = replay.extract(primary["input"]["chart_in_rank_order"])
    keys, images, _ = w005.census()
    catalog, group = audit_group(keys, images)
    root41, logs41, _ = primitive_logs(41)
    toy_checks = toy_pack_oracle()
    supports = [tuple(sorted(x for x, _ in arrow)) for arrow in packet]
    plants = positive_controls(supports, keys, images, seed=PLANT_SEED)
    rng = random.Random(NULL_SEED)
    subsets = []
    for row in local["subsets"]:
        if not row["maximal_compatible"]:
            continue
        passages = row["passages"]
        indices = tuple(PASSAGES.index(p) for p in passages)
        subset = tuple(packet[i] for i in indices)
        control_counts = []
        for plant in plants:
            mode = tuple(plant["planted_mode"][i] for i in indices)
            slopes = tuple(sum(logs41[n] for n, _ in plant["factors"][i]) % 40 for i in indices)
            planted = plant["planted_zero"], mode, slopes
            result = screen(catalog, root41, tuple(plant["arrows"][i] for i in indices), planted)
            control_counts.append(result["cycle_quotient_cells"])
        null_counts = []
        for _ in range(32):
            test = screen(catalog, root41, shape_shuffle(subset, rng))
            null_counts.append([test["block_cells"], test["cycle_quotient_cells"]])
        subsets.append({
            "passages": passages, "plant_cell_counts": control_counts, "null_cell_counts": null_counts,
            "eye": screen(catalog, root41, subset),
        })
    output = {"group": group, "toy_pack_checks": toy_checks, "subsets": subsets,
              "plant_seed": PLANT_SEED, "null_seed": NULL_SEED,
              "seconds": time.perf_counter() - started}
    (RECEIPTS / "affine_cycles.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps({"group": group, "toy_pack_checks": toy_checks, "seconds": output["seconds"],
                      "eye": [(r["passages"], r["eye"]["block_cells"],
                               r["eye"]["cycle_quotient_cells"]) for r in subsets]}))


if __name__ == "__main__":
    main()
