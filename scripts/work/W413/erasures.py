"""Independently verify chart-free lower bounds on erased observations."""

from collections import Counter
from functools import lru_cache
from itertools import combinations, product
import json
from pathlib import Path
from random import Random
from runpy import run_path
import subprocess
from time import perf_counter, process_time

PRIMARY = run_path(str(Path(__file__).with_name("run.py")))
BULK, NOTE, RESULTS, WIDTHS = (PRIMARY[key] for key in ("BULK", "NOTE", "RESULTS", "WIDTHS"))
carriers, check_freeze, digest, now, save = (PRIMARY[key] for key in ("carriers", "check_freeze", "digest", "now", "save"))
from controls import NATIVE, protocol
from feasibility import PERIOD, SIZE, starts

CAP = 600
HERE = Path(__file__).resolve().parent
FLAGS = ("-std=c++17", "-O3", "-Wall", "-Wextra", "-Werror")
DOSES = (1, 4, 12, 32)


@lru_cache(maxsize=None)
def literal_banks(size, width):
    wheel = list(range(size))
    banks = [set((wheel[i:] + wheel[:i])[:width]) for i in wheel]
    return tuple((len(banks[0] & bank), len(banks[0] | bank)) for bank in banks)


@lru_cache(maxsize=None)
def oriented_offsets(size, width, intersection, union):
    return sum(1 << d for d, (shared, joined) in enumerate(literal_banks(size, width))
               if intersection <= shared and union <= joined)


def rotated(mask, displacement, size):
    return ((mask << displacement) | (mask >> (size - displacement))) & ((1 << size) - 1)


def has_three(between, size):
    a_b, a_c, b_c = between
    while a_b:
        first = a_b & -a_b
        if rotated(b_c, first.bit_length() - 1, size) & a_c:
            return True
        a_b ^= first
    return False


def fits_budget(columns, size, width, budget):
    if budget < 0:
        return False
    pairs = list(combinations(range(3), 2))
    needed = [(len(columns[a] & columns[b]), len(columns[a] | columns[b])) for a, b in pairs]
    unary = [max(0, len(column) - width) for column in columns]
    for first in range(unary[0], budget - unary[1] - unary[2] + 1):
        for second in range(unary[1], budget - first - unary[2] + 1):
            deletions = (first, second, budget - first - second)
            edges = []
            for (a, b), (shared, joined) in zip(pairs, needed):
                allowed = deletions[a] + deletions[b]
                edges.append(oriented_offsets(size, width, max(0, shared - allowed), max(0, joined - allowed)))
            if has_three(edges, size):
                return True
    return False


