"""Freeze and run the synthetic gate and single-window-only Eye release."""
import csv
from hashlib import sha256
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys
from time import process_time, sleep

import pysat
import pysolvers

from wl2011_cases import make_packet, practice as draw_practice, validate_sheet
from wl2011_engine import BOUNDS, PREFIX_BUDGETS, RUNGS, branch, membership, probes, second_check
from wl2011_replay import visible_cells
from wl2011_runtime import (
    CASES, EYE_CAP, EYE_LAYOUT, EYE_PIN, EYE_WEAK_CAP, FRAME, FRESH, GEOMETRY, OUT, PREMISES,
    PRACTICE_CAP, PROBE_CAP, ROOT, WORK, check_clock, check_disk, pin, read, receipt, seed, write,
)

FREEZE = OUT / "FREEZE.json"
GENERATED_EYE = OUT / "EYE_WINDOWS.json"
INPUTS = (FRAME, FRESH, GEOMETRY, EYE_PIN)
INHERITED = ("cz1759_model", "cz1760_packets", "eg1279_generator", "el1774_model",
             "fm1577_common", "jp1746_model", "mf1956_model", "mk1961_practice",
             "nj1775_model", "nj1775_run", "nj2009_clauses", "ra1941_model",
             "ra1941_practice", "wd2007_model", "wj1969_windows")
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
SAT_ENGINES = ("CaDiCaL 1.9.5", "Glucose 4.2")
JOBS = WORK / "jobs"


def git(*args):
    return subprocess.check_output(["git", "-c", "pack.threads=1", *args], cwd=ROOT,
                                   timeout=50).strip()


def config_paths():
    own = sorted((ROOT / "scripts").glob("wl2011_*.py"))
    return (*own, *(ROOT / "scripts" / f"{name}.py" for name in INHERITED),
            *(ROOT / item for item in INPUTS), EYE_LAYOUT, OUT / "START.json",
            OUT / "STAGE0.json", OUT / "TOYS.json")


def binary_pins():
    paths = (Path(sys.executable).resolve(), Path(pysolvers.__file__))
    return {p.name: pin(p) for p in paths}


def freeze():
    check_clock()
    free = check_disk()
    assert not FREEZE.exists()
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    assert read(OUT / "TOYS.json")["status"] == "PASS"
    archived = read(ROOT / GEOMETRY)["input"]
    commitment = read(ROOT / EYE_PIN)["input"]
    assert archived["path"] == commitment["path"]
    path = commitment["path"]
    assert git("rev-parse", f"HEAD:{path}").decode() == commitment["frozen_blob"]
    inputs = {str(p.relative_to(ROOT)): pin(p) for p in config_paths()}
    receipt("FREEZE", status="FROZEN_BEFORE_PRACTICE_DRAW", free_bytes=free,
            source_pins=inputs, native_binary_sha256=binary_pins(), pysat=pysat.__version__,
            eye_window_geometry=pin(EYE_LAYOUT), eye_glyph_commitment=archived | commitment,
            access="One read after practice. Verify archived hash, strip CSV index zero, "
                   "then mask except all window and opening/fork cells. "
                   "No reader names, named letters, full-message decoding or recovery gate.",
            data_preview="Intake shell printed first five E1 raw CSV rows, including framing. "
                         "None were window cells. No target decision preceded release.",
            model=dict(n=83, gauge="Unit +1 pull; translate the unique space reader to zero.",
                move="M[dest] is source in the advanced deck. One shared permutation.",
                word="Advance R(p)=p+1. Append R or R o M, on the right of the pull composition, "
                     "after reading. At pair fork f use an identical deck D_f, then chart "
                     "D_f o W_right o inverse(W_left) o inverse(D_f).",
                exact="Full chart arrows at each window start, equal space flags across each "
                      "literal copy, common prefix/forks and role of site zero only on visible "
                      "cells. Reject observed adjacent equal glyphs where both cells are visible. "
                      "Observed and transitively derived arrows lift to every aligned clock under identical updates. "
                      "Lazy guarded move arcs retain exact SAT after independent replay.",
                words="Body clocks start at zero. No initial or adjacent spaces. Between "
                      "separators there are 1–K letters; the right edge may truncate a word.",
                outside_windows="Schedule flags only beyond the published windows and opening tree. "
                                "Observable glyphs in disjoint adjacent windows still forbid doubles. "
                                "The other reader sites are neither assigned nor constrained."),
            protocol=dict(bounds=BOUNDS, premises=PREMISES, rungs=RUNGS,
                          prefix_cpu_fractions=PREFIX_BUDGETS, backend=SAT_ENGINES,
                          practice_case_variant_cpu=PRACTICE_CAP, eye_cpu=EYE_CAP,
                          eye_failed_gate_cpu=EYE_WEAK_CAP, probe_cpu=PROBE_CAP,
                          confirmation_cpu_max=600, workers=2, seed_rule="SHA256/WINDOWLEGAL2011/v1",
                          ladder_order="Sum of two legs from the common opening fork, then stable window ID.",
                          arms=CASES, books=read(OUT / "STAGE0.json")["editions"],
                          seeds={label: {part: seed(name) for part, name in {
                              "source": f"source/fresh/{label.rsplit('-', 1)[-1]}",
                              "fork": f"source/fork-colors/fresh/{label.rsplit('-', 1)[-1]}",
                              "bank": f"{label}/bank", "moves": f"{label}/moves",
                              "conditional_move": f"{label}/conditional-space", "shuffle": label
                          }.items()} for label in CASES},
                          practice="Fresh four prose draws constrained to 1–12-letter words and exact "
                                   "copies. Controls share donors' text, positions and opening tree. "
                                   "Both sides of each control window have the same equality pattern. "
                                   "Shuffles preserve every visible glyph, per-body counts and no doubles. "
                                   "Exact projected-input equality transfers the paired dispositions.",
                          practice_search="Allow for pinned verification on plants. Spend up to half the search cap on E, the remainder on F. "
                                          "A checked E witness is valid under F. An F proof also excludes E. "
                                          "Keep both rung receipts if that implication is used. A separate pinned "
                                          "CNF check and nested exact replay verify true model membership.",
                          gate="For each variant and premise, 4/4 full-window SAT with independent replay "
                               "and at least 6/8 controls proved UNSAT. A variant that fails either "
                               "premise uses the 600 CPU s cap on both Eye checks, for UNSAT only.",
                          eye="One frozen run each for A/E, A/F, B/E, B/F, after all practice dispositions. "
                              "Check every UNSAT via a proof path or second solver, then deletion. "
                              "Probe SAT only under a passed variant. Only certified exclusions shrink sets."))


