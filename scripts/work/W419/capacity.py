"""Anonymous phase-occupancy certificates for the ESA affine wheel."""

import json
import random
from collections import Counter
from itertools import permutations
from time import perf_counter

from trial import check_null, euler_packet, histogram_packet
from wheel import (
    HERE, INDEX, MENU, NOTE, RESULTS, SIZES, Wheel, cursor_schedule, eye_data,
    reference_schedule, sha, source_data, utc, write_json,
)

SIZES_TESTED = (22, 28, 30, 37, 42, 50, 60, 70, 83)
SEED = 2026120541902
WHEELS = tuple(MENU[i] for i in range(0, len(MENU), 2))


def cursor_index(visit):
    return visit.cursors[visit.direction] % 12


def add_phase_counts(bins, glyph, visit, shift):
    bins[(cursor_index(visit) + shift * visit.direction) % 12][glyph] += 1


def partition(cells, schedule, shift, by_row=False):
    sections = {}
    for panel, row in cells.items():
        for (physical_row, glyph), visit in zip(row, schedule[panel]):
            key = (panel, physical_row) if by_row else panel
            if key not in sections:
                sections[key] = [Counter() for _ in range(12)]
            add_phase_counts(sections[key], glyph, visit, shift)
    return sections


def pool(subsets):
    return [sum(counts, Counter()) for counts in zip(*subsets.values())]


def phase_bound(bins, sizes):
    frequencies = [sorted(counter.values(), reverse=True) for counter in bins]
    return [sum(sum(row[size:]) for row in frequencies) for size in sizes]


def phase_levels(bins, sizes):
    """Count what is left in each layer of the phase-frequency histogram."""
    layers = []
    for phase in bins:
        for coverage in range(1, max(phase.values(), default=0) + 1):
            layers.append(sum(frequency >= coverage for frequency in phase.values()))
    return [sum(max(0, layer - size) for layer in layers) for size in sizes]


def capacity_bound(bins, images, n):
    demand, capacity = Counter(), Counter()
    for c in range(n):
        demand[sum(c in phase for phase in bins)] += 1
        capacity[sum(c in phase for phase in images)] += 1
    deficits = []
    for t in range(1, len(bins) + 1):
        left = sum(demand[d] for d in range(t, len(bins) + 1))
        right = sum(capacity[d] for d in range(t, len(bins) + 1))
        deficits.append(max(0, left - right))
    return dict(bound=sum(deficits), deficits=deficits, demand=dict(demand), capacity=dict(capacity))


def phase_images(setting, allowed):
    charts = Wheel(setting)
    return [{charts.direct[setting.coefficients(j)][p] for p in allowed} for j in range(12)]


def native_bins_independent(images, setting, shift):
    pooled = [Counter() for _ in range(12)]
    physical = {}
    for panel, record in images.items():
        sections = {}
        for coordinates, digits in zip(record.coordinates[2:], record.digits[2:]):
            ordinal = min(row for row, _ in coordinates) // 2
            down = coordinates[0][0] % 2
            key = ordinal if setting.reset == "row" else 0
            seen = sections.setdefault(key, [])
            clock = len(seen) if setting.advance == "together" else seen.count(down)
            seen.append(down)
            phase = (clock + shift * down) % 12
            glyph = int(digits, 5)
            pooled[phase][glyph] += 1
            byphase = physical.setdefault((panel, ordinal), [Counter() for _ in range(12)])
            byphase[phase][glyph] += 1
    return pooled, physical


