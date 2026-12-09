"""Exact phase census and 83-symbol support check for the published mask."""

from collections import Counter
import itertools
import json
from pathlib import Path
import random
import time

import replay
import trial


def pupil_offsets(panel, reset, counted_hold):
    """Streaming phase coordinates. Coordinate replay uses a separate formula."""
    held = set(panel.triangles[0] + panel.triangles[1])
    offsets = {}
    clock = 0
    for row, width in enumerate(panel.widths):
        if row % 2 == 0 and reset == "pair":
            clock = 0
        for col in range(width):
            site = (row, col)
            if site in held:
                clock += counted_hold
            else:
                offsets[site] = clock
                clock += 1
    return tuple(tuple(offsets[site] for site in triangle) for triangle in panel.triangles[2:])


def phase_choices(bits, offsets):
    """Partition all phases by the three bits read at these offsets."""
    full = (1 << len(bits)) - 1
    positions = [sum(bits[(phase + off) % len(bits)] << phase for phase in range(len(bits)))
                 for off in offsets]
    candidates = [(0, full)]
    for slot in positions:
        refined = []
        for value, phases in candidates:
            zeros, ones = phases & (full ^ slot), phases & slot
            if zeros:
                refined.append((2 * value, zeros))
            if ones:
                refined.append((2 * value + 1, ones))
        candidates = refined
    return tuple(candidates)