def checked_freeze():
    frozen = read(FREEZE)
    for name, item in frozen["source_pins"].items():
        assert pin(ROOT / name) == item, name
    assert binary_pins() == frozen["native_binary_sha256"]
    relative = str(FREEZE.relative_to(ROOT))
    out = git("rev-parse", "origin/main").decode()
    assert git("show", f"{out}:{relative}") == FREEZE.read_bytes().strip()
    return frozen, out


def paths(label):
    folder = WORK / label
    return folder / "packet.json", folder / "witness.json", folder / "result.json"


def practice_job(label, variant):
    packet_path, answer_path, _ = paths(label)
    packet = read(packet_path)
    bounds = BOUNDS[variant]
    started = process_time()
    table, witnesses = {}, {}
    search_cap = PRACTICE_CAP - (16.0 if answer_path.exists() else 0.0)
    for premise, limit in PREMISES.items():
        if premise == "F" and "E" in witnesses:
            from wl2011_replay import verify
            assert verify(packet, packet["windows"], witnesses["E"], *bounds, limit)
            table[premise] = dict(status="SAT", deepest_rung=18, method="physically checked E witness",
                                  cpu_seconds=0.0)
            witnesses[premise] = witnesses["E"]
            continue
        remaining = search_cap - (process_time() - started) - 0.4
        budget = min(search_cap / 2 - 0.4, remaining) if premise == "E" else remaining
        table[premise], witness = branch(packet, bounds, limit, budget)
        if witness:
            witnesses[premise] = witness
    if table["F"]["status"] == "UNSAT" and table["E"]["status"] != "UNSAT":
        assert table["E"]["status"] != "SAT"
        table["E"] = table["E"] | dict(status="UNSAT", first_fail_rung=table["F"]["first_fail_rung"],
                                      strongest_run=table["E"]["status"], method="F proof also excludes E")
    audits = {}
    if answer_path.exists():
        answer = read(answer_path)
        for premise, limit in PREMISES.items():
            audits[premise] = membership(packet, answer, bounds, limit)
    item = dict(label=label, variant=variant, truth_audits=audits, premises=table,
                total_cpu_seconds=round(process_time() - started, 6))
    for premise, witness in witnesses.items():
        file = JOBS / f"practice-{variant}-{label}-{premise}-witness.json"
        write(file, witness)
        item["premises"][premise]["verified_witness"] = pin(file)
    return item


