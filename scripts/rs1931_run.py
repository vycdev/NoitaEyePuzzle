"""Replay and benchmark shuffled branching on the opened W4 practice decks."""

from datetime import datetime, timezone
import json
import os
from pathlib import Path
from random import Random
import shutil
from statistics import median
import subprocess
import sys

from cd1917_intake import ROOT, audit, awake, matched, pin, read, support, write
from cd1917_run import wire
from dw1923_run import brute, projected_key, toy, verified
from fl1887_intake import shuffle_with_fixed_messages
from ls1925_run import audit_nogoods, expanded, extra_toy, grade_trial, setup
from mp1928_run import wire as pool_wire

OUT = ROOT / "results/restarts_1931_20261127"
WORK = OUT / "generated"
DW = ROOT / "results/deckwithheld_1923_20261127"
LS = ROOT / "results/learnfree_1925_20261127"
MP = ROOT / "results/menupos_1928_20261127"
BINARY = WORK / "rs1931-v1"
SOURCE = WORK / "rs1931-v1.cpp"
PATCH = ROOT / "scripts/rs1931_search.patch"
BUILD_FLAGS = ("clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror")
LIMIT = 10_800
RESERVE = 180
SEEDS = list(range(1931001, 1931033))
PORTFOLIO = (1931101, 1931102)
RUNGS = (4, 7, 10, 13, 20)
DECKS = ("FA-360", "FB-360")
os.environ.update(TMPDIR=str(WORK / "tmp"), PYTHONPYCACHEPREFIX=str(WORK / "tmp/pycache"))


def checkpoint(name, **data):
    path = OUT / f"{name}.json"
    assert not path.exists(), path
    elapsed = awake() - read(OUT / "START.json")["awake_origin"]
    write(path, dict(utc=datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
                     awake_seconds=round(elapsed, 3), **data))
    print(f"{name} at {elapsed:.2f} awake s", flush=True)


def begin(stage, allowance):
    start = read(OUT / "START.json")["awake_origin"]
    now = awake()
    deadline = min((start if stage == 0 else now) + allowance, start + LIMIT - RESERVE)
    if now >= deadline:
        raise TimeoutError(f"stage {stage}: awake time exhausted")
    checkpoint(f"STAGE{stage}_START", deadline=deadline, remaining_awake_seconds=deadline - now)
    return deadline


def launch(label, puzzle, cap, deadline, *, binary=BINARY, seed=0, base=0, keep=False, mode="first"):
    folder = WORK / label
    folder.mkdir(parents=True)
    keys, stats, clauses = (folder / f for f in ("keys.jsonl", "stats.json", "nogoods.jsonl"))
    argv = [str(binary), mode, str(puzzle), str(keys), str(stats), str(cap), "0",
            str(deadline), str(folder / "unused-pilot.json")]
    if binary.name != "dw1923_search":
        argv.extend((str(clauses), "-1"))
    if binary.name.startswith("rs1931"):
        argv.extend((str(seed), str(base), str(int(keep))))
    if awake() >= deadline:
        raise TimeoutError(label)
    with (folder / "native.log").open("x") as log:
        child = subprocess.Popen(argv, cwd=ROOT, stdout=log, stderr=log)
    return child, folder, puzzle, cap


def collect(folder, puzzle, cap):
    keys, stats, clauses = (folder / f for f in ("keys.jsonl", "stats.json", "nogoods.jsonl"))
    native = read(stats)
    seal = dict(native=native, wire=pin(puzzle), witnesses=pin(keys), cpu_cap_seconds=cap)
    if clauses.exists():
        seal["nogoods"] = pin(clauses)
    write(folder / "seal.json", seal)
    found = [json.loads(line) for line in keys.read_text().splitlines()]
    assert native["keys"] == len(found), folder
    return seal, found, clauses


