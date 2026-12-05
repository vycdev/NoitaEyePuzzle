"""Combine the physical advance menu with shared row-reset support checks."""

import random
import time
from collections import Counter
from functools import reduce
from itertools import combinations, product
from operator import and_

from scripts.work.W337 import model, pupil_clocks, replay, restarts, shared_rows, support, trial


SIZE = model.SIZE
FULL = support.FULL
WIDTH = 66
SEED = trial.SEED * 100 + 8
CPU_CAP = 900
CELLS = tuple(product(pupil_clocks.FRAMES, shared_rows.MODES))
SHARED = ("shared-by-ordinal", "one-phase")
SCOPES = support.SCOPES
NAMED = support.zero_phase_masks(support.PALETTES[WIDTH], SCOPES[0])
PLACE = shared_rows.LETTER_RANKS


def reference_bank():
    oracle = replay.Encoder(tuple(range(SIZE)), model.MENU[0], {})
    lookup = []
    for rank in range(SIZE):
        sites = {chart.index(rank) for chart in oracle.charts}
        for offset in range(SIZE):
            allowed = sum(1 << phase for phase in range(SIZE)
                          if any((site - offset - phase) % SIZE in PLACE for site in sites))
            lookup.append(allowed)
    return tuple(lookup)


def segment_mask(sequence, steps):
    named = upper = FULL
    q = 0
    for tag in sequence:
        rank = tag % SIZE
        gate = NAMED[rank]
        if rank >= support.TAIL:
            gate = ((gate >> q) | (gate << (SIZE - q))) & FULL
            upper &= gate
            if not upper:
                return 0, 0
            named &= gate
        elif named:
            named &= ((gate >> q) | (gate << (SIZE - q))) & FULL
        q = (q + steps[tag]) % SIZE
    return named, upper


def reference_mask(records, arm, advances, bank):
    phase_counts = [0] * 5
    named, upper = FULL, FULL
    for rank, pupils in records:
        offset = sum(a * n for a, n in zip(advances, phase_counts)) % SIZE
        valid = bank[rank * SIZE + offset]
        named &= valid
        if rank >= support.TAIL:
            upper &= valid
        phase_counts[pupils[arm]] += 1
    return named, upper


def segment_layout(tagged, physical, seams):
    """Cache each distinct slice once across the four framing/reset cells."""
    tapes, physical_tapes, plans = [], [], {}
    seen = {}
    for frame, mode in CELLS:
        trim = int(frame == "external")
        plans[frame, mode] = []
        for panel, (body, starts) in enumerate(zip(tagged, seams)):
            edges = [trim] + [edge for edge in starts if trim < edge < len(body)] + [len(body)]
            chunks = []
            for first, last in zip(edges, edges[1:]):
                cuts = {first, last}
                if mode == "rows-and-marker":
                    for t in range(max(first, 1), last):
                        if body[t] % SIZE == 66:
                            cuts.update((t, t + 1))
                cuts = sorted(cuts)
                row = []
                for lo, hi in zip(cuts, cuts[1:]):
                    key = (panel, lo, hi)
                    if key not in seen:
                        seen[key] = len(tapes)
                        tapes.append(body[lo:hi])
                        if physical:
                            physical_tapes.append(physical[panel][lo:hi])
                    row.append(seen[key])
                chunks.append(tuple(row))
            plans[frame, mode].append(tuple(chunks))
    return tapes, physical_tapes, plans


def max_supported(panels):
    rows = max(map(len, panels))
    active = [body + (FULL,) * (rows - len(body)) for body in panels if all(body)]
    best = 0

    def search(first, size, allowed):
        nonlocal best
        best = max(best, size)
        for i in range(first, len(active)):
            if size + len(active) - i <= best:
                break
            candidate = tuple(a & b for a, b in zip(allowed, active[i]))
            if all(candidate):
                search(i + 1, size + 1, candidate)

    search(0, 0, (FULL,) * rows)
    return best


def reference_max(panels):
    rows = max(map(len, panels))
    eligible = [body + (FULL,) * (rows - len(body)) for body in panels if all(body)]
    for size in range(len(eligible), 0, -1):
        if any(all(reduce(and_, phase) for phase in zip(*subset))
               for subset in combinations(eligible, size)):
            return size
    return 0


def measure(plan, segment_values, verify):
    result = {}
    for scope_index, scope in enumerate(SCOPES):
        rows = [tuple(segment_values[parts[0]][scope_index]
                      if all(segment_values[index][scope_index] for index in parts) else 0
                      for parts in panel) for panel in plan]
        for sharing, options in zip(SHARED, (rows, [(reduce(and_, body),) for body in rows])):
            largest = max_supported(options)
            if verify:
                assert largest == reference_max(options)
            result[scope, sharing] = largest
    return result


