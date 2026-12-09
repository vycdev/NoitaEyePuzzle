"""Repeat the BACKGROUND inventory screen with horizontal edge reversals."""

from collections import Counter
import itertools
import json
from pathlib import Path
import random
import time

import compass
import palette
import phases
import replay
import trial


TRAVERSALS = ("all-reverse", "east-reverse", "west-reverse")
LAWS = (("mod5", 1), ("mod5", -1), ("compass", 1), ("compass", 2), ("compass", 3))


def reversed_columns(panel, traversal):
    return traversal == "all-reverse" or panel.name.startswith(traversal.split("-")[0])


def compiled_layout(panels, bits, restart, held, traversal):
    all_options, cache = [], {}
    for panel in panels:
        reverse = reversed_columns(panel, traversal)
        protected = set(panel.triangles[0] + panel.triangles[1])
        offsets, clock = {}, 0
        for row, width in enumerate(panel.widths):
            if restart == "pair" and row % 2 == 0:
                clock = 0
            columns = range(width - 1, -1, -1) if reverse else range(width)
            for col in columns:
                if (row, col) in protected:
                    clock += held
                else:
                    offsets[row, col] = clock
                    clock += 1
        options = []
        for triangle in panel.triangles[2:]:
            sites = tuple(offsets[site] % 50 for site in triangle)
            if sites not in cache:
                cache[sites] = phases.phase_choices(bits, sites)
            options.append(cache[sites])
        all_options.append(options)
    return all_options


def coordinate_index(widths, row, col, restart, held, reverse):
    """Independent index from column reflections and lengths, without a clock walk."""
    if row < 2 and col < 3:
        return None
    start_row = row - row % 2 if restart == "pair" else 0
    before_row = sum(widths[start_row:row])
    into_row = widths[row] - 1 - col if reverse else col
    if not held:
        before_row -= 3 * max(0, min(2, row) - start_row)
        if row < 2 and not reverse:
            into_row -= 3
    return before_row + into_row


def turn_digit(kind, move, digit):
    return (digit + move) % 5 if kind == "mod5" else compass.TURN_MAPS[move % 4][digit]


def native(panel, rows, setting, phase, held, traversal, kind, move):
    bits = setting.bits
    reverse = reversed_columns(panel, traversal)
    result = []
    for row, row_values in enumerate(rows):
        line = []
        for col, digit in enumerate(row_values):
            index = coordinate_index(panel.widths, row, col, setting.restart, held, reverse)
            if index is not None and bits[(index + phase) % 50]:
                digit = turn_digit(kind, move, digit)
            line.append(digit)
        result.append(tuple(line))
    return tuple(result)


def raw_counters(panels, setting, held, traversal):
    result = []
    bits = setting.bits
    for panel in panels:
        reverse = reversed_columns(panel, traversal)
        records = []
        for triangle in replay.shape_triangles(panel.widths)[2:]:
            rank = int("".join(str(panel.rows[r][c]) for r, c in triangle), 5)
            offsets = [coordinate_index(panel.widths, r, c, setting.restart, held, reverse) for r, c in triangle]
            records.append((rank, *offsets))
        by_phase = []
        for phase in range(50):
            banks = [Counter() for _ in range(8)]
            for rank, a, b, c in records:
                selector = 4 * bits[(a + phase) % 50] + 2 * bits[(b + phase) % 50] + bits[(c + phase) % 50]
                banks[selector][rank] += 1
            by_phase.append(banks)
        result.append(by_phase)
    return result


def law_table(kind, move):
    return phases.TABLES[move] if kind == "mod5" else compass.TABLES[move]


def direct_counts(raw_panel, table):
    return [sum(n for selector, choices in enumerate(banks) for rank, n in choices.items()
                if table[rank][selector] >= 83) for banks in raw_panel]


def combine_counters(raw):
    combined = []
    for by_panel in zip(*raw):
        merged = [set() for _ in range(8)]
        for banks in by_panel:
            for ranks, source in zip(merged, banks):
                ranks.update(source)
        combined.append(merged)
    return combined


def for_edge(panels, traversal):
    return tuple((setting, held, compiled_layout(panels, setting.bits, setting.restart, held, traversal))
                 for setting, held in itertools.product((s for s in trial.MENU[:-1] if s.sign == 1), (False, True)))