def run_many(specs, deadline):
    assert 1 <= len(specs) <= 2
    children = []
    try:
        for label, puzzle, cap, options in specs:
            children.append(launch(label, puzzle, cap, deadline, **options))
        for child, folder, _, _ in children:
            if child.wait(timeout=max(1, deadline - awake() + 3)):
                raise RuntimeError(f"{folder}: solver exited {child.returncode}; see native.log")
        return [collect(folder, puzzle, cap) for _, folder, puzzle, cap in children]
    finally:
        for child, *_ in children:
            if child.poll() is None:
                child.kill()
                child.wait()


def run(label, puzzle, cap, deadline, **options):
    return run_many([(label, puzzle, cap, options)], deadline)[0]


def stage_zero():
    deadline = begin(0, 20 * 60)
    if shutil.disk_usage(ROOT).free < 6 * 1024 ** 3:
        raise RuntimeError("free disk below 6 GiB")
    df, lf, mf = (read(folder / file) for folder, file in
                  ((DW, "dw1923_FREEZE.json"), (LS, "ls1925_FREEZE.json"), (MP, "mp1928_FREEZE.json")))
    pins = {f"freeze_{tag}": pin(folder / file) for tag, folder, file in (
        ("dw", DW, "dw1923_FREEZE.json"), ("ls", LS, "ls1925_FREEZE.json"), ("mp", MP, "mp1928_FREEZE.json"))}
    for tag, manifest in (("dw", df), ("ls", lf), ("mp", mf)):
        for field in ("source", "binary", "patch"):
            pins[f"{tag}_{field}"] = pin(verified(manifest[field]))
    intake = read(LS / "ls1925_INTAKE_PINS.json")
    old_inputs = [spec for fields in intake["inputs"].values() for spec in fields.values()]
    wires = [case["wire"] for case in lf["frozen_cases"].values()]
    ds = [case["wire"] for case in df["cases"].values() if "wire" in case]
    dw_material = [spec for fields in df["local_input_materials"].values() for spec in fields.values()]
    inputs = old_inputs + wires + ds + dw_material + list(mf["packet_pins"].values()) + list(mf["pool_pins"].values())
    for spec in inputs:
        pins[spec["path"]] = pin(verified(spec))

    runs = {}
    for prefix, binary in (("base", verified(df["binary"])), ("pilot", verified(lf["binary"]))):
        for k in (2, 4):
            historical = read(LS / f"ls1925_{prefix}_FA-360_k{k}.json")
            expected = historical["grade"]
            puzzle = verified(historical["seal"]["wire"])
            result = grade_trial(setup("FA-360", k), run(f"stage0_{prefix}_k{k}", puzzle, 10, deadline, binary=binary))
            grade = result["grade"]
            assert grade["status"] == expected["status"], (grade, expected)
            if k == 2:
                assert (grade["correct_letters"], grade["arc_trials"]) == (
                    expected["correct_letters"], expected["arc_trials"]), (grade, expected)
                assert result["seal"]["witnesses"]["sha256"] == historical["seal"]["witnesses"]["sha256"]
                verified(historical["seal"]["witnesses"])
                pins[historical["seal"]["witnesses"]["path"]] = historical["seal"]["witnesses"]
            else:
                # Rates are an approximate throughput check across different load windows.
                rate = grade["arc_trials"] / grade["cpu_seconds"]
                old_rate = expected["arc_trials"] / expected["cpu_seconds"]
                result["rate_check"] = dict(short_arcs_per_cpu_s=rate, historical_arcs_per_cpu_s=old_rate,
                                            historical_fraction=rate / old_rate, allowed_fraction=[0.5, 2])
                assert 0.5 <= rate / old_rate <= 2, result["rate_check"]
            runs[f"{prefix}_k{k}"] = result
    rate = runs["pilot_k4"]["rate_check"]["short_arcs_per_cpu_s"]
    base = max(10_000, round(4 * rate / 10_000) * 10_000)
    checkpoint("STAGE0", status="PASS", pins=pins, runs=runs,
               base_arc_cutoff=base, rule="Four CPU seconds at the local learning k=4 short-cap rate, rounded to nearest 10,000 arcs.")


