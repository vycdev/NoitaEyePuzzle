"""Measure the exact color-bank width and erasure thresholds without fitting a key."""

from collections import Counter
from itertools import combinations, product
import json
from pathlib import Path
from runpy import run_path
from statistics import median
from time import perf_counter, process_time

PRIMARY = run_path(str(Path(__file__).with_name("run.py")))
BULK, NOTE, RESULTS, WIDTHS = (PRIMARY[key] for key in ("BULK", "NOTE", "RESULTS", "WIDTHS"))
carriers, check_freeze, digest, now, save = (PRIMARY[key] for key in ("carriers", "check_freeze", "digest", "now", "save"))
from feasibility import PERIOD, SIZE, starts

CPU_CAP = 600


def smallest_cover(column, size):
    ranks = sorted(set(column))
    if not ranks:
        return 0
    gaps = [b - a for a, b in zip(ranks, ranks[1:] + [ranks[0] + size])]
    return size + 1 - max(gaps)


def most_covered(column, width, size):
    counts = [0] * size
    for rank in column:
        counts[rank] += 1
    bank_count = best = sum(counts[:width])
    for shift in range(1, size):
        bank_count += counts[(shift + width - 1) % size] - counts[shift - 1]
        best = max(best, bank_count)
    return best


def forward_banks(chart, width):
    return [frozenset((chart[s:] + chart[:s])[:width]) for s in range(len(chart))]


def local_rows(wire):
    return [[row[1 + phase::PERIOD] for phase in range(PERIOD)] for row in wire]


def gather(local, origins):
    return [[g for panel, start in zip(local, origins) for g in panel[(phase - start) % PERIOD]]
            for phase in range(PERIOD)]


def physical_columns(wire, origins):
    by_phase = [[] for _ in range(PERIOD)]
    for row, origin in zip(wire, origins):
        phase = origin
        for glyph in row[1:]:
            by_phase[phase].append(glyph)
            phase = (phase + 1) % PERIOD
    return by_phase


def interval_metrics(primary, replay, chart, widths, verify_width=True):
    size = len(chart)
    assert len(primary) == len(replay)
    assert all(Counter(chart[r] for r in fast) == Counter(literal) for fast, literal in zip(primary, replay))
    minimum = [smallest_cover(col, size) for col in primary]
    if verify_width:
        cached = {}
        for bound, literal in zip(minimum, replay):
            if bound == 0:
                assert not literal
                continue
            observed = set(literal)
            for w in (bound - 1, bound):
                if w not in cached:
                    cached[w] = forward_banks(chart, w)
                assert any(observed <= bank for bank in cached[w]) == (w == bound)
    costs = {}
    for w in widths:
        fast = [len(c) - most_covered(c, w, size) for c in primary]
        banks = forward_banks(chart, w)
        for column, f in zip(replay, fast):
            observed = Counter(column)
            assert f == min(sum(count for g, count in observed.items() if g not in b) for b in banks)
        costs[w] = sum(fast)
    return max(minimum), costs


def first_empty_by_extensions(wire, origin, width):
    """Increment each phase bank only when the physically next prefix cell enters."""
    allowed = [sum(1 << ((rank - j) % SIZE) for j in range(width)) for rank in range(SIZE)]
    domains = [(1 << SIZE) - 1] * PERIOD
    for count in range(1, max(map(len, wire))):
        for row, start in zip(wire, origin):
            if count < len(row):
                phase = (count - 1 + start) % PERIOD
                domains[phase] &= allowed[row[count]]
        empty = [p for p, mask in enumerate(domains) if not mask]
        if empty:
            return count, empty
    return None, []


def prefix_forwards(wire, origin, chart, width, size):
    rows = [row[:size + 1] for row in wire]
    columns = physical_columns(rows, origin)
    banks = forward_banks(chart, width)
    return [p for p, observed in enumerate(map(set, columns)) if not any(observed <= b for b in banks)]


def prefix_decision(primary, csv, origin, chart, width):
    low, high = 0, max(map(len, csv)) - 1
    assert not prefix_forwards(csv, origin, chart, width, low)
    reported, phases = first_empty_by_extensions(primary, origin, width)
    if not prefix_forwards(csv, origin, chart, width, high):
        assert reported is None
        return None, []
    while high - low > 1:
        middle = (low + high) // 2
        if prefix_forwards(csv, origin, chart, width, middle):
            high = middle
        else:
            low = middle
    assert high == reported
    assert prefix_forwards(csv, origin, chart, width, high) == phases
    return high, phases


