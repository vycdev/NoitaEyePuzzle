"""Freeze, run and grade step 1913 on the allowlisted practice decks."""

from collections import Counter, deque
from importlib.metadata import version
from math import floor
from pathlib import Path
from random import Random
import resource
import subprocess
import sys
from time import process_time
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, environment, pin, read, verify, write
from rf1913_intake import (
    AWAKE_CAP, CPU_CAP, WORK, begin, checkpoint, exact_bytes, receipt, remaining,
)
from rf1913_solver import Circuit, Deadline, new_solver, opening_conflict

BRIDGE = WORK / "rf1913_deadline.dylib"
BRIDGE_SOURCE = ROOT / "scripts/cq1882_deadline.cpp"
CASE_CPU = 1200
PILOT_CPU = 120
SEARCH_CPU = 2400
LADDER_CPU = 120
TIMER_RESERVE = 3
CPU_RESERVE = 180
THRESHOLD = 98
RANDOM_SEEDS = {"random-reset-1": 191302, "random-reset-2": 191303}
GROUPS = {
    "A": ("random-reset-1", "FA-480", "FA-360"),
    "B": ("random-reset-2", "FB-360", "FA-360-shuffle"),
}
ORACLE = ("FA-480", "FA-360", "FB-360")
CONTROLS = (*RANDOM_SEEDS, "FA-360-shuffle")
OWN = ("rf1913_intake.py", "rf1913_solver.py", "rf1913_toys.py", "rf1913_run.py")
DEPENDENCIES = (
    "ft1578_runtime.py", "sc1409_replay_sat.py", "sc1409_sat.py",
    "cq1882_solver.py", "cq1882_deadline.cpp", "lw1780_layout.py",
    "nj1606_common.py", "fm1577_common.py", "if1878_floor.py", "wr1784_rule.py",
)


def git(*args):
    return subprocess.check_output(("git", *args), cwd=ROOT, text=True).strip()


def compile_bridge():
    args = ["clang++", "-std=c++17", "-O2", "-dynamiclib", str(BRIDGE_SOURCE), "-o", str(BRIDGE)]
    subprocess.run(args, cwd=ROOT, check=True, timeout=60)
    return args


def total_cpu():
    phases = ("STAGE0", "STAGE1", "STAGE2_A", "STAGE2_B", "STAGE3")
    return sum((read(receipt(p)) or {}).get("cpu_seconds", 0) for p in phases)