def build(deadline):
    parent = verified(read(LS / "ls1925_FREEZE.json")["source"])
    trial_source = WORK / "tmp" / SOURCE.name
    trial_source.unlink(missing_ok=True)
    with PATCH.open() as patch:
        subprocess.run(["patch", "-s", "-o", str(trial_source), str(parent)], stdin=patch,
                       check=True, timeout=max(1, deadline - awake()))
    trial_source.replace(SOURCE)
    subprocess.run([*BUILD_FLAGS, str(SOURCE), "-o", str(BINARY)], check=True,
                   timeout=max(1, deadline - awake()))


def check_episodes(native):
    budgets, arcs = (native[key] for key in ("episode_arc_budgets", "episode_arcs"))
    assert len(arcs) == len(budgets) and all(spent <= cap + 3 for spent, cap in zip(arcs, budgets))
    count = native["restarts"]
    assert len(arcs) in (count, count + 1)
    assert all(arcs[i] >= budgets[i] for i in range(count))
    assert sum(arcs) == native["nodes"] or not budgets
    for i, cap in enumerate(budgets, 1):
        power = 1
        while (1 << power) - 1 < i:
            power += 1
        index = i
        while index != (1 << power) - 1:
            index -= (1 << (power - 1)) - 1
            power = index.bit_length()
        assert cap == native["arc_base"] * (1 << (power - 1))


def check_toy(packet, reset, policy, expected, output, mode):
    seal, keys, clauses = output
    native = seal["native"]
    want = ("ENUMERATED" if mode == "all" else "KEY") if expected else "KEYLESS"
    assert native["status"] == want, (seal, want)
    found = set()
    for key in keys:
        replay = audit(packet, key)
        fixed = {p for p, glyph in enumerate(reset) if glyph >= 0}
        bound = {p for p, glyph in enumerate(key["q_partial"]) if glyph >= 0}
        assert bound == set(replay["replay_starting_slots"]) | fixed
        assert all(key["q"][p] == reset[p] for p in fixed)
        found.add(projected_key(key["q_partial"], key["T"], key["plaintext"]))
    assert found <= expected and len(keys) == len(found)
    assert mode != "all" or found == expected
    if native["arc_base"]:
        check_episodes(native)
    return audit_nogoods(clauses, native, toy_keys=expected)["clauses_checked"]


def stage_one():
    deadline = read(OUT / "STAGE1_START.json")["deadline"]
    build(deadline)
    data = read(LS / "ls1925_pilot_FA-360_k2.json")
    puzzle = verified(data["seal"]["wire"])
    replay = grade_trial(setup("FA-360", 2), run("stage1_seed_zero", puzzle, 30, deadline))
    assert replay["grade"]["status"] == "READ"
    assert replay["seal"]["witnesses"]["sha256"] == data["seal"]["witnesses"]["sha256"]
    assert replay["seal"]["nogoods"]["sha256"] == data["seal"]["nogoods"]["sha256"]
    expected = data["seal"]["native"]
    deterministic_counts = [name for name in expected if name not in (
        "solver_cpu_seconds", "awake_seconds", "build_cpu_seconds", "cpu_samples_10ms")]
    assert all(replay["seal"]["native"][name] == expected[name] for name in deterministic_counts)

    rng = Random(192501)
    cases = []
    for i in range(64):
        packet, reset, policy = toy(rng, i) if i < 48 else extra_toy(rng, i)
        expected, tables = brute(packet, reset, policy)
        path = WORK / f"toy_{i:02d}.txt"
        wire(path, packet, reset, policy)
        checks = [(seed, 0, False, "first") for seed in SEEDS]
        checks.extend((seed, 0, False, "all") for seed in (0, SEEDS[0], SEEDS[-1]))
        checks.extend((SEEDS[j], 5, keep, "first") for j, keep in enumerate((False, True)))
        restarts = carried = discarded = clauses = 0
        for j in range(0, len(checks), 2):
            batch = checks[j:j + 2]
            specs = [(f"toy_{i:02d}_{j + offset:02d}", path, 10,
                      dict(seed=seed, base=base, keep=keep, mode=mode))
                     for offset, (seed, base, keep, mode) in enumerate(batch)]
            for output, (_, _, _, mode) in zip(run_many(specs, deadline), batch, strict=True):
                native = output[0]["native"]
                clauses += check_toy(packet, reset, policy, expected, output, mode)
                restarts += native["restarts"]
                carried += native["clauses_carried"]
                discarded += native["discarded_clauses"]
        cases.append(dict(case=i, wire=pin(path), candidate_tables=tables,
                          complete_keys=len(set(expanded(expected, packet["n"]))),
                          runs=len(checks), restarts=restarts, clauses_checked=clauses,
                          clauses_carried=carried, discarded_clauses=discarded))
    totals = {name: sum(case[name] for case in cases) for name in (
        "candidate_tables", "complete_keys", "runs", "restarts", "clauses_checked",
        "clauses_carried", "discarded_clauses")}
    totals.update(toys=len(cases), keyless=sum(case["complete_keys"] == 0 for case in cases),
                  ambiguous=sum(case["complete_keys"] > 1 for case in cases))
    assert all(totals[key] for key in ("keyless", "ambiguous", "restarts", "clauses_carried", "discarded_clauses"))
    checkpoint("STAGE1", status="PASS", replay=replay, matched_counters=deterministic_counts,
               toy_draw=192501, totals=totals, cases=cases)