def read_eye(frozen):
    assert not GENERATED_EYE.exists()
    layout = read(EYE_LAYOUT)
    commitment = frozen["eye_glyph_commitment"]
    contents = (ROOT / commitment["path"]).read_bytes()
    assert len(contents) == commitment["bytes"] and sha256(contents).hexdigest() == commitment["sha256"]
    by_name = {name: {} for name in NAMES}
    for item in csv.DictReader(contents.decode().splitlines()):
        rank, glyph = int(item["index"]), int(item["value"])
        row = by_name[item["message"]]
        assert rank not in row and glyph == int(item["digits_base5"], 5) and 0 <= glyph < 83
        row[rank] = glyph
    bodies = []
    for (name, row), length in zip(by_name.items(), layout["lengths"], strict=True):
        assert sorted(row) == list(range(length + 1)), name
        bodies.append([row[t] for t in range(1, length + 1)])
    validate_sheet(layout, bodies)
    packet = make_packet(layout, bodies)
    cells = visible_cells(packet, packet["windows"])
    packet["glyphs"] = [[g if j in cells[i] else None for j, g in enumerate(row)]
                        for i, row in enumerate(bodies)]
    write(GENERATED_EYE, packet)
    return dict(source=commitment, packet=pin(GENERATED_EYE), visible_cells=sum(map(len, cells)))


def eye_job(variant, premise, gate):
    packet = read(GENERATED_EYE)
    bounds, limit = BOUNDS[variant], PREMISES[premise]
    budget = EYE_CAP if gate else EYE_WEAK_CAP
    result, witness = branch(packet, bounds, limit, budget - 0.4)
    result.update(variant=variant, premise=premise, gate=gate, budget=budget)
    if result["status"] == "UNSAT":
        before = process_time()
        result["confirmation"] = second_check(packet, bounds, limit, result, 599.0)
        result["confirmation_cpu_seconds"] = process_time() - before
    elif witness and gate:
        result["implications"] = probes(packet, bounds, limit, PROBE_CAP - 0.4, witness)
    return result


def probe_job(label, variant, premise):
    packet_path, answer_path, _ = paths(label)
    packet, truth = read(packet_path), read(answer_path)
    witness = read(JOBS / f"practice-{variant}-{label}-{premise}-witness.json")
    return probes(packet, BOUNDS[variant], PREMISES[premise], PROBE_CAP - 0.4, witness, truth)


def child(kind, name, args):
    check_clock(25)
    check_disk()
    cap = PRACTICE_CAP + 3 if kind == "practice" else (EYE_CAP + PROBE_CAP + 3)
    resource.setrlimit(resource.RLIMIT_CPU, (cap, cap + 1))
    signal.setitimer(signal.ITIMER_REAL, max(1, 12540 - check_clock()))
    if kind == "practice":
        row = practice_job(*args)
    elif kind == "eye":
        row = eye_job(args[0], args[1], args[2] == "True")
    else:
        row = probe_job(*args)
    file = JOBS / f"{name}.json"
    write(file, row)


def run_jobs(kind, items):
    queued = iter(items)
    active, outputs = {}, {}
    env = os.environ | {"TMPDIR": str(WORK / "tmp"), "PYTHONDONTWRITEBYTECODE": "1",
                        "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1",
                        "VECLIB_MAXIMUM_THREADS": "1", "MKL_NUM_THREADS": "1"}
    try:
        while True:
            check_clock(30)
            while len(active) < 2:
                item = next(queued, None)
                if item is None:
                    break
                name, args = item
                file = JOBS / f"{name}.json"
                if file.exists():
                    outputs[name] = read(file)
                    continue
                check_disk()
                with (JOBS / f"{name}.log").open("w") as log:
                    process = subprocess.Popen([sys.executable, "-B", __file__, "child", kind, name, *args],
                                               cwd=ROOT, env=env, stdout=log, stderr=log)
                active[name] = process, file
            if not active:
                break
            for name, (process, file) in list(active.items()):
                code = process.poll()
                if code is None:
                    continue
                if code:
                    tail = (JOBS / f"{name}.log").read_text()[-1500:]
                    outputs[name] = dict(status="ERROR", returncode=code, detail=tail)
                else:
                    outputs[name] = read(file)
                print(f"{kind} {name} completed", flush=True)
                del active[name]
            if active:
                sleep(2)
    finally:
        for process, _ in active.values():
            if process.poll() is None:
                process.terminate()
        for process, _ in active.values():
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
    return outputs