def stage1():
    from rf1913_toys import toys

    started = process_time()
    begin("STAGE1")
    assert read(receipt("STAGE0"))["status"] == "PASS"
    args = compile_bridge()
    audit = toys(BRIDGE)
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    checkpoint("STAGE1", status="PASS", toys=audit, finite_cases=len(audit),
               raw_trials=sum(row["raw_trials"] for row in audit),
               legal_keys=sum(row["legal_keys"] for row in audit),
               incremental_assumption_control=True,
               bridge=pin(BRIDGE), build=args,
               cpu_seconds=round(process_time() - started + children.ru_utime + children.ru_stime, 6))
    checkpoint(
        "FREEZE", status="FROZEN", solver="rf1913-v1", python=sys.version.split()[0],
        python_sat=version("python-sat"), native="CaDiCaL 3.0.0, deterministic seed 1913",
        sources=[pin(ROOT / "scripts" / filename) for filename in (*OWN, *DEPENDENCIES)],
        intake=pin(receipt("STAGE0")), checks=pin(receipt("STAGE1")),
        model=("Clock-adjusted card paths through a shared encrypted-prefix tree. Every W4 "
               "permutation is represented by at most four active vertices and a derangement. "
               "The packet's structural row 0 stays identity. No candidate move lists or language score. "
               "Known and one-hop copied letters are hard reads. Latent reads extend deterministically "
               "after physical replay fails. A read requires the first exact full-replay key to qualify."),
        stage2=dict(oracle=ORACLE, controls=CONTROLS, groups=GROUPS,
                    random_reset_seeds=RANDOM_SEEDS,
                    shuffle_reset="Original FA-360 plant reset. The shuffle has no independent planted key.",
                    pilot_cpu=PILOT_CPU, case_cpu=CASE_CPU, timer_reserve_cpu=TIMER_RESERVE,
                    continuation="Continue a capped pilot in the same solver, within the case and task CPU limits. "
                    "Project formula and conflict throughput only; there is no completion-time estimator.",
                    rule="Both 360 plants and the 480 positive control must read. Each null must return no exact "
                    "key. Mark capped nulls explicitly unresolved. If both 360 searches cap or prove keyless, "
                    "stop the reset-first route at this budget.",
                    reading="At least 98% of all 1,027 letters correct, all residuals certified by a legal key "
                    "and independent physical re-encryption of all nine messages."),
        stage3=dict(gate="Only after a Stage 2 pass.", ladder=[4, 8, 16], ladder_cpu=LADDER_CPU,
                    ladder_reveal="For each supplied or tied read in the first k clocks, expose the reset slot "
                    "of its observed card. Export only those pairs from the already opened oracle reset.",
                    search="No oracle input. Split on the two most-read unforced reset slots. Estimate first reads "
                    "with pure advance over supplied and copied clocks, count frequency, break ties by first "
                    "clock, message and slot. Order distinct-glyph assignments by combined early-read rank. "
                    "Reuse clauses and add reset assumptions per cube, with 1, 4, 16, then 64 CPU s slices.",
                    search_cpu=SEARCH_CPU, control="Matched FA-360 shuffle, same per-case budget.",
                    holdout="FB-360 only if FA-360 reads. All results are opened feasibility.",
                    allocation="When aggregate CPU is tight, reserve enough for a matched pair with equal caps. "
                    "Use the remaining budget up to 2,400 s for eligible held-out FB-360."),
        awake_limit=AWAKE_CAP, total_cpu_cap=CPU_CAP, cpu_reserve=CPU_RESERVE,
        scope="Opened synthetic practice decks only. Zero owner-gate credit."
    )


def check_freeze():
    frozen = read(receipt("FREEZE"))
    for entry in [frozen["intake"], frozen["checks"], *frozen["sources"]]:
        verify(entry)
    assert version("python-sat") == frozen["python_sat"]
    assert read(receipt("FREEZE_PUSHED"))["status"] == "ON_ORIGIN_MAIN"


def confirm():
    git("fetch", "origin", "main")
    freeze_path = str(receipt("FREEZE").relative_to(ROOT))
    revision = git("log", "-1", "--format=%H", "--", freeze_path)
    subprocess.run(("git", "merge-base", "--is-ancestor", revision, "origin/main"), cwd=ROOT, check=True)
    checkpoint("FREEZE_PUSHED", status="ON_ORIGIN_MAIN", freeze_commit=revision,
               origin_main=git("rev-parse", "origin/main"))


def packet_of(name):
    if name in RANDOM_SEEDS:
        name = "FA-360"
    spec = read(receipt("STAGE0"))["inputs"][name]["packet"]
    return read_verified(spec)


def read_verified(spec):
    import json

    return json.loads(exact_bytes(ROOT / spec["path"], spec))


def truth_of(name):
    assert name in ORACLE
    return read_verified(read(receipt("STAGE0"))["inputs"][name]["truth"])


def oracle_reset(name, n):
    if name in RANDOM_SEEDS:
        return dict(enumerate(Random(RANDOM_SEEDS[name]).sample(range(n), n)))
    reset_source = name if name in ORACLE else "FA-360"
    return dict(enumerate(truth_of(reset_source)["q"]))


def cpu_mark(started):
    return round(process_time() - started, 6)


def pilot_projection(pilot, cap):
    stats = pilot["formula"] or {}
    conflicts = stats.get("sat", {}).get("conflicts", 0)
    ratio = conflicts / max(pilot["solver_cpu_seconds"], 0.001)
    return dict(projected_conflicts=round(cap * ratio),
                conflicts_per_solver_cpu_s=round(ratio, 3),
                projected_full_solver_cpu_cap=cap,
                complete_at_pilot=pilot["status"] != "CAPPED",
                forecast=("Final outcome already known" if pilot["status"] != "CAPPED"
                          else "Constant-throughput projection; completion remains unresolved"))


