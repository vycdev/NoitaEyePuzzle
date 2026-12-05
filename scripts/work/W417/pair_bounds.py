"""Two-body palette compatibility for shared independent staircase-site shifts."""

import itertools
import json
import random
import sys
import time
from collections import Counter
from functools import lru_cache, reduce
from operator import and_

import site_bounds
import support
import trial
import pair_batches


MOD = trial.MOD
CAP = 750
DOMAIN = (1 << MOD) - 1
PALETTES = (
    frozenset(range(40)),
    frozenset(range(30)) | {trial.ALPHABET.index(mark) for mark in ".,;:!?-'\"()"},
)
PALETTE_NAMES = ("first_40", "letters_space_and_punctuation_41")
PAIRS = tuple(itertools.combinations(range(len(trial.NAMES)), 2))
ZERO = (0, 0)


def allowed_by_rank(palette, modulus=MOD):
    return tuple(sum(1 << ((rank - letter) % modulus) for letter in palette)
                 for rank in range(modulus))


ALLOWED = tuple(allowed_by_rank(palette) for palette in PALETTES)


def loss(observations, allowed):
    """Track offsets covering at least j inputs with a bitset for each j."""
    at_least = [DOMAIN] + [0] * len(observations)
    for i, rank in enumerate(observations, 1):
        hits = allowed[rank]
        for covered in range(i, 0, -1):
            at_least[covered] |= at_least[covered - 1] & hits
    kept = next(covered for covered in range(len(observations), -1, -1) if at_least[covered])
    return len(observations) - kept


def brute_loss(observations, palette):
    return min(sum((value - shift) % MOD not in palette for value in observations)
               for shift in range(MOD))


def same_union(left, right):
    return all(a & b for a, b in zip(left, right))


def relative_bits(left, right, modulus=MOD):
    domain = (1 << modulus) - 1
    possible = tuple(range(modulus))
    for a, b in zip(left, right):
        if not a or not b:
            return frozenset()
        if a == domain or b == domain:
            continue
        possible = tuple(
            delta for delta in possible
            if a & ((b >> delta) | (b << (modulus - delta))) & domain
        )
        if not possible:
            break
    return frozenset(possible)


def relative_sets(left, right, modulus=MOD):
    possible = set(range(modulus))
    for a, b in zip(left, right):
        ranks_a = [offset for offset in range(modulus) if a & (1 << offset)]
        ranks_b = [offset for offset in range(modulus) if b & (1 << offset)]
        possible.intersection_update({(x - y) % modulus for x in ranks_b for y in ranks_a})
        if not possible:
            break
    return frozenset(possible)


def rotate(mask, offset):
    offset %= MOD
    return ((mask << offset) | (mask >> (MOD - offset))) & DOMAIN


def bits(mask):
    while mask:
        least = mask & -mask
        yield least.bit_length() - 1
        mask ^= least


@lru_cache(maxsize=65536)
def normalized(mask):
    """Canonical cyclic mask and the shift that restores its original position."""
    return min((rotate(mask, -position), position) for position in bits(mask))


@lru_cache(maxsize=65536)
def canonical_differences(a, b, audit):
    possible = 0
    for offset in bits(a):
        possible |= rotate(b, -offset)
        if possible == DOMAIN:
            break
    if audit:
        direct = {(right - left) % MOD for left in bits(a) for right in bits(b)}
        assert possible == sum(1 << delta for delta in direct)
    return possible


def cached_relative_mask(left, right, audit):
    possible = DOMAIN
    for a, b in zip(left, right):
        if a == DOMAIN or b == DOMAIN:
            continue
        a_shape, a_offset = normalized(a)
        b_shape, b_offset = normalized(b)
        allowed = canonical_differences(a_shape, b_shape, audit)
        if allowed != DOMAIN:
            possible &= rotate(allowed, b_offset - a_offset)
        if not possible:
            break
    return possible


