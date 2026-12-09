"""An 83-glyph necessary condition for all stationary relative pupil maps."""

from collections import Counter
import itertools
import json
from pathlib import Path
import random
import time

import phases
import replay
import trial


PERIOD = 50
LIMIT = 83
PHASE_MASK = (1 << PERIOD) - 1
IDENTITY = tuple(range(5))
REMAPS = tuple(p for p in itertools.permutations(IDENTITY) if p != IDENTITY)
PROBES = ((1, 0, 2, 3, 4), (4, 3, 2, 1, 0))
WEIGHTS = (25, 5, 1)
AXIS_MASKS = tuple(
    tuple(sum(PHASE_MASK << (PERIOD * rank) for rank in range(125) if rank // weight % 5 == digit)
          for digit in IDENTITY)
    for weight in WEIGHTS
)


def compile_axis_moves(permutation):
    plans = []
    for weight, masks in zip(WEIGHTS, AXIS_MASKS):
        by_shift = {}
        for digit, to in enumerate(permutation):
            shift = PERIOD * weight * (to - digit)
            by_shift[shift] = by_shift.get(shift, 0) | masks[digit]
        plans.append(tuple(by_shift.items()))
    return tuple(plans)


MOVES = {p: compile_axis_moves(p) for p in REMAPS}


def shift_axis(word, moves):
    result = 0
    for shift, axis_mask in moves:
        part = word & axis_mask
        result |= (part << shift) if shift >= 0 else (part >> -shift)
    return result


def move_selector(word, selector, moves):
    if selector & 4:
        word = shift_axis(word, moves[0])
    if selector & 2:
        word = shift_axis(word, moves[1])
    if selector & 1:
        word = shift_axis(word, moves[2])
    return word


def pack(values):
    return sum(value << (PERIOD * rank) for rank, value in enumerate(values))


def coordinate_sets(panels, bits, reset, held):
    """Independent parser uses only raw rows and direct pupil coordinates."""
    bins = [[set() for _ in range(8)] for _ in range(PERIOD)]
    for panel in panels:
        shapes = replay.shape_triangles(panel.widths)[2:]
        symbols = []
        for triangle in shapes:
            rank = int("".join(str(panel.rows[r][c]) for r, c in triangle), 5)
            offsets = [replay.clock_index(panel.widths, r, c, reset, held) for r, c in triangle]
            symbols.append((rank, *offsets))
        for phase, banks in enumerate(bins):
            for rank, a, b, c in symbols:
                selector = 4 * bits[(a + phase) % PERIOD] + 2 * bits[(b + phase) % PERIOD] + bits[(c + phase) % PERIOD]
                banks[selector].add(rank)
    return bins


def packed_sources(panels, layout):
    presence = [[0] * 125 for _ in range(8)]
    for panel, sites in zip(panels, layout):
        for rank, branches in zip(panel.ranks[2:], sites):
            for selector, active in branches:
                presence[selector][rank] |= active
    return tuple(pack(ranks) for ranks in presence)


def phase_count_planes(words, moves):
    combined = words[0]
    for index in range(1, 8):
        combined |= move_selector(words[index], index, moves)
    planes = []
    while combined:
        phases.add_phase_counts(planes, combined & PHASE_MASK)
        combined >>= PERIOD
    return planes


def min_and_passes(planes):
    remaining = PHASE_MASK
    minimum = 0
    for i in reversed(range(len(planes))):
        zeros = remaining & ~planes[i]
        if zeros:
            remaining = zeros
        else:
            minimum |= 1 << i
    equal, below = PHASE_MASK, 0
    for i in reversed(range(max(len(planes), LIMIT.bit_length()))):
        ones = planes[i] if i < len(planes) else 0
        if LIMIT & (1 << i):
            below |= equal & ~ones
            equal &= ones
        else:
            equal &= ~ones
    return minimum, bin(below | equal).count("1")


def direct_table(permutation):
    table = []
    for selector in range(8):
        ranks = []
        for raw in range(125):
            digs = (raw // 25, raw % 25 // 5, raw % 5)
            mapped = [permutation[digit] if selector & (4 >> k) else digit for k, digit in enumerate(digs)]
            ranks.append(int("".join(map(str, mapped)), 5))
        table.append(tuple(ranks))
    return tuple(table)


DIRECT = {p: direct_table(p) for p in REMAPS}


def direct_spectrum(sources, transformation):
    sizes = []
    for phase in sources:
        symbols = set()
        for letter_bank, mapping in zip(phase, transformation):
            symbols.update(mapping[rank] for rank in letter_bank)
        sizes.append(len(symbols))
    return sizes


def check_direct_sources(packed, by_phase):
    for selector, word in enumerate(packed):
        reconstructed = 0
        for phase, groups in enumerate(by_phase):
            for rank in groups[selector]:
                reconstructed |= 1 << (PERIOD * rank + phase)
        assert word == reconstructed


def qualify(deadline):
    checks = 0
    for relative in REMAPS:
        if time.process_time() >= deadline:
            raise RuntimeError("Capped: 900 seconds CPU")
        for selector, exact in enumerate(DIRECT[relative]):
            for raw, dst in enumerate(exact):
                # Multiple independent phase bits in each input block.
                source = 0b10000000101 | (1 << (PERIOD - 1))
                word = source << (PERIOD * raw)
                assert move_selector(word, selector, MOVES[relative]) == source << (PERIOD * dst)
                checks += 1
    assert checks == 119 * 8 * 125
    for size in range(126):
        planes = []
        for _ in range(size):
            phases.add_phase_counts(planes, PHASE_MASK)
        assert min_and_passes(planes) == (size, PERIOD if size <= LIMIT else 0)

    given = trial.MENU[0]
    a, b = (2, 4, 1, 3, 0), (1, 0, 4, 2, 3)
    relative = tuple(a[b.index(digit)] for digit in range(5))
    assert relative in REMAPS
    tested = []
    for size in (83, 84):
        chart = tuple(range(42)) + tuple(range(125 - size + 42, 125))
        assert len(set(chart)) == size
        clear = trial.fixture("known-map", (50, 66) + chart)
        rotated = []
        for row, line in enumerate(clear.rows):
            written = []
            for col, digit in enumerate(line):
                index = replay.clock_index(clear.widths, row, col, given.restart, True)
                encoding = b if index is not None and given.bits[(index + 17) % PERIOD] else a
                written.append(digit if index is None else encoding[digit])
            rotated.append(tuple(written))
        rotated = tuple(rotated)
        wire = trial.Panel(clear.name, rotated, clear.triangles, replay.read(rotated))
        layout, _ = phases.compiled_layout((wire,), given.bits, given.restart, True)
        packed = packed_sources((wire,), layout)
        coordinate = coordinate_sets((wire,), given.bits, given.restart, True)
        check_direct_sources(packed, coordinate)
        spectrum = direct_spectrum(coordinate, DIRECT[relative])
        expected = phases.unpack(phase_count_planes(packed, MOVES[relative]), PERIOD)
        assert expected == spectrum and spectrum[17] == size
        tested.append(size)
    return {"permutation_basis_checks": checks, "uniform_count_checks": 126,
            "known_chart_capacity_controls": tested}


def census(panels, clocks, audit, deadline):
    clock_minima = Counter()
    best = 125
    passes = 0
    for setting, held, layout in clocks:
        if time.process_time() >= deadline:
            raise RuntimeError("Capped: 900 seconds CPU")
        packed = packed_sources(panels, layout)
        if audit:
            physical = coordinate_sets(panels, setting.bits, setting.restart, held)
            check_direct_sources(packed, physical)
        for relative in REMAPS:
            planes = phase_count_planes(packed, MOVES[relative])
            low, allowed = min_and_passes(planes)
            if audit == "all" or (audit == "probes" and relative in PROBES):
                expected = direct_spectrum(physical, DIRECT[relative])
                assert phases.unpack(planes, PERIOD) == expected
                assert low == min(expected) and allowed == sum(size <= LIMIT for size in expected)
            clock_minima[low] += 1
            passes += allowed
            best = min(best, low)
    return {"minimum_distinct": best, "under_84_declarations": passes,
            "counts_of_clock_and_map_minima": dict(sorted(clock_minima.items()))}


def main():
    start, wall, cpu = trial.utc(), time.perf_counter(), time.process_time()
    deadline = cpu + 900
    qualification = qualify(deadline)
    panels = trial.load_eye()
    clocks = []
    for setting, held in itertools.product((s for s in trial.MENU[:-1] if s.sign == 1), (False, True)):
        layout, _ = phases.compiled_layout(panels, setting.bits, setting.restart, held)
        clocks.append((setting, held, layout))
    declarations = len(clocks) * PERIOD * len(REMAPS)
    assert declarations == 95200
    eye = census(panels, clocks, "all", deadline)
    print(f"Eye arbitrary-map capacity: {eye}", flush=True)

    literal_path = trial.RESULTS / "literal.json"
    literal = json.loads(literal_path.read_bytes())
    master, nulls = random.Random(trial.SEED), {}
    for family in ("histogram", "euler"):
        nulls[family] = []
        for i, (packet, record) in enumerate(trial.control_packets(panels, master, family)):
            stored = literal["nulls"][family][i]
            assert all(stored[key] == value for key, value in record.items())
            audit = "probes" if i in (0, trial.DRAWS - 1) else ""
            result = census(packet, clocks, audit, deadline)
            nulls[family].append(result)
            if (i + 1) % 13 == 0:
                print(f"{family}: {i+1}/{trial.DRAWS} full capacity menus", flush=True)

    protocol = trial.NOTE.read_text(encoding="utf-8").split("### Follow-up 6 — Arbitrary stationary orientation maps\n", 1)[1]
    protocol = protocol.split("\n### ", 1)[0].split("\n## ", 1)[0].strip()
    trial.dump(trial.RESULTS / "palette.json", {
        "start": start, "end": trial.utc(), "wall_seconds": time.perf_counter() - wall,
        "cpu_seconds": time.process_time() - cpu, "cpu_cap": 900, "declarations": declarations,
        "protocol_sha256": trial.digest(protocol.encode("utf-8")), "code": trial.pin(Path(__file__).resolve()),
        "literal_receipt": trial.pin(literal_path), "regenerate": "python3 -B scripts/work/W436/palette.py",
        "qualification": qualification, "eye": eye, "nulls": nulls, "probe_map_count": len(PROBES),
    })


if __name__ == "__main__":
    main()