def practice():
    check_clock(30)
    _, revision = checked_freeze()
    assert not (OUT / "DRAWS.json").exists()
    receipt("STAGE2_START", status="START", free_bytes=check_disk(), pushed_freeze=revision)
    cases = draw_practice(read(EYE_LAYOUT))
    rows = {}
    for label, (packet, witness, detail) in cases.items():
        packet_path, answer_path, _ = paths(label)
        packet_path.parent.mkdir(exist_ok=True)
        write(packet_path, packet)
        if CASES[label] == "A":
            write(answer_path, witness)
        rows[label] = dict(detail, packet=pin(packet_path))
    receipt("DRAWS", status="FRESH_MATCHED_COHORT", cases=rows)
    jobs = [(f"practice-{v}-{label}", (label, v))
            for label, law in CASES.items() if law != "shuffle" for v in BOUNDS]
    solved = run_jobs("practice", jobs)
    for label, law in CASES.items():
        if law != "shuffle":
            continue
        donor = label.removeprefix("shuffle-")
        packet, parent = cases[label][0], cases[donor][0]
        visible = visible_cells(packet, packet["windows"])
        assert all(packet["glyphs"][i][t] == parent["glyphs"][i][t]
                   for i, cells in enumerate(visible) for t in cells)
        assert all(packet[field] == parent[field] for field in packet if field != "glyphs")
        for variant in BOUNDS:
            source = solved[f"practice-{variant}-{donor}"]
            dispositions = {premise: value | {"cpu_seconds": 0.0, "inherited_from": donor}
                            for premise, value in source.get("premises", {}).items()}
            solved[f"practice-{variant}-{label}"] = dict(label=label, variant=variant,
                premises=dispositions, truth_audits={}, total_cpu_seconds=0.0)
    gates = {}
    for variant in BOUNDS:
        arms = [(label, solved[f"practice-{variant}-{label}"]) for label in CASES]
        gates[variant] = {}
        for premise in PREMISES:
            cases_for_arm = [(label, result.get("premises", {}).get(premise, {"status": "ERROR"}))
                             for label, result in arms]
            plants = sum(row["status"] == "SAT" for label, row in cases_for_arm if CASES[label] == "A")
            controls = sum(row["status"] == "UNSAT" for label, row in cases_for_arm if CASES[label] != "A")
            gates[variant][premise] = dict(plants_sat=plants, controls_unsat=controls,
                cpu_seconds=sum(row.get("cpu_seconds", 0.0) for _, row in cases_for_arm),
                passed=plants == 4 and controls >= 6)
        gates[variant]["passed"] = all(gates[variant][p]["passed"] for p in PREMISES)
    assert len(solved) == len(CASES) * len(BOUNDS)
    receipt("STAGE2", status="COMPLETE", gates=gates, jobs=solved)


def eye():
    check_clock(35)
    frozen, revision = checked_freeze()
    practice_result = read(OUT / "STAGE2.json")
    assert practice_result["status"] == "COMPLETE"
    assert all("premises" in row for row in practice_result["jobs"].values())
    receipt("STAGE3_START", status="START", free_bytes=check_disk(), pushed_freeze=revision)
    release = read_eye(frozen)
    receipt("EYE_ACCESS", status="SINGLE_MASKED_RELEASE", **release)
    tasks = [(f"eye-{v}-{p}", (v, p, str(practice_result["gates"][v]["passed"])))
             for v in BOUNDS for p in PREMISES]
    results = run_jobs("eye", tasks)
    receipt("EYE_RESULTS", status="COMPLETE", jobs=results)
    arms = {(row["variant"], row["premise"]) for row in results.values() if "implications" in row}
    probe_tasks = [(f"probe-{v}-{p}-{label}", (label, v, p)) for v, p in sorted(arms)
                   for label, law in CASES.items() if law == "A"]
    checks = run_jobs("probe", probe_tasks) if probe_tasks else {}
    receipt("STAGE3", status="COMPLETE", eye_results=pin(OUT / "EYE_RESULTS.json"),
            plant_probes=checks)


def main():
    (WORK / "tmp").mkdir(exist_ok=True)
    JOBS.mkdir(exist_ok=True)
    op = sys.argv[1]
    if op == "child":
        child(sys.argv[2], sys.argv[3], sys.argv[4:])
    else:
        {"freeze": freeze, "practice": practice, "eye": eye}[op]()


if __name__ == "__main__":
    main()