def tiny_controls():
    rng = random.Random(20261207417 ^ 7)
    compatible = 0
    for case in range(96):
        modulus = 5 if case % 2 == 0 else 7
        domain = (1 << modulus) - 1
        left, right = [
            tuple(rng.randrange(domain + 1) for _ in range(1 + case % 5))
            for _ in range(2)
        ]
        direct = relative_sets(left, right, modulus)
        assert direct == relative_bits(left, right, modulus)
        assert same_union(left, right) == (0 in direct)
        compatible += bool(direct)
        if all(left) and all(right):
            batch = pair_batches.batch(Counter({left: 2}), Counter({right: 3}), modulus,
                                       time.perf_counter() + 1)
            assert batch["nominal_frames_checked"] == 6
            assert batch["shared_frames"] == (6 if 0 in direct else 0)
            assert batch["relative_frames"] == (6 if direct else 0)
    for _ in range(96):
        left, right = [
            tuple(rng.randrange(1, DOMAIN + 1) for _ in range(4)) for _ in range(2)
        ]
        assert set(bits(cached_relative_mask(left, right, True))) == relative_sets(left, right)
    return {"cases": 96, "relative_compatible": compatible, "cached_F83_checks": 96}


def panel_groups(grouping):
    return tuple(tuple(tuple(pos for pos in group if start <= pos < end) for group in grouping)
                 for start, end in zip((0, *site_bounds.PANEL_ENDS), site_bounds.PANEL_ENDS))


def observations(group, packet):
    return tuple(packet[pos] for pos in group)


def offsets_for(raw_groups, allowed):
    return tuple(reduce(and_, (allowed[value] for value in ranks), DOMAIN)
                 for ranks in raw_groups)


def all_layouts(native, physical_native):
    cells = {}
    for setting in site_bounds.DEFINITIONS:
        primary = site_bounds.members(setting, native, support.tape)
        independent = site_bounds.members(setting, physical_native, support.independent_tape)
        assert primary == independent
        cells[setting] = panel_groups(primary)
    return cells


def pair_name(pair):
    return "/".join(trial.LABELS[panel] for panel in pair)


def scope(setting):
    _, placement, emission, _ = setting
    return placement, emission


