"""Frozen case runner for the opened arc puzzle feasibility ladder."""

import argparse
import os
from pathlib import Path
import resource
import subprocess
import sys
import time

import pysat

from as1905_clock import OUT, ROOT, START, WORK, PAST_CPU, awake, check, cpu, event, write
from es1884_load import digest, pin, read


BUDGET = 900
OVERHEAD = 5
LADDER = ("600", "150", "opening", "zero")
LANGUAGES = ("English", "Finnish")
ARMS = ("Arc", "W4", "shuffle")
FREEZE = OUT / "as1905_FREEZE.json"
PROTOCOL = OUT / "as1905_PROTOCOL.md"
SCRIPT_FILES = [ROOT / "scripts" / f"as1905_{name}.py"
                for name in ("clock", "intake", "solver", "checks", "run")]


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def freeze():
    check()
    if FREEZE.exists():
        raise RuntimeError("The solver freeze already exists")
    assert read(OUT / "as1905_STAGE1.json")["verdict"] == "PASS"
    info = read(OUT / "as1905_STAGE0.json")
    write(FREEZE, dict(
        status="frozen before development receives a solve",
        solver=pin(ROOT / "scripts/as1905_solver.py"),
        code=[pin(path) for path in SCRIPT_FILES],
        protocol=pin(PROTOCOL),
        stage0=pin(OUT / "as1905_STAGE0.json"),
        stage1=pin(OUT / "as1905_STAGE1.json"),
        reservations=pin(OUT / "as1905_RESERVATIONS.json"),
        python=sys.version.split()[0], pysat=pysat.__version__, engine="CaDiCaL 1.9.5",
        cpu_seconds_per_case=BUDGET, cpu_seconds_total=START["cpu_cap"],
        awake_seconds_total=START["awake_cap"],
        ladder=LADDER, supply_cuts=info["supply_cuts"],
        cases={name: dict(input_sha256=row["input"]["sha256"], answer_sha256=row["answer"]["sha256"])
               for name, row in info["admitted_cases"].items()},
        grade="First independently replayed exact key selected. Pass with >=98 percent correct letters, "
              "including unchanged text under a replay-equivalent key, and independent re-encryption "
              "of both plaintexts under their legal keys. Any exact key on a control fails its screen.",
        control_order=ARMS, minimum_passing_supply="opening",
        zero_eye_reads=True, recovery_gate_credit=0))
    event("stage1_frozen_locally", complete=True)


def verify_freeze():
    frozen = read(FREEZE)
    assert frozen["code"] == [pin(path) for path in SCRIPT_FILES]
    assert frozen["protocol"] == pin(PROTOCOL)
    for name, suffix in (("stage0", "STAGE0"), ("stage1", "STAGE1"),
                         ("reservations", "RESERVATIONS")):
        assert frozen[name] == pin(OUT / f"as1905_{suffix}.json")
    remote = git("rev-parse", "origin/main")
    assert git("show", f"{remote}:{FREEZE.relative_to(ROOT)}") == FREEZE.read_text().strip()
    commit = git("log", "-1", "--format=%H", remote, "--", str(FREEZE.relative_to(ROOT)))
    return frozen, commit


def worker(input_path, progress, output):
    # CPU limit applies to this solver only. An external kill still leaves
    # the last atomic progress snapshot for conflict reporting.
    resource.setrlimit(resource.RLIMIT_CPU, (BUDGET, BUDGET))
    from as1905_solver import solve
    packet = read(input_path)
    started = time.process_time()
    remaining = BUDGET - started - 0.25
    verdict, found, stats = solve(packet, remaining, record=lambda row: write(progress, row))
    write(output, dict(verdict=verdict, found=found, stats=stats))