def core_for_panel(primary, csv, chart, width):
    prefix, phases = prefix_decision([primary], [csv], [0], chart, width)
    if prefix is None:
        return None
    banks = forward_banks(chart, width)
    for n in range(1, (prefix + PERIOD - 1) // PERIOD + 1):
        for phase in phases:
            body_coords = range(phase + 1, prefix + 1, PERIOD)
            for chosen in combinations(body_coords, n):
                observed = {csv[j] for j in chosen}
                if any(observed <= bank for bank in banks):
                    continue
                assert all(any({csv[i] for i in subset} <= bank for bank in banks)
                           for k in range(n) for subset in combinations(chosen, k))
                assert max(chosen) == prefix
                return {"payload_prefix": prefix, "phase_zero": phase, "raw_coordinates": [j + 1 for j in chosen],
                        "glyphs": [csv[j] for j in chosen]}
    raise AssertionError("a finite contradictory phase must contain a core")


def tiny():
    cases = 0
    for size, limit in ((3, 5), (5, 5), (7, 4)):
        chart = list(range(size))
        for fraction in range(limit + 1):
            for column in product(chart, repeat=fraction):
                smallest, cost = interval_metrics([column], [column], chart, tuple(range(1, size + 1)))
                exhaustive = [w for w in range(1, size + 1)
                              if any(set(column) <= bank for bank in forward_banks(chart, w))]
                assert smallest == (min(exhaustive) if column else 0)
                assert all(cost[w] == 0 for w in exhaustive)
                cases += 1
    return cases


def controls_audit(cases, checked):
    report = []
    for case in cases:
        out = {"language": case["language"], "index": case["index"], "status": case["status"]}
        report.append(out)
        if case["status"] != "complete":
            continue
        width = 26 if case["language"] == "EN" else 28
        for arm, wire in case["wires"].items():
            for n in (6, 9):
                checked()
                start = starts(case["true_mask"], n)
                retained = wire[:n]
                bound, costs = interval_metrics(gather(local_rows(retained), start), physical_columns(retained, start),
                                               list(range(SIZE)), (width,))
                out.setdefault(str(n), {})[arm] = {"minimum_width_at_true_mask": bound,
                                                   "erasures_at_true_mask": costs[width]}
                if arm != "euler":
                    assert costs[width] == 0 and bound <= width
    return report


def eye_audit(checked):
    data = {}
    primary, csv, chart = carriers()
    index = {glyph: rank for rank, glyph in enumerate(chart)}
    ranks = [[SIZE, *(index[g] for g in row[1:])] for row in primary]
    local = local_rows(ranks)
    for n in (6, 9):
        records, repeat = [], 1 << (9 - n)
        for mask in range(0, 256, repeat):
            checked()
            start = starts(mask, n)
            explicit_start = [17 * int(bit) for bit in f"0{mask:08b}"[:n]]
            assert start == explicit_start
            width, required = interval_metrics(gather(local[:n], start), physical_columns(csv[:n], explicit_start),
                                               chart, WIDTHS)
            prefixes = {w: prefix_decision(ranks[:n], csv[:n], start, chart, w)[0] for w in WIDTHS}
            records.append({"mask": mask, "minimum_width": width, "minimum_erasures": required,
                            "first_impossible_prefix": prefixes})
        assert all(all(v is not None for v in m["first_impossible_prefix"].values()) for m in records)
        data[str(n)] = {
            "masks": records,
            "summaries": {
                "minimum_width": span(row["minimum_width"] for row in records),
                "minimum_erasures": {w: span(row["minimum_erasures"][w] for row in records) for w in WIDTHS},
                "first_impossible_prefix": {w: span(row["first_impossible_prefix"][w] for row in records) for w in WIDTHS},
            },
        }
    cores = [{w: core_for_panel(p, c, chart, w) for w in WIDTHS} for p, c in zip(ranks, csv)]
    return data, cores


def span(values):
    rows = list(values)
    return [min(rows), median(rows), max(rows)]


def main():
    before, cpu = perf_counter(), process_time()

    def checked():
        if process_time() - cpu >= CPU_CAP:
            raise TimeoutError("follow-up A CPU cap")

    check_freeze()
    prior = json.loads((RESULTS / "controls.json").read_text())
    path = BULK / "controls.json"
    assert prior["qualified"] and digest(path) == prior["generated_sha256"]
    protocol = NOTE.read_text().split("### Follow-up A", 1)[1].split("\n### ", 1)[0].strip()
    save(RESULTS / "robustness_freeze.json", {"utc": now(), "protocol": "### Follow-up A" + protocol,
         "script_sha256": digest(Path(__file__)), "primary_freeze_sha256": digest(RESULTS / "freeze.json"),
         "controls_sha256": digest(path), "cpu_cap": CPU_CAP})
    tiny_cases = tiny()
    controls = controls_audit(json.loads(path.read_text()), checked)
    eyes, cores = eye_audit(checked)
    save(RESULTS / "robustness.json", {"eyes": eyes, "cores": cores, "controls": controls, "tiny_trials": tiny_cases,
         "cpu_seconds": process_time() - cpu, "wall_seconds": perf_counter() - before})
    print({n: view["summaries"] for n, view in eyes.items()}, flush=True)
    print(cores, flush=True)


if __name__ == "__main__":
    main()