def pair_scan(packet, layouts, deadline, audit=False, batched=False):
    start = time.perf_counter()
    @lru_cache(maxsize=131072)
    def values_at(entries):
        return tuple(sorted(observations(entries, packet)))

    @lru_cache(maxsize=131072)
    def group_loss(values):
        return ZERO if len(values) < 2 else tuple(loss(values, allowed) for allowed in ALLOWED)

    @lru_cache(maxsize=131072)
    def group_audit(values, index):
        return brute_loss(values, PALETTES[index])

    @lru_cache(maxsize=65536)
    def group_masks(panel, index):
        raw_groups = tuple(values_at(group) for group in panel)
        return offsets_for(raw_groups, ALLOWED[index])

    minima = {(pair, k): (len(packet) + 1, None) for pair in PAIRS for k in range(len(PALETTES))}
    admissible = {}
    eligible_fixed = [0] * len(PALETTES)
    verified_conflicts = [0] * len(PALETTES)
    for setting, panels in layouts.items():
        if time.perf_counter() > deadline:
            raise TimeoutError("Pairwise bound elapsed cap")
        for index in range(len(PALETTES)):
            eligible = admissible.setdefault((scope(setting), index), [Counter() for _ in panels])
            for panel_index, panel in enumerate(panels):
                masks = group_masks(panel, index)
                if all(masks):
                    eligible[panel_index][masks] += 1
        for pair in PAIRS:
            left, right = map(panels.__getitem__, pair)
            totals = [0] * len(PALETTES)
            conflict = [None] * len(PALETTES)
            for a, b in zip(left, right):
                ranks = tuple(sorted(values_at(a) + values_at(b)))
                costs = group_loss(ranks)
                for index, cost in enumerate(costs):
                    totals[index] += cost
                    if cost and conflict[index] is None:
                        conflict[index] = ranks
            for index, total in enumerate(totals):
                if total < minima[pair, index][0]:
                    minima[pair, index] = (total, setting)
                if total == 0:
                    eligible_fixed[index] += 1
                elif audit:
                    assert group_audit(conflict[index], index) > 0
                    verified_conflicts[index] += 1

    minima_by_palette = {name: {} for name in PALETTE_NAMES}
    for (pair, index), (cost, setting) in minima.items():
        if audit:
            left, right = map(layouts[setting].__getitem__, pair)
            assert sum(group_audit(tuple(sorted(values_at(a) + values_at(b))), index)
                       for a, b in zip(left, right)) == cost
        minima_by_palette[PALETTE_NAMES[index]][pair_name(pair)] = {"cost": cost, "setting": setting}

    if audit:
        checkpoint = {
            "common_framing_minima": minima_by_palette,
            "common_framing_zeroes": dict(zip(PALETTE_NAMES, eligible_fixed)),
            "independent_conflicts": dict(zip(PALETTE_NAMES, verified_conflicts)),
        }
        checkpoint_name = "pair_batched_checkpoint.json" if batched else "pair_common_checkpoint.json"
        (trial.BULK / checkpoint_name).write_text(
            json.dumps(checkpoint, separators=(",", ":")) + "\n", encoding="utf-8"
        )
        print(f"Finished common framing: {time.perf_counter() - start:.2f}s", flush=True)

    expanded = {}
    for index, name in enumerate(PALETTE_NAMES):
        checked = 0
        nominal_checked = 0
        raw_eligible_pairs = set()
        shared_pairs = set()
        relative_pairs = set()
        shared_frames = 0
        relative_frames = 0
        for (routing, kind), panels in admissible.items():
            if kind != index:
                continue
            for left, right in PAIRS:
                if batched:
                    if not panels[left] or not panels[right]:
                        continue
                    result = pair_batches.batch(panels[left], panels[right], MOD, deadline)
                    checked += result["unique_frames_checked"]
                    nominal_checked += result["nominal_frames_checked"]
                    raw_eligible_pairs.add((left, right))
                    if result["shared_frames"]:
                        shared_pairs.add((left, right))
                        shared_frames += result["shared_frames"]
                    if result["relative_frames"]:
                        relative_pairs.add((left, right))
                        relative_frames += result["relative_frames"]
                    continue
                for a, b in itertools.product(sorted(panels[left]), sorted(panels[right])):
                    if time.perf_counter() > deadline:
                        raise TimeoutError("Pairwise feasibility elapsed cap")
                    checked += 1
                    multiplicity = panels[left][a] * panels[right][b]
                    nominal_checked += multiplicity
                    raw_eligible_pairs.add((left, right))
                    shared = same_union(a, b)
                    deltas = 1 if shared else cached_relative_mask(a, b, audit)
                    assert shared == bool(deltas & 1)
                    if shared:
                        shared_pairs.add((left, right))
                        shared_frames += multiplicity
                    if deltas:
                        relative_pairs.add((left, right))
                        relative_frames += multiplicity
        expanded[name] = {
            "individually_legal_framing_mask_pairs_checked": checked,
            "individually_legal_nominal_framing_pairs_checked": nominal_checked,
            "individually_legal_panel_pairs": sorted(map(pair_name, raw_eligible_pairs)),
            "shared_shift_frame_pairs": shared_frames,
            "shared_shift_panel_pairs": sorted(map(pair_name, shared_pairs)),
            "relative_shift_frame_pairs": relative_frames,
            "relative_shift_panel_pairs": sorted(map(pair_name, relative_pairs)),
        }
    return {
        "common_framing_minima": minima_by_palette,
        "common_framing_zeroes": dict(zip(PALETTE_NAMES, eligible_fixed)),
        "independent_conflicts": dict(zip(PALETTE_NAMES, verified_conflicts)),
        "independent_framing": expanded,
    }