def run_case(info, phase, language, arm, level, hidden=False):
    check()
    entry = info["admitted_cases"][f"{phase}-{language}"]
    label = "-".join((phase, language, arm, level, "hidden" if hidden else "sites"))
    available = START["cpu_cap"] - START["setup_cpu_allowance"] - PAST_CPU - cpu()
    if available < BUDGET + OVERHEAD:
        return dict(label=label, status="NOT_RUN", reason="Aggregate CPU cap leaves less than a full case")
    if START["awake_cap"] - awake() < OVERHEAD:
        return dict(label=label, status="NOT_RUN", reason="Overall awake limit")

    for kind in ("input", "answer"):
        assert pin(ROOT / entry[kind]["path"]) == entry[kind]
    arms = read(ROOT / entry["input"]["path"])
    answers = read(ROOT / entry["answer"]["path"])
    arm_data = arms[arm]
    plain = answers["plain"]
    cuts = info["supply_cuts"][level]
    crib = [[letter if pos < cut else None for pos, letter in enumerate(row)]
            for cut, row in zip(cuts, plain, strict=True)]
    packet = dict(n=83, width=6, alphabet=27, crib=crib, glyphs=arm_data["glyphs"],
                  readers=None if hidden else arm_data["readers"])
    inp, snap, out = (WORK / f"{label}-{role}.json" for role in ("packet", "snap", "output"))
    assert not snap.exists() and not out.exists()
    write(inp, packet)
    event("case_start", case=label, supplied_letters=sum(cuts), cpu_budget_seconds=BUDGET)
    environment = dict(os.environ, TMPDIR=str(WORK), OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
                       VECLIB_MAXIMUM_THREADS="1", MKL_NUM_THREADS="1")
    start_cpu = cpu()
    start_awake = awake()
    command = [sys.executable, "-B", __file__, "worker", str(inp), str(snap), str(out)]
    with subprocess.Popen(command, cwd=ROOT, env=environment) as child:
        try:
            while child.poll() is None:
                try:
                    child.wait(timeout=min(30, max(0.1, START["awake_cap"] - awake())))
                except subprocess.TimeoutExpired:
                    check()
        except BaseException:
            child.kill()
            child.wait()
            raise
    process_code = child.returncode
    elapsed = round(cpu() - start_cpu, 6)
    result = read(out) if out.exists() else None
    stats = result["stats"] if result else read(snap) if snap.exists() else {}
    if result is None:
        tag = "CAP" if process_code < 0 and elapsed >= BUDGET - 3 else "ERROR"
    else:
        tag = result["verdict"]

    output = dict(label=label, arm=arm, language=language, level=level,
                  supplied_letters=sum(cuts), hidden_sites=hidden, cpu_seconds=elapsed,
                  awake_seconds=round(awake() - start_awake, 3), return_code=process_code,
                  status=tag, stats=stats, input_sha256=digest(packet), read=False,
                  conflicts=stats.get("conflicts", 0))
    if result and result["found"]:
        from as1905_solver import replay
        witness, = result["found"]
        recovered = replay(packet, witness["key"])
        assert recovered == witness["text"]
        output.update(exact_key=True, witness_sha256=digest(witness),
                      witness_pin=pin(out), exact_reencryptions=len(recovered))
        if arm == "Arc":
            verified = replay(packet, answers["keys"]["Arc"])
            assert verified == plain
            diff = [[i, t] for i, (actual, expected) in enumerate(zip(recovered, plain, strict=True))
                    for t, (a, b) in enumerate(zip(actual, expected, strict=True)) if a != b]
            total = sum(map(len, plain))
            correct = total - len(diff)
            output.update(correct_letters=correct, total_letters=total,
                          differences=diff if correct * 100 >= 98 * total else len(diff),
                          all_differences_ciphertext_equivalent=True,
                          read=100 * correct >= 98 * total)
    else:
        output["exact_key"] = False

    write(OUT / f"as1905_CASE_{label}.json", output)
    event("case_complete", case=label, status=tag, read=output["read"], conflicts=output["conflicts"],
          cpu_seconds=elapsed)
    if tag == "ERROR":
        raise RuntimeError(f"Solver subprocess failed on {label}, exit {process_code}")
    return output


def run_stage2():
    check()
    _, commit = verify_freeze()
    info = read(OUT / "as1905_STAGE0.json")
    event("stage2_start", remote_freeze=commit)
    rungs, diagnostic, lowest = {}, [], None
    for level in LADDER:
        records = [run_case(info, "dev", lang, "Arc", level) for lang in LANGUAGES]
        passing = all(row.get("read") for row in records)
        rungs[level] = dict(passing=passing, cases=[summary(r) for r in records])
        if not passing:
            break
        lowest = level

    if lowest is not None:
        # One repeated rung, with the same two decks and no reader sites.
        diagnostic = [summary(run_case(info, "dev", lang, "Arc", lowest, hidden=True))
                      for lang in LANGUAGES]
    write(OUT / "as1905_STAGE2.json", dict(freeze_commit=commit, lowest_passing_level=lowest,
          rungs=rungs, hidden_diagnostic=diagnostic, stage3_eligible=lowest is not None))
    event("stage2_complete", complete=True, lowest_passing_level=lowest)


def summary(case):
    return {k: case[k] for k in ("label", "status", "reason", "correct_letters", "cpu_seconds",
                                 "conflicts", "exact_key", "supplied_letters", "read") if k in case}


def run_stage3():
    check()
    _, commit = verify_freeze()
    event("stage3_start", remote_freeze=commit)
    dev = read(OUT / "as1905_STAGE2.json")
    lowest = dev["lowest_passing_level"]
    records = []
    if lowest is not None:
        info = read(OUT / "as1905_STAGE0.json")
        for arm in ARMS:
            records.extend(summary(run_case(info, "test", lang, arm, lowest)) for lang in LANGUAGES)
    plants, controls = records[:2], records[2:]
    controls_clear = len(controls) == 4 and all(
        row["status"] in ("KEYLESS", "CAP") and not row["exact_key"] for row in controls)
    qualified = len(plants) == 2 and all(r.get("read") for r in plants)
    heldout_pass = qualified and controls_clear
    verdict = ("RESTS_AT_600" if lowest is None else "OPENING_FEASIBLE" if
               heldout_pass and lowest in ("opening", "zero") else "HIGH_SUPPLY_ONLY" if
               heldout_pass else "HELD_OUT_INCOMPLETE_OR_FAILED")
    write(OUT / "as1905_STAGE3.json", dict(freeze_commit=commit, lowest_passing_level=lowest,
          verdict=verdict, test_decks_opened=bool(records and records[0]["status"] != "NOT_RUN"),
          plants=plants, controls=controls, heldout_pass=heldout_pass,
          earns_sealed_gate=verdict == "OPENING_FEASIBLE", recovery_gate_credit=0, eye_reads=0))
    event("stage3_complete", complete=True, verdict=verdict)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("freeze", "stage2", "stage3", "worker"))
    parser.add_argument("worker_paths", nargs="*", type=Path)
    args = parser.parse_args()
    if args.stage == "worker":
        worker(*args.worker_paths)
        return
    try:
        {"freeze": freeze, "stage2": run_stage2, "stage3": run_stage3}[args.stage]()
    except BaseException as exc:
        event(f"{args.stage}_stopped", complete=True, error=repr(exc))
        raise


if __name__ == "__main__":
    main()
