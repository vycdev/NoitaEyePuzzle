"""Find the fewest panels proving that a shared phase needs more glyphs."""

import json
import random
import time
from itertools import chain, combinations, product

from replay import buckets, occupied
from screen import (
    CAPS, PALETTE, PERIODS, RESULTS, inputs, matched_packet, no_doubles,
    planted_tapes, set_cpu_limit, utc, write_receipt,
)

SEED = 202612053541
BUDGET = 450
POPCOUNT = getattr(int, "bit_count", lambda bits: bin(bits).count("1"))


def masks_for(tapes, period):
    panels = []
    for tape in tapes:
        masks = [0] * period
        for offset, rank in enumerate(tape):
            masks[offset % period] |= 1 << rank
        panels.append([tuple(masks[-start:] + masks[:-start]) if start else tuple(masks)
                       for start in range(period)])
    return panels


def mask_search(panels, subset, period, cap, proof=None):
    def visit(prefix, current):
        depth = len(prefix)
        if depth == len(subset):
            return prefix
        panel = panels[subset[depth]]
        for start in (range(period) if depth else (0,)):
            branch = prefix + (start,)
            merged = tuple(a | b for a, b in zip(current, panel[start]))
            for phase, mask in enumerate(merged):
                if POPCOUNT(mask) > cap:
                    if proof is not None:
                        proof.append((branch, phase, mask))
                    break
            else:
                witness = visit(branch, merged)
                if witness is not None:
                    return witness
        return None

    return visit((), (0,) * period)


def reverse_search(support, subset, period, cap):
    """Assign the final panel first using sets instead of integer masks."""
    starts = [0] * len(subset)

    def visit(index, pool):
        if index < 0:
            return tuple(starts)
        residues = support[subset[index]]
        for origin in range(period) if index else (0,):
            combined = [
                values | residues[(phase - origin) % period]
                for phase, values in enumerate(pool)
            ]
            if max(map(len, combined)) <= cap:
                starts[index] = origin
                witness = visit(index - 1, combined)
                if witness is not None:
                    return witness
        return None

    return visit(len(subset) - 1, [set() for _ in range(period)])


def raw_peak(tapes, period, origins):
    return max(len({entry[0] for entry in phase}) for phase in occupied(tapes, period, origins))


def verify_cover(tapes, period, cap, proof):
    intervals = []
    for prefix, phase, mask in proof:
        assert 1 <= len(prefix) <= len(tapes) and prefix[0] == 0
        assert all(0 <= start < period for start in prefix) and 0 <= phase < period
        cells = occupied(tapes[:len(prefix)], period, prefix)[phase]
        raw = {entry[0] for entry in cells}
        assert mask == sum(1 << rank for rank in raw) and len(raw) > cap
        index = 0
        for start in prefix:
            index = index * period + start
        suffix_count = period ** (len(tapes) - len(prefix))
        intervals.append((index * suffix_count, (index + 1) * suffix_count))
    covered = 0
    for left, right in sorted(intervals):
        assert left == covered and left < right
        covered = right
    assert covered == period ** (len(tapes) - 1)
    return covered


def subset_screen(tapes, physical, save_proofs=False):
    table = []
    for period in PERIODS:
        grouped = masks_for(tapes, period)
        raw = buckets(physical, period)
        for cap in CAPS:
            counts = []
            chosen = None
            for size in range(1, len(tapes) + 1):
                tested = rejects = 0
                for subset in combinations(range(len(tapes)), size):
                    tested += 1
                    found = mask_search(grouped, subset, period, cap)
                    replay_tapes = [physical[panel] for panel in subset]
                    if found is None:
                        assert reverse_search(raw, subset, period, cap) is None
                        rejects += 1
                        if chosen is None:
                            chosen = subset
                    else:
                        assert raw_peak(replay_tapes, period, found) <= cap
                counts.append({"panels": size, "tested": tested, "excluded": rejects})
                if chosen is not None:
                    break
            row = {"period": period, "cap": cap, "levels": counts, "first_exclusion": chosen}
            if chosen is None:
                row["full_witness"] = found
            elif save_proofs:
                proof = []
                assert mask_search(grouped, chosen, period, cap, proof) is None
                selected_tapes = [physical[panel] for panel in chosen]
                row["contradicted_tuples"] = verify_cover(selected_tapes, period, cap, proof)
                row["proof"] = proof
            table.append(row)
    return table


