"""Necessary arbitrary fixed-hold base-orbit support bounds, no motifs.

One common unknown deck is gauged to identity; the other82 coordinates may
have any permutation cycle partition. Four designated heavy labels strengthen
the residue-count relaxation with exact translated unions inside each cycle.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[1]
SIZE = 83
NAMES = ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"]


def rotate(mask, distance, period):
    distance %= period
    return ((mask << distance) | (mask >> (period - distance))) & ((1 << period) - 1)


def frame(seq, hold, size):
    deck, result = list(range(size)), []
    for card in seq:
        selected = deck.index(card)
        result.append(selected)
        deck[selected], deck[hold] = deck[hold], deck[selected]
    return result


def encrypt(plain, base, hold, initial):
    deck, result = list(initial), []
    for selected in plain:
        assert selected != hold
        result.append(deck[selected])
        deck[selected], deck[hold] = deck[hold], deck[selected]
        moved = [None] * len(deck)
        for old, card in enumerate(deck):
            moved[base[old]] = card
        deck = moved
    return result


def times_for(seqs, hold, size):
    times = defaultdict(set)
    for name, seq in seqs.items():
        for t, label in enumerate(frame(seq, hold, size)):
            if label == hold:
                return None, {"type": "forbidden_hold_selection", "message": name, "step": t}
            times[label].add(t)
    return dict(times), None


def minimum_union(masks, period):
    """Exact minimum for<=4 distinct cycle addresses, with rotation gauge."""
    if len(masks) > period:
        return None
    if not masks:
        return 0
    masks = sorted(masks, key=lambda m: (-m.bit_count(), m))
    lower = max(m.bit_count() for m in masks)
    if len(masks) == 1 or lower == period:
        return lower
    rotations = [[rotate(mask, d, period) for d in range(period)] for mask in masks]
    # A valid greedy placement supplies an upper bound, never a lower bound.
    union, used = masks[0], {0}
    for r in rotations[1:]:
        d = min((d for d in range(period) if d not in used),
                key=lambda d: ((union | r[d]).bit_count(), d))
        union |= r[d]
        used.add(d)
    best = union.bit_count()
    def search(index, current, assigned):
        nonlocal best
        if best == lower or current.bit_count() >= best:
            return
        if index == len(masks):
            best = current.bit_count()
            return
        choices = sorted((d for d in range(period) if d not in assigned),
                         key=lambda d: ((current | rotations[index][d]).bit_count(), d))
        for d in choices:
            search(index + 1, current | rotations[index][d], assigned | {d})
            if best == lower:
                return
    search(1, masks[0], {0})
    return best


def residue_mask(times, period):
    return sum(1 << residue for residue in {t % period for t in times})


def costs_for(times, heavy, cycle_total, cache):
    nonheavy = sorted(set(times) - set(heavy))
    costs, basic = {}, {}
    full = (1 << len(heavy)) - 1
    for length in range(1, cycle_total + 1):
        all_counts = sorted(len({t % length for t in ts}) for ts in times.values())
        basic[length] = all_counts[length - 1]
        others = sorted(len({t % length for t in times[l]}) for l in nonheavy)
        for subset in range(full + 1):
            count = subset.bit_count()
            remaining = length - count
            if remaining < 0 or remaining > len(nonheavy):
                continue
            selected = [residue_mask(times[heavy[i]], length)
                        for i in range(len(heavy)) if subset >> i & 1]
            signature = (length, tuple(sorted(selected)))
            if signature not in cache:
                cache[signature] = minimum_union(selected, length)
            heavy_bound = cache[signature]
            nonheavy_bound = others[remaining - 1] if remaining else 0
            costs[length, subset] = max(heavy_bound, nonheavy_bound)
    return costs, basic


def partition_dp(costs, total, heavy_count, required_lengths=None):
    full = (1 << heavy_count) - 1
    infinity = total + 1
    dp = {(0, 0): (0, [])}
    if required_lengths is not None:
        stage = {(0, 0): (0, [])}
        for length in required_lengths:
            following = {}
            for (covered, mask), (cost, path) in stage.items():
                available = full ^ mask
                sub = available
                while True:
                    addition = costs.get((length, sub))
                    if addition is not None:
                        key = (covered + length, mask | sub)
                        value = cost + addition
                        if value < following.get(key, (infinity, None))[0]:
                            following[key] = (value, path + [[length, sub, addition]])
                    if sub == 0:
                        break
                    sub = (sub - 1) & available
            stage = following
        return stage.get((total, full))
    for covered in range(total + 1):
        for mask in range(full + 1):
            if (covered, mask) not in dp:
                continue
            previous, path = dp[covered, mask]
            available = full ^ mask
            for length in range(1, total - covered + 1):
                subset = available
                while True:
                    addition = costs.get((length, subset))
                    if addition is not None:
                        key = (covered + length, mask | subset)
                        value = previous + addition
                        if value < dp.get(key, (infinity, None))[0]:
                            dp[key] = (value, path + [[length, subset, addition]])
                    if subset == 0:
                        break
                    subset = (subset - 1) & available
    return dp.get((total, full))


def basic_dp(basic, total):
    dp = {0: (0, [])}
    for covered in range(total):
        previous, path = dp[covered]
        for length in range(1, total - covered + 1):
            value = previous + basic[length]
            if value < dp.get(covered + length, (total + 1, None))[0]:
                dp[covered + length] = (value, path + [[length, basic[length]]])
    return dp[total]


def case_for(seqs, hold, size, cache):
    times, forbidden = times_for(seqs, hold, size)
    if times is None:
        return {"hold": hold, "status": "forbidden_hold_selection", "certificate": forbidden}
    # The Eye and controls see every nonheld coordinate. General partial data
    # need an explicit unseen-coordinate extension before using this bound.
    if set(times) != set(range(size)) - {hold}:
        return {"hold": hold, "status": "unobserved_coordinate_scope_not_supported"}
    heavy = sorted(times, key=lambda l: (-len(times[l]), l))[:4]
    costs, basic = costs_for(times, heavy, size - 1, cache)
    lower, witness = partition_dp(costs, size - 1, len(heavy))
    old_lower, old_witness = basic_dp(basic, size - 1)
    selected_partitions = []
    for lengths in ([82], [41, 41], [27, 27, 28], [20, 20, 21, 21], [2, 2, 78]):
        if sum(lengths) == size - 1:
            value = partition_dp(costs, size - 1, len(heavy), lengths)
            selected_partitions.append({"cycle_lengths": lengths,
                                       "necessary_support": value[0], "relaxing_assignment": value[1]})
    return {"hold": hold, "status": "necessary_relaxation_bound",
            "observed_nonhold_coordinates": len(times), "heavy_labels": heavy,
            "heavy_time_sets": [sorted(times[l]) for l in heavy],
            "basic_necessary_support": old_lower, "basic_relaxing_partition": old_witness,
            "four_heavy_necessary_support": lower, "four_heavy_relaxing_partition": witness,
            "selected_cycle_partitions": selected_partitions,
            "cycle_cost_matrix": [[costs.get((length, subset)) for subset in range(16)]
                                  for length in range(1, size)],
            "limits": "Nonheavy labels may be reused between different relaxed cycles; this can only weaken the bound."}


def cycle_partition(base, hold):
    unseen = set(range(len(base))) - {hold}
    cycles = []
    while unseen:
        first = min(unseen)
        current, cycle = first, []
        while current not in cycle:
            cycle.append(current)
            unseen.remove(current)
            current = base[current]
        assert current == first
        cycles.append(cycle)
    return cycles


def controls(lengths):
    rng = random.Random(8302702)
    hold = rng.randrange(SIZE)
    other = [q for q in range(SIZE) if q != hold]
    rng.shuffle(other)
    base = list(range(SIZE))
    # A shuffled arbitrary permutation, rather than forcing one long cycle.
    images = other.copy()
    rng.shuffle(images)
    for old, new in zip(other, images):
        base[old] = new
    initial = list(range(SIZE))
    rng.shuffle(initial)
    # Ensure every true orbit is represented, so the observed-coordinate
    # premise is exercised rather than vacuous for unselected short cycles.
    true_orbits = cycle_partition(base, hold)
    codes = [rng.choice(orbit) for orbit in true_orbits]
    codes.extend(rng.sample([q for q in other if q not in codes], 27 - len(codes)))
    plain = {n: [rng.choice(codes) for _ in range(lengths[n])] for n in NAMES}
    cipher = {n: encrypt(seq, base, hold, initial) for n, seq in plain.items()}
    gauged = [None] * SIZE
    for q in range(SIZE):
        gauged[initial[q]] = initial[base[q]]
    gh = initial[hold]
    true_codes = {initial[q] for seq in plain.values() for q in seq}
    assert len(true_codes) == 27
    times, forbidden = times_for(cipher, gh, SIZE)
    assert forbidden is None
    cycles = cycle_partition(gauged, gh)
    coordinate_checks = 0
    for name, seq in cipher.items():
        rotating = frame(seq, gh, SIZE)
        for t, label in enumerate(rotating):
            image = label
            for _ in range(t):
                image = gauged[image]
            assert image == initial[plain[name][t]]
            coordinate_checks += 1
    assert set(times) == set(range(SIZE)) - {gh}
    if set(times) == set(range(SIZE)) - {gh}:
        row = case_for(cipher, gh, SIZE, {})
        assert row["four_heavy_necessary_support"] <= 27
        heavy = row["heavy_labels"]
        costs = {(i + 1, mask): value for i, entries in enumerate(row["cycle_cost_matrix"])
                 for mask, value in enumerate(entries) if value is not None}
        actual_sum = 0
        for cycle in cycles:
            subset = sum(1 << i for i, label in enumerate(heavy) if label in cycle)
            actual_support = len(true_codes & set(cycle))
            assert costs[len(cycle), subset] <= actual_support
            actual_sum += actual_support
        assert actual_sum == 27
        lower = row["four_heavy_necessary_support"]
    else:
        lower = None
    # Independent set-enumeration controls for the translated-union primitive.
    primitive = 0
    from itertools import permutations
    for period in range(2, 8):
        for count in range(1, min(4, period) + 1):
            for _ in range(6):
                sets = [{q for q in range(period) if rng.randrange(2)} or {0} for _ in range(count)]
                masks = [sum(1 << q for q in ts) for ts in sets]
                expected = min(len(set().union(*[{(q + d) % period for q in ts}
                                                  for ts, d in zip(sets, (0,) + ds)]))
                               for ds in permutations(range(1, period), count - 1))
                assert minimum_union(masks, period) == expected
                primitive += 1
    dp_checks = 0
    for total in range(3, 8):
        heavy_count = min(4, total)
        full = (1 << heavy_count) - 1
        for _ in range(4):
            costs = {(length, mask): rng.randrange(1, total + 1)
                     for length in range(1, total + 1) for mask in range(full + 1)
                     if 0 <= length - mask.bit_count() <= total - heavy_count}
            best = total * total + 1
            def explicit(left, unassigned, minimum_length, value):
                nonlocal best
                if not left:
                    if not unassigned:
                        best = min(best, value)
                    return
                for length in range(minimum_length, left + 1):
                    for subset in range(full + 1):
                        if subset & unassigned != subset or (length, subset) not in costs:
                            continue
                        explicit(left - length, unassigned ^ subset, length, value + costs[length, subset])
            explicit(total, full, 1, 0)
            actual = partition_dp(costs, total, heavy_count)
            assert actual[0] == best
            dp_checks += 1
    return {"seed": 8302702, "known_key_arbitrary_permutation_frame_checks": coordinate_checks,
            "known_key_common_code_support": 27, "true_gauged_hold": gh,
            "true_cycle_lengths": sorted(map(len, cycles)), "necessary_lower_bound": lower,
            "observed_nonhold_coordinates": len(times),
            "exact_union_explicit_set_controls": primitive,
            "partition_dp_explicit_partition_controls": dp_checks,
            "actual_unknown_key_recovery_claimed": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "results/general_orbit_probe.json")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()
    raw = (ROOT / "data/derived/messages.json").read_bytes()
    data = json.loads(raw)["messages"]
    seqs = {n: data[n]["values"][1:] for n in NAMES}
    result = {"status": "NECESSARY ORBIT CAPACITY RELAXATION; no full decoder claimed",
              "corpus_sha256": hashlib.sha256(raw).hexdigest(),
              "model": "common reset; emit/swap fixedhold; arbitrary fixed permutationB fixinghold",
              "alphabet": "common arbitrary nonheld code set", "body_output_count": sum(map(len, seqs.values())),
              "motif_equality_assumptions": 0, "controls": controls({n: len(s) for n, s in seqs.items()}),
              "eye_cases": [], "limits": ["DP optimizes a necessary relaxation, not a realizable full key.",
                 "Nonheavy residue quantiles permit reused labels acrosscycles and omit all their pairwise unions.",
                 "Four designated heavy labels may be assigned to separate small cycles.",
                 "A support bound is not decipherment or a claim about all natural language encodings."]}
    cache = {}
    for hold in range(SIZE):
        case = case_for(seqs, hold, SIZE, cache)
        result["eye_cases"].append(case)
        if args.verbose:
            print(json.dumps({k: case[k] for k in ("hold", "status", "basic_necessary_support", "four_heavy_necessary_support")
                              if k in case}), flush=True)
    valid = [row for row in result["eye_cases"] if "four_heavy_necessary_support" in row]
    result["global_necessary_support"] = min(row["four_heavy_necessary_support"] for row in valid)
    result["all_holds_excluded_for_support_at_most"] = result["global_necessary_support"] - 1
    result["cached_exact_union_instances"] = len(cache)
    partitions = {}
    for row in valid:
        for item in row["selected_cycle_partitions"]:
            key = ",".join(map(str, item["cycle_lengths"]))
            partitions[key] = min(partitions.get(key, SIZE), item["necessary_support"])
    result["selected_partition_global_necessary_support"] = partitions
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"global_necessary_support": result["global_necessary_support"],
                      "selected_partition_global_support": partitions,
                      "known_key_control_lower_bound": result["controls"]["necessary_lower_bound"]}), flush=True)


if __name__ == "__main__":
    main()