def planted(case, arm, frame, advances, rng):
    coords = (((0, 0), (0, 1), (1, 0)), ((1, 2), (1, 1), (0, 2)))
    roles = tuple(pupil_clocks.physical_record(replay.digits(c), triangle)[1]
                  for triangle in coords for c in range(SIZE))
    table = tuple(advances[pupils[arm]] for pupils in roles)
    charts = model.build_charts()
    phases = [66] * 5 if case == 0 else [66] + [rng.randrange(SIZE) for _ in range(4)]
    trim = int(frame == "external")
    tagged, physical, seams = [], [], []
    for panel in range(9):
        n = 92 + panel * 4
        source = ("A " + trial.PROSE[(case + panel) % len(trial.PROSE)] * 2)[:n - trim]
        starts = [i for i in (25, 51, 77, 103) if i < n]
        canonical = [66] if trim else []
        for row, (first, last) in enumerate(zip([trim] + starts, starts + [n])):
            q = phases[row]
            for t in range(first, last):
                chart = rng.choice(charts)
                p = replay.ORACLE_ALPHABET.index(source[t - trim])
                c = (chart[q:] + chart[:q])[p]
                canonical.append(c)
                q = (q + advances[roles[c + (t % 2) * SIZE][arm]]) % SIZE
        assert canonical[0] == 66
        tags = tuple(c + (t % 2) * SIZE for t, c in enumerate(canonical))
        tagged.append(tags)
        physical.append(tuple((tag % SIZE, roles[tag]) for tag in tags))
        seams.append(starts)
    return table, segment_layout(tagged, physical, seams)


def qualify(laws, bank):
    rng = random.Random(SEED)
    checked = 0
    for arm, frame, case in product(range(len(pupil_clocks.ARM)), pupil_clocks.FRAMES, range(2)):
        advance = tuple(rng.randint(1, 5) for _ in range(5))
        table, (tapes, independent, plans) = planted(case, arm, frame, advance, rng)
        assert table in laws
        segments = [segment_mask(tape, table) for tape in tapes]
        assert segments == [reference_mask(tape, arm, advance, bank) for tape in independent]
        for mode in shared_rows.MODES:
            result = measure(plans[frame, mode], segments, True)
            assert all(result[scope, SHARED[0]] == 9 for scope in SCOPES)
            assert case or all(result[scope, SHARED[1]] == 9 for scope in SCOPES)
        checked += 1
    return checked


def census(laws, plan, bank, deadline):
    tapes, physical, templates = plan
    counts = {frame: {mode: {scope: {sharing: Counter() for sharing in SHARED} for scope in SCOPES}
                      for mode in shared_rows.MODES} for frame in pupil_clocks.FRAMES}
    for i, (table, (arm, advances)) in enumerate(laws.items()):
        if i % 256 == 0 and time.process_time() >= deadline:
            raise RuntimeError(f"Combined row CPU cap at {i}/{len(laws)} in active packet")
        masks = [segment_mask(tape, table) for tape in tapes]
        if physical:
            assert masks == [reference_mask(tape, arm, advances, bank) for tape in physical]
        for (frame, mode), panels in templates.items():
            for (scope, sharing), largest in measure(panels, masks, bool(physical)).items():
                counts[frame][mode][scope][sharing][largest] += 1
    return counts


def main():
    start, cpu = time.perf_counter(), time.process_time()
    laws = pupil_clocks.menu()
    bank = reference_bank()
    checks = qualify(laws, bank)
    eye, controls, ranks = support.load_inputs()
    assert all(glyph == rank for glyph, rank in ranks.items())
    native, records = model.read_csv(model.CSV.read_bytes())
    atlas, _ = replay.read_physical(model.JSON.read_bytes(), model.NAMES, records)
    frames = tuple(rows[0] for rows in native)
    seams = restarts.get_seams()
    planned = segment_layout(*pupil_clocks.layouts(eye, atlas, frames, native=True, both_routes=True), seams)
    observed = census(laws, planned, bank, cpu + CPU_CAP)
    print("Eye segments and independent census complete", flush=True)
    controls_done = {}
    for arm, packets in controls.items():
        controls_done[arm] = {}
        for i in (0, len(packets) - 1):
            planned = segment_layout(*pupil_clocks.layouts(packets[i], atlas, frames), seams)
            controls_done[arm][i + 1] = census(laws, planned, bank, cpu + CPU_CAP)
            print(f"{arm} packet {i + 1} complete", flush=True)
    receipt = {"regenerate": "python3 -B -m scripts.work.W337.cross_rows", "seed": SEED,
               "plant_packets": checks, "clocks": len(laws), "eye": observed, "control_tables": controls_done,
               "cpu_cap_seconds": CPU_CAP, "cpu_seconds": time.process_time() - cpu,
               "wall_seconds": time.perf_counter() - start}
    trial.dump(model.RESULTS / "cross_rows.json", receipt)
    print(receipt["wall_seconds"], flush=True)


if __name__ == "__main__":
    main()