def tiny_controls():
    words = list(chain.from_iterable(product(range(2), repeat=length)
                                     for length in (1, 2, 3)))
    count = 0
    for tapes in product(words, repeat=3):
        for period in (2, 3):
            grouped = masks_for(tapes, period)
            raw = buckets(tapes, period)
            for size in (1, 2, 3):
                for subset in combinations(range(3), size):
                    selected = [tapes[i] for i in subset]
                    truth = min(raw_peak(selected, period, (0, *tail))
                                for tail in product(range(period), repeat=size - 1))
                    for cap in (1, 2):
                        proof = []
                        kept = mask_search(grouped, subset, period, cap, proof)
                        replay = reverse_search(raw, subset, period, cap)
                        assert (kept is not None) == (replay is not None) == (truth <= cap)
                        if kept is None:
                            verify_cover(selected, period, cap, proof)
                        else:
                            assert raw_peak(selected, period, kept) <= cap
                            assert raw_peak(selected, period, replay) <= cap
                        count += 1
    return count


def regenerate_plant(row):
    windows = [[(start + offset) % PALETTE for offset in range(row["width"])]
               for start in row["planted_window_starts"]]
    rng = random.Random(row["seed"])
    for _ in range(row["attempts"]):
        tapes = planted_tapes(windows, row["planted_origins"], rng)
    assert len(set(chain.from_iterable(tapes))) == PALETTE
    assert all(no_doubles((66, *tape)) for tape in tapes)
    return tapes


def regenerate_plants(receipt):
    checked = []
    for row in receipt["plants"]:
        cap, period = row["width"], row["period"]
        origins = row["planted_origins"]
        tapes = regenerate_plant(row)
        peak = raw_peak(tapes, period, origins)
        assert peak <= cap
        chosen = tuple(range(len(tapes)))
        forward = mask_search(masks_for(tapes, period), chosen, period, cap)
        reverse = reverse_search(buckets(tapes, period), chosen, period, cap)
        assert forward is not None and reverse is not None
        assert raw_peak(tapes, period, forward) <= cap and raw_peak(tapes, period, reverse) <= cap
        checked.append({"kind": row["kind"], "period": period, "cap": cap, "planted_peak": peak})
    return checked


def verify_relabelling(tapes, mapped):
    labels = {66: 66}
    for a, b in zip(tapes, mapped):
        assert len(a) == len(b)
        for rank, actual in zip(a, b):
            assert labels.setdefault(rank, actual) == actual
    assert len(labels) == len(set(labels.values())) == PALETTE
    for period in PERIODS:
        for actual, expected in zip(buckets(mapped, period), buckets(tapes, period)):
            assert actual == [{labels[rank] for rank in bucket} for bucket in expected]


def main():
    started = utc()
    cpu_start = time.process_time()
    wall_start = time.monotonic()
    set_cpu_limit(BUDGET)
    receipt = json.loads((RESULTS / "main.json").read_text())
    assert all(row["independent"]["minimum"] > max(CAPS) for row in receipt["eye"])
    tiny = tiny_controls()
    plants = regenerate_plants(receipt)
    print(f"{utc()} cardinality qualification passed {tiny} tiny decisions and {len(plants)} plants",
          flush=True)

    tapes, physical, _, hashes, _ = inputs()
    assert hashes == receipt["inputs"]
    rng = random.Random(SEED)
    controls = []
    for _ in range(12):
        seed = rng.getrandbits(64)
        sample, attempts = matched_packet("histogram", tapes, seed)
        result = subset_screen(sample, sample)
        controls.append({"seed": seed, "attempts": attempts, "table": result})
    renamings = []
    for _ in range(12):
        seed = rng.getrandbits(64)
        sample, _ = matched_packet("rank", tapes, seed)
        verify_relabelling(physical, sample)
        renamings.append(seed)

    eye = subset_screen(tapes, physical, save_proofs=True)
    result = {
        "started_utc": started, "finished_utc": utc(),
        "cpu_seconds": time.process_time() - cpu_start,
        "wall_seconds": time.monotonic() - wall_start,
        "seed": SEED, "budget_cpu": BUDGET, "tiny_decisions": tiny, "plants": plants,
        "histogram_controls": controls, "rank_permutation_seeds": renamings, "eye": eye,
    }
    print(write_receipt("cardinality.json", result), flush=True)
    for row in eye:
        print(row["period"], row["cap"], row["first_exclusion"],
              row["levels"][-1]["excluded"], "of", row["levels"][-1]["tested"])
    print(f"{result['cpu_seconds']:.3f} CPU s / {result['wall_seconds']:.3f} wall s")


if __name__ == "__main__":
    main()