def decision(label, name, result, key, cap, started, **details):
    key_spec = None
    if key is not None:
        path = WORK / f"rf1913_{label}.witness.json"
        assert not path.exists()
        write(path, key)
        key_spec = pin(path)
    return checkpoint(label + "_DECISION", case=name, status=result, key=key_spec,
                      solver_cpu_seconds=cpu_mark(started), case_cpu_cap=cap, **details)


def grade(label, name, packet):
    """Open planted text only after the candidate decision and digest are written."""
    from lw1780_layout import physical

    record = read(receipt(label + "_DECISION"))
    key = read_verified(record["key"]) if record["key"] else None
    if name not in ORACLE:
        if key is not None:
            replay = physical(packet, key, frozen_law=False)
            return dict(status="CONTROL_KEY", exact_replay=replay)
        return dict(status=record["status"], exact_replay=None, no_exact_key_returned=True)
    if key is None and record["status"] == "CAPPED":
        return dict(status="CAPPED", read=False)
    truth = truth_of(name)
    assert physical(packet, truth, frozen_law=False)["letters"] == 1027
    if key is None:
        return dict(status="KEYLESS", read=False, independently_verified_plant=True)

    import if1878_floor as equivalence

    replay = physical(packet, key, frozen_law=False)
    differences = [[m, t] for m, (actual, expected) in enumerate(zip(
        key["plaintext"], truth["plaintext"], strict=True))
        for t, (a, b) in enumerate(zip(actual, expected, strict=True)) if a != b]
    # 1878 counts reset completions for a fixed schedule with contiguous cribs.
    # All sparse/copy reads were already checked on the exact same witness.
    prefix = [line[:next((i for i, value in enumerate(line) if value is None), len(line))]
              for line in packet["crib"]]
    fixed = packet | dict(crib=[start + [None] * (len(line) - len(start))
                               for start, line in zip(prefix, packet["crib"], strict=True)],
                          names=list(enumerate(key["q"])))
    with patch.multiple(equivalence, shape=lambda row: True, remaining=remaining):
        count = equivalence.count_keys(fixed, key["T"], cpu_limit=10)
    assert count["key_count"] == 1 and count.pop("witness") == key
    correct = replay["letters"] - len(differences)
    reads = 100 * correct >= THRESHOLD * replay["letters"]
    return dict(status="READ" if reads else "EXACT_REPLAY_LOW_ACCURACY", read=reads,
                correct_letters=correct, certified_residual_positions=differences,
                replay=replay, fixed_schedule_certificate=count,
                raw_equal_rows=sum(a == b for a, b in zip(key["T"], truth["T"], strict=True)),
                same_reset=key["q"] == truth["q"])


def conditioned(label, name, packet, reset, cap, pilot=False):
    started = process_time()
    wall_end = awake() + remaining() - 90
    root_conflict = opening_conflict(packet, reset)
    if root_conflict is not None:
        if pilot:
            preview = dict(status="KEYLESS", solver_cpu_seconds=cpu_mark(started), formula=None,
                           opening_conflict_message=root_conflict)
            checkpoint(label + "_PILOT", case=name, **preview, projection=pilot_projection(preview, cap))
        return decision(label, name, "KEYLESS", None, cap, started,
                        opening_conflict_message=root_conflict, formula=None)

    circuit = None
    raw_build = None
    limit = Deadline(0, wall_end)
    with new_solver() as solver:
        def run_phase(seconds):
            nonlocal circuit, raw_build
            limit.cpu = started + seconds - TIMER_RESERVE
            try:
                limit.check()
                if circuit is None:
                    circuit = Circuit(packet, reset, solver, limit.check)
                if raw_build is None:
                    circuit.install_crib()
                    raw_build = cpu_mark(started)
                return circuit.solve((), limit.cpu, limit.wall, BRIDGE)
            except TimeoutError:
                return "CAPPED", None

        if pilot:
            status, key = run_phase(min(PILOT_CPU, cap))
            preview = dict(status=status, solver_cpu_seconds=cpu_mark(started),
                           formula=circuit.statistics() if circuit else None,
                           build_cpu_seconds=raw_build)
            checkpoint(label + "_PILOT", case=name, **preview, projection=pilot_projection(preview, cap))
            if status == "CAPPED" and cap > PILOT_CPU:
                if circuit is None:
                    # An interrupted constructor can have inserted incomplete
                    # clauses. Restart it in a new solver with the remaining time.
                    with new_solver() as restarted:
                        solver = restarted
                        status, key = run_phase(cap)
                else:
                    status, key = run_phase(cap)
        else:
            status, key = run_phase(cap)
        stats = circuit.statistics() if circuit else None
    return decision(label, name, status, key, cap, started, formula=stats, build_cpu_seconds=raw_build)


