"""Prepare and audit independent body-origin coverage for the two atlas components."""

import argparse
import itertools
import json
import random
import subprocess
import time

import copies
import replay
import trial

FIELD = 83
SAMPLE_PHASES = (0, 7, 15, 23)
SOLVER_SECONDS = 120
REPLAY_SECONDS = 90
WORK = trial.BULK / "phases"
SCOPES = copies.GROUPS[:2]


def input_files(raw, layouts, chart, edges, label, route, start, phases):
    used = {name for edge in edges for name, _ in edge}
    names = [name for name in trial.NAMES if name in used]
    numeral = {name: index for index, name in enumerate(names)}
    lookup = {value: rank for rank, value in enumerate(chart)}
    states = [copies.routes(raw, copies.Routing(route, p, start, False)) for p in phases]
    ctl = WORK / f"{label}.source"
    with ctl.open("w", encoding="ascii") as file:
        print(len(phases), len(names), len(edges), file=file)
        for edge in edges:
            print(*(numeral[cell[0]] for cell in edge), file=file)
            for name, pos in edge:
                body = raw[name]
                for config in states:
                    c, pred, j, k = config[name, pos]
                    assert pred is not None
                    print(lookup[body[c]], lookup[body[pred]], j, k, file=file)
    audit = WORK / f"{label}.physical"
    bits = copies.Routing(route, 0, start, False).bits()
    with audit.open("w", encoding="ascii") as file:
        print(len(names), len(phases), len(edges), start, bits, file=file)
        print(*phases, file=file)
        print(*chart, file=file)
        for name in names:
            layout = layouts[name]
            assert [replay.base5(line[3]) for line in layout] == raw[name]
            print(len(layout), *("".join(map(str, line[3])) for line in layout), file=file)
        for ((a, pos), (b, other)) in edges:
            print(numeral[a], pos, numeral[b], other, file=file)
    return names, ctl, audit


def native_pass(raw, layouts, chart, edges, label, route, start, phases):
    names, source, physical = input_files(raw, layouts, chart, edges, label, route, start, phases)
    proof_path = WORK / f"{label}.proofs"
    began = time.perf_counter()
    started_utc = trial.utc()
    with source.open(encoding="ascii") as data, proof_path.open("w", encoding="ascii") as out:
        subprocess.run([trial.BULK / "phase_search", str(SOLVER_SECONDS)], stdin=data, stdout=out,
                       check=True, timeout=SOLVER_SECONDS + 10)
    solver_wall = time.perf_counter() - began
    replay_start = time.perf_counter()
    with physical.open(encoding="ascii") as data:
        result = subprocess.run([trial.BULK / "phase_replay", proof_path, str(REPLAY_SECONDS)], stdin=data,
                                capture_output=True, text=True, check=True, timeout=REPLAY_SECONDS + 10)
    replay_wall = time.perf_counter() - replay_start
    headline, *remaining = result.stdout.splitlines()
    status, *fields = headline.split()
    info = {
        "label": label, "route": route, "start_raw": start, "phases": list(phases), "group_names": names,
        "candidate_count": len(phases) ** len(names), "comparisons": len(edges), "status": status,
        "started_utc": started_utc, "finished_utc": trial.utc(),
        "solver_wall_seconds": solver_wall, "replay_wall_seconds": replay_wall,
        "proof_file": trial.pin(proof_path),
    }
    if status == "PASS":
        keys = ("pair_attempts", "full_attempts", "verified", "tested_unproved", "unexamined", "checked_blocks")
        info.update(zip(keys, map(int, fields)))
    else:
        assert status == "CAP"
        verified, blocks = map(int, fields)
        info.update(verified=verified, checked_blocks=blocks)
    print(json.dumps({k: info[k] for k in ("label", "status", "verified", "candidate_count",
                     "solver_wall_seconds", "replay_wall_seconds")}), flush=True)
    return names, info, remaining


def direct_oracle(raw, edges, names, route, start, phases):
    # Use a reverse scan and full dense elimination even where independently
    # constructed block proofs would have let us skip the phase tuple.
    cases = WORK / "control_dense_matrix.txt"
    used = {c for edge in edges for c in edge}
    states = {}
    lookup = dict(enumerate(range(FIELD)))
    for cell in used:
        for p in phases:
            r = copies.reverse_endpoint(cell, copies.Routing(route, p, start, False))
            states[cell, p] = copies.observed_endpoint(cell, r, raw, None, lookup)
    with cases.open("w", encoding="ascii") as file:
        for vector in itertools.product(phases, repeat=len(names)):
            by_name = dict(zip(names, vector))
            equations = {
                i: copies.independent_equation(states[a, by_name[a[0]]], states[b, by_name[b[0]]],
                                              FIELD, FIELD, "free")
                for i, (a, b) in enumerate(edges)
            }
            copies.write_reference(file, equations, FIELD, FIELD, "free")
    with cases.open(encoding="ascii") as file:
        results = subprocess.run([trial.BULK / "copy_matrix"], stdin=file, capture_output=True,
                                 text=True, check=True).stdout.splitlines()
    assert set(results) <= {"open", "tie"}
    return "".join("0" if verdict == "open" else "1" for verdict in results)