def rank_table(sign):
    result = []
    for rank in range(125):
        digits = (rank // 25, rank // 5 % 5, rank % 5)
        result.append(tuple(sum(weight * ((digit - sign * ((mask >> shift) & 1)) % 5)
                                for weight, digit, shift in zip((25, 5, 1), digits, (2, 1, 0)))
                            for mask in range(8)))
    return tuple(result)


TABLES = {sign: rank_table(sign) for sign in (-1, 1)}


def add_phase_counts(planes, phases):
    index = 0
    while phases:
        if index == len(planes):
            planes.append(phases)
            break
        carry = planes[index] & phases
        planes[index] ^= phases
        phases = carry
        index += 1


def unpack(planes, period):
    return [sum((1 << j) for j, plane in enumerate(planes) if plane & (1 << phase))
            for phase in range(period)]


def tally(ranks, layouts, sign, inventory, period):
    table = TABLES[sign]
    counts = []
    for rank, choices in zip(ranks, layouts):
        illegal = 0
        fixed = table[rank]
        for selector, phases in choices:
            clear = fixed[selector]
            inventory[clear] |= phases
            if clear >= 83:
                illegal |= phases
        add_phase_counts(counts, illegal)
    return unpack(counts, period)


def compiled_layout(panels, bits, reset, counted_hold):
    period = len(bits)
    unique = {}
    per_panel = []
    all_offsets = [pupil_offsets(panel, reset, counted_hold) for panel in panels]
    for offsets in all_offsets:
        choices = []
        for indices in offsets:
            residues = tuple(i % period for i in indices)
            if residues not in unique:
                unique[residues] = phase_choices(bits, residues)
            choices.append(unique[residues])
        per_panel.append(choices)
    return tuple(per_panel), all_offsets


def stats(panels, layouts, sign, period):
    inventory = [0] * 125
    counts = [tally(panel.ranks[2:], layout, sign, inventory, period)
              for panel, layout in zip(panels, layouts)]
    planes = []
    for seen in inventory:
        add_phase_counts(planes, seen)
    return counts, unpack(planes, period)


def direct(panels, bits, sign, restart, counted_hold):
    """Independent inverse reconstructs plaintext ranks from physical row values."""
    all_counts = [[] for _ in panels]
    inventories = []
    for phase in range(len(bits)):
        inventory = set()
        for panel, counts in zip(panels, all_counts):
            clear = replay.transform(panel.rows, bits, -sign, restart, phase, counted_hold)
            ranks = replay.read(clear)[2:]
            inventory.update(ranks)
            counts.append(sum(rank >= 83 for rank in ranks))
        inventories.append(len(inventory))
    return all_counts, inventories


def qualify(plants):
    rng = random.Random(trial.SEED + 1)
    for _ in range(128):
        bits = tuple(rng.randrange(2) for _ in range(rng.randint(1, 13)))
        reset, counted_hold, sign = rng.choice(("pair", "panel")), bool(rng.randrange(2)), rng.choice((-1, 1))
        case = trial.fixture("tiny", (36, 66) + tuple(rng.randrange(125) for _ in range(rng.randint(25, 55))))
        layout, _ = compiled_layout((case,), bits, reset, counted_hold)
        assert stats((case,), layout, sign, len(bits)) == direct((case,), bits, sign, reset, counted_hold)

    recovered = mismatched = 0
    cases = []
    for name, text, frame in zip(("Finnish", "English", "boundaries"),
                                 plants + [trial.ALPHABET + trial.ALPHABET[::-1]], (50, 80, 36)):
        cases.append(trial.fixture(name, (frame, 66) + tuple(trial.ALPHABET.index(ch) for ch in text)))
    for setting, phase, counted_hold, original in itertools.product(trial.MENU[:-1], (1, 17, 49), (False, True), cases):
        source_text = "".join(trial.ALPHABET[rank] for rank in original.ranks[2:])
        rows = replay.transform(original.rows, setting.bits, setting.sign, setting.restart, phase, counted_hold)
        encrypted = trial.Panel(original.name, rows, original.triangles, replay.read(rows))
        assert trial.evaluate(encrypted, setting, phase, counted_hold) == ([], source_text)
        wrong = trial.evaluate(encrypted, setting, phase, not counted_hold)
        mismatched += wrong != ([], source_text)
        recovered += 1
    assert mismatched

    chart = tuple(range(42)) + tuple(range(84, 125))
    given = trial.MENU[0]
    clear = trial.fixture("arbitrary-chart", (50, 66) + chart)
    encrypted_rows = replay.transform(clear.rows, given.bits, given.sign, given.restart, 17, True)
    transmitted = trial.Panel(clear.name, encrypted_rows, clear.triangles, replay.read(encrypted_rows))
    layouts, _ = compiled_layout((transmitted,), given.bits, given.restart, True)
    invalid, support = stats((transmitted,), layouts, given.sign, 50)
    assert support[17] == len(chart) == 83 and invalid[0][17] == 41
    assert replay.transform(encrypted_rows, given.bits, -given.sign, given.restart, 17, True) == clear.rows
    return {"reduced_phase_cases": 128, "full_recovered": recovered, "wrong_protection_changed": mismatched,
            "arbitrary_chart_size": support[17], "arbitrary_chart_outside_0_82": invalid[0][17]}


def summarize(trace):
    minimum_invalid = None
    least_invalid_per_panel = [125] * len(trace[0]["body_invalid"])
    complete = []
    cardinality_passes = 0
    smallest_support = 125
    for row in trace:
        for phase, support in enumerate(row["support"]):
            counts = [profile[phase] for profile in row["body_invalid"]]
            total = sum(counts)
            minimum_invalid = total if minimum_invalid is None else min(minimum_invalid, total)
            smallest_support = min(smallest_support, support)
            cardinality_passes += support <= 83
            for index, count in enumerate(counts):
                least_invalid_per_panel[index] = min(least_invalid_per_panel[index], count)
                if count == 0:
                    complete.append((row["setting"], row["counted_hold"], phase, index))
    return {"minimum_invalid": minimum_invalid, "minimum_invalid_per_panel": least_invalid_per_panel,
            "complete": complete, "smallest_support": smallest_support, "chart_passes": cardinality_passes}


def census(panels, configs, independent, cpu_deadline):
    trace = []
    for setting, counted_hold, layouts in configs:
        if time.process_time() >= cpu_deadline:
            raise RuntimeError("Capped: 360 seconds CPU")
        invalid, support = stats(panels, layouts, setting.sign, 50)
        if independent:
            assert (invalid, support) == direct(panels, setting.bits, setting.sign, setting.restart, counted_hold)
        trace.append({"setting": setting.label, "counted_hold": counted_hold, "body_invalid": invalid,
                      "support": support})
    return trace, summarize(trace)


def offered(panels, summary):
    settings = {setting.label: setting for setting in trial.MENU[:-1]}
    offers = []
    for setting_label, counted_hold, phase, i in summary["complete"]:
        invalid, text = trial.evaluate(panels[i], settings[setting_label], phase, counted_hold)
        assert not invalid
        offers.append({"setting": setting_label, "counted_hold": counted_hold, "phase": phase,
                       "panel": panels[i].name, "text": text})
    return offers


def check_phase_zero(traces, literal):
    for row in traces:
        if row["counted_hold"]:
            continue
        rejected = literal["eye"][row["setting"]]["rejected"]
        assert [profile[0] for profile in row["body_invalid"]] == [
            rejected[name]["count"] if name in rejected else 0 for name in trial.NAMES
        ]


def main():
    start, wall, cpu = trial.utc(), time.perf_counter(), time.process_time()
    cpu_deadline = cpu + 360
    literal_path = trial.RESULTS / "literal.json"
    literal = json.loads(literal_path.read_bytes())
    plants, _ = trial.edition_material()
    qualification = qualify(plants)
    panels = trial.load_eye()
    configs = []
    masks = set()
    for setting, counted_hold in itertools.product(trial.MENU[:-1], (False, True)):
        bits = setting.bits
        layouts, offsets = compiled_layout(panels, bits, setting.restart, counted_hold)
        flat = tuple(site for panel in offsets for triangle in panel for site in triangle)
        for phase in range(50):
            masks.add(bytes((setting.sign * bits[(site + phase) % 50]) % 5 for site in flat))
        configs.append((setting, counted_hold, layouts))
    assert len(configs) * 50 == 1600
    eye_trace, eye = census(panels, configs, True, cpu_deadline)
    check_phase_zero(eye_trace, literal)
    print(f"Eye replay: {eye}", flush=True)

    master, controls = random.Random(trial.SEED), {}
    offers = {"eye": offered(panels, eye)}
    for family in ("histogram", "euler"):
        controls[family] = []
        for i, (packet, record) in enumerate(trial.control_packets(panels, master, family)):
            stored = literal["nulls"][family][i]
            assert all(stored[key] == value for key, value in record.items())
            _, summary = census(packet, configs, i in (0, trial.DRAWS - 1), cpu_deadline)
            controls[family].append(summary)
            if summary["complete"]:
                offers[f"{family}/{i+1}"] = offered(packet, summary)
        print(f"{family}: {len(controls[family])} complete menus", flush=True)
    bulk = trial.dump(trial.BULK / "phase_offers.json", offers)
    protocol = trial.NOTE.read_text(encoding="utf-8").split("### Follow-up 1 — Unknown starting bit and protected clock positions\n", 1)[1]
    protocol = protocol.split("\n### ", 1)[0].split("\n## ", 1)[0].strip()
    trial.dump(trial.RESULTS / "phases.json", {
        "start": start, "end": trial.utc(), "wall_seconds": time.perf_counter() - wall,
        "cpu_seconds": time.process_time() - cpu, "cpu_cap": 360,
        "protocol_sha256": trial.digest(protocol.encode("utf-8")), "geometry_count": len(panels),
        "code": trial.pin(Path(__file__).resolve()), "literal_receipt": trial.pin(literal_path),
        "regenerate": "python3 -B scripts/work/W436/phases.py",
        "qualification": qualification, "declared": 1600, "distinct_shift_vectors": len(masks),
        "eye": eye, "eye_trace": eye_trace, "nulls": controls, "bulk": bulk,
        "replay_packets": 5,
    })


if __name__ == "__main__":
    main()
