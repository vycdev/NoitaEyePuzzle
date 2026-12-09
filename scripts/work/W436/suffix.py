"""A first-row-pair-independent range check for the named BACKGROUND masks."""

from collections import Counter
import itertools
import json
from pathlib import Path
import random
import time

import compass
import edges
import phases
import replay
import trial


TRAVERSALS = ("native",) + edges.TRAVERSALS


def first_pair_lengths(panels):
    cuts = []
    for panel in panels:
        boundary = sum(triangle[0][0] < 2 for triangle in panel.triangles)
        reconstructed = replay.shape_triangles(panel.widths[:2])
        assert all(coords[0][0] < 2 for coords in panel.triangles[:boundary])
        assert all(coords[0][0] >= 2 for coords in panel.triangles[boundary:])
        assert len(reconstructed) == boundary == sum(panel.widths[:2]) // 3
        cuts.append(boundary)
    return tuple(cuts)


def suffix_layout(panels, cuts, traversal):
    clocks = []
    for setting in (s for s in trial.MENU[:-1] if s.sign == 1):
        full = edges.compiled_layout(panels, setting.bits, setting.restart, False, traversal)
        clocks.append((setting, tuple(sites[cut - 2:] for cut, sites in zip(cuts, full))))
    return clocks


def rank_view(panels, cuts):
    return tuple(trial.Panel(panel.name, panel.rows, panel.triangles,
                             panel.ranks[:2] + panel.ranks[cut:]) for panel, cut in zip(panels, cuts))


def independent_suffix_counters(panels, setting, traversal):
    """Subtract physical first-pair counters, independently of rank slices."""
    heads = []
    for panel in panels:
        rows = panel.rows[:2]
        heads.append(trial.Panel(panel.name, rows, replay.shape_triangles(panel.widths[:2]), replay.read(rows)))
    whole = edges.raw_counters(panels, setting, False, traversal)
    prefixes = edges.raw_counters(heads, setting, False, traversal)
    result = []
    for panel, head, whole_phases, prefix_phases in zip(panels, heads, whole, prefixes):
        counts = []
        for all_banks, head_banks in zip(whole_phases, prefix_phases):
            banks = []
            for all_ranks, head_ranks in zip(all_banks, head_banks):
                assert all(all_ranks[rank] >= count for rank, count in head_ranks.items())
                banks.append(all_ranks - head_ranks)
            assert sum(sum(bank.values()) for bank in banks) == len(panel.ranks) - len(head.ranks)
            counts.append(banks)
        result.append(counts)
    return result


def census(panels, cuts, clocks, audit, deadline):
    profile = rank_view(panels, cuts)
    summaries = {}
    for traversal in TRAVERSALS:
        overall_minimum = 1018
        minimum_per_panel = [125] * len(panels)
        valid_suffix_counts = Counter()
        for setting, options in clocks[traversal]:
            if time.process_time() >= deadline:
                raise RuntimeError("Capped: 360 seconds CPU")
            counters = independent_suffix_counters(panels, setting, traversal) if audit else ()
            for kind, move in edges.LAWS:
                if kind == "mod5":
                    counts, _ = phases.stats(profile, options, move, 50)
                else:
                    counts, _ = compass.packet_profile(profile, options, move)
                if audit:
                    table = edges.law_table(kind, move)
                    assert counts == [edges.direct_counts(raw_panel, table) for raw_panel in counters]
                overall_minimum = min(overall_minimum, min(map(sum, zip(*counts))))
                minimum_per_panel = list(map(min, zip(minimum_per_panel, map(min, counts))))
                valid_suffix_counts.update(sum(count == 0 for count in phase) for phase in zip(*counts))
        assert sum(valid_suffix_counts.values()) == 2000
        summaries[traversal] = {"minimum_invalid": overall_minimum, "minimum_per_panel_invalid": minimum_per_panel,
                                "declarations_by_valid_suffixes": dict(sorted(valid_suffix_counts.items()))}
    return summaries


