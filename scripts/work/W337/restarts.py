"""Bound the out-of-palette cells left after fixed or arbitrary W337 restarts."""

import random
import time
from functools import lru_cache
from itertools import accumulate, product

from scripts.work.W337 import model, replay, support, trial


NAMED = ("before-66", "after-66", "row-pair", "row-and-both-marker")
SEED = trial.SEED * 100 + 3
CPU_CAP = 600


def segment_counter(masks):
    # Each phase has one bit per invalid cell. Slice that bitset at the cut.
    bad = [0] * support.SIZE
    for cell, mask in enumerate(masks):
        excluded = support.FULL ^ mask
        while excluded:
            bit = excluded & -excluded
            bad[bit.bit_length() - 1] |= 1 << cell
            excluded ^= bit

    @lru_cache(maxsize=None)
    def cost(start, stop):
        window = (1 << stop) - (1 << start)
        return min(bin(window & phase).count("1") for phase in bad)

    return cost


def prefix_counter(masks):
    cumulative = [tuple(accumulate((not mask & (1 << phase) for mask in masks), initial=0))
                  for phase in range(support.SIZE)]

    @lru_cache(maxsize=None)
    def cost(start, stop):
        return min(phase[stop] - phase[start] for phase in cumulative)

    return cost


def partition_cost(cost, size, boundaries):
    edges = [0] + sorted(set(edge for edge in boundaries if 0 < edge < size)) + [size]
    return sum(cost(lo, hi) for lo, hi in zip(edges, edges[1:]))


def greedy_resets(masks, full):
    resets = 0
    allowed = full
    for mask in masks:
        updated = allowed & mask
        if not updated:
            assert mask
            resets += 1
            updated = mask
        allowed = updated
    return resets


def shortest_path_resets(masks, full):
    if not masks:
        return 0
    best = [0]
    for stop in range(1, len(masks) + 1):
        choices = []
        allowed = full
        for start in range(stop - 1, -1, -1):
            allowed &= masks[start]
            if not allowed:
                break
            choices.append(best[start] + 1)
        best.append(min(choices))
    return best[-1] - 1


def positions(body, trim):
    occurrences = [[] for _ in range(support.SIZE)]
    for i, rank in enumerate(body):
        if i + trim > 0:
            occurrences[rank].append(i)
    return occurrences


def named_boundaries(occurrences, seams):
    before = occurrences[66]
    after = [i + 1 for i in before]
    return (before, after, seams, [*seams, *before, *after])


def reset_profile(masks, occurrences, seams, marker_positions, independent=False):
    fast = segment_counter(masks)
    slow = prefix_counter(masks) if independent else None

    def cost(cuts):
        primary = partition_cost(fast, len(masks), cuts)
        if slow:
            assert primary == partition_cost(slow, len(masks), cuts)
        return primary

    named = [cost(edges) for edges in named_boundaries(occurrences, seams)]
    before = [cost(edges) for edges in occurrences]
    after = [cost([i + 1 for i in edges]) for edges in occurrences]
    assert (named[0], named[1]) == (before[66], after[66])
    windows = []
    start = 0
    for stop in [*marker_positions, len(masks)]:
        windows.append(masks[start:stop])
        start = stop + 1
    resets = [greedy_resets(cells, support.FULL) for cells in [masks, *windows]]
    if independent:
        assert resets == [shortest_path_resets(cells, support.FULL) for cells in [masks, *windows]]
    return named, before, after, resets[0], max(resets[1:], default=0)


def make_planted_body(clock, frame, variant, case, rng):
    # Fake row pairs have 30 trigram cells each and the first body glyph is 66.
    prose = trial.PROSE[(case + variant) % len(trial.PROSE)]
    trim = int(frame == "external")
    preset_markers = (22, 56, 88)
    tags = sorted(support.PALETTES[38])
    for attempt in range(1, 65):
        text = prose
        if variant == 1 and not trim:
            if attempt < 64:
                tag = rng.choice(tags)
            else:
                step = 1 if clock == "unit" else 2
                tag = replay.ORACLE_ALPHABET[(replay.ORACLE_ALPHABET.index(prose[0]) + step) % support.SIZE]
                assert tag in support.PALETTES[38]
            text = tag + prose
        seams = [canonical - trim for canonical in range(29, len(text) + trim, 30)]
        q = rng.randrange(support.SIZE)
        first = [66] if trim else []
        emitted = []
        active = 0
        for t, letter in enumerate(text):
            p = replay.ORACLE_ALPHABET.index(letter)
            if t + trim == 0:
                q = (66 - p) % support.SIZE
            if variant in (0, 3) and t in preset_markers:
                reset = (66 - p) % support.SIZE
                active += reset != q
                q = reset
            if variant in (2, 3) and t in seams:
                reset = rng.randrange(support.SIZE)
                active += reset != q
                q = reset
            front = rng.sample(range(support.TAIL), rng.randrange(1, support.TAIL + 1))
            chart = tuple(front + [r for r in range(support.SIZE) if r not in front])
            rank = (chart[q:] + chart[:q])[p]
            emitted.append(rank)
            q = (q + (rank % 5 if clock == "feedback" else 0) + 1) % support.SIZE
            if variant in (1, 3) and rank == 66 and t + trim > 0 and t < len(text) - 1:
                reset = rng.randrange(support.SIZE)
                if attempt == 64 and reset == q:
                    reset = (q + 1) % support.SIZE
                active += reset != q
                q = reset
        if active:
            assert (first + emitted)[0] == 66 and set(text) <= support.PALETTES[38]
            return emitted, seams, active, attempt
    raise RuntimeError("Synthetic restart qualification capped")


