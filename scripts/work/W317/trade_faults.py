"""Exact affine-parent trade aliases with coordinate faults and clean reserves."""

import argparse
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import product
from time import process_time

from common import DIRECTIONS, FIT, HELD, P, RESULTS, TRADE, CpuCap, charts, cpu_cap, read_json, repair_cells, write_json
from fit import solve_packet
from protocol import relabel
from w317_replay import independent_census, literal, rename

CAP = 600
AFFINE_AXES = (1, 2)
TRUE_CHART = (0, 82)
RESERVE = tuple(z for z in HELD if z not in FIT)
SAMPLE = FIT + RESERVE
FAULT_COUNT = 4*len(FIT)
FULL = (1 << FAULT_COUNT) - 1
MENU = ('inputs_chart_supplied', 'inputs_supplied', 'chart_supplied', 'joint')
MASK_BYTES = 6


def assert_trade(edits):
    assert len({(x, y) for x, y, _ in edits}) == len(edits) == 40
    incidence = Counter()
    for x, y, z in edits:
        old = (x+y) % P
        assert z != old
        for axis, key in enumerate((x, y)):
            incidence[axis, key, z] += 1
            incidence[axis, key, old] -= 1
    assert all(v == 0 for v in incidence.values())


def forward_samples(axis, edits, nominal):
    for dx, dy in product(range(P), repeat=2):
        transformed = {((x+dx) % P, (y+dy) % P): (z+dx+dy) % P for x, y, z in edits}
        yield (dx, dy), tuple(transformed.get((x, axis*y % P), z) for (x, y), z in zip(SAMPLE, nominal))


def inverse_samples(axis, edits, nominal):
    bank = {(x, y): (z-x-y) % P for x, y, z in edits}
    variants = defaultdict(dict)
    for i, (x, y) in enumerate(SAMPLE):
        u, v = x, axis*y % P
        for (a, b), delta in bank.items():
            translation = (u-a) % P, (v-b) % P
            variants[translation][i] = (u+v+delta) % P
    for shift in product(range(P), repeat=2):
        mapped = list(nominal)
        for i, z in variants.get(shift, {}).items():
            mapped[i] = z
        yield shift, tuple(mapped)


def chart_replayable(normalized, raw):
    swap = next(((a, b) for a, b in zip(normalized, raw) if a != b), None)
    if swap is None:
        return True
    x, y = swap
    return all((y if z == x else x if z == y else z) == target for z, target in zip(normalized, raw))


def all_parent_repairs(nominal, axis):
    fit = nominal[:len(FIT)]
    shifts = (1, -1, axis, -axis)

    def adjust(word, site, delta):
        return word[:site] + ((word[site]+delta) % P,) + word[site+1:]

    alternatives = []
    for k in range(FAULT_COUNT):
        site, direction = divmod(k, 4)
        reported = adjust(fit, site, shifts[direction])
        candidates = set([reported, *(adjust(reported, i, delta) for i in range(len(fit)) for delta in shifts)])
        alternatives.append(candidates)
    return alternatives


def primary_checker(nominal, axis):
    fit, held = nominal[:len(FIT)], nominal[len(FIT):]
    repairs = all_parent_repairs(nominal, axis)

    @lru_cache(maxsize=None)
    def score(raw, with_held):
        disclosed, expected = (raw, nominal) if with_held else (raw[:len(fit)], fit)
        decoded = relabel(disclosed, TRUE_CHART)
        limit = decoded[:len(fit)]
        held_ok = not with_held or decoded[len(fit):] == held
        exact_known = FULL if decoded == expected else 0
        exact_uncertain = FULL if chart_replayable(expected, disclosed) else 0
        repair_known = repair_uncertain = 0
        suffix = held if with_held else ()
        for fault, possibilities in enumerate(repairs):
            if held_ok and limit in possibilities:
                repair_known |= 1 << fault
            if any(chart_replayable(word + suffix, disclosed) for word in possibilities):
                repair_uncertain |= 1 << fault
        return exact_known, exact_uncertain, repair_known, repair_uncertain

    return score


