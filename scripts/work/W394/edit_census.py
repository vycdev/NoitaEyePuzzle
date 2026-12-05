"""Exact six-substitution census with two independent candidate and decision routes."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations, product
import random
import resource
from time import perf_counter, process_time

import edit_decision as exact
import repeat_masks as mask
import w394_model as model
from repeat_census import held_out_streams, payloads_from_csv

CAP = 6
CPU_LIMIT = 1800
SEED = 394120541
ROOMS = (5, 7, 9)
ALL = tuple(range(83))
MENUS = {"room": ROOMS, "any": ALL}


def repeated_groups(wire):
    positions = defaultdict(list)
    for index, value in enumerate(wire):
        positions[value].append(index)
    return tuple(tuple(group) for group in positions.values() if len(group) > 1)


def mix(at_most_a, at_most_b):
    output = []
    for k in range(CAP + 1):
        possible = 0
        for i in range(k + 1):
            possible |= at_most_a[i] & at_most_b[k - i]
        output.append(possible)
    return output


def duplicate_masks(room_offset, groups, domain, tables):
    menu = {name: [0] * (CAP + 1) for name in MENUS}
    for drive in ALL:
        compatible = [domain] * (CAP + 1)
        for group in groups:
            hits = [tables[j - i][-drive * (j - i) % 83] >> (room_offset + i)
                    for i, j in combinations(group, 2)]
            if len(group) == 2:
                counts = [hits[0] & domain, *([domain] * CAP)]
            elif len(group) == 3:
                all_agree = hits[0] & hits[1] & hits[2] & domain
                any_agree = (hits[0] | hits[1] | hits[2]) & domain
                counts = [all_agree, any_agree, *([domain] * (CAP - 1))]
            else:
                raise ValueError("Bitmap lower bound expects groups of at most three cells")
            compatible = mix(compatible, counts)
        for name, rates in MENUS.items():
            if drive in rates:
                menu[name] = [a | b for a, b in zip(menu[name], compatible)]
    return menu


def bitmap_filter(source, wire_rows, tables):
    count = len(source) - sum(map(len, wire_rows)) + 1
    full = (1 << count) - 1
    masks = {name: [full] * (CAP + 1) for name in MENUS}
    offset = 0
    for row in wire_rows:
        added = duplicate_masks(offset, repeated_groups(row), full, tables)
        for name in MENUS:
            masks[name] = mix(masks[name], added[name])
        offset += len(row)
    width = mask.bitmap_size(count)
    return {name: flags[CAP].to_bytes(width, "little") for name, flags in masks.items()}


def build_reference(wire_rows):
    plans = []
    offset = 0
    for wire in wire_rows:
        groups = repeated_groups(wire)
        equations = tuple(tuple((offset + i, offset + j, pow(j - i, -1, 83))
                                for i, j in combinations(group, 2)) for group in groups)
        plans.append((sum(len(g) - 1 for g in groups), equations))
        offset += len(wire)
    return plans


def repeated_deficits(source, start, perfect_loss, equation_groups):
    gains = {}
    for equations in equation_groups:
        if len(equations) == 1:
            i, j, inverse = equations[0]
            d = (source[start + i] - source[start + j]) * inverse % 83
            gains[d] = gains.get(d, 0) + 1
        else:
            d0, d1, d2 = ((source[start + i] - source[start + j]) * inverse % 83
                          for i, j, inverse in equations)
            if d0 == d1:
                if d0 != d2:
                    raise AssertionError("Triple agreement is transitive")
                gains[d0] = gains.get(d0, 0) + 2
            else:
                for drive in (d0, d1, d2):
                    gains[drive] = gains.get(drive, 0) + 1
    return (perfect_loss - max(gains.get(5, 0), gains.get(7, 0), gains.get(9, 0)),
            perfect_loss - max(gains.values(), default=0))


def reference_filter(source, wire_rows):
    count = len(source) - sum(map(len, wire_rows)) + 1
    traces = {name: bytearray(mask.bitmap_size(count)) for name in MENUS}
    plans = sorted(build_reference(wire_rows), reverse=True, key=lambda row: row[0])
    for start in range(count):
        failures_room = failures_any = 0
        for perfect_loss, equations in plans:
            room, any_step = repeated_deficits(source, start, perfect_loss, equations)
            failures_room += room
            failures_any += any_step
            if failures_any > CAP:
                break
        if failures_any <= CAP:
            traces["any"][start >> 3] |= 1 << (start & 7)
        if failures_room <= CAP:
            traces["room"][start >> 3] |= 1 << (start & 7)
    return {name: bytes(trace) for name, trace in traces.items()}


def source_costs(source, start, rows, rates, cost):
    tally = offset = 0
    for wire in rows:
        stop = offset + len(wire)
        section = source[start + offset:start + stop]
        tally += cost(section, wire, rates, CAP - tally)
        if tally > CAP:
            return CAP + 1
        offset = stop
    return tally


def check_stream_panel(source, a_rows, b_rows, tables):
    a = bitmap_filter(source, a_rows, tables)
    b = reference_filter(source, b_rows)
    if a != b:
        raise AssertionError("The exact repeated-label candidate sets differ")
    out = {}
    for name, rates in MENUS.items():
        coarse, complete = a[name], [bytearray(len(a[name])) for _ in range(CAP + 1)]
        tested = 0
        for octet, flags in enumerate(coarse):
            while flags:
                bit = flags & -flags
                flags ^= bit
                start = 8 * octet + bit.bit_length() - 1
                found = source_costs(source, start, a_rows, rates, exact.cost_matching)
                independently = source_costs(source, start, b_rows, rates, exact.cost_cover)
                if independently != found:
                    raise AssertionError("Exact minimum edit decisions disagree")
                tested += 1
                for budget in range(found, CAP + 1):
                    complete[budget][octet] |= bit
        out[name] = {"coarse_survivors_checked": tested, "coarse_sha256": sha256(coarse).hexdigest(),
                     "exact": [{"count": sum(bin(x).count("1") for x in s), "sha256": sha256(s).hexdigest()}
                               for s in complete]}
    return out


def brute_keep(source, wire, drive, modulus):
    n = len(source)
    raw = [(rank + i * drive) % modulus for i, rank in enumerate(source)]
    for count in range(n, -1, -1):
        if any(all((wire[i] == wire[j]) == (raw[i] == raw[j])
                   for i, j in combinations(retained, 2))
               for retained in combinations(range(n), count)):
            return count
    raise AssertionError("Empty retained set always works")


def checks():
    alph = tuple(range(3))
    count = 0
    for length in (2, 3):
        for source in product(alph, repeat=length):
            for wire in product(alph, repeat=length):
                for d in alph:
                    optimum = brute_keep(source, wire, d, 3)
                    graph = exact.graph_violations(source, wire, d, 3)
                    if optimum != exact.chart_matches(source, wire, d, 3):
                        raise AssertionError("Tiny matching oracle disagreement")
                    for changed in range(length + 1):
                        if (length - optimum <= changed) != exact.repairs_possible(graph, changed):
                            raise AssertionError("Tiny vertex cover oracle disagreement")
                    count += 1
    rng = random.Random(SEED)
    charts = [rng.sample(range(83), 83) for _ in range(2)]
    wire = (10, 9, 10, 19, 31, 40, 31)
    tests = []
    for drive in ROOMS:
        base = [(q - i * drive) % 83 for i, q in enumerate(wire)]
        # Changing a singleton to the phased rank of another singleton creates one
        # cross-label conflict. The other edit breaks a disjoint repeated-label pair.
        first = base.copy()
        first[3] = (wire[1] - 3 * drive) % 83
        second = first.copy()
        second[-1] = (base[-1] + 1) % 83
        broken = (*wire[:2], 82, *wire[3:])
        for before, target, expected in ((base, wire, 0), (first, wire, 1),
                                         (second, wire, 2), (base, broken, 1)):
            for chart in charts:
                marked = tuple(chart[v] for v in target)
                a = exact.cost_matching(before, marked, (drive,), CAP)
                b = exact.cost_cover(before, marked, (drive,), CAP)
                if a != expected or b != expected:
                    raise AssertionError("Controlled edit count or relabel invariance failed")
                tests.append((drive, expected))
        stream = bytes(rng.randrange(30) for _ in range(10)) + bytes(base) + bytes(rng.randrange(30) for _ in range(10))
        table = mask.source_differences(stream, len(wire) - 1)
        positive = check_stream_panel(stream, (wire,), (wire,), table)
        if not all(row["exact"][0]["count"] for row in positive.values()):
            raise AssertionError("Full census missed a supplied exact source window")
    return {"enumerated_tiny_wire_source_drive_tuples": count, "controlled_edits": tests}


def main():
    start, wall, cpu = model.utc(), perf_counter(), process_time()
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_LIMIT, CPU_LIMIT + 1))
    output_path = model.RESULTS / "edit_census.json"
    controls = checks()
    groups, wires = model.read_eye()
    a_rows = {panel: (rows[0][2:],) + rows[1:] for panel, rows in groups.items()}
    b_rows = payloads_from_csv(wires)
    if a_rows != b_rows:
        raise AssertionError("The two geometry routes disagree")
    report = {"utc_start": start, "exact_edit_cap": CAP, "cpu_limit": CPU_LIMIT, "seed": SEED,
              "inputs": [model.pin(path) for path in [
                  model.CSV_PATH, model.JSON_PATH, *model.EDITIONS.values(),
                  model.HERE / "edit_census.py", model.HERE / "edit_decision.py"]],
              "controls": controls, "complete": False, "streams": {}}
    for stream, source in held_out_streams():
        tables = mask.source_differences(source, max(len(row) for panel in a_rows.values() for row in panel) - 1)
        stats = report["streams"].setdefault(stream, {})
        for panel in model.PANELS:
            stats[panel] = check_stream_panel(source, a_rows[panel], b_rows[panel], tables)
            report["last_complete_utc"] = model.utc()
            model.write_json(output_path, report)
            print(report["last_complete_utc"], stream, panel,
                  {key: (row["coarse_survivors_checked"], [r["count"] for r in row["exact"]])
                   for key, row in stats[panel].items()}, flush=True)
        del tables
    report.update(complete=True, wall_seconds=perf_counter() - wall,
                  cpu_seconds=process_time() - cpu, utc_end=model.utc())
    model.write_json(output_path, report)
    print(report["utc_end"], report["wall_seconds"])


if __name__ == "__main__":
    main()