def qualify(mask_bank):
    rng = random.Random(SEED)
    for _ in range(128):
        width = rng.randrange(3, 7)
        full = (1 << width) - 1
        masks = [rng.randint(1, full) for _ in range(rng.randrange(2, 10))]
        feasible = []
        for cuts in range(1 << (len(masks) - 1)):
            edges = [0] + [i for i in range(1, len(masks)) if cuts & (1 << (i - 1))] + [len(masks)]
            if all(any(all(mask & (1 << phase) for mask in masks[lo:hi]) for phase in range(width))
                   for lo, hi in zip(edges, edges[1:])):
                feasible.append(len(edges) - 2)
        assert greedy_resets(masks, full) == shortest_path_resets(masks, full) == min(feasible)
    attempts, active_resets = [], []
    for (clock, frame), variant, case in product(support.CELLS, range(len(NAMED)), range(3)):
        body, seams, active, attempt = make_planted_body(clock, frame, variant, case, rng)
        allowed = support.mask_sequence(body, clock, mask_bank[38])
        support.verify_masks(body, clock, "any-uppercase-keyword", support.PALETTES[38], allowed)
        named, *_ = reset_profile(allowed, positions(body, int(frame == "external")), seams,
                                  [i for i, c in enumerate(body) if c == 66], independent=True)
        assert named[variant] == 0
        attempts.append(attempt)
        active_resets.append(active)
    return {"exhaustive_tiny_cases": 128, "known_restart_bodies": len(attempts),
            "max_enrollment_draws": max(attempts), "active_plant_resets": sum(active_resets)}


def get_seams():
    raw, records = model.read_csv(model.CSV.read_bytes())
    physical, _ = replay.read_physical(model.JSON.read_bytes(), model.NAMES, records)
    seams = []
    for name, panel, source in zip(model.NAMES, physical, raw):
        from_csv = [i - 1 for i in range(1, len(source)) if records[name][i][1] != records[name][i - 1][1]]
        from_native = []
        pair = None
        for i, (_, _, coords) in enumerate(panel[1]):
            top = min(r for r, _ in coords)
            if pair is not None and top != pair:
                from_native.append(i - 1)
            pair = top
        assert from_native == from_csv
        seams.append(from_native)
    return seams


def eligible(rows, budget):
    return sum(value <= budget for value in rows)


def profile(packet, ranks, seams, mask_bank, independent):
    canonical = [tuple(ranks[glyph] for glyph in panel) for panel in packet]
    records = {}
    for clock, frame in support.CELLS:
        trim = int(frame == "external")
        cases = {}
        for width, bank in mask_bank.items():
            reports = []
            for panel, boundaries in zip(canonical, seams):
                body = panel[trim:]
                masked = support.mask_sequence(body, clock, bank)
                reports.append(reset_profile(masked, positions(body, trim), [cut - trim for cut in boundaries],
                                             [i for i, c in enumerate(body) if c == 66], independent))
            named = dict(zip(NAMED, zip(*(item[0] for item in reports))))
            marker_counts = {}
            for mode, field in (("before", 1), ("after", 2)):
                across_panels = list(zip(*(item[field] for item in reports)))
                marker_counts[mode] = {budget: sum(eligible(counts, budget) >= 2 for counts in across_panels)
                                       for budget in (0, 2)}
            cases[width] = {"named_marker_and_rows": named, "marker_counts": marker_counts,
                            "minimum_unrestricted_resets": [item[3] for item in reports],
                            "max_resets_in_marker_free_window": [item[4] for item in reports]}
        records[f"{clock}/{frame}"] = cases
    return records


def overview(result):
    metrics = {}
    for cell, cases in result.items():
        for width, row in cases.items():
            prefix = f"{cell}/{width}"
            for name, counts in row["named_marker_and_rows"].items():
                metrics[f"{prefix}/{name}/total_outside"] = sum(counts)
                for budget in (0, 2):
                    metrics[f"{prefix}/{name}/eligible_at_{budget}"] = eligible(counts, budget)
            for mode, counts in row["marker_counts"].items():
                for budget, count in counts.items():
                    metrics[f"{prefix}/all-markers-{mode}/passing_at_{budget}"] = count
            metrics[f"{prefix}/unrestricted_resets"] = sum(row["minimum_unrestricted_resets"])
            metrics[f"{prefix}/max_resets_in_marker_free_window"] = max(row["max_resets_in_marker_free_window"])
    return metrics


def main():
    start, cpu = time.perf_counter(), time.process_time()
    mask_bank = {width: support.zero_phase_masks(palette, "any-uppercase-keyword")
                 for width, palette in support.PALETTES.items()}
    checks = qualify(mask_bank)
    eye, controls, ranks = support.load_inputs()
    seams = get_seams()
    actual = profile(eye, ranks, seams, mask_bank, True)
    ranges = {}
    for arm, packets in controls.items():
        rows = []
        for index, packet in enumerate(packets):
            if time.process_time() - cpu > CPU_CAP:
                raise RuntimeError(f"Restart cap before {arm} packet {index + 1}")
            rows.append(overview(profile(packet, ranks, seams, mask_bank, index in (0, len(packets) - 1))))
        ranges[arm] = {key: [min(row[key] for row in rows), max(row[key] for row in rows)]
                       for key in rows[0]}
    result = {"regenerate": "python3 -B -m scripts.work.W337.restarts", "seed": SEED,
              "checks": checks, "canonical_row_starts": seams, "eye": actual, "control_ranges": ranges,
              "cpu_cap_seconds": CPU_CAP, "cpu_seconds": time.process_time() - cpu,
              "wall_seconds": time.perf_counter() - start}
    trial.dump(model.RESULTS / "restarts.json", result)
    print(result["checks"], result["wall_seconds"], flush=True)


if __name__ == "__main__":
    main()
