"""Replay a bounded chart-free search over complete glyph-incidence removals."""

from collections import Counter
from itertools import combinations
import json
import os
from pathlib import Path
from random import Random
from runpy import run_path
import subprocess
from time import perf_counter, process_time

ERASURE = run_path(str(Path(__file__).with_name("erasures.py")))
BULK, NOTE, RESULTS, WIDTHS = (ERASURE[key] for key in ("BULK", "NOTE", "RESULTS", "WIDTHS"))
carriers, check_freeze, digest, now, save = (ERASURE[key] for key in ("carriers", "check_freeze", "digest", "now", "save"))
oriented_offsets, has_three, fits_budget = (ERASURE[key] for key in ("oriented_offsets", "has_three", "fits_budget"))
from feasibility import PERIOD, SIZE, starts

HERE = Path(__file__).resolve().parent
WIDTH = 28
BUDGETS = (2, 4, 8)
CAP = 600
FLAGS = ("-std=c++17", "-O3", "-Wall", "-Wextra", "-Werror")


def count_primary(wire, origins):
    columns = [Counter() for _ in range(PERIOD)]
    for row, origin in zip(wire, origins):
        for i, g in enumerate(row[1:]):
            columns[(i + origin) % PERIOD][g] += 1
    return columns


def count_literal(wire, origins):
    return [Counter(g for row, origin in zip(wire, origins) for g in row[1 + (phase - origin) % PERIOD::PERIOD])
            for phase in range(PERIOD)]


def offsets(a, b):
    return oriented_offsets(SIZE, WIDTH, len(a & b), len(a | b))


def check_all(columns):
    if any(len(column) > WIDTH for column in columns):
        return False
    pairs = {(a, b): offsets(columns[a], columns[b]) for a, b in combinations(range(PERIOD), 2)}
    return all(pairs.values()) and all(has_three((pairs[a, b], pairs[a, c], pairs[b, c]), SIZE)
                                       for a, b, c in combinations(range(PERIOD), 3))


def figure(record, available, counts, budget, state, stop):
    """Independently verify one node and every child allowed by its first-hit branch cover."""
    if process_time() >= stop:
        raise TimeoutError("independent exact-erasure replay CPU cap")
    kind, a, b, c = next(record)
    if kind == 0:
        assert check_all(state)
        return "survive", budget
    if kind in (1, 4):
        assert len(state[a]) > WIDTH
        if kind == 4:
            assert len(state[a]) - WIDTH > budget
            return "exclude", budget
        witness = (a,)
    else:
        assert kind in (3, 5) and a < b < c < PERIOD
        assert not has_three((offsets(state[a], state[b]), offsets(state[a], state[c]), offsets(state[b], state[c])), SIZE)
        if kind == 5:
            assert not fits_budget([state[a], state[b], state[c]], SIZE, WIDTH, budget)
            return "exclude", budget
        witness = (a, b, c)
    locked = list(available)
    for phase in witness:
        for glyph in sorted(state[phase]):
            cost = counts[phase][glyph]
            if cost > budget or glyph in locked[phase]:
                continue
            assert cost > 0
            state[phase].remove(glyph)
            result, left = figure(record, locked, counts, budget - cost, state, stop)
            state[phase].add(glyph)
            if result == "survive":
                return result, left
            locked[phase] = locked[phase] | {glyph}
    return "exclude", budget


def build(work):
    env = dict(os.environ, TMPDIR=str(work))
    for name in ("starts_menu", "erasure_bounds"):
        subprocess.run(["clang++", *FLAGS, "-Dmain=upstream_" + name, "-c", str(HERE / f"{name}.cpp"),
                        "-o", str(work / f"{name}.o")], env=env, check=True)
    exe = work / "erasure_search"
    subprocess.run(["clang++", *FLAGS, str(HERE / "erasure_search.cpp"),
                    str(work / "starts_menu.o"), str(work / "erasure_bounds.o"), "-o", str(exe)], env=env, check=True)
    return exe


def packet_text(path, packets):
    with path.open("x", encoding="utf-8") as file:
        print(len(packets), file=file)
        for query in packets:
            print(query["budget"], file=file)
            for column in query["counts"]:
                print(*(column[i] for i in range(SIZE)), file=file)


def execute(exe, stream, proof, total_cap):
    before = perf_counter()
    with stream.open() as file:
        out = subprocess.run([str(exe), str(proof), str(total_cap)], stdin=file, stdout=subprocess.PIPE,
                             check=True, text=True)
    *items, timing = out.stdout.strip().splitlines()
    runs = []
    for line in items:
        status, stored, visited = line.split()
        runs.append((status, int(stored), int(visited)))
    assert proof.stat().st_size == 4 * sum(stored for _, stored, _ in runs)
    return runs, {"engine_cpu_seconds": float(timing.split()[1]), "wall_seconds": perf_counter() - before,
                  "proof_sha256": digest(proof), "proof_bytes": proof.stat().st_size,
                  "input_sha256": digest(stream)}


def verify(packets, runs, proof):
    assert len(packets) == len(runs)
    history, timeouts = [], 0
    before = process_time()
    with proof.open("rb") as file:
        for query, (status, stored, visited) in zip(packets, runs):
            chunk = file.read(4 * stored)
            assert len(chunk) == 4 * stored
            row = {k: v for k, v in query.items() if k != "counts"}
            row.update(status=status, visited_nodes=visited, verified_nodes=0)
            history.append(row)
            if status == "cap":
                continue
            iterator = iter(chunk[i:i + 4] for i in range(0, len(chunk), 4))
            state = [set(column) for column in query["counts"]]
            try:
                checked, left = figure(iterator, [frozenset() for _ in state], query["counts"], query["budget"],
                                       state, before + CAP)
            except TimeoutError:
                row["status"] = "replay_cap"
                timeouts += 1
                continue
            assert checked == status and next(iterator, None) is None
            row["verified_nodes"] = stored
            if checked == "survive":
                row["erased_cells_in_local_witness"] = query["budget"] - left
        assert not file.read(1)
    return history, {"replay_cpu_seconds": process_time() - before, "replay_caps": timeouts}