def freeze():
    deadline = read(OUT / "STAGE1_START.json")["deadline"]
    assert awake() < deadline and read(OUT / "STAGE1.json")["status"] == "PASS"
    lf = read(LS / "ls1925_FREEZE.json")
    mf = read(MP / "mp1928_FREEZE.json")
    cases = {}
    inputs = WORK / "inputs"
    inputs.mkdir(exist_ok=True)
    for d, deck in enumerate(DECKS):
        packet, _, _, _ = setup(deck, 0)
        effective = [[-1 if letter is None else letter for letter in line] for line in packet["crib"]]
        seed = 1931201 + d
        shuffled, evidence = shuffle_with_fixed_messages(packet["ciphertext"], effective, set(), seed)
        control = packet | {"ciphertext": shuffled}
        changed = matched(packet, control)
        control_path = inputs / f"{deck}-shuffle.json"
        write(control_path, control)
        ladder = {}
        rungs = (2, *RUNGS) if deck == "FA-360" else RUNGS
        for k in rungs:
            _, _, reset, policy = setup(deck, k)
            supplied = [x for x, (mode, _) in enumerate(policy) if mode != -1 and x != 0]
            historical = lf["frozen_cases"].get(f"main_{deck}_k{k}")
            label = f"{deck}_k{k}"
            plant_wire = inputs / f"{label}.txt"
            control_wire = inputs / f"{label}-shuffle.txt"
            wire(plant_wire, packet, reset, policy)
            wire(control_wire, control, reset, policy)
            if historical:
                assert historical["supplied_rows"] == supplied
                verified(historical["wire"], plant_wire)
            ladder[str(k)] = dict(wire=pin(plant_wire), shuffle=pin(control_wire),
                                  rows_supplied=supplied, mutable_rows_free=packet["a"] - 1 - len(supplied))
        cases[deck] = dict(ladder=ladder, shuffle_packet=pin(control_path), shuffle_seed=seed,
                           shuffle_changed=changed, shuffle_evidence=evidence,
                           effective_letters=sum(x >= 0 for line in effective for x in line))
    menus = {}
    for deck in ("FA-480", "S4"):
        packet = read(verified(mf["packet_pins"][deck]))
        pools = read(verified(mf["pool_pins"][deck]))
        target = inputs / f"{deck}-pooled.txt"
        pool_wire(target, packet, pools)
        old_label = "PILOT_FA" if deck == "FA-480" else "PILOT_S"
        historical = read(MP / f"mp1928_{old_label}.json")["trial"]["rounds"][0]["seal"]["wire"]
        verified(historical, target)
        menus[deck] = dict(wire=pin(target), archived=historical, packet=mf["packet_pins"][deck],
                           pools=mf["pool_pins"][deck])
    parent = lf["source"]["path"]
    commands = [f"patch -s -o {SOURCE.relative_to(ROOT)} {parent} < {PATCH.relative_to(ROOT)}",
                " ".join([*BUILD_FLAGS, str(SOURCE.relative_to(ROOT)), "-o", str(BINARY.relative_to(ROOT))])]
    checkpoint("FREEZE", version="rs1931-v1", source=pin(SOURCE), binary=pin(BINARY),
               patch=pin(PATCH), controller=pin(Path(__file__).resolve()), build=commands,
               compiler=subprocess.check_output(["clang++", "--version"], text=True).splitlines()[0],
               intake=pin(OUT / "STAGE0.json"), checks=pin(OUT / "STAGE1.json"),
               base_arc_cutoff=read(OUT / "STAGE0.json")["base_arc_cutoff"],
               restart_rule="Luby 1,1,2,1,1,2,4,... times base. Count W4 arcs in atomic moves "
                            "of up to four arcs. Reseed ordering from the ongoing mt19937_64 stream "
                            "at each epoch; rollback to the traced root. Seed 0 uses the old order.",
               learning="Keep or clear the inherited 65,536-clause table at each restart. "
                        "Audit every retained clause against eligible planted keys and every found key.",
               pilot=dict(seeds=SEEDS, plain_caps={"2": 30, "4": 15}, restart_seed=1931033,
                          restart_cap=240, restart_keep=True,
                          gate="At least two k=4 fixed-seed reads, one k=4 restart read, or k=2 "
                               "max/min >=10 with a cap and median < one-quarter local seed-0 CPU."),
               grade="Seal the first legal key from each arm before grading. Read means >=98% "
                     "of planted letters and exact replay of all nine messages under a legal W4 key.",
               main=dict(rungs=RUNGS, workers=2, cpu_per_rung=1200, seed_list=PORTFOLIO,
                         keep_clauses=[True, False], stop="First capped rung without a qualified reading",
                         shuffle="Per-deck matched control at highest reading rung using same 1200-second budget",
                         menu_cpu=300, menu_rule="Identical frozen 1928 initial pools, two 150-second arms"),
               cases=cases, menu_cases=menus)


