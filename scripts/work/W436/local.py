"""Range-only certificates with independent native row-pair or panel clocks."""

from collections import defaultdict
import itertools
import json
from pathlib import Path
import random
import time

import compass
import envelope
import phases
import replay
import trial


def pair_slices(panel):
    spans = defaultdict(list)
    for index, triangle in enumerate(panel.triangles[2:]):
        spans[triangle[0][0] // 2].append(index)
    return tuple((pair, positions[0], positions[-1] + 1) for pair, positions in spans.items())


def inverse_table(kind, move):
    return phases.TABLES[move] if kind == "mod5" else compass.TABLES[move]


def wire_turn(panel, bits, kind, move, phase, held):
    if kind == "mod5":
        return replay.transform(panel.rows, bits, move, "pair", phase, held)
    return compass.native_turn(panel.rows, bits, move % 4, "pair", phase, held)


def local_counts(panels, layout, slices, table):
    """Count phase violations for each row pair, with no phase selected."""
    result = []
    for panel, group_options, groups in zip(panels, layout, slices):
        active = []
        ranks = panel.ranks[2:]
        for _, left, right in groups:
            planes = []
            for rank, branches in zip(ranks[left:right], group_options[left:right]):
                selectors = table[rank]
                bad = 0
                for selected, phase_cover in branches:
                    if selectors[selected] >= 83:
                        bad |= phase_cover
                phases.add_phase_counts(planes, bad)
            active.append(phases.unpack(planes, 50))
        result.append(active)
    return result


def direct_counts(panels, bits, kind, move, held):
    result = []
    for panel in panels:
        expected = pair_slices(panel)
        layouts = replay.shape_triangles(panel.widths)[2:]
        by_pair = defaultdict(list)
        for i, coords in enumerate(layouts):
            pair = min(r for r, _ in coords) // 2
            by_pair[pair].append(i)
        assert tuple((pair, inds[0], inds[-1] + 1) for pair, inds in by_pair.items()) == expected
        count = [[] for _ in by_pair]
        for phase in range(50):
            clear = wire_turn(panel, bits, kind, -move, phase, held)
            ranks = replay.read(clear)[2:]
            for cuts, (pair, group) in zip(count, by_pair.items()):
                assert group and pair < len(panel.rows) // 2
                cuts.append(sum(ranks[i] >= 83 for i in group))
        result.append(count)
    return result


def numbered_configs(panels):
    plans = []
    laws = (("mod5", 1), ("mod5", -1), ("compass", 1), ("compass", 2), ("compass", 3))
    for setting, held in itertools.product((s for s in trial.MENU[:-1] if s.sign == 1 and s.restart == "pair"),
                                           (False, True)):
        layout, _ = phases.compiled_layout(panels, setting.bits, "pair", held)
        for kind, move in laws:
            plans.append((setting, held, kind, move, layout))
    assert len(plans) == 40
    return plans


def local_phase(panels, plans, slices, audit, deadline, detailed):
    optimistic = [[125] * len(groups) for groups in slices]
    best = None
    least_panel = [125] * len(panels)
    settings_open = 0
    trace = []
    for setting, held, kind, move, layout in plans:
        if time.process_time() >= deadline:
            raise RuntimeError("Capped: 300 seconds CPU")
        all_counts = local_counts(panels, layout, slices, inverse_table(kind, move))
        if audit:
            assert all_counts == direct_counts(panels, setting.bits, kind, move, held)
        minima = [[min(profile) for profile in group] for group in all_counts]
        for prior, group in zip(optimistic, minima):
            for i, best_for_group in enumerate(group):
                prior[i] = min(prior[i], best_for_group)
        panel_minima = list(map(sum, minima))
        least_panel = list(map(min, zip(least_panel, panel_minima)))
        total = sum(panel_minima)
        best = total if best is None else min(best, total)
        settings_open += total == 0
        if detailed:
            trace.append({"order": (setting.group, setting.within), "held_counts": held,
                          "law": kind, "move": move, "minimum_per_pair": minima,
                          "legal_phase_counts": [[profile.count(0) for profile in group] for group in all_counts]})
    summary = {
        "least_failures_shared_law": best,
        "least_failures_law_can_vary_by_panel": sum(least_panel),
        "least_failures_law_can_vary_by_pair": sum(map(sum, optimistic)),
        "panels_pass_when_law_varies_by_panel": [panels[i].name for i, value in enumerate(least_panel) if value == 0],
        "best_per_panel": least_panel,
        "all_laws_blocked_pair_count": sum(value > 0 for group in optimistic for value in group),
        "law_settings_passing": settings_open,
    }
    if detailed:
        summary["best_per_pair_any_law"] = optimistic
        summary["trace"] = trace
    return summary


def panel_envelope(panels, reset_layouts, cache, detailed, deadline):
    limits, dose_minima = [], []
    trace = {}
    for i, panel in enumerate(panels):
        rows = []
        for sign, reset, held in itertools.product((1, -1), ("panel", "pair"), (False, True)):
            if time.process_time() >= deadline:
                raise RuntimeError("Capped: 300 seconds CPU")
            offsets = reset_layouts[(reset, held)][i]
            rows.append(envelope.bound((panel,), 50, 23, sign, reset, held, (offsets,), cache))
        limits.append(max(row["all_digits_zero_error_weight_cap"] for row in rows))
        dose_minima.append(min(row["shared_dose"] for row in rows))
        if detailed:
            trace[panel.name] = [{"sign": row["sign"], "reset": row["reset"],
                                  "held_counts": row["counted_hold"],
                                  "cap": row["all_digits_zero_error_weight_cap"],
                                  "witnesses": row["ordered_forced_zero_witnesses"]} for row in rows]
    summary = {"zero_error_caps": limits, "independent_panel_dose": sum(dose_minima),
               "panels_with_cap_below_23": [p.name for p, cap in zip(panels, limits) if cap < 23]}
    if detailed:
        summary["trace"] = trace
    return summary


def qualify(plants):
    texts = plants + [trial.ALPHABET, trial.ALPHABET[::-1]]
    cases = tuple(trial.fixture(f"positive-{i}", (50, 66) + tuple(trial.ALPHABET.index(x) for x in text))
                  for i, text in enumerate(texts))
    slices = tuple(map(pair_slices, cases))
    phase_positive, differing_zero = 0, 0
    for setting, held, kind, move, layout in numbered_configs(cases):
        encrypted = []
        drawn_phases = []
        for i, panel in enumerate(cases):
            drawn = [(11 * i + 17 * pair + 3) % 50 for pair, _, _ in slices[i]]
            assert len(drawn) == len(set(drawn))
            rows = []
            for (pair, _, _), phase in zip(slices[i], drawn):
                turned = wire_turn(panel, setting.bits, kind, move, phase, held)
                rows.extend(turned[2 * pair:2 * pair + 2])
            ranks = replay.read(rows)
            transmitted = trial.Panel(panel.name, tuple(rows), panel.triangles, ranks)
            encrypted.append(transmitted)
            drawn_phases.append(drawn)
            wrong = wire_turn(transmitted, setting.bits, kind, -move, 0, held)
            differing_zero += wrong != panel.rows
        counts = local_counts(encrypted, layout, slices, inverse_table(kind, move))
        assert counts == direct_counts(encrypted, setting.bits, kind, move, held)
        for seen, truth in zip(counts, drawn_phases):
            assert all(row[phase] == 0 for row, phase in zip(seen, truth))
        phase_positive += len(cases)
    assert differing_zero

    rng = random.Random(trial.SEED + 3)
    weights = set()
    for sign, reset, held, clear in itertools.product((1, -1), ("pair", "panel"), (False, True), cases):
        active = set(rng.sample(range(50), 23))
        bits = tuple(int(i in active) for i in range(50))
        weights.add(bits)
        rows = replay.transform(clear.rows, bits, sign, reset, padded=held)
        transmitted = trial.Panel(clear.name, rows, clear.triangles, replay.read(rows))
        offsets = envelope.residues((transmitted,), 50, reset, held)
        proof = envelope.bound((transmitted,), 50, 23, sign, reset, held, offsets, {})
        assert proof["shared_dose"] == 0 and proof["all_digits_zero_error_weight_cap"] >= 23
        assert all(not bits[i] for _, _, update in proof["ordered_forced_zero_witnesses"] for i in update)
    assert len(weights) == 32
    return {"panel_phase_positive": phase_positive, "wrong_phase_zero_changes": differing_zero,
            "different_weight_23_masks": len(weights)}


def main():
    start, wall, cpu = trial.utc(), time.perf_counter(), time.process_time()
    deadline = cpu + 300
    plants, _ = trial.edition_material()
    qualification = qualify(plants)
    panels = trial.load_eye()
    plans = numbered_configs(panels)
    slices = tuple(map(pair_slices, panels))
    reset_layouts = {(reset, held): envelope.residues(panels, 50, reset, held)
                     for reset, held in itertools.product(("panel", "pair"), (False, True))}
    cache = {}
    eye = {
        "phase": local_phase(panels, plans, slices, True, deadline, True),
        "envelope": panel_envelope(panels, reset_layouts, cache, True, deadline),
    }
    print({kind: {k: v for k, v in summary.items() if k != "trace"} for kind, summary in eye.items()}, flush=True)

    literal_path = trial.RESULTS / "literal.json"
    literal = json.loads(literal_path.read_bytes())
    master, nulls = random.Random(trial.SEED), {}
    for family in ("histogram", "euler"):
        nulls[family] = []
        for i, (packet, record) in enumerate(trial.control_packets(panels, master, family)):
            stored = literal["nulls"][family][i]
            assert all(stored[key] == value for key, value in record.items())
            nulls[family].append({"phase": local_phase(packet, plans, slices, i in (0, trial.DRAWS - 1), deadline, False),
                                  "envelope": panel_envelope(packet, reset_layouts, cache, False, deadline)})
        print(f"{family}: {len(nulls[family])} independently audited local menus", flush=True)

    protocol = trial.NOTE.read_text(encoding="utf-8").split(
        "### Follow-up 4 — Give native row pairs or panels independent starts\n", 1)[1]
    protocol = protocol.split("\n### ", 1)[0].split("\n## ", 1)[0].strip()
    trial.dump(trial.RESULTS / "local.json", {
        "start": start, "end": trial.utc(), "wall_seconds": time.perf_counter() - wall,
        "cpu_seconds": time.process_time() - cpu, "cpu_cap": 300, "outer_settings": len(plans),
        "phases": 50, "row_pairs": sum(map(len, slices)), "protocol_sha256": trial.digest(protocol.encode("utf-8")),
        "code": trial.pin(Path(__file__).resolve()), "literal_receipt": trial.pin(literal_path),
        "regenerate": "python3 -B scripts/work/W436/local.py",
        "qualification": qualification, "eye": eye, "nulls": nulls, "phase_replay_packets": 5,
    })


if __name__ == "__main__":
    main()
