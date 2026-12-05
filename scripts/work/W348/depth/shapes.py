"""Use cyclic translation classes to certify the narrow bank bottleneck."""

from collections import Counter
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, permutations
import json
from pathlib import Path
import random
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from physical import HOLD, LAWS, NAMES, ROOT, demand_inverse, read_eyes, require

RESULTS = ROOT / "results/work/W348"
SCRATCH = ROOT / "generated/work_W348"
TOTAL_CAP = 30
CPU_LIMIT = 1350
ALL_PANELS = (1 << len(NAMES)) - 1
ODD_TICKS = sum(1 << tick for tick in range(1, 26, 2))
EVEN_TICKS = ((1 << 26) - 1) ^ ODD_TICKS


@lru_cache(maxsize=40_000)
def cycle_gaps(period, mask):
    sites = [index for index in range(period) if mask & (1 << index)]
    if not sites:
        return ()
    gaps = tuple(b - a for a, b in zip(sites, sites[1:] + [sites[0] + period], strict=True))
    return min(gaps[index:] + gaps[:index] for index in range(len(gaps)))


def class_bound(period, cap, masks):
    smaller = sum(mask.bit_count() < cap for mask in masks)
    classes = Counter(cycle_gaps(period, mask) for mask in masks if mask.bit_count() == cap)
    largest = max(classes.values(), default=0)
    return {"less_than_cap": smaller, "exact_width_labels": sum(classes.values()),
            "exact_width_classes": len(classes), "largest_class": largest, "bound": smaller + largest}


def min_short_sites(masks, cycles=5):
    require(len(masks) >= 2 * cycles, "Too few labels for the requested short cycles")
    empty = masks.count(0)
    even = sum(bool(mask) and not (mask & ODD_TICKS) for mask in masks)
    odd = sum(bool(mask) and not (mask & EVEN_TICKS) for mask in masks)
    options = []
    for blanks in range(cycles + 1):
        if 2 * blanks > empty:
            break
        for singles in range(cycles - blanks + 1):
            fillers = max(0, singles - even) + max(0, singles - odd)
            if fillers <= empty - 2 * blanks:
                options.append(singles + 2 * (cycles - blanks - singles))
    return min(options), (empty, even, odd, len(masks) - empty - even - odd)


def prove(masks, detail=False):
    short, parity = min_short_sites(masks)
    required = sorted(mask.bit_count() for mask in masks)[71]
    split_count = 0
    survivors = []
    evidence = []
    for a in range(TOTAL_CAP - short + 1):
        b = TOTAL_CAP - short - a
        if max(a, b) < required:
            continue
        split_count += 1
        a_proof = class_bound(35, a, masks)
        b_proof = class_bound(37, b, masks)
        if a_proof["bound"] >= 35 and b_proof["bound"] >= 37:
            survivors.append([a, b])
        if detail:
            evidence.append({"caps": [a, b], "period_35": a_proof, "period_37": b_proof})
    return {"short_floor": short, "parity_counts": parity, "width_for_72_distinct_labels": required,
            "width_survivor_splits": split_count, "unresolved": survivors, "shape_evidence": evidence}