def load_freeze():
    freeze_data = read(OUT / "FREEZE.json")
    for key in ("source", "binary", "patch", "controller", "intake", "checks"):
        verified(freeze_data[key])
    assert read(OUT / "FREEZE_PUSHED.json")["freeze"] == pin(OUT / "FREEZE.json")
    return freeze_data


def result_row(output, configuration, *, seed, control=False):
    seal, found, clauses = output
    result = grade_trial(configuration, output, control=control)
    native = seal["native"]
    check_episodes(native)
    row = dict(seed=seed, grade=result["grade"], free_rows=result["free_rows"],
               native_status=native["status"], search_cpu_seconds=native["search_cpu_seconds"],
               solver_cpu_seconds=native["solver_cpu_seconds"], awake_seconds=native["awake_seconds"],
               cap_cause=native["cap_cause"], restarts=native["restarts"],
               max_static_routes_matched=native["max_static_routes_matched"],
               static_routes=native["static_routes"], arc_trials=native["nodes"],
               episode_arcs=native["episode_arcs"], episode_budgets=native["episode_arc_budgets"],
               clauses_carried=native["clauses_carried"], discarded_clauses=native["discarded_clauses"],
               nogood_audit=result["nogood_audit"],
               evidence={k: seal[k] for k in ("witnesses", "wire", "nogoods")})
    if found:
        key, = found
        _, planted, _, _ = configuration
        witness = audit_nogoods(clauses, native, key)
        row["witness_clause_audit"] = witness["violated_by_reference"]
        if not control:
            row["planted_key_exact"] = all(key[k] == planted[k] for k in ("q", "T"))
            row["planted_deck_matches"] = sum(a == b for a, b in zip(key["q"], planted["q"], strict=True))
            row["planted_row_matches"] = sum(a == b for a, b in zip(key["T"], planted["T"], strict=True))
            row["free_exact_moves"] = [x for x in row["free_rows"] if key["T"][x] == planted["T"][x]]
    return row