def finish_case(label, name, packet):
    result = grade(label, name, packet)
    checkpoint(label + "_GRADE", case=name, **result)
    return result


def start2():
    check_freeze()
    begin("STAGE2")


def stage2_worker(group):
    check_freeze()
    started = process_time()
    begin("STAGE2_" + group)
    assert receipt("STAGE2_START").exists()
    s1 = sum(read(receipt(p))["cpu_seconds"] for p in ("STAGE0", "STAGE1"))
    group_cap = floor((CPU_CAP - CPU_RESERVE - s1) / 2)
    cases = {}
    for i, name in enumerate(GROUPS[group]):
        if remaining() <= 90:
            raise TimeoutError("Measured awake deadline before Stage 2 case")
        packet = packet_of(name)
        reset = oracle_reset(name, packet["n"])
        key = "ORACLE_" + name
        allowance = min(CASE_CPU, floor(group_cap - cpu_mark(started) -
                                        (len(GROUPS[group]) - i - 1) * PILOT_CPU))
        assert allowance >= PILOT_CPU
        result = conditioned(key, name, packet, reset, allowance, pilot=True)
        grade = finish_case(key, name, packet)
        cases[name] = dict(decision=pin(receipt(key + "_DECISION")), grade=pin(receipt(key + "_GRADE")),
                           status=grade["status"], solver_cpu_seconds=result["solver_cpu_seconds"],
                           cpu_allowance=allowance)
    return checkpoint("STAGE2_" + group, status="COMPLETE", cpu_seconds=cpu_mark(started), cases=cases,
                      process_peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


def finish2():
    rows = {}
    for group in GROUPS:
        rows.update(read(receipt("STAGE2_" + group))["cases"])
    passing = all(rows[case]["status"] == "READ" for case in ORACLE)
    clean = all(rows[case]["status"] in ("KEYLESS", "CAPPED") for case in CONTROLS)
    return checkpoint("STAGE2", status="PASS" if passing and clean else "STOP", cases=rows,
                      positives_read=sum(rows[case]["status"] == "READ" for case in ORACLE),
                      clean_controls=clean, cpu_seconds=sum(stage["solver_cpu_seconds"] for stage in rows.values()),
                      total_task_cpu_seconds=total_cpu(), stage3_authorized=passing and clean,
                      two_360_unresolved_or_keyless=all(rows[c]["status"] in ("CAPPED", "KEYLESS")
                                                        for c in ("FA-360", "FB-360")))


def reveal(packet, reset, k):
    known_glyphs = {glyph for crib, cipher in zip(packet["crib"], packet["ciphertext"], strict=True)
                    for letter, glyph in zip(crib[:k], cipher[:k], strict=True) if letter is not None}
    return {p: glyph for p, glyph in reset.items() if glyph in known_glyphs}


def most_read(packet, circuit):
    n, sites = packet["n"], packet["sites"]
    votes, first, forced = {}, {}, set()
    for m, (crib, cipher) in enumerate(zip(packet["crib"], packet["ciphertext"], strict=True)):
        for t, (letter, glyph) in enumerate(zip(crib, cipher, strict=True)):
            if letter is None:
                continue
            slot = (sites[letter] + t) % n
            first[slot] = min(first.get(slot, (t, m)), (t, m))
            votes.setdefault(slot, Counter())[glyph] += 1
            if t == 0:
                forced.add(slot)
    possible = set(range(n)) - forced
    slots = sorted(possible, key=lambda p: (-sum(votes.get(p, {}).values()), first.get(p, (n * n, n)), p))[:2]
    choices = [
        sorted(circuit.reset.forward[p], key=lambda glyph: (-votes.get(p, {}).get(glyph, 0), glyph))
        for p in slots
    ]
    return slots, choices


def branch(label, name, packet, cap):
    started = process_time()
    deadline = Deadline(started + cap - TIMER_RESERVE, awake() + remaining() - 90)
    key, status, circuit = None, "CAPPED", None
    attempted = unresolved = proven = 0
    slots = []
    with new_solver() as solver:
        try:
            circuit = Circuit(packet, {}, solver, deadline.check)
            circuit.install_crib()
            slots, options = most_read(packet, circuit)
            assert len(slots) == 2
            pairs = sorted((i + j, i, j, x, y)
                           for i, x in enumerate(options[0]) for j, y in enumerate(options[1]) if x != y)
            pending = deque((x, y, 0) for _, _, _, x, y in pairs)
            while pending:
                deadline.check()
                first, second, count = pending.popleft()
                slice_cap = (1, 4, 16, 64)[min(count, 3)]
                flags = [circuit.reset.forward[p][g] for p, g in zip(slots, (first, second), strict=True)]
                outcome, key = circuit.solve(flags, min(deadline.cpu, process_time() + slice_cap),
                                             deadline.wall, BRIDGE)
                attempted += 1
                if outcome == "KEY":
                    status = outcome
                    break
                if outcome == "KEYLESS":
                    proven += 1
                else:
                    pending.append((first, second, count + 1))
                unresolved = len(pending)
            else:
                status = "KEYLESS"
        except TimeoutError:
            pass
        stats = circuit.statistics() if circuit else None
    return decision(label, name, status, key, cap, started, formula=stats,
                    reset_slots=slots, cube_calls=attempted, unresolved_cubes=unresolved, keyless_cubes=proven)


def stage3():
    check_freeze()
    started = process_time()
    begin("STAGE3")
    ceiling = read(receipt("STAGE2"))
    if not ceiling["stage3_authorized"]:
        return checkpoint("STAGE3", status="GATE_CLOSED", ladder=[], search=[],
                          reason="The Stage 2 oracle and control rule did not pass", cpu_seconds=cpu_mark(started))
    prior_cpu = total_cpu()

    def available():
        return floor(CPU_CAP - CPU_RESERVE - prior_cpu - cpu_mark(started))

    fa = packet_of("FA-360")
    partial, search = {}, {}
    reset = oracle_reset("FA-360", fa["n"])
    for k in (4, 8, 16):
        label = f"LADDER_FA-360_{k}"
        pins = reveal(fa, reset, k)
        cap = min(LADDER_CPU, available())
        if cap <= TIMER_RESERVE:
            partial[str(k)] = dict(status="TASK_CPU_LIMIT", reset_slots=len(pins))
            continue
        record = conditioned(label, "FA-360", fa, pins, cap)
        report = finish_case(label, "FA-360", fa)
        partial[str(k)] = dict(status=report["status"], reset_slots=len(pins),
                               solver_cpu_seconds=record["solver_cpu_seconds"])
    cap = min(SEARCH_CPU, available() // 2)
    for name in ("FA-360", "FA-360-shuffle", "FB-360"):
        if name == "FB-360":
            if search.get("FA-360", {}).get("status") != "READ":
                search[name] = dict(status="DEVELOPMENT_GATE_CLOSED")
                continue
            cap = min(SEARCH_CPU, available())
        if cap <= TIMER_RESERVE or remaining() <= 90:
            search[name] = dict(status="TASK_TIME_LIMIT")
            continue
        packet = packet_of(name)
        label = "SEARCH_" + name
        record = branch(label, name, packet, cap)
        report = finish_case(label, name, packet)
        search[name] = dict(status=report["status"], budget=cap,
                            solver_cpu_seconds=record["solver_cpu_seconds"])
    return checkpoint("STAGE3", status="COMPLETE", ladder=partial, search=search, cpu_seconds=cpu_mark(started))


if __name__ == "__main__":
    environment(WORK / "tmp")
    command = sys.argv[1]
    commands = dict(stage1=stage1, confirm=confirm, start2=start2,
                    worker=lambda: stage2_worker(sys.argv[2]), finish2=finish2, stage3=stage3)
    commands[command]()
