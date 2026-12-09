"""Repeat the physical phase screen using turns that fix a centered pupil."""

import itertools
import json
from pathlib import Path
import random
import time
import unicodedata

import phases
import replay
import trial


# Orientation labels pinned against the derived-carrier header.
CLOCKWISE = (0, 2, 3, 4, 1)
TURN_MAPS = (
    (0, 1, 2, 3, 4), CLOCKWISE, (0, 3, 4, 1, 2), (0, 4, 1, 2, 3),
)


def rank_table(turn):
    """Output ranks by three-bit selector via arithmetic on the four compass digits."""
    def undo(digit):
        return 1 + (digit - 1 - turn) % 4 if digit else 0

    table = []
    for rank in range(125):
        u, tail = divmod(rank, 25)
        v, w = divmod(tail, 5)
        table.append(tuple(
            25 * (undo(u) if first else u) + 5 * (undo(v) if second else v) + (undo(w) if third else w)
            for first, second, third in itertools.product((0, 1), repeat=3)
        ))
    return tuple(table)


TABLES = {turn: rank_table(turn) for turn in (1, 2, 3)}


def native_turn(rows, bits, turn, reset, phase, counted_hold):
    """Independent source uses an explicit clockwise permutation at each address."""
    widths = tuple(map(len, rows))
    turned = []
    for r, line in enumerate(rows):
        result = []
        for c, pupil in enumerate(line):
            site = replay.clock_index(widths, r, c, reset, counted_hold)
            if site is not None and bits[(site + phase) % len(bits)]:
                pupil = TURN_MAPS[turn][pupil]
            result.append(pupil)
        turned.append(tuple(result))
    return tuple(turned)


def packet_profile(panels, layout, turn):
    all_counts = []
    present = [0] * 125
    table = TABLES[turn]
    for panel, sites in zip(panels, layout):
        invalid_planes = []
        for rank, branches in zip(panel.ranks[2:], sites):
            range_failure = 0
            ranks_by_selector = table[rank]
            for selector, active_phases in branches:
                mapped = ranks_by_selector[selector]
                present[mapped] |= active_phases
                if mapped > 82:
                    range_failure |= active_phases
            phases.add_phase_counts(invalid_planes, range_failure)
        all_counts.append(phases.unpack(invalid_planes, 50))
    support_planes = []
    for member_phases in present:
        phases.add_phase_counts(support_planes, member_phases)
    return all_counts, phases.unpack(support_planes, 50)


def direct_profile(panels, bits, turn, restart, counted_hold):
    all_counts = [[] for _ in panels]
    support = []
    for phase in range(50):
        all_ranks = set()
        for panel, head in zip(panels, all_counts):
            clear = native_turn(panel.rows, bits, 4 - turn, restart, phase, counted_hold)
            ranks = replay.read(clear)[2:]
            all_ranks.update(ranks)
            head.append(sum(rank >= 83 for rank in ranks))
        support.append(len(all_ranks))
    return all_counts, support


def normalize_lines(path, anchor, count):
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    line = next(i for i, text in enumerate(lines) if text.strip() == anchor)
    text = " ".join(line.strip() for line in lines[line:line + count])
    assert text.endswith(".")
    text = unicodedata.normalize("NFC", text.upper()).translate(str.maketrans("‘’“”", "''\"\""))
    assert set(text) <= set(trial.ALPHABET)
    return text


def qualify(configs, known_finnish):
    turn_truth_checks = 0
    for turn, rank, selector in itertools.product((1, 2, 3), range(125), range(8)):
        cipher = f"{rank // 25}{rank // 5 % 5}{rank % 5}"
        clear = [int(ch) for ch in cipher]
        for j in range(3):
            if selector & (4 >> j):
                for _ in range(4 - turn):
                    clear[j] = CLOCKWISE[clear[j]]
        assert TABLES[turn][rank][selector] == int("".join(map(str, clear)), 5)
        turn_truth_checks += 1
    en_path, en_anchor = trial.EDITIONS[1]
    texts = (
        known_finnish, normalize_lines(en_path, en_anchor, 5),
        normalize_lines(en_path, "Thereupon the rising storm-wind", 5),
        trial.ALPHABET + trial.ALPHABET[::-1],
    )
    cases = tuple(trial.fixture(f"supplied-{i}", (frame, 66) + tuple(trial.ALPHABET.index(x) for x in text))
                  for i, (frame, text) in enumerate(zip((50, 80, 36, 76), texts)))
    for setting, turn, held in configs:
        layout, _ = phases.compiled_layout(cases, setting.bits, setting.restart, held)
        for phase in (1, 17, 49):
            wire = []
            for clear in cases:
                rows = native_turn(clear.rows, setting.bits, turn, setting.restart, phase, held)
                ranks = replay.read(rows)
                assert ranks[:2] == clear.ranks[:2]
                wire.append(trial.Panel(clear.name, rows, clear.triangles, ranks))
                assert native_turn(rows, setting.bits, 4 - turn, setting.restart, phase, held) == clear.rows
            counts, supports = packet_profile(wire, layout, turn)
            assert all(panel_counts[phase] == 0 for panel_counts in counts)
            assert supports[phase] == 83
    return {"truth_table_entries": turn_truth_checks, "supplied_packets": len(configs) * 3,
            "supplied_bodies": len(configs) * 3 * len(cases), "source_excerpts": texts[:3]}