def plants(native, layouts):
    rng = random.Random(20261207417)
    source, _ = trial.plant_texts()
    controls = []
    for case in range(12):
        placement = list(trial.ORDERS)[case % 2]
        order = trial.ORDERS[placement]
        emission = support.EMISSIONS[case % len(support.EMISSIONS)]
        site_shifts = {site: rng.randrange(MOD) for site in site_bounds.SITES}
        phases = [0] * len(trial.NAMES) if case < 6 else [rng.randrange(MOD) for _ in trial.NAMES]
        settings = [(rng.choice(("continuous", "native")), placement, emission,
                     rng.randrange(1, trial.WIDTH + 1)) for _ in trial.NAMES]
        plain = [trial.ALPHABET.index(letter) for panel in source[case % len(source)] for letter in panel]
        wire = [-1] * sum(trial.LENGTHS)
        for panel, setting in enumerate(settings):
            reset, _, _, cut = setting
            for start, width in site_bounds.block_slices(site_bounds.partitions(native, reset), cut):
                if site_bounds.raw_position(start)[0] != trial.LABELS[panel]:
                    continue
                filled = support.independent_tape(order, width, "identity")
                row_values = dict(zip(filled, plain[start:start + width]))
                emitted = support.independent_tape(order, width, emission)
                for index, site in enumerate(emitted, start):
                    wire[index] = (row_values[site] + site_shifts[site] + phases[panel]) % MOD
                recovered = {
                    site: (wire[index] - site_shifts[site] - phases[panel]) % MOD
                    for index, site in enumerate(support.tape(order, width, emission), start)
                }
                assert [recovered[site] for site in support.tape(order, width, "identity")] == (
                    plain[start:start + width])
        assert all(value >= 0 for value in wire)
        calls = 0
        for allowed in ALLOWED:
            masks = [offsets_for([observations(group, wire) for group in layouts[setting][panel]], allowed)
                     for panel, setting in enumerate(settings)]
            assert all(all(row) for row in masks)
            for a, b in PAIRS:
                deltas = relative_bits(masks[a], masks[b])
                assert relative_sets(masks[a], masks[b]) == deltas
                assert set(bits(cached_relative_mask(masks[a], masks[b], True))) == deltas
                assert (phases[b] - phases[a]) % MOD in deltas
                if case < 6:
                    assert same_union(masks[a], masks[b])
                calls += 1
        controls.append({"settings": settings, "nonzero_body_phase_arm": case >= 6,
                         "known_pair_replays": calls})
    return controls


def main():
    start = time.perf_counter()
    batched = "--batched" in sys.argv[1:]
    assert tuple(map(len, PALETTES)) == (40, 41)
    eyes, chart, messages, physical, _ = trial.load_eyes()
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    native = tuple(tuple(item["row_pair"] for item in message["trigrams"][2:]) for message in messages)
    physical_native = tuple(tuple(site[0][0] // 2 for site in panel.sites[2:]) for panel in physical)
    layouts = all_layouts(native, physical_native)
    fixtures = plants(physical_native, layouts)
    tiny = tiny_controls()
    result = {
        "palette_ranks": dict(zip(PALETTE_NAMES, map(sorted, PALETTES))),
        "common_layouts": len(layouts),
        "pairs_per_layout": len(PAIRS),
        "plants": fixtures,
        "tiny_controls": tiny,
        "eye": pair_scan(support.flatten(eyes, ranks), layouts, start + CAP, audit=True, batched=batched),
        "nulls": {},
    }
    result["batched_offset_intersections"] = batched
    print(f"Finished Eye pair checks: {time.perf_counter() - start:.2f}s", flush=True)
    controls, _ = trial.sample_controls(eyes)
    for arm, packets in controls.items():
        result["nulls"][arm] = []
        for packet in packets[:4]:
            try:
                row = pair_scan(support.flatten(packet, ranks), layouts, start + CAP, batched=batched)
            except TimeoutError:
                break
            result["nulls"][arm].append(row)
            print(f"Finished {arm} packet {len(result['nulls'][arm])}: {time.perf_counter()-start:.2f}s",
                  flush=True)
        print(f"Finished {arm}: {time.perf_counter() - start:.2f}s", flush=True)
    result["elapsed_seconds"] = time.perf_counter() - start
    filename = "pair_bounds_batched.json" if batched else "pair_bounds.json"
    (trial.RESULTS / filename).write_text(json.dumps(result, separators=(",", ":")) + "\n",
                                          encoding="utf-8")


if __name__ == "__main__":
    main()
