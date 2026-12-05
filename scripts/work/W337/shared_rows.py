"""Phase-support intersections when physical row resets are shared by panels."""

import random
import time
from collections import Counter
from itertools import product

from scripts.work.W337 import model, replay, restarts, support, trial


SEED = trial.SEED * 100 + 7
CPU_CAP = 300
WIDTH = 66
MODES = ("rows", "rows-and-marker")
SIZE = model.SIZE
FULL = support.FULL
LETTER_RANKS = frozenset(replay.ORACLE_ALPHABET.index(c) for c in support.PALETTES[WIDTH])
ZERO_PHASE = support.zero_phase_masks(support.PALETTES[WIDTH], "any-uppercase-keyword")


def segment_mask(sequence, clock, verify):
    option = FULL
    for cell in support.mask_sequence(sequence, clock, ZERO_PHASE):
        option &= cell
    if verify:
        independent = 0
        for phase in range(SIZE):
            q = phase
            for rank in sequence:
                if rank >= support.TAIL and (rank - q) % SIZE not in LETTER_RANKS:
                    break
                q += 1 if clock == "unit" else 1 + divmod(rank, 5)[1]
            else:
                independent |= 1 << phase
        assert option == independent
    return option


def row_masks(body, boundaries, trim, clock, marker_restarts, verify):
    starts = [trim] + [edge for edge in boundaries if trim < edge < len(body)]
    masks = []
    for first, last in zip(starts, starts[1:] + [len(body)]):
        edges = {first, last}
        if marker_restarts:
            for t in range(max(first, 1), last):
                if body[t] == 66:
                    edges.update((t, t + 1))
        edges = sorted(edges)
        segments = [segment_mask(body[lo:hi], clock, verify) for lo, hi in zip(edges, edges[1:])]
        masks.append(segments[0] if all(segments) else 0)
    return masks


def subset_flags(per_panel, phase_count, verify):
    n = len(per_panel)
    full = (1 << phase_count) - 1
    rows = [[panel[index] if index < len(panel) else full for panel in per_panel]
            for index in range(max(map(len, per_panel)))]
    varying = [True] * (1 << n)
    common = [full] * (1 << n)
    for row in rows:
        allowed = [full]
        for subset in range(1, 1 << n):
            bit = subset & -subset
            option = allowed[subset ^ bit] & row[bit.bit_length() - 1]
            allowed.append(option)
            varying[subset] &= bool(option)
            common[subset] &= option
    if verify:
        # Flip the incidence table to ask which entire subsets a phase serves.
        available = [[sum(1 << i for i, mask in enumerate(row) if mask & (1 << phase))
                      for phase in range(phase_count)] for row in rows]
        for subset in range(1, 1 << n):
            assert varying[subset] == all(any(group & subset == subset for group in row) for row in available)
            assert bool(common[subset]) == any(all(row[phase] & subset == subset for row in available)
                                               for phase in range(phase_count))
    return varying, list(map(bool, common))


def qualify():
    rng = random.Random(SEED)
    vary, same = subset_flags(((3, 1), (6, 1), (5, 1)), 3, True)
    assert all(vary[subset] for subset in (3, 5, 6)) and not vary[7]
    assert vary[3] and not same[3]
    for case in range(128):
        size = rng.randrange(3, 8)
        n = rng.randrange(2, 6)
        groups = [tuple(rng.randrange(1 << size) for _ in range(rng.randrange(1, 5))) for _ in range(n)]
        subset_flags(groups, size, True)

    plants = 0
    for (clock, frame), case in product(support.CELLS, range(12)):
        trim = int(frame == "external")
        phases = [66] * 5 if case < 6 else [66] + [rng.randrange(SIZE) for _ in range(4)]
        fronts = [rng.sample(range(support.TAIL), rng.randrange(1, support.TAIL + 1)) for _ in range(3)]
        charts = [tuple(front + [rank for rank in range(SIZE) if rank not in front]) for front in fronts]
        groups = []
        for panel in range(9):
            n = 95 + 3 * panel
            prose = trial.PROSE[(case + panel) % len(trial.PROSE)]
            text = ("A " + (prose + " ") * 2)[:n - trim]
            boundaries = [t for t in (25, 51, 77, 103) if t < n]
            source = tuple(replay.ORACLE_ALPHABET.index(char) for char in text)
            emitted = [66] if trim else []
            for row, (first, last) in enumerate(zip([trim] + boundaries, boundaries + [n])):
                q = phases[row]
                for t in range(first, last):
                    chart = rng.choice(charts)
                    rank = (chart[q:] + chart[:q])[source[t - trim]]
                    emitted.append(rank)
                    q = (q + (rank % 5 if clock == "feedback" else 0) + 1) % SIZE
            assert emitted[0] == 66
            candidate = row_masks(emitted, boundaries, trim, clock, False, True)
            assert all(option & (1 << q) for option, q in zip(candidate, phases))
            marker_candidate = row_masks(emitted, boundaries, trim, clock, True, True)
            assert all(option & (1 << q) for option, q in zip(marker_candidate, phases))
            groups.append(candidate)
        vary, same = subset_flags(groups, SIZE, True)
        assert vary[-1] and (case >= 6 or same[-1])
        plants += 1
    return {"reduced_incidence": 128, "shared_phase_packets": plants, "constant_phase_packets": plants // 2}


def census(packet, ranks, seams, verify):
    bodies = tuple(tuple(ranks[glyph] for glyph in body) for body in packet)
    rows = {}
    for (clock, frame), mode in product(support.CELLS, MODES):
        trim = int(frame == "external")
        panels = [row_masks(body, boundaries, trim, clock, mode == MODES[1], verify)
                  for body, boundaries in zip(bodies, seams)]
        vary, same = subset_flags(panels, SIZE, verify)
        for label, flags in (("shared-by-ordinal", vary), ("one-phase", same)):
            sizes = Counter(bin(subset).count("1") for subset, fits in enumerate(flags) if subset and fits)
            rows[f"{clock}/{frame}/{mode}/{label}"] = [sizes[i] for i in range(1, 10)]
    return rows


def main():
    start, cpu = time.perf_counter(), time.process_time()
    checks = qualify()
    eye, controls, ranks = support.load_inputs()
    seams = restarts.get_seams()
    observed = census(eye, ranks, seams, verify=True)
    references = {}
    for arm, packets in controls.items():
        rows = []
        for index, packet in enumerate(packets):
            if time.process_time() - cpu > CPU_CAP:
                raise RuntimeError(f"Shared-row CPU cap before {arm} packet {index + 1}")
            rows.append(census(packet, ranks, seams, index in (0, len(packets) - 1)))
        references[arm] = {key: [[min(row[key][i] for row in rows), max(row[key][i] for row in rows)]
                                 for i in range(9)] for key in observed}
    result = {"regenerate": "python3 -B -m scripts.work.W337.shared_rows", "seed": SEED,
              "checks": checks, "eye_subset_counts_by_size": observed, "control_ranges_by_size": references,
              "cpu_cap_seconds": CPU_CAP, "cpu_seconds": time.process_time() - cpu,
              "wall_seconds": time.perf_counter() - start}
    trial.dump(model.RESULTS / "shared_rows.json", result)
    print(result["checks"], result["wall_seconds"], flush=True)


if __name__ == "__main__":
    main()