def score(panels, traversal, plans, verify, deadline):
    min_palette = 125
    min_invalid = 125 * len(panels)
    min_panel_invalid = [125] * len(panels)
    capacity_passes = 0
    full_offers = []
    for setting, held, layout in plans:
        if time.process_time() >= deadline:
            raise RuntimeError("Capped: 1200 seconds CPU")
        source = palette.packed_sources(panels, layout)
        if verify:
            raw = raw_counters(panels, setting, held, traversal)
            sets = combine_counters(raw)
            palette.check_direct_sources(source, sets)
        for relative in palette.REMAPS:
            planes = palette.phase_count_planes(source, palette.MOVES[relative])
            low, passes = palette.min_and_passes(planes)
            min_palette = min(min_palette, low)
            capacity_passes += passes
            if verify:
                exact = palette.direct_spectrum(sets, palette.DIRECT[relative])
                assert phases.unpack(planes, 50) == exact
        for kind, move in LAWS:
            if kind == "mod5":
                by_panel, _ = phases.stats(panels, layout, move, 50)
            else:
                by_panel, _ = compass.packet_profile(panels, layout, move)
            if verify:
                assert by_panel == [direct_counts(records, law_table(kind, move)) for records in raw]
            min_invalid = min(min_invalid, min(map(sum, zip(*by_panel))))
            for i, (panel, counts) in enumerate(zip(panels, by_panel)):
                min_panel_invalid[i] = min(min_panel_invalid[i], min(counts))
                for phase, count in enumerate(counts):
                    if count:
                        continue
                    clear = native(panel, panel.rows, setting, phase, held, traversal, kind, -move)
                    ranks = replay.read(clear)
                    assert ranks[:2] == panel.ranks[:2] and all(rank < 83 for rank in ranks[2:])
                    text = "".join(trial.ALPHABET[rank] for rank in ranks[2:])
                    replayed = replay.paint(panel.widths, ranks[:2] + tuple(trial.ALPHABET.index(c) for c in text))
                    assert native(panel, replayed, setting, phase, held, traversal, kind, move) == panel.rows
                    full_offers.append({"panel": panel.name, "group_order": setting.group, "within": setting.within,
                                        "phase": phase, "reset": setting.restart, "held_counts": held,
                                        "law": kind, "move": move, "text": text})
    return {"minimum_distinct": min_palette, "capacity_passes": capacity_passes,
            "minimum_invalid": min_invalid, "minimum_per_panel_invalid": min_panel_invalid,
            "complete_body_offers": len(full_offers)}, full_offers


def qualify(plants):
    texts = plants + [trial.ALPHABET, trial.ALPHABET[::-1]]
    names = ("east-1", "west-1", "east-2", "west-2")
    clear = tuple(trial.fixture(name, (50, 66) + tuple(trial.ALPHABET.index(c) for c in text))
                  for name, text in zip(names, texts))
    checks = wrong = 0
    for traversal in TRAVERSALS:
        for setting, held, layout in for_edge(clear, traversal):
            for (kind, move), phase in itertools.product(LAWS, (1, 17, 49)):
                cipher = []
                for panel in clear:
                    moved = native(panel, panel.rows, setting, phase, held, traversal, kind, move)
                    ranks = replay.read(moved)
                    wire = trial.Panel(panel.name, moved, panel.triangles, ranks)
                    assert ranks[:2] == panel.ranks[:2]
                    assert native(wire, moved, setting, phase, held, traversal, kind, -move) == panel.rows
                    wrong += native(wire, moved, setting, phase, held, "native", kind, -move) != panel.rows
                    cipher.append(wire)
                if kind == "mod5":
                    counts, support = phases.stats(cipher, layout, move, 50)
                else:
                    counts, support = compass.packet_profile(cipher, layout, move)
                assert all(row[phase] == 0 for row in counts)
                assert support[phase] == 83
                checks += len(clear)
    assert wrong
    return {"supplied_bodies": checks, "wrong_start_altered_rows": wrong}


def main():
    start, wall, cpu = trial.utc(), time.perf_counter(), time.process_time()
    deadline = cpu + 1200
    receipts = {name: json.loads((trial.RESULTS / f"{name}.json").read_bytes())
                for name in ("phases", "compass", "palette")}
    assert receipts["phases"]["qualification"]["full_recovered"] == 288
    assert receipts["compass"]["qualification"]["truth_table_entries"] == 3000
    assert receipts["palette"]["qualification"]["permutation_basis_checks"] == 119000
    plants, _ = trial.edition_material()
    qualification = qualify(plants)
    panels = trial.load_eye()
    plans = {traversal: for_edge(panels, traversal) for traversal in TRAVERSALS}
    offers = {}

    def run_packet(packet, name, audit):
        results = {}
        for traversal in TRAVERSALS:
            results[traversal], texts = score(packet, traversal, plans[traversal], audit, deadline)
            if texts:
                offers[f"{name}/{traversal}"] = texts
        return results

    eye = run_packet(panels, "eye", True)
    print(f"Eye edge traversals: {eye}", flush=True)
    literal_path = trial.RESULTS / "literal.json"
    literal = json.loads(literal_path.read_bytes())
    master, nulls = random.Random(trial.SEED), {}
    for family in ("histogram", "euler"):
        nulls[family] = []
        for i, (packet, record) in enumerate(trial.control_packets(panels, master, family)):
            stored = literal["nulls"][family][i]
            assert all(stored[key] == value for key, value in record.items())
            result = run_packet(packet, f"{family}/{i+1}", i in (0, trial.DRAWS - 1))
            nulls[family].append(result)
            if (i + 1) % 13 == 0:
                print(f"{family}: {i+1}/{trial.DRAWS} full edge menus", flush=True)

    bulk = trial.dump(trial.BULK / "edge_offers.json", offers)
    protocol = trial.NOTE.read_text(encoding="utf-8").split("### Follow-up 8 — Read from the other horizontal edge\n", 1)[1]
    protocol = protocol.split("\n### ", 1)[0].split("\n## ", 1)[0].strip()
    trial.dump(trial.RESULTS / "edges.json", {
        "start": start, "end": trial.utc(), "wall_seconds": time.perf_counter() - wall,
        "cpu_seconds": time.process_time() - cpu, "cpu_cap": 1200,
        "bulk": bulk, "regenerate": "python3 -B scripts/work/W436/edges.py",
        "protocol_sha256": trial.digest(protocol.encode("utf-8")), "code": trial.pin(Path(__file__).resolve()),
        "literal_receipt": trial.pin(literal_path), "qualification": qualification,
        "literal_declarations": 12000, "capacity_declarations": 285600, "eye": eye, "nulls": nulls,
    })


if __name__ == "__main__":
    main()
