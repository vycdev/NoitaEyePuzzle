"""Exact complete-panel and continuation feasibility for staircase palettes."""

import itertools
import json
import random
import time
from functools import lru_cache

import direction
import pair_bounds
import site_bounds
import support
import trial


MOD = trial.MOD
CAP = 450
WINDOW = 32
BODY_COUNT = len(trial.NAMES)
ALL_BODIES = (1 << BODY_COUNT) - 1
PALETTES = {"FI30": frozenset(range(30)), "P41": pair_bounds.PALETTES[1]}


@lru_cache(maxsize=None)
def tape(placement, fill, phased, alternate):
    builder = direction.alternate_schedule if alternate else direction.schedule
    result = []
    for panel, length in enumerate(trial.LENGTHS):
        begin = site_bounds.PANEL_ENDS[panel - 1] if panel else 0
        body = []
        for block, local in direction.blocks(length):
            width = min(trial.WIDTH, length - local)
            sites = builder(placement, fill, width)
            positions = [None] * width
            for offset, (source, orb, depth) in enumerate(sites):
                phase = block % 2 if phased else 0
                group = phase * trial.WIDTH + site_bounds.SITE_INDEX[orb, depth]
                positions[source] = (begin + local + offset, group)
            assert all(site is not None for site in positions)
            body.extend(positions)
        result.append(tuple(body))
    return tuple(result)


def build_body_masks(packet, tapes, allowed, groups):
    rows = []
    for path in tapes:
        masks = [pair_bounds.DOMAIN] * groups
        for offset, group in path:
            masks[group] &= allowed[packet[offset]]
        rows.append(tuple(masks))
    return rows


def intersect_bodies(masks):
    width = len(masks[0])
    by_subset = [None] * (ALL_BODIES + 1)
    by_subset[0] = (pair_bounds.DOMAIN,) * width
    for subset in range(1, ALL_BODIES + 1):
        added = subset & -subset
        previous = by_subset[subset ^ added]
        if previous is not None:
            joint = tuple(left & right for left, right in zip(previous, masks[added.bit_length() - 1]))
            if all(joint):
                by_subset[subset] = joint
    return by_subset


@lru_cache(maxsize=16384)
def all_rank_sets(ranks, palette):
    return {shift for shift in range(MOD) if all((rank - shift) % MOD in palette for rank in ranks)}


def build_audit_sets(packet, tapes, palette, count):
    groups = []
    for path in tapes:
        site_ranks = [[] for _ in range(count)]
        for offset, group in path:
            site_ranks[group].append(packet[offset])
        groups.append(tuple(all_rank_sets(tuple(sorted(set(values))), palette) for values in site_ranks))
    return groups


def audit_subsets(body_sets):
    compatible = set(range(ALL_BODIES + 1))
    for group in zip(*body_sets):
        covered = set()
        for shift in range(MOD):
            mask = sum(1 << panel for panel, choices in enumerate(group) if shift in choices)
            covered.add(mask)
        feasible = {0}
        for mask in covered:
            subset = mask
            while subset:
                feasible.add(subset)
                subset = (subset - 1) & mask
        compatible.intersection_update(feasible)
    return compatible


def windows_for_body(path, packet, allowed):
    windows = []
    for start in range(len(path) - WINDOW + 1):
        groups = {}
        for index, group in path[start:start + WINDOW]:
            groups[group] = groups.get(group, pair_bounds.DOMAIN) & allowed[packet[index]]
        windows.append(tuple(groups.items()))
    return tuple(windows)


def windows_audit(path, packet, palette, first, second):
    size = len(path) - WINDOW + 1
    all_starts = (1 << size) - 1
    by_group = {}
    for position, (wire, group) in enumerate(path):
        lower = max(0, position - WINDOW + 1)
        upper = min(position, size - 1)
        window_mask = ((1 << (upper - lower + 1)) - 1) << lower
        by_group.setdefault(group, []).append((packet[wire], window_mask))
    compatible = all_starts
    for group, occurrences in by_group.items():
        legal_here = 0
        for shift in first[group] & second[group]:
            blocked = 0
            for rank, exposure in occurrences:
                if (rank - shift) % MOD not in palette:
                    blocked |= exposure
            legal_here |= all_starts ^ blocked
            if legal_here == all_starts:
                break
        compatible &= legal_here
        if not compatible:
            break
    return bin(compatible).count("1")