def independent_checker(nominal, axis):
    deltas = (1, P-1, axis, -axis % P)

    @lru_cache(maxsize=None)
    def repaired_mask(differences):
        if not differences:
            return FULL
        if len(differences) > 2:
            return 0
        if len(differences) == 1:
            (site, delta), = differences
            return sum(1 << (4*site+j) for j, v in enumerate(deltas)
                       if (delta-v) % P in (0, *deltas))
        output = 0
        for (i, diff), (_, other) in (differences, differences[::-1]):
            if other in deltas:
                output |= sum(1 << (4*i+j) for j, v in enumerate(deltas) if diff == v)
        return output

    @lru_cache(maxsize=None)
    def score(raw, with_held):
        disclosed, expected = (raw, nominal) if with_held else (raw[:len(FIT)], nominal[:len(FIT)])
        exact_known = exact_uncertain = repair_known = repair_uncertain = 0
        distinct = {}
        for swap in charts(P):
            decoded = tuple(rename(swap, z) for z in disclosed)
            distinct[decoded] = distinct.get(decoded, False) or swap == TRUE_CHART
        for decoded, known_chart in distinct.items():
            if with_held and decoded[len(FIT):] != expected[len(FIT):]:
                continue
            differences = tuple((i, (a-b) % P) for i, (a, b) in enumerate(zip(decoded, expected)) if a != b)
            mask = repaired_mask(differences)
            repair_uncertain |= mask
            exact_uncertain |= 0 if differences else FULL
            if known_chart:
                repair_known |= mask
                exact_known |= 0 if differences else FULL
        return exact_known, exact_uncertain, repair_known, repair_uncertain

    return score


def tally(tally_here, raw_fit, raw_held, universe):
    def popcount(mask):
        return bin(mask & universe).count('1')

    tally_here['settings'] += popcount(FULL)
    for j, name in enumerate(MENU):
        tally_here[f'fit_{name}'] += popcount(raw_fit[j])
        tally_here[f'reserve_{name}'] += popcount(raw_held[j])
    tally_here['fit_coordinate_only_increment'] += popcount(raw_fit[3] & ~raw_fit[1])
    tally_here['reserve_coordinate_only_increment'] += popcount(raw_held[3] & ~raw_held[1])
    tally_here['fit_chart_only_increment'] += popcount(raw_fit[3] & ~raw_fit[2])
    tally_here['reserve_chart_only_increment'] += popcount(raw_held[3] & ~raw_held[2])


def audit_alias(axis, sample, shift, mask, raw, edits, verified):
    k = (mask & -mask).bit_length() - 1
    fault, direction = divmod(k, 4)
    reported = repair_cells(FIT, 1 + k, P)
    primary = solve_packet(reported, raw[:len(FIT)], RESERVE)
    independent = independent_census(reported, raw[:len(FIT)], RESERVE)
    assert primary['tables'] == independent['tables'] and primary['forecasts'] == independent['forecasts']
    candidate = (0, axis, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0)
    repairs = dict(dict(primary['tables'])[candidate])
    exact_repair = 1 + 4*fault + (direction ^ 1)
    normalized_reserve = tuple((x + axis*y) % P for x, y in RESERVE)
    viable = {r: [i for i in indices
                  if not verified or relabel(normalized_reserve, charts(P)[i]) == raw[len(FIT):]]
              for r, indices in repairs.items()}
    assert any(viable.values()) and not viable.get(exact_repair)
    assert all(literal(candidate, x, y) == (x + axis*y) % P for x in range(P) for y in range(P))
    dx, dy = shift
    moved = {((a+dx) % P, (b+dy) % P): (z+dx+dy) % P for a, b, z in edits}
    trade = [[moved.get((x, axis*y % P), (x+axis*y) % P) for y in range(P)] for x in range(P)]
    assert sum(trade[x][y] != (x+axis*y) % P for x in range(P) for y in range(P)) == 40
    assert all(len(set(line)) == P for direction in (trade, zip(*trade)) for line in direction)
    assert tuple(trade[x][y] for x, y in SAMPLE) == sample
    return {'shift': shift, 'site': fault, 'direction': DIRECTIONS[k % 4],
            'raw_packet': raw, 'false_parent_repair_chart_pairs': sum(map(len, repairs.values())),
            'fit_and_reserve_under_some_parent_chart': any(
                relabel(tuple((x + axis*y) % P for x, y in RESERVE), charts(P)[index]) == raw[len(FIT):]
                for group in repairs.values() for index in group),
            'all_cubic_tables': len(primary['tables'])}