def runtime_stats(rows):
    observed = sorted(row["search_cpu_seconds"] for row in rows)
    capped = sum(row["native_status"] == "CAPPED" for row in rows)
    reads = sum(row["grade"]["status"] == "READ" for row in rows)
    return dict(min=observed[0], median=median(observed), max=observed[-1],
                spread=observed[-1] / observed[0], capped=capped, reads=reads,
                solver_cpu_seconds=sum(row["solver_cpu_seconds"] for row in rows))


def stage_two():
    freeze_data = load_freeze()
    deadline = begin(2, 45 * 60)
    pilot = freeze_data["pilot"]
    data = {}
    for k in (2, 4):
        puzzle = verified(freeze_data["cases"]["FA-360"]["ladder"][str(k)]["wire"])
        config = setup("FA-360", k)
        rows = []
        seeds = pilot["seeds"]
        for i in range(0, len(seeds), 2):
            batch = seeds[i:i + 2]
            specs = [(f"pilot_k{k}_{seed}", puzzle, pilot["plain_caps"][str(k)], dict(seed=seed))
                     for seed in batch]
            rows.extend(result_row(result, config, seed=seed)
                        for seed, result in zip(batch, run_many(specs, deadline), strict=True))
        summary = runtime_stats(rows)
        checkpoint(f"PILOT_K{k}", summary=summary, runs=rows)
        data[k] = summary
    seed = pilot["restart_seed"]
    result = run("pilot_k4_luby", puzzle, pilot["restart_cap"], deadline, seed=seed,
                 base=freeze_data["base_arc_cutoff"], keep=pilot["restart_keep"])
    restart = result_row(result, config, seed=seed)
    deterministic = read(OUT / "STAGE1.json")["replay"]["seal"]["native"]["search_cpu_seconds"]
    tail = (data[2]["spread"] >= 10 and data[2]["capped"] > 0 and data[2]["median"] < deterministic / 4)
    opens = data[4]["reads"] >= 2 or restart["grade"]["status"] == "READ" or tail
    checkpoint("STAGE2", status="GATE_OPEN" if opens else "GATE_CLOSED",
               k2=data[2], k4=data[4], restart=restart, deterministic_search_cpu_seconds=deterministic,
               heavy_tail_gate=tail, solver_cpu_seconds=data[2]["solver_cpu_seconds"] +
               data[4]["solver_cpu_seconds"] + restart["solver_cpu_seconds"])


def portfolio(label, puzzle, configuration, cpu, frozen, deadline, *, control=False):
    main = frozen["main"]
    seeds = main["seed_list"]
    outputs = run_many([
        (f"{label}_{seed}", puzzle, cpu / 2,
         dict(seed=seed, base=frozen["base_arc_cutoff"], keep=keep))
        for seed, keep in zip(seeds, main["keep_clauses"], strict=True)
    ], deadline)
    return [result_row(output, configuration, seed=seed, control=control)
            for output, seed in zip(outputs, seeds, strict=True)]