def qualify(plants):
    full, suffixes, replay_checks = 0, 0, 0
    for i, plain in enumerate(plants):
        name = "east-supplied" if i == 0 else "west-supplied"
        panel = trial.fixture(name, (50, 66) + tuple(trial.ALPHABET.index(x) for x in plain))
        for setting, traversal, (kind, move), phase in itertools.product(
                (s for s in trial.MENU[:-1] if s.sign == 1), TRAVERSALS, edges.LAWS, (1, 17, 49)):
            wire = edges.native(panel, panel.rows, setting, phase, False, traversal, kind, move)
            phase_counted = phase - 6 if setting.restart == "panel" else phase
            a = edges.native(panel, wire, setting, phase, False, traversal, kind, -move)
            b = edges.native(panel, wire, setting, phase_counted, True, traversal, kind, -move)
            assert a == panel.rows and b[2:] == a[2:]
            full += a == b
            suffixes += 1
        for traversal, restart in itertools.product(TRAVERSALS, ("panel", "pair")):
            setting = next(s for s in trial.MENU if s.restart == restart)
            counters, = independent_suffix_counters((panel,), setting, traversal)
            for kind, move in edges.LAWS:
                summarized = edges.direct_counts(counters, edges.law_table(kind, move))
                for phase in (1, 17, 49):
                    rows = edges.native(panel, panel.rows, setting, phase, False, traversal, kind, -move)
                    assert summarized[phase] == sum(rank >= 83 for rank in replay.read(rows[2:]))
                    replay_checks += 1
    assert suffixes == 960
    return {"suffix_alias_cases": suffixes, "whole_row_agreements": full,
            "frequency_checks_against_physical_inverse": replay_checks}


def main():
    start, wall, cpu = trial.utc(), time.perf_counter(), time.process_time()
    deadline = cpu + 360
    plants, _ = trial.edition_material()
    qualification = qualify(plants)
    panels = trial.load_eye()
    cuts = first_pair_lengths(panels)
    clocks = {traversal: suffix_layout(panels, cuts, traversal) for traversal in TRAVERSALS}
    eye = census(panels, cuts, clocks, True, deadline)
    print(f"Eye suffix-only range: {eye}", flush=True)

    literal_path = trial.RESULTS / "literal.json"
    literal = json.loads(literal_path.read_bytes())
    master, nulls = random.Random(trial.SEED), {}
    for family in ("histogram", "euler"):
        nulls[family] = []
        for i, (packet, record) in enumerate(trial.control_packets(panels, master, family)):
            stored = literal["nulls"][family][i]
            assert all(stored[key] == value for key, value in record.items())
            result = census(packet, cuts, clocks, i in (0, trial.DRAWS - 1), deadline)
            nulls[family].append(result)
            if (i + 1) % 13 == 0:
                print(f"{family}: {i+1}/{trial.DRAWS} full suffix menus", flush=True)

    protocol = trial.NOTE.read_text(encoding="utf-8").split("### Follow-up 9 — Discard the whole first row pair\n", 1)[1]
    protocol = protocol.split("\n### ", 1)[0].split("\n## ", 1)[0].strip()
    trial.dump(trial.RESULTS / "suffix.json", {
        "start": start, "end": trial.utc(), "wall_seconds": time.perf_counter() - wall,
        "cpu_seconds": time.process_time() - cpu, "cpu_cap": 360, "declarations": 8000, "raw_start": cuts,
        "regenerate": "python3 -B scripts/work/W436/suffix.py",
        "protocol_sha256": trial.digest(protocol.encode("utf-8")), "code": trial.pin(Path(__file__).resolve()),
        "literal_receipt": trial.pin(literal_path), "qualification": qualification, "eye": eye, "nulls": nulls,
    })


if __name__ == "__main__":
    main()