def do_axis(axis, route, edits, budget):
    nominal = tuple((x+axis*y) % P for x, y in SAMPLE)
    start = process_time()
    digest = sha256()
    groups = {name: Counter() for name in ('fit_visible', 'fit_invisible', 'fault_on_change', 'fault_elsewhere')}
    sequence = forward_samples(axis, edits, nominal) if route == 'primary' else inverse_samples(axis, edits, nominal)
    score = primary_checker(nominal, axis) if route == 'primary' else independent_checker(nominal, axis)
    raw_nominal = relabel(nominal, TRUE_CHART)
    assert score(raw_nominal, False) == score(raw_nominal, True) == (FULL, FULL, FULL, FULL)
    examples = {}
    closed = 0
    capped = False
    try:
        with cpu_cap(budget):
            for shift, sample in sequence:
                raw = relabel(sample, TRUE_CHART)
                fit = score(raw, False)
                verified = score(raw, True)
                contact = [i for i in range(len(FIT)) if sample[i] != nominal[i]]
                on_change = sum(15 << (4*i) for i in contact)
                assert all(a & ~b == 0 for a, b in zip(verified, fit))
                assert fit[0] & ~fit[1] == fit[2] & ~fit[3] == fit[1] & ~fit[3] == 0
                digest.update(bytes(sample))
                for mask in (*fit, *verified):
                    digest.update(mask.to_bytes(MASK_BYTES, 'little'))
                tally(groups['fit_visible' if contact else 'fit_invisible'], fit, verified, FULL)
                tally(groups['fault_on_change'], fit, verified, on_change)
                tally(groups['fault_elsewhere'], fit, verified, FULL ^ on_change)
                for key, masks in (('new_fit', fit), ('new_after_reserve', verified)):
                    if contact and key not in examples and (mask := masks[3] & ~masks[1]):
                        examples[key] = (sample, shift, mask, raw)
                closed += 1
    except CpuCap:
        capped = True
    if not capped:
        assert closed == P*P
    if route == 'primary':
        examples = {key: audit_alias(axis, *record, edits, verified=(key == 'new_after_reserve'))
                    for key, record in examples.items()}
    else:
        examples = {key: record[1] for key, record in examples.items()}
    return {'axis': axis, 'closed_translations': closed, 'cap': capped, 'masks_sha256': digest.hexdigest(),
            'counts': groups, 'examples': examples, 'cpu_seconds': round(process_time() - start, 6),
            'scored_word_masks': score.cache_info().currsize}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('route', choices=('primary', 'independent'))
    route = parser.parse_args().route
    start = process_time()
    edits = tuple(map(tuple, read_json(TRADE)['trade']))
    assert_trade(edits)
    result = []
    for axis in AFFINE_AXES:
        left = CAP - (process_time()-start)
        if left <= 0:
            break
        result.append(do_axis(axis, route, edits, left))
        write_json(RESULTS / f'trade_faults_{route}.json', result)
        print(f'{route}: x+{axis}y completed {result[-1]["closed_translations"]} translations '
              f'in {result[-1]["cpu_seconds"]:.3f} CPU s', flush=True)


if __name__ == '__main__':
    main()