def envelope(cells, schedule, check=None):
    rows = []
    per_panel, per_row = {}, {}
    for shift in range(12):
        sections = partition(cells, schedule, shift)
        narrow = partition(cells, schedule, shift, by_row=True)
        pooled = pool(sections)
        bound = phase_bound(pooled, SIZES_TESTED)
        rows.append(dict(relative_offset=shift, out=bound, distinct=[len(x) for x in pooled]))
        if check:
            other, other_narrow = native_bins_independent(*check, shift)
            assert other == pooled and other_narrow == narrow
            assert phase_levels(other, SIZES_TESTED) == bound
        for key, counts in sections.items():
            per_panel.setdefault(key, []).append(phase_bound(counts, SIZES_TESTED))
        for key, counts in narrow.items():
            per_row.setdefault(key, []).append(phase_bound(counts, SIZES_TESTED))

    def independently_minimized(parts):
        return [sum(min(curve[i] for curve in relative) for relative in parts.values())
                for i in range(len(SIZES_TESTED))]

    return dict(
        relative_offsets=rows,
        pooled_min=[min(row["out"][i] for row in rows) for i in range(len(SIZES_TESTED))],
        pooled_min_maxdistinct=min(max(row["distinct"]) for row in rows),
        freely_per_panel=independently_minimized(per_panel),
        freely_per_row=independently_minimized(per_row),
    )


def tiny_controls():
    rng = random.Random(SEED)
    charts = list(permutations(range(5)))
    checked, positive = 0, [0, 0]
    for _ in range(120):
        allowed = rng.sample(range(5), rng.randrange(1, 6))
        maps = [(rng.randrange(1, 5), rng.randrange(5)) for _ in range(3)]
        images = [{(a * p + b) % 5 for p in allowed} for a, b in maps]
        weights = [Counter(rng.choices(range(5), k=rng.randrange(1, 13))) for _ in images]
        bound = phase_bound(weights, [len(allowed)])[0]
        common = capacity_bound(weights, images, 5)["bound"]
        observed = min(
            sum(v for allowed_set, stage in zip(images, weights)
                for glyph, v in stage.items() if col[glyph] not in allowed_set)
            for col in charts
        )
        assert observed >= max(bound, common)
        assert phase_levels(weights, [len(allowed)]) == [bound]
        checked += len(charts)
        positive[0] += bound > 0
        positive[1] += common > 0
    return dict(cases=120, chart_enumerations=checked, positive_bound=positive)


def source_controls(sources, physical, reference):
    rng = random.Random(SEED + 100)
    checks = Counter()
    for language, text in sources.items():
        used = set(text)
        for start_tile in range(2, 6):
            start = start_tile * sum(SIZES)
            plain = {}
            for p, size in zip(physical, SIZES):
                plain[p] = text[start:start + size]
                start += size
            chart = rng.sample(range(83), 83)
            for setting in MENU:
                wheel = Wheel(setting)
                schedule = {p: tuple(reference_schedule(layout, setting)) for p, layout in reference.items()}
                planted = {p: tuple((row, chart[c]) for (row, _), c in zip(
                    reference[p], wheel.reference_encode(body, schedule[p])
                )) for p, body in plain.items()}
                bins = pool(partition(planted, schedule, 0))
                assert max(phase_bound(bins, [len(used)])) == 0
                assert capacity_bound(bins, phase_images(setting, used), 83)["bound"] == 0
                checks[language + "-packets"] += 1
    for setting in MENU:
        schedule = {p: tuple(reference_schedule(layout, setting)) for p, layout in reference.items()}
        for shift in range(12):
            chart = rng.sample(range(83), 83)
            planted = {
                p: tuple((row, chart[(a * rng.randrange(30) + b) % 83])
                         for (row, _), visit in zip(reference[p], visits)
                         for a, b in [setting.coefficients(cursor_index(visit) + shift * visit.direction)])
                for p, visits in schedule.items()
            }
            bins = pool(partition(planted, schedule, shift))
            assert phase_bound(bins, [30]) == [0]
            checks["relative-offset-packets"] += 1
    return dict(checks)


def positions(reference, canonical):
    return {p: tuple((row, glyph) for (row, _), glyph in zip(reference[p], body[1:]))
            for p, body in canonical.items()}