def control_packet(lengths, edges, route, start, case):
    rng = random.Random(f"W340/phases/positive/{case}")
    inverse = rng.sample(list(range(FIELD)), FIELD)
    slopes = tuple(rng.sample(range(1, FIELD), 2))
    offsets = {n: (rng.randrange(FIELD), rng.randrange(FIELD)) for n in trial.NAMES}
    phases = {name: rng.choice(SAMPLE_PHASES) for name in trial.NAMES}
    text = dict(copies.copy_sources(lengths, edges, copies.Routing(route, 0, start, False), rng))
    raw = {}
    for i, name in enumerate(trial.NAMES):
        config = copies.Routing(route, phases[name], start, False)
        first_j = int(config.bits()[config.phase])
        header = [i] if start == 1 else [i, 66]
        if start == 1:
            text[name][0] = (inverse[66] - offsets[name][first_j]) % FIELD
        raw.update(copies.encode_source({name: text[name]}, inverse, config, slopes, offsets, FIELD, {name: header}))
    solution = inverse + list(slopes) + [entry for n in trial.NAMES for entry in offsets[n]]
    for a, b in edges:
        assert text[a[0]][a[1] - start + 1] == text[b[0]][b[1] - start + 1]
        pair = [copies.observed_endpoint(cell,
                copies.reverse_endpoint(cell, copies.Routing(route, phases[cell[0]], start, False)),
                raw, None, dict(enumerate(range(FIELD)))) for cell in (a, b)]
        eq = copies.independent_equation(*pair, FIELD, FIELD, "free")
        assert not copies.equation_value(eq, solution, FIELD)
    return raw, phases


def controls(windows):
    began = time.perf_counter()
    lengths = json.loads((trial.RESULTS / "trial.json").read_text(encoding="utf-8"))["raw_lengths"]
    records = []
    for case in range(16):
        group = SCOPES[case % 2]
        route = ("printed", "reversed")[case // 2 % 2]
        start = 1 + case // 4 % 2
        edges = windows[group]
        raw, true = control_packet(lengths, edges, route, start, case)
        comp = copies.ALTERED_BODIES[case % 2]
        labels = [x for x in range(FIELD) if x != 66]
        rng = random.Random(f"W340/phases/negative/{case}")
        renaming = dict(zip(labels, rng.sample(labels, len(labels))))
        fake = raw.copy()
        fake[comp] = raw[comp][:1] + [renaming.get(x, x) for x in raw[comp][1:]]
        assert raw[comp] != fake[comp]
        for arm, packet in (("positive", raw), ("negative", fake)):
            layout = trial.synthetic_rows(packet)
            label = f"{arm}_{case:02}"
            names, result, bitmap = native_pass(packet, layout, range(FIELD), edges,
                                                 label, route, start, SAMPLE_PHASES)
            reference = direct_oracle(packet, edges, names, route, start, SAMPLE_PHASES)
            assert result["status"] == "PASS" and result["unexamined"] == 0
            assert bitmap == [reference], (arm, case)
            true_tuple = 0
            for name in names:
                true_tuple = len(SAMPLE_PHASES) * true_tuple + SAMPLE_PHASES.index(true[name])
            if arm == "positive":
                assert bitmap[0][true_tuple] == "0"
            records.append({**result, "group": group, "case": case, "arm": arm, "true_tuple": true_tuple,
                            "true_tuple_excluded": bitmap[0][true_tuple] == "1"})
    report = {"controls": records, "wall_seconds": time.perf_counter() - began,
              "dense_compared_tuples": sum(row["candidate_count"] for row in records)}
    trial.save(trial.RESULTS / "phase_controls.json", report)


def eye(windows):
    began = time.perf_counter()
    controls_path = trial.RESULTS / "phase_controls.json"
    assert controls_path.is_file()
    raw, layouts, chart = trial.read_eye()
    records = []
    for route in ("printed", "reversed"):
        for start in (1, 2):
            for group_index, group in enumerate(SCOPES):
                label = f"eye_{route}_{start}_{group_index}"
                _, result, _ = native_pass(raw, layouts, chart, windows[group], label, route, start, range(30))
                records.append({**result, "group": group})
    report = {
        "wall_seconds": time.perf_counter() - began, "groups": records,
        "solver_wall_cap_per_group": SOLVER_SECONDS, "replay_wall_cap_per_group": REPLAY_SECONDS,
        "controls": trial.pin(controls_path),
        "code": [trial.pin(trial.ROOT / "scripts/work/W340" / name) for name in (
            "phases.py", "phase_search.cpp", "phase_replay.cpp", "copies.py", "copy_matrix.cpp"
        )],
    }
    trial.save(trial.RESULTS / "independent_phases.json", report)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("controls", "eye"))
    args = parser.parse_args()
    WORK.mkdir(exist_ok=True)
    windows, _ = copies.atlas_windows()
    (controls if args.mode == "controls" else eye)(windows)