def census(panels, configs, independent, cpu_deadline):
    trace = []
    for setting, turn, counted_hold, layout in configs:
        if time.process_time() >= cpu_deadline:
            raise RuntimeError("Capped: 480 seconds CPU")
        counts, support = packet_profile(panels, layout, turn)
        if independent:
            assert (counts, support) == direct_profile(panels, setting.bits, turn, setting.restart, counted_hold)
        trace.append({"setting": setting.label, "turn": turn, "counted_hold": counted_hold,
                      "body_invalid": counts, "support": support})
    # Keep turns explicit in the offer keys used by the shared summary.
    marked = [dict(row, setting=(row["setting"], row["turn"])) for row in trace]
    return trace, phases.summarize(marked)


def offered(panels, summary):
    settings = {setting.label: setting for setting in trial.MENU[:-1]}
    accepted = []
    for (name, turn), counted_hold, phase, i in summary["complete"]:
        panel = panels[i]
        setting = settings[name]
        rows = native_turn(panel.rows, setting.bits, 4 - turn, setting.restart, phase, counted_hold)
        ranks = replay.read(rows)
        assert all(r < 83 for r in ranks[2:]) and ranks[:2] == panel.ranks[:2]
        text = "".join(trial.ALPHABET[r] for r in ranks[2:])
        repainted = replay.paint(panel.widths, ranks[:2] + tuple(trial.ALPHABET.index(c) for c in text))
        assert native_turn(repainted, setting.bits, turn, setting.restart, phase, counted_hold) == panel.rows
        accepted.append({"setting": name, "turn": turn, "counted_hold": counted_hold,
                         "phase": phase, "panel": panel.name, "text": text})
    return accepted


def main():
    start, wall, cpu = trial.utc(), time.perf_counter(), time.process_time()
    deadline = cpu + 480
    plans = tuple(itertools.product((setting for setting in trial.MENU[:-1] if setting.sign == 1),
                                    (1, 2, 3), (False, True)))
    plants, _ = trial.edition_material()
    qualification = qualify(plans, plants[0])
    carrier = json.loads(trial.JSON.read_bytes())
    assert carrier["orientation_labels"] == ["center", "up", "right", "down", "left"]
    panels = trial.load_eye()
    layouts = {}
    configs = []
    for setting, turn, held in plans:
        key = (setting.label, held)
        if key not in layouts:
            layouts[key], _ = phases.compiled_layout(panels, setting.bits, setting.restart, held)
        configs.append((setting, turn, held, layouts[key]))
    assert len(configs) * 50 == 2400

    eye_trace, eye = census(panels, configs, True, deadline)
    print(f"Eye compass: {eye}", flush=True)
    literal_path = trial.RESULTS / "literal.json"
    literal = json.loads(literal_path.read_bytes())
    master, nulls = random.Random(trial.SEED), {}
    offers = {"eye": offered(panels, eye)}
    for family in ("histogram", "euler"):
        nulls[family] = []
        for i, (packet, record) in enumerate(trial.control_packets(panels, master, family)):
            stored = literal["nulls"][family][i]
            assert all(stored[key] == value for key, value in record.items())
            _, summary = census(packet, configs, i in (0, trial.DRAWS - 1), deadline)
            nulls[family].append(summary)
            if summary["complete"]:
                offers[f"{family}/{i+1}"] = offered(packet, summary)
        print(f"{family}: {len(nulls[family])} compass menus", flush=True)

    bulk = trial.dump(trial.BULK / "compass_offers.json", offers)
    protocol = trial.NOTE.read_text(encoding="utf-8").split("### Follow-up 3 — Geometric turns with the center held fixed\n", 1)[1]
    protocol = protocol.split("\n### ", 1)[0].split("\n## ", 1)[0].strip()
    trial.dump(trial.RESULTS / "compass.json", {
        "start": start, "end": trial.utc(), "wall_seconds": time.perf_counter() - wall,
        "cpu_seconds": time.process_time() - cpu, "cpu_cap": 480,
        "protocol_sha256": trial.digest(protocol.encode("utf-8")), "code": trial.pin(Path(__file__).resolve()),
        "literal_receipt": trial.pin(literal_path), "regenerate": "python3 -B scripts/work/W436/compass.py",
        "qualification": qualification, "declared": 2400, "eye": eye, "eye_trace": eye_trace, "nulls": nulls,
        "bulk": bulk, "replay_packets": 5,
    })


if __name__ == "__main__":
    main()
