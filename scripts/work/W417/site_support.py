"""Necessary support certificates for translated, unnamed rank sets."""

import itertools
import json
import random
import time
from functools import lru_cache

import site_bounds
import support
import trial


SITE_LIMIT = 12
ALPHABET_LIMIT = 30
ROTATION_CAP = 1_000_000
TIME_CAP = 900
MOD = trial.MOD


try:
    cardinality = int.bit_count
except AttributeError:
    def cardinality(mask):
        return bin(mask).count("1")


class RotationCap(RuntimeError):
    pass


@lru_cache(maxsize=16384)
def rotations(mask, modulus):
    domain = (1 << modulus) - 1
    return tuple(sorted({((mask << shift) | (mask >> (modulus - shift))) & domain
                         for shift in range(modulus)}))


def mask_for(values):
    return sum(1 << value for value in values)


def selected_supports(groups, packet):
    sites = [(tuple(sorted({packet[index] for index in group})), group) for group in groups if group]
    sites.sort(key=lambda pair: (-len(pair[0]), -len(pair[1]), pair[1]))
    return tuple(values for values, _ in sites[:SITE_LIMIT])


def orbit_signature(sets, modulus):
    representatives = {rotations(mask_for(values), modulus)[0] for values in sets}
    return tuple(sorted(representatives, key=lambda mask: (-cardinality(mask), mask)))


class Budget:
    def __init__(self, deadline):
        self.deadline = deadline
        self.checks = 0

    def visit(self):
        if self.checks == ROTATION_CAP:
            raise RotationCap
        self.checks += 1
        if self.checks % 4096 == 0 and time.perf_counter() >= self.deadline:
            raise TimeoutError


def grow_union(signature, modulus, limit, budget):
    if not signature:
        return True
    if cardinality(signature[0]) > limit:
        return False
    options = tuple(rotations(mask, modulus) for mask in signature[1:])

    @lru_cache(maxsize=65536)
    def visit(index, union):
        if index == len(options):
            return True
        for mask in options[index]:
            budget.visit()
            combined = union | mask
            if cardinality(combined) <= limit and visit(index + 1, combined):
                return True
        return False

    return visit(0, signature[0])


def intersect_complements(sets, modulus, limit, budget):
    if not sets:
        return True
    domain = (1 << modulus) - 1
    required = modulus - limit
    ordered = sorted(sets, key=len, reverse=True)
    anchor = domain ^ mask_for(ordered[0])
    if cardinality(anchor) < required:
        return False
    translated = {
        tuple(sorted({domain ^ mask_for({(item + offset) % modulus for item in values})
                      for offset in range(modulus)}))
        for values in ordered[1:]
    }

    def overlay(unused, remaining):
        if not remaining:
            return True
        eligible = []
        for choices in remaining:
            matches = []
            for missing in choices:
                budget.visit()
                if cardinality(unused & missing) >= required:
                    matches.append(missing)
            if not matches:
                return False
            eligible.append(tuple(matches))
        pivot = min(range(len(eligible)), key=lambda index: (len(eligible[index]), index))
        choices = eligible.pop(pivot)
        next_groups = tuple(eligible)
        return any(overlay(unused & missing, next_groups) for missing in choices)

    # A translated set identical to the anchor can adopt the anchor's placement.
    anchor_orbit = {domain ^ mask_for({(item + offset) % modulus for item in ordered[0]})
                    for offset in range(modulus)}
    translated.discard(tuple(sorted(anchor_orbit)))
    return overlay(anchor, tuple(sorted(translated)))


def solve(selected, modulus, limit, deadline, cache):
    signature = orbit_signature(selected, modulus)
    if signature in cache:
        return cache[signature]
    if time.perf_counter() >= deadline:
        raise TimeoutError
    primary = Budget(deadline)
    alternative = Budget(deadline)
    try:
        first = grow_union(signature, modulus, limit, primary)
        second = intersect_complements(selected, modulus, limit, alternative)
        assert first == second, (selected, modulus, limit)
        status = "compatible_subset" if first else "excluded"
    except RotationCap:
        status = "rotation_cap"
    result = {
        "status": status,
        "groups": len(signature),
        "largest_raw_support": max(map(cardinality, signature), default=0),
        "rotation_checks": [primary.checks, alternative.checks],
    }
    cache[signature] = result
    return result


def brute_support(sets, modulus, limit):
    if not sets:
        return True
    for offsets in itertools.product(range(modulus), repeat=len(sets) - 1):
        ranks = {(rank + shift) % modulus for values, shift in zip(sets, (0, *offsets))
                 for rank in values}
        if len(ranks) <= limit:
            return True
    return False


def tiny_controls(deadline):
    rng = random.Random(20261206417 ^ 7)
    tally = {"compatible_subset": 0, "excluded": 0}
    for i in range(96):
        modulus = 5 if i % 2 == 0 else 7
        limit = (2, 3, 4)[i % 3]
        sets = tuple(tuple(sorted(rng.sample(range(modulus), rng.randrange(1, modulus))))
                     for _ in range(rng.randrange(2, 7)))
        expected = brute_support(sets, modulus, limit)
        result = solve(sets, modulus, limit, deadline, {})
        assert result["status"] == ("compatible_subset" if expected else "excluded")
        tally[result["status"]] += 1
    return tally


def full_block_groups(lead):
    groups = [[] for _ in range(trial.WIDTH)]
    segments = tuple((length,) for length in trial.LENGTHS)
    starts = [start for start, width in site_bounds.block_slices(segments, lead)
              if width == trial.WIDTH]
    alternative = []
    for start, end in zip((0, *site_bounds.PANEL_ENDS), site_bounds.PANEL_ENDS):
        if lead == trial.WIDTH:
            alternative.extend(range(start, end - trial.WIDTH + 1, trial.WIDTH))
        else:
            alternative.extend(range(start + lead, end - trial.WIDTH + 1, trial.WIDTH))
    assert starts == alternative
    for start in starts:
        for slot, membership in enumerate(groups):
            membership.append(start + slot)
    return tuple(map(tuple, groups))