def compact_summaries(schedules, reference, body, primary):
    records = {}
    replay = []
    for arm, generator in (("histogram", histogram_packet), ("euler", euler_packet)):
        test_values = {setting.name: [] for setting in WHEELS}
        for entry in primary["null_details"][arm][:32]:
            wire, _ = generator(body, entry["seed"])
            assert check_null(body, wire, arm == "euler") == entry["changes"]
            observed_sha = sha(json.dumps(wire).encode())
            assert observed_sha == entry["sha256"]
            replay.append(observed_sha)
            cells = positions(reference, wire)
            for setting in WHEELS:
                schedule = schedules[setting.name]
                row = [phase_bound(pool(partition(cells, schedule, shift)), [30])[0]
                       for shift in range(12)]
                test_values[setting.name].append(min(row))
        records[arm] = {name: dict(min=min(row), max=max(row), values=row)
                        for name, row in test_values.items()}
    return records, replay


def main():
    before, clock = utc(), perf_counter()
    note = NOTE.read_text().split("### Follow-up 2", 1)[1].split("## What was run", 1)[0].strip()
    freeze = dict(utc=before, protocol_sha256=sha(note.encode()), seed=SEED,
                  scripts={s.name: sha(s.read_bytes()) for s in (HERE / "wheel.py", HERE / "trial.py", HERE / "capacity.py")})
    tiny = tiny_controls()
    source, source_hashes = source_data()
    cvs, physical, reference, body, chart, _, hashes = eye_data()
    positives = source_controls(source, physical, reference)
    cells = positions(reference, body)
    schedules = {s.name: {p: tuple(cursor_schedule(panel[2:], s)) for p, panel in cvs.items()}
                 for s in MENU}
    alphabet = {
        "FI22": set(source["FI"]), "EN28": set(source["EN"]), "A30": set(range(30)),
        "A37": set(range(30)) | {INDEX[c] for c in ".,;:'!?"},
        "P83": set(range(83)),
    }
    assert [len(row) for row in alphabet.values()] == [22, 28, 30, 37, 83]
    output = {s.name: envelope(cells, schedules[s.name], check=(physical, s)) for s in WHEELS}
    zero_start = {}
    for setting in MENU:
        bins = pool(partition(cells, schedules[setting.name], 0))
        data = {}
        for name, chars in alphabet.items():
            capacity = capacity_bound(
                [{chart.index(g): count for g, count in row.items()} for row in bins],
                phase_images(setting, chars), 83,
            )
            phase = phase_bound(bins, [len(chars)])[0]
            data[name] = dict(capacity=capacity, phase=phase, combined=max(phase, capacity["bound"]))
        zero_start[setting.name] = data
    rng = random.Random(SEED + 200)
    for _ in range(8):
        relabel = dict(zip(chart, rng.sample(chart, len(chart))))
        changed = {p: tuple((row, relabel[g]) for row, g in sequence) for p, sequence in cells.items()}
        for setting in WHEELS:
            assert envelope(changed, schedules[setting.name]) == output[setting.name]
    primary = json.loads((RESULTS / "primary.json").read_text())
    nulls, null_replay = compact_summaries(schedules, reference, body, primary)
    receipt = dict(
        freeze=freeze, seconds=perf_counter() - clock, end_utc=utc(), source=hashes | source_hashes,
        tiny=tiny, positive=positives, alphabet_sizes=SIZES_TESTED, templates=output,
        zero_start=zero_start, invariance_checked=8, nulls=nulls, null_hashes=null_replay,
    )
    print(write_json(RESULTS / "capacity.json", receipt))
    for setting, data in output.items():
        print(setting, data["pooled_min"], data["pooled_min_maxdistinct"],
              data["freely_per_panel"], data["freely_per_row"])
    print({name: {r: v["combined"] for r, v in d.items()} for name, d in zero_start.items()})
    print(tiny, positives)


if __name__ == "__main__":
    main()