def exact_abstract_cost(columns, size, width):
    baseline = [max(0, len(column) - width) for column in columns]
    observed = [(len(a & b), len(a | b)) for a, b in combinations(columns, 2)]
    base_pair = [a + b for a, b in combinations(baseline, 2)]
    cap = literal_banks(size, width)
    best = size * 3
    for a, b in product(range(size), repeat=2):
        budgets = [max(0, seen_i - cap_i - old, seen_u - cap_u - old)
                   for (seen_i, seen_u), (cap_i, cap_u), old in zip(observed, (cap[a], cap[b], cap[(b - a) % size]), base_pair)]
        best = min(best, max(max(budgets), (sum(budgets) + 1) // 2))
    return sum(baseline) + best


def tiny():
    rng = Random("W413|erasures|tiny")
    result = Counter()
    for size in (*range(5, 20, 2), SIZE):
        widths = range(1, size // 2 + 1) if size != SIZE else WIDTHS
        for width in widths:
            for case in range(12):
                if case % 2:
                    rows = [set(rng.sample(range(size), rng.randrange(size + 1))) for _ in range(3)]
                else:
                    rows = []
                    for _ in range(3):
                        start = rng.randrange(size)
                        row = [(start + rank) % size for rank in range(width)]
                        rows.append(set(rng.sample(row, rng.randrange(width + 1))))
                exact = exact_abstract_cost(rows, size, width)
                assert fits_budget(rows, size, width, exact)
                assert not fits_budget(rows, size, width, exact - 1)
                if case % 2 == 0:
                    assert exact == 0
                result["checked_trials"] += 1
                result["positive_bound_trials"] += exact > 0
    return result


def pack_primary(wire, origins):
    bits = [0] * PERIOD
    for origin, row in zip(origins, wire):
        phase = origin
        for glyph in row[1:]:
            bits[phase] |= 1 << glyph
            phase = (phase + 1) % PERIOD
    return bits


def literal(wire, origins):
    return [set().union(*(row[1 + (phase - origin) % PERIOD::PERIOD] for origin, row in zip(origins, wire)))
            for phase in range(PERIOD)]


def corrupt(wire, lang, index, dose):
    chosen = [row.copy() for row in wire]
    counts = Counter(g for row in chosen for g in row[1:])
    locations = [(p, j) for p, row in enumerate(chosen) for j in range(1, len(row))]
    rng = protocol.seeded("W413|erasure|corrupt", lang, index, dose)
    rng.shuffle(locations)
    kept = []
    for p, j in locations:
        row = chosen[p]
        prior = row[j]
        if counts[prior] == 1:
            continue
        avoid = {prior, row[j - 1]}
        if j + 1 < len(row):
            avoid.add(row[j + 1])
        new = rng.choice([g for g in range(SIZE) if g not in avoid])
        row[j] = new
        counts[prior] -= 1
        counts[new] += 1
        kept.append((p, j))
        if len(kept) == dose:
            break
    assert len(kept) == dose
    assert set(counts) == set(range(SIZE)) and min(counts.values()) >= 1
    assert all(a != b for row in chosen for a, b in zip(row, row[1:]))
    assert len([(p, j) for p, (a, b) in enumerate(zip(wire, chosen)) for j, (x, y) in enumerate(zip(a, b)) if x != y]) == dose
    return chosen


def queries(cases):
    raw, csv, _ = carriers()
    packets = []
    for n in (6, 9):
        for width in WIDTHS:
            for mask in range(0, 256, 1 << (9 - n)):
                origin = starts(mask, n)
                alternative = [17 * int(bit) for bit in f"0{mask:08b}"[:n]]
                assert origin == alternative
                packet = {"scope": "eye", "panels": n, "width": width, "mask": mask}
                packets.append((packet, pack_primary(raw[:n], origin), literal(csv[:n], alternative)))
    for case in cases:
        assert case["status"] == "complete"
        lang, index, mask = (case[k] for k in ("language", "index", "true_mask"))
        wires = dict(case["wires"])
        for dose in DOSES:
            wires[f"corrupt_{dose}"] = corrupt(wires["paired"], lang, index, dose)
        for n in (6, 9):
            origin = starts(mask, n)
            for arm, wire in wires.items():
                width = NATIVE[lang]
                packet = {"scope": "control", "panels": n, "width": width, "mask": mask,
                          "language": lang, "index": index, "arm": arm}
                packets.append((packet, pack_primary(wire[:n], origin), literal(wire[:n], origin)))
    return packets


def partitions():
    rng = Random("W413|erasure|partitions")
    return [rng.sample(range(PERIOD), PERIOD) for _ in range(15)]


def write_inputs(infile, data, choices):
    with infile.open("x", encoding="utf-8") as file:
        print(len(data), file=file)
        for permutation in choices:
            print(*permutation, file=file)
        for packet, bits, independent in data:
            assert [sum(1 << g for g in col) for col in independent] == bits
            print(packet["width"], file=file)
            for column in bits:
                print(column & ((1 << 64) - 1), column >> 64, file=file)


def replay(data, results, choices, cap_start):
    checked = []
    unresolved = []
    for i, (packet, _, columns) in enumerate(data):
        if i >= len(results) or process_time() - cap_start >= CAP:
            unresolved.append(packet)
            continue
        bound, choice, *terms = results[i]
        assert len(terms) == 12 and 0 <= choice <= len(choices)
        order = sorted(range(PERIOD), key=lambda p: (-len(columns[p]), p)) if choice == 0 else choices[choice - 1]
        assert sorted(order) == list(range(PERIOD))
        width = packet["width"]
        for j, sub_bound in enumerate(terms[:-1]):
            group = [columns[p] for p in order[3*j:3*j + 3]]
            assert fits_budget(group, SIZE, width, sub_bound)
            assert not fits_budget(group, SIZE, width, sub_bound - 1)
        assert terms[-1] == max(0, len(columns[order[-1]]) - width)
        assert sum(terms) == bound
        if packet["scope"] == "control":
            arm = packet["arm"]
            if arm.startswith("corrupt_"):
                assert bound <= int(arm.split("_")[1])
            elif arm != "euler":
                assert bound == 0
        checked.append(dict(packet, bound=bound, partition=choice, terms=terms))
    return checked, unresolved


def summarize(checked):
    eye, controls = {}, {}
    for packet in checked:
        if packet["scope"] == "eye":
            section = eye.setdefault(str(packet["panels"]), {}).setdefault(str(packet["width"]), Counter())
        else:
            section = controls.setdefault(str(packet["panels"]), {}).setdefault(packet["arm"], Counter())
        section[packet["bound"]] += 1
    return {"eye": eye, "controls": controls}


def main():
    before = perf_counter()
    check_freeze()
    prior = json.loads((RESULTS / "controls.json").read_text())
    path = BULK / "controls.json"
    assert prior["qualified"] and digest(path) == prior["generated_sha256"]
    executable = BULK / "erasure_bounds"
    source = HERE / "erasure_bounds.cpp"
    subprocess.run(["clang++", *FLAGS, str(source), "-o", str(executable)], check=True)
    fixed = NOTE.read_text().split("### Follow-up E", 1)[1].split("\n## ", 1)[0].strip()
    save(RESULTS / "erasures_freeze.json", {"utc": now(), "protocol": "### Follow-up E" + fixed,
         "script_sha256": digest(Path(__file__)), "compiled_sha256": digest(executable),
         "source_sha256": digest(source), "primary_freeze_sha256": digest(RESULTS / "freeze.json"),
         "controls_sha256": digest(path), "cpu_cap": CAP, "compile_flags": FLAGS})
    oracle = tiny()
    variants = partitions()
    data = queries(json.loads(path.read_text()))
    inp = BULK / "erasures_input.txt"
    write_inputs(inp, data, variants)
    with inp.open() as stream:
        run = subprocess.run([str(executable), str(CAP)], stdin=stream, text=True, check=True,
                             stdout=subprocess.PIPE)
    *lines, stats = run.stdout.strip().splitlines()
    completed, cpu = stats.split()[1::2]
    assert int(completed) == len(lines) <= len(data)
    cpu_start = process_time()
    checked, unresolved = replay(data, [list(map(int, line.split())) for line in lines], variants, cpu_start)
    result = {"checked": checked, "unresolved": unresolved, "integer_trials": oracle,
              "aggregate": summarize(checked), "engine_cpu_seconds": float(cpu),
              "replay_cpu_seconds": process_time() - cpu_start, "wall_seconds": perf_counter() - before,
              "bulk_input_sha256": digest(inp)}
    save(RESULTS / "erasures.json", result)
    print(result["aggregate"], flush=True)
    print({"unresolved": len(unresolved), "engine_cpu_seconds": float(cpu), "wall_seconds": result["wall_seconds"]}, flush=True)


if __name__ == "__main__":
    main()