def plants(row_groups, deadline):
    rng = random.Random(20261206417)
    records = []
    for i in range(12):
        index = (103 * i + 17) % len(site_bounds.DEFINITIONS)
        setting = site_bounds.DEFINITIONS[index]
        reset, placement, emission, cut = setting
        order = trial.ORDERS[placement]
        palette = rng.sample(range(MOD), ALPHABET_LIMIT)
        offsets = {site: rng.randrange(MOD) for site in site_bounds.SITES}
        text = rng.choices(palette, k=sum(trial.LENGTHS))
        assert len(set(text)) == ALPHABET_LIMIT
        segments = site_bounds.partitions(row_groups, reset)
        wire = []
        for start, width in site_bounds.block_slices(segments, cut):
            occupied = support.independent_tape(order, width, "identity")
            source = dict(zip(occupied, text[start:start + width]))
            wire.extend((source[site] + offsets[site]) % MOD
                        for site in support.independent_tape(order, width, emission))
        rebuilt = []
        for start, width in site_bounds.block_slices(segments, cut):
            visit = support.tape(order, width, emission)
            values = {(orb, depth): (wire[start + offset] - offsets[(orb, depth)]) % MOD
                      for offset, (orb, depth) in enumerate(visit)}
            rebuilt.extend(values[site] for site in support.tape(order, width, "identity"))
        assert rebuilt == text
        groups = site_bounds.members(setting, row_groups, support.tape)
        # Individually replay the generating alphabet at every scheduled site.
        assert all((wire[index] - offsets[site]) % MOD in palette
                   for site, group in zip(site_bounds.SITES, groups) for index in group)
        result = solve(selected_supports(groups, wire), MOD, ALPHABET_LIMIT, deadline, {})
        assert result["status"] == "compatible_subset", (setting, result)
        records.append({"setting": setting, "search": result})
    return records


def scan(packet, layouts, full_blocks, deadline):
    cache = {}
    stairs = []
    unconditional_tape = []
    for setting, groups in layouts.items():
        try:
            selected = selected_supports(groups, packet)
            result = solve(selected, MOD, ALPHABET_LIMIT, deadline, cache)
        except TimeoutError:
            break
        stairs.append({"setting": setting, **result})
    for lead, groups in full_blocks.items():
        try:
            selected = selected_supports(groups, packet)
            result = solve(selected, MOD, ALPHABET_LIMIT, deadline, cache)
        except TimeoutError:
            break
        unconditional_tape.append({"lead": lead, "full_blocks": len(groups[0]), **result})
    return stairs, unconditional_tape, len(cache)


def status_counts(rows, expected):
    counts = dict.fromkeys(("compatible_subset", "excluded", "rotation_cap"), 0)
    for row in rows:
        counts[row["status"]] += 1
    counts["elapsed_cap"] = expected - len(rows)
    return counts


def main():
    start = time.perf_counter()
    deadline = start + TIME_CAP
    eyes, chart, messages, physical, _ = trial.load_eyes()
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    physical_ranks = tuple(ranks[25 * a + 5 * b + c]
                           for panel in physical for a, b, c in panel.digits[2:])
    assert physical_ranks == support.flatten(eyes, ranks)
    native = tuple(tuple(item["row_pair"] for item in message["trigrams"][2:]) for message in messages)
    physical_native = tuple(tuple(site[0][0] // 2 for site in panel.sites[2:]) for panel in physical)
    assert native == physical_native
    tiny = tiny_controls(deadline)
    plant_checks = plants(physical_native, deadline)
    layouts = {}
    for setting in site_bounds.DEFINITIONS:
        groups = site_bounds.members(setting, native, support.tape)
        assert groups == site_bounds.members(setting, physical_native, support.independent_tape)
        layouts[setting] = groups
    full_blocks = {lead: full_block_groups(lead) for lead in range(1, trial.WIDTH + 1)}
    eye, eye_full, profiles = scan(physical_ranks, layouts, full_blocks, deadline)
    print(f"Eye: {status_counts(eye, len(layouts))}; full blocks: {status_counts(eye_full, len(full_blocks))}",
          flush=True)
    controls, _ = trial.sample_controls(eyes)
    nulls = {}
    for arm, packets in controls.items():
        nulls[arm] = []
        for packet in packets[:4]:
            rows, full, computed = scan(support.flatten(packet, ranks), layouts, full_blocks, deadline)
            nulls[arm].append({
                "staircases": status_counts(rows, len(layouts)),
                "full_block_cuts": status_counts(full, len(full_blocks)),
                "unique_selected_supports": computed,
            })
        print(f"Finished {arm}: {time.perf_counter() - start:.2f}s", flush=True)
    receipt = {
        "site_limit": SITE_LIMIT,
        "alphabet_limit": ALPHABET_LIMIT,
        "rotation_cap_per_search": ROTATION_CAP,
        "layout_count": len(layouts),
        "full_block_cut_count": len(full_blocks),
        "tiny_controls": tiny,
        "supplied_plants": plant_checks,
        "eye_by_setting": eye,
        "eye_full_block_cuts": eye_full,
        "eye_unique_selected_supports": profiles,
        "control_summary": nulls,
        "elapsed_seconds": time.perf_counter() - start,
    }
    (trial.RESULTS / "site_support.json").write_text(json.dumps(receipt, separators=(",", ":")) + "\n",
                                                    encoding="utf-8")


if __name__ == "__main__":
    main()