def menu_trials(frozen, deadline):
    records = {}
    cpu = frozen["main"]["menu_cpu"]
    for deck, details in frozen["menu_cases"].items():
        if deadline - awake() < cpu / 2 + 45:
            break
        puzzle = verified(details["wire"])
        packet = read(verified(details["packet"]))
        pools = read(verified(details["pools"]))
        seeds = frozen["main"]["seed_list"]
        outputs = run_many([
            (f"menu_{deck}_{seed}", puzzle, cpu / 2,
             dict(seed=seed, base=frozen["base_arc_cutoff"], keep=keep))
            for seed, keep in zip(seeds, frozen["main"]["keep_clauses"], strict=True)
        ], deadline)
        rows = []
        for seed, (seal, keys, clauses) in zip(seeds, outputs, strict=True):
            native = seal["native"]
            check_episodes(native)
            result = dict(seed=seed, seal=seal, retained=audit_nogoods(clauses, native))
            if keys:
                key, = keys
                result["replay"] = audit(packet, key)
                assert all(support(move) in pool for move, pool in zip(key["T"], pools, strict=True))
                result["witness_clause_audit"] = audit_nogoods(clauses, native, key)["violated_by_reference"]
                if deck == "FA-480":
                    _, truth, _, _ = setup(deck, 0)
                    result["planted_correct"] = sum(
                        x == y for line, expected in zip(key["plaintext"], truth["plaintext"], strict=True)
                        for x, y in zip(line, expected, strict=True))
            rows.append(result)
        records[deck] = rows
    return records


def stage_three():
    frozen = load_freeze()
    pilot = read(OUT / "STAGE2.json")
    if pilot["status"] == "GATE_CLOSED":
        checkpoint("STAGE3", status="GATED", plant_cpu_seconds=0, shuffle_cpu_seconds=0,
                   menu_cpu_seconds=0, reason="The frozen pilot gate stayed closed.")
        return
    deadline = begin(3, LIMIT)
    main = frozen["main"]
    results = {}
    for deck in DECKS:
        rows, best = {}, None
        ladder = frozen["cases"][deck]["ladder"]
        for k in main["rungs"]:
            if awake() >= deadline:
                break
            case = ladder[str(k)]
            configuration = setup(deck, k)
            arms = portfolio(f"main_{deck}_k{k}", verified(case["wire"]), configuration,
                             main["cpu_per_rung"], frozen, deadline)
            rows[k] = arms
            assert all(arm["native_status"] != "KEYLESS" for arm in arms), deck
            checkpoint(f"MAIN_{deck}_k{k}", arms=arms, k=k, rows_free=case["mutable_rows_free"])
            if any(arm["grade"]["status"] == "READ" for arm in arms):
                best = k
            elif any(arm["native_status"] == "CAPPED" for arm in arms):
                break
        controls = []
        if best is not None and awake() < deadline:
            case = ladder[str(best)]
            _, _, reset, policy = setup(deck, best)
            control = read(verified(frozen["cases"][deck]["shuffle_packet"]))
            controls = portfolio(f"shuffle_{deck}_k{best}", verified(case["shuffle"]),
                                 (control, None, reset, policy), main["cpu_per_rung"],
                                 frozen, deadline, control=True)
            checkpoint(f"SHUFFLE_{deck}_k{best}", arms=controls, k=best,
                       rows_free=case["mutable_rows_free"])
        results[deck] = dict(rungs=rows, highest_k=best, shuffle=controls,
                             highest_free_rows=None if best is None else ladder[str(best)]["mutable_rows_free"])
    menus = menu_trials(frozen, deadline)
    plant_cpu = sum(arm["solver_cpu_seconds"] for deck in results.values()
                    for rung in deck["rungs"].values() for arm in rung)
    shuffle_cpu = sum(arm["solver_cpu_seconds"] for deck in results.values() for arm in deck["shuffle"])
    menu_cpu = sum(arm["seal"]["native"]["solver_cpu_seconds"] for arms in menus.values() for arm in arms)
    checkpoint("STAGE3", status="PASS" if awake() < deadline else "AWAKE_LIMIT", decks=results,
               menus=menus, plant_cpu_seconds=plant_cpu, shuffle_cpu_seconds=shuffle_cpu,
               menu_cpu_seconds=menu_cpu)


if __name__ == "__main__":
    {"stage0": stage_zero, "stage1": stage_one, "freeze": freeze,
     "stage2": stage_two, "stage3": stage_three}[sys.argv[1]]()