def windows_counts(packet, paths, allowed, subsets, audit_sets=None, palette=None):
    constraints = [windows_for_body(path, packet, allowed) for path in paths]
    compatible, exposures, compatible_companions = 0, 0, 0
    for a, b in pair_bounds.PAIRS:
        pair = (1 << a) | (1 << b)
        for third in range(BODY_COUNT):
            if third in (a, b):
                continue
            windows = constraints[third]
            exposures += len(windows)
            base = subsets[pair]
            if base is None:
                passed = 0
            elif subsets[pair | (1 << third)] is not None:
                passed = len(windows)
            else:
                passed = sum(all(mask & base[site] for site, mask in window) for window in windows)
                if audit_sets is not None:
                    assert passed == windows_audit(paths[third], packet, palette,
                                                   audit_sets[a], audit_sets[b])
            compatible += passed
            compatible_companions += passed > 0
    return {"compatible_32_cell_windows": compatible, "window_exposures": exposures,
            "pair_third_choices_with_a_window": compatible_companions}


def one_rule(packet, placement, fill, phased, palette, audit):
    path = tape(placement, fill, phased, False)
    allowed = pair_bounds.allowed_by_rank(palette)
    groups = trial.WIDTH * (2 if phased else 1)
    masks = build_body_masks(packet, path, allowed, groups)
    subsets = intersect_bodies(masks)
    successes = {subset for subset in range(ALL_BODIES + 1) if subsets[subset] is not None}
    checks = None
    if audit:
        independent = tape(placement, fill, phased, True)
        assert independent == path
        checks = build_audit_sets(packet, independent, palette, groups)
        assert successes == audit_subsets(checks)
    counts = [0] * BODY_COUNT
    for subset in successes - {0}:
        counts[bin(subset).count("1") - 1] += 1
    windows = windows_counts(packet, path, allowed, subsets, checks, palette)
    return {"compatible_subsets_by_size": counts, **windows}


def geometry_menu():
    return itertools.product(trial.ORDERS, ("column", "row"))


def scan(packet, audit, deadline):
    reports = {}
    for (placement, fill), phased, (name, palette) in itertools.product(
        geometry_menu(), (False, True), PALETTES.items()
    ):
        if time.perf_counter() > deadline:
            raise TimeoutError("Cohort palette bounds reached their elapsed cap")
        key = f"{placement}/{fill}/{('by_parity' if phased else 'shared')}/{name}"
        reports[key] = one_rule(packet, placement, fill, phased, palette, audit)
    return reports


def plants():
    rng = random.Random(20261209417)
    sources, _ = trial.plant_texts()
    rows = []
    for geometry, (placement, fill) in enumerate(geometry_menu()):
        primary = tape(placement, fill, True, False)
        alternate = tape(placement, fill, True, True)
        for replicate in range(3):
            packet = sources[(geometry + replicate) % len(sources)]
            shifts = [rng.randrange(MOD) for _ in range(2 * trial.WIDTH)]
            wire = [-1] * sum(trial.LENGTHS)
            for body, positions in zip(packet, alternate):
                for letter, (cell, group) in zip(body, positions):
                    wire[cell] = (trial.ALPHABET.index(letter) + shifts[group]) % MOD
            assert all(value >= 0 for value in wire)
            for body, positions in zip(packet, primary):
                assert "".join(trial.ALPHABET[(wire[cell] - shifts[group]) % MOD]
                               for cell, group in positions) == body
            results = one_rule(wire, placement, fill, True, PALETTES["FI30"], audit=True)
            assert sum(results["compatible_subsets_by_size"]) == ALL_BODIES
            assert results["compatible_32_cell_windows"] == results["window_exposures"]
            rows.append({"placement": placement, "fill": fill, "replicate": replicate + 1})
    return rows


def main():
    start = time.perf_counter()
    deadline = start + CAP
    supplied = plants()
    eyes, chart, _, physical, _ = trial.load_eyes()
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    pupil_ranks = tuple(ranks[25 * a + 5 * b + c]
                        for panel in physical for a, b, c in panel.digits[2:])
    assert pupil_ranks == support.flatten(eyes, ranks)
    result = {"plants": supplied, "eye": scan(pupil_ranks, True, deadline), "nulls": {}}
    print(f"Finished Eye continuation checks: {time.perf_counter() - start:.2f}s", flush=True)
    controls, _ = trial.sample_controls(eyes)
    for arm, packets in controls.items():
        result["nulls"][arm] = []
        for index, packet in enumerate(packets[:4]):
            try:
                report = scan(support.flatten(packet, ranks), index == 0, deadline)
            except TimeoutError:
                break
            result["nulls"][arm].append(report)
        print(f"Finished {arm}: {time.perf_counter() - start:.2f}s", flush=True)
    result["elapsed_seconds"] = time.perf_counter() - start
    (trial.RESULTS / "cohort_bounds.json").write_text(json.dumps(result, separators=(",", ":")) + "\n",
                                                     encoding="utf-8")


if __name__ == "__main__":
    main()