def three_sets_feasible(columns):
    if any(len(col) > WIDTH for col in columns):
        return False
    return has_three(tuple(offsets(a, b) for a, b in combinations(columns, 2)), SIZE)


def brute(counts, budget):
    sets = [set(c) for c in counts[:3]]
    incidences = [(p, g, n) for p, column in enumerate(counts[:3]) for g, n in column.items() if n <= budget]
    for k in range(budget + 1):
        for deleted in combinations(incidences, k):
            cost = sum(n for _, _, n in deleted)
            if cost > budget:
                continue
            for p, g, _ in deleted:
                sets[p].remove(g)
            fits = three_sets_feasible(sets)
            for p, g, _ in deleted:
                sets[p].add(g)
            if fits:
                return True
    return False


def synthetic():
    rng = Random("W413|exact-erasure|stress")
    trials = []
    for index in range(24):
        chart = rng.sample(range(SIZE), SIZE)
        shifts = [rng.randrange(SIZE) for _ in range(3)]
        rows = [Counter(chart[(shift + r) % SIZE] for r in range(WIDTH)) for shift in shifts]
        if index % 4 == 1:
            rows[0][chart[(shifts[0] + WIDTH) % SIZE]] += 1
        elif index % 4 == 2:
            rows[0][chart[(shifts[0] + WIDTH) % SIZE]] += 2
            rows[1][chart[(shifts[1] + WIDTH) % SIZE]] += 1
        elif index % 4 == 3:
            rows = [Counter(rng.sample(chart, WIDTH)) for _ in shifts]
        for column in rows:
            for g in rng.sample(list(column), 4):
                column[g] += 1
        rows.extend(Counter() for _ in range(PERIOD - 3))
        for limit in range(3):
            trials.append({"index": index, "budget": limit, "counts": rows, "oracle_survivor": brute(rows, limit)})
    return trials


def actual(loose):
    raw, csv, _ = carriers()
    packets, pruned = [], []
    certified = {row["mask"]: row["bound"] for row in loose["checked"]
                 if row["scope"] == "eye" and row["panels"] == 9 and row["width"] == WIDTH}
    assert sorted(certified) == list(range(256))
    for budget in BUDGETS:
        for mask in range(256):
            bound = certified[mask]
            query = {"mask": mask, "budget": budget, "initial_bound": bound}
            if bound > budget:
                pruned.append(dict(query, status="exclude_by_partition"))
                continue
            origin = starts(mask, 9)
            independent = [17 * int(bit) for bit in f"0{mask:08b}"]
            assert origin == independent
            count = count_primary(raw, origin)
            assert count == count_literal(csv, independent)
            packets.append(dict(query, counts=count))
    return packets, pruned


def collect_summary(rows):
    summaries = {budget: Counter(row["status"] for row in rows if row["budget"] == budget) for budget in BUDGETS}
    assert all(sum(count.values()) == 256 for count in summaries.values())
    return summaries


def main():
    before = perf_counter()
    check_freeze()
    loose_path = RESULTS / "erasures.json"
    assert loose_path.exists()
    work = BULK / "exact_erasures"
    work.mkdir(parents=True, exist_ok=True)
    exe = build(work)
    fixed = NOTE.read_text().split("### Follow-up G", 1)[1].split("\n## ", 1)[0].strip()
    src = ("erasures_exact.py", "erasure_search.cpp", "starts_menu.cpp", "erasure_bounds.cpp", "erasures.py")
    save(RESULTS / "erasures_exact_freeze.json", {"utc": now(), "protocol": "### Follow-up G" + fixed,
         "source": {name: digest(HERE / name) for name in src}, "compiled_sha256": digest(exe),
         "csv_json_freeze_sha256": digest(RESULTS / "freeze.json"), "loose_bounds_sha256": digest(loose_path),
         "cpu_cap": CAP, "compile_flags": FLAGS})
    controls = synthetic()
    inputs, proofs = work / "synthetic.txt", work / "synthetic.bin"
    packet_text(inputs, controls)
    attempts, control_run = execute(exe, inputs, proofs, CAP)
    checked, control_replay = verify(controls, attempts, proofs)
    assert all(row["status"] == ("survive" if row["oracle_survivor"] else "exclude") for row in checked)
    assert any(row["status"] == "exclude" for row in checked)
    assert any(row.get("erased_cells_in_local_witness", 0) > 0 for row in checked)
    print({"synthetic": Counter(row["status"] for row in checked), "preflight_engine": control_run,
           "synthetic_replay": control_replay}, flush=True)
    packets, pruned = actual(json.loads(loose_path.read_text()))
    inp, proof = work / "eye.txt", work / "eye.bin"
    packet_text(inp, packets)
    attempts, run = execute(exe, inp, proof, CAP)
    checked_eye, replay_stats = verify(packets, attempts, proof)
    summary = collect_summary(checked_eye + pruned)
    save(RESULTS / "erasures_exact.json", {"eyes": checked_eye, "pruned": pruned, "eye_counts": summary,
         "eye_run": run, "eye_replay": replay_stats, "controls": checked, "control_run": control_run,
         "control_replay": control_replay, "wall_seconds": perf_counter() - before})
    print({"eyes": summary, "eye_run": run, "eye_replay": replay_stats}, flush=True)


if __name__ == "__main__":
    main()
