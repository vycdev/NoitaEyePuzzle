"""Use the source ring set in a per-lap feasibility check, without recovering an order."""

import itertools
import json
import time
from collections import Counter
from functools import lru_cache, reduce
from operator import and_

from work.W304 import pair_bound, palette_bound as bound, replay, trial

RESULT = trial.ROOT / "results/work/W304/source_ring_bound.json"
ALL_RINGS = (1 << bound.STAGES) - 1
NO_CELL = bound.SIZE
RING_COUNTS = [bin(mask).count("1") for mask in range(ALL_RINGS + 1)]


def build_domains(alphabet, rings, palette):
    return [
        [
            sum(1 << r for r, ring in enumerate(rings)
                if ring[(ring.index(char) - shift) % bound.SIZE] in palette)
            for shift in range(bound.SIZE)
        ]
        for char in alphabet
    ] + [[ALL_RINGS] * bound.SIZE]


def replay_domains(alphabet, rings, palette):
    domains = [[0] * bound.SIZE for _ in alphabet]
    ranks = {char: i for i, char in enumerate(alphabet)}
    for r, ring in enumerate(rings):
        source_indices = [i for i, char in enumerate(ring) if char in palette]
        for shift in range(bound.SIZE):
            moved = ring[shift:] + ring[:shift]
            for index in source_indices:
                domains[ranks[moved[index]]][shift] |= 1 << r
    return domains + [[ALL_RINGS] * bound.SIZE]


def has_matching(domains):
    restricted = [mask for mask in domains if mask != ALL_RINGS]
    owner = [None] * bound.STAGES

    def augment(stage, seen):
        for ring_index in range(bound.STAGES):
            if not restricted[stage] & (1 << ring_index) or ring_index in seen:
                continue
            seen.add(ring_index)
            old_stage = owner[ring_index]
            if old_stage is None or augment(old_stage, seen):
                owner[ring_index] = stage
                return True
        return False

    return all(augment(stage, set()) for stage in range(len(restricted)))


def hall_subsets(domains):
    """Track the largest subset whose union of permitted rings equals each mask."""
    largest = {0: 0}
    for domain, multiplicity in Counter(domains).items():
        if domain == ALL_RINGS:
            continue
        for previous_union, previous_size in list(largest.items()):
            union = previous_union | domain
            size = previous_size + multiplicity
            if RING_COUNTS[union] < size:
                return False
            largest[union] = max(largest.get(union, 0), size)
    return True


def lap_signatures(first, second):
    for left in range(0, max(len(first), len(second)), bound.STAGES):
        slots = itertools.zip_longest(
            first[left:left + bound.STAGES], second[left:left + bound.STAGES], fillvalue=NO_CELL,
        )
        yield tuple(sorted(
            tuple(sorted((a, b))) for a, b in slots if a != NO_CELL or b != NO_CELL
        ))


def plant_text(text, phase, alphabet, rings):
    body = [NO_CELL] * phase
    for clock, char in enumerate(text, phase):
        lap, stage = divmod(clock, bound.STAGES)
        ring = rings[(stage + 3 * lap) % bound.STAGES]
        advance = (7 + lap * (lap + 11)) % bound.SIZE
        rotated = ring[advance:] + ring[:advance]
        body.append(alphabet.index(rotated[ring.index(char)]))
    return body


def main():
    time_started = time.perf_counter()
    _, alphabet, source_rings = replay.source_rings(trial.SOURCE)
    _, rings = trial.build_rings()
    assert rings == source_rings
    palette = bound.PALETTES["expanded"]
    domains = build_domains(alphabet, rings, palette)
    assert domains == replay_domains(alphabet, source_rings, palette)
    for row, expected in (((3, 3, 3), False), ((1, 3, 7), True), ((ALL_RINGS, 0), False)):
        assert has_matching(row) == hall_subsets(row) == expected

    slot_domains, slot_shifts = {}, {}
    for a, b in itertools.combinations_with_replacement(range(NO_CELL + 1), 2):
        masks = [left & right for left, right in zip(domains[a], domains[b])]
        slot_domains[a, b] = masks
        slot_shifts[a, b] = sum(1 << shift for shift, mask in enumerate(masks) if mask)
    matching_checks = 0
    rejected_matchings = 0

    @lru_cache(maxsize=None)
    def lap_is_possible(signature):
        nonempty = reduce(and_, (slot_shifts[slot] for slot in signature), bound.ALL_SHIFTS)
        nonlocal matching_checks, rejected_matchings
        while nonempty:
            bit = nonempty & -nonempty
            shift = bit.bit_length() - 1
            cells = [slot_domains[slot][shift] for slot in signature]
            accepted = has_matching(cells)
            assert accepted == hall_subsets(cells)
            matching_checks += 1
            if accepted:
                return True
            rejected_matchings += 1
            nonempty ^= bit
        return False

    for phase1, phase2 in itertools.product(range(bound.STAGES), repeat=2):
        first = plant_text(trial.PLANT_PASSAGES[0][:112], phase1, alphabet, rings)
        second = plant_text(trial.PLANT_PASSAGES[8][:120], phase2, alphabet, rings)
        assert all(map(lap_is_possible, lap_signatures(first, second)))

    physical = replay.physical_bodies(trial.JSON, trial.CSV, trial.NAMES)
    chart = sorted({glyph for name in trial.NAMES for glyph in physical[name][1:]})
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    views = {}
    for name in trial.NAMES:
        assert physical[name][1] == 66
        views[name] = {
            (frame, phase): [NO_CELL] * phase + [ranks[glyph] for glyph in physical[name][offset:]]
            for offset, frame in ((1, "data"), (2, "indicator"))
            for phase in range(bound.STAGES)
        }
    earlier = json.loads(pair_bound.RESULT.read_text(encoding="utf-8"))
    earlier_counts = {tuple(row["pair"]): row["surviving_views"] for row in earlier["pairs"]}
    results = []
    for name1, name2 in itertools.combinations(trial.NAMES, 2):
        counts = Counter()
        common_frame_zero = {}
        for first, second in itertools.product(views[name1], views[name2]):
            signatures = lap_signatures(views[name1][first], views[name2][second])
            blocked = sum(not lap_is_possible(signature) for signature in signatures)
            counts[blocked] += 1
            if first == second and first[1] == 0:
                common_frame_zero[first[0]] = blocked
        assert counts[0] <= earlier_counts[name1, name2]
        results.append({
            "pair": [name1, name2], "blocked_lap_histogram": dict(sorted(counts.items())),
            "surviving_views": counts[0], "minimum_blocked_laps": min(counts),
            "shared_frame_phase_zero_blocked_laps": common_frame_zero,
        })

    receipt = {
        "command": "PYTHONPATH=scripts python3 -B -m work.W304.source_ring_bound",
        "paired_plant_replays": bound.STAGES ** 2,
        "slot_rank_shift_domains_replayed": bound.SIZE ** 2,
        "evaluated_title_ring_compatibility_tables": lap_is_possible.cache_info().currsize,
        "matching_checks": matching_checks, "failed_matching_checks": rejected_matchings,
        "view_pairs": sum(sum(row["blocked_lap_histogram"].values()) for row in results),
        "pairs": results, "seconds": time.perf_counter() - time_started,
    }
    RESULT.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in receipt.items() if key != "pairs"}))
    print("surviving views", sum(row["surviving_views"] for row in results),
          "surviving panel pairs", sum(row["surviving_views"] > 0 for row in results))


if __name__ == "__main__":
    main()