def controls():
    gap_checks = 0
    for period in range(2, 9):
        observed, inverse = {}, {}
        limit = (1 << period) - 1
        for mask in range(1 << period):
            expected = min(((mask << t) | (mask >> (period - t))) & limit for t in range(period))
            key = cycle_gaps(period, mask)
            observed.setdefault(key, expected)
            inverse.setdefault(expected, key)
            require(observed[key] == expected and inverse[expected] == key,
                    "Cyclic gap class differs from literal shifts")
            gap_checks += 1

    bank_checks = 0
    rng = random.Random(34820261301)
    for period in (4, 5, 6, 7):
        for _ in range(8):
            masks = [rng.randrange(1 << period) for _ in range(period + 2)]
            translations = [{frozenset((i + t) % period for i in range(period) if mask & (1 << i))
                             for t in range(period)} for mask in masks]
            for cap in range(period + 1):
                maximum = 0
                for bank in combinations(range(period), cap):
                    available = set(bank)
                    compatibility = sum(any(orbit <= available for orbit in orbits)
                                        for orbits in translations)
                    maximum = max(maximum, compatibility)
                    bank_checks += 1
                require(maximum <= class_bound(period, cap, masks)["bound"],
                        "A literal tiny bank violated the class bound")
    short_checks = 0
    phase = (set(), {0}, {1}, {0, 1})
    for parity in combinations_with_replacement(range(4), 6):
        minimum = min(sum(len(phase[parity[order[i]]] | {1 - tick for tick in phase[parity[order[i + 1]]]})
                          for i in (0, 2)) for order in permutations(range(6), 4))
        require(min_short_sites(parity, cycles=2)[0] == minimum,
                "Short-cycle parity capacity differs from brute physical pairs")
        short_checks += 1
    return {"cyclic_shape_checks": gap_checks, "exhaustive_tiny_banks": bank_checks,
            "exhaustive_short_parity_cases": short_checks}


def run(laws):
    require(all(law in LAWS for law in laws), "Unknown reset law")
    start = time.process_time()
    before = subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()
    qualifications = controls()
    left, right, _ = read_eyes()
    require(left == right and all(len(row) <= 26 for panel in left for row in panel),
            "Row width exceeds the shared residue premise")
    shared = time.process_time() - start
    for law in laws:
        basis = json.loads((RESULTS / f"{law}_depth.json").read_text())
        spent = basis["cpu_seconds"] + basis["previous_cpu_seconds"]
        continuation = RESULTS / f"{law}_resume.json"
        if continuation.exists():
            additional = json.loads(continuation.read_text())
            require(abs(additional["previous_cpu_seconds"] - spent) < 1e-6,
                    "Continuation CPU charge differs")
            spent += additional["cpu_seconds"]
        available = CPU_LIMIT - spent - shared - 0.3
        law_start = time.process_time()
        deadline = law_start + max(available, 0)
        packets = []
        for panel in left:
            demands, _, conflicts = demand_inverse((panel,), law, HOLD, 83)
            require(not conflicts, "Fixed-hold panel has a phase obstruction")
            packets.append(tuple(sum(1 << tick for tick in times) for times in demands.values()))
        labels = len(packets[0])
        padding = [tuple(0 for _ in range(labels))]
        tally = {size: {"tested": 0, "excluded": 0, "first_excluded_subset": None}
                 for size in range(1, len(left) + 1)}
        all_nine = prove(tuple(_union(sequence) for sequence in zip(*packets, strict=True)), detail=True)
        for subset in range(1, ALL_PANELS + 1):
            if time.process_time() >= deadline:
                break
            previous = subset & (subset - 1)
            panel = (subset ^ previous).bit_length() - 1
            masks = tuple(a | b for a, b in zip(padding[previous], packets[panel], strict=True))
            padding.append(masks)
            outcome = prove(masks)
            counts = tally[subset.bit_count()]
            counts["tested"] += 1
            if not outcome["unresolved"]:
                counts["excluded"] += 1
                if counts["first_excluded_subset"] is None:
                    counts["first_excluded_subset"] = [NAMES[i] for i in range(len(left)) if subset & (1 << i)]
        after = subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()
        report = {"law": law, "all_nine": all_nine, "subsets": tally,
                  "controls": qualifications, "shared_cpu_seconds": shared,
                  "law_cpu_seconds": time.process_time() - law_start, "started_utc": before, "finished_utc": after}
        require(report["law_cpu_seconds"] + shared + spent <= CPU_LIMIT,
                "Shape follow-up exceeded remaining law budget")
        temporary = SCRATCH / f"{law}_shapes.tmp"
        temporary.write_text(json.dumps(report, separators=(",", ":"), sort_keys=True) + "\n")
        temporary.replace(RESULTS / f"{law}_shapes.json")
        print(json.dumps(report, sort_keys=True), flush=True)


def _union(values):
    combined = 0
    for value in values:
        combined |= value
    return combined


if __name__ == "__main__":
    run(tuple(sys.argv[1:]) or LAWS)
