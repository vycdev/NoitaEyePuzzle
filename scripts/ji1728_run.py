"""Run the joint 83-card proposal and the unchanged four-phase puzzle read."""

from collections import deque
from pathlib import Path
import math
import os
import random
import signal
import subprocess
import sys
import time

from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, write
from ji1728_precheck import ARCHIVE, OLD, OUT, WORK, checked, checkpoint
import sh1723_guarded as guarded
import sh1723_run as frozen

READ_DIR = WORK / "read"
INTAKE = OLD / "SEALED_INPUTS.json"
CUTS_900 = (86, 89, 103, 88, 119, 108, 103, 104, 100)
V3_ORDER = (13, 11, 10, 12, 15, 14, 9, 8, 7, 6, 5, 4, 3, 2, 1, 0)
CLOSEOUT = 480


def end():
    return read(OUT / "START.json")["start_awake"] + 14400


def remaining():
    return end() - awake()


def git(*args):
    return subprocess.run(["git", "-c", "pack.threads=1", *args], cwd=ROOT, check=True,
                          capture_output=True, text=True, timeout=45).stdout.strip()


def declared():
    filename = OUT / "DESIGN.json"
    relative = str(filename.relative_to(ROOT))
    git("fetch", "origin", "main")
    revision = git("log", "-1", "--format=%H", "origin/main", "--", relative)
    assert revision and git("show", f"{revision}:{relative}") == filename.read_text().strip()
    for spec in read(filename)["code"]:
        checked(spec)
    return revision


def old_case(tag):
    pair = read(INTAKE)["inputs"][tag]
    return tuple(checked(pair[key]) for key in ("packet", "root"))


def answer(tag):
    return read(checked(read(INTAKE)["evaluator_commitments"][tag]))


def proposal_row(packet, output, index, timing):
    from ss1686_moves import prefix_hits

    row = dict(index=index, timing=timing)
    if not output.exists() or timing["status"] not in {"FINISHED", "CPU_CAP"}:
        return row
    data = read(output)
    hits = prefix_hits(read(packet), data)
    loss = data["stats"]["best_surrogate_loss"]
    assert hits == data["prefix_hits"] and math.isfinite(loss)
    return row | dict(hits=hits, loss=loss, proposal=pin(output), soft=pin(output.with_suffix(".npz")))


def choose(rows):
    return min((row for row in rows if "hits" in row),
               key=lambda row: (-row["hits"], row["loss"], row["index"]))


def archived(tag):
    selected = read(OLD / "SELECTIONS.json")["cases"][tag]
    progress = read(checked(read(OLD / "SELECTIONS.json")["start_checkpoints"]))[tag]
    packet = old_case(tag)[0]
    rows = []
    for index, original in progress.items():
        path = ROOT / original["proposal"]["path"]
        soft_path = ROOT / original["soft"]["path"]
        if path.exists() and soft_path.exists():
            row = proposal_row(packet, checked(original["proposal"]), int(index), original)
            assert row["hits"] == original["hits"] and row["loss"] == original["loss"]
            checked(original["soft"])
        # The graded closeout pruned unselected starts for cases other than EN0.
        # Their scores and charges are still pinned by the published checkpoint.
        rows.append(dict(index=int(index), hits=original["hits"], loss=original["loss"],
                         proposal=original["proposal"], soft=original["soft"],
                         archived_cpu_s=original["cpu_seconds"],
                         retained=path.exists() and soft_path.exists()))
    assert len(rows) == 16 and choose(rows)["index"] == selected["index"]
    checked(selected["proposal"])
    checked(selected["soft"])
    return rows, selected["cpu_seconds"]


def legacy_cap(used, index):
    from ji1728_joint import PROPOSAL_CPU

    later = len(V3_ORDER) - V3_ORDER.index(index) - 1
    return min(420, PROPOSAL_CPU - used - 3 - 4 * later)


def admit_archived(old, joint):
    """Charge stored work against the same pool used for fresh work."""
    used = sum(row["timing"]["cpu_seconds"] for row in joint)
    lookup = {row["index"]: row for row in old}
    eligible, cut = [], []
    for index in V3_ORDER:
        cap = legacy_cap(used, index)
        original = lookup[index]
        if original["archived_cpu_s"] <= cap:
            used += original["archived_cpu_s"]
            eligible.append(original)
        else:
            cut.append(index)
            used += max(0, cap)
    return eligible, used, cut


def launch_reader():
    from sh1727_panel import install_telemetry

    guarded.install()
    install_telemetry()
    READ_DIR.mkdir(exist_ok=True)
    frozen.SOLVER = READ_DIR
    frozen.deadline = lambda _: end() - CLOSEOUT + 300


def worker_joint(limit, packet, root, output, index, cap):
    from sh1723_guarded_worker import check_limit

    check_limit(limit)
    from ji1728_joint import STARTS, run

    spec = next(item for item in STARTS if item["index"] == index)
    run(packet, root, output, spec, cap, ARCHIVE / "assets/rank.dylib")


def batch(jobs, stage_deadline, report):
    active = {}
    queue = deque(jobs)
    done = {}
    try:
        while active or queue:
            while queue and len(active) < 2 and awake() < stage_deadline:
                tag, phase, pair, index, cap = queue.popleft()
                output = WORK / f"{tag}-v4-start{index:02d}.json"
                if phase == "joint":
                    args = (*pair, output, index, cap)
                else:
                    args = (*pair, frozen.SCHEDULE, output, index, cap)
                active[tag, index] = (frozen.Worker(output.stem, phase, cap, args), output, pair[0])
            if not active:
                break
            for name, (child, output, packet) in list(active.items()):
                timing = child.poll(awake() >= stage_deadline)
                if timing is None:
                    continue
                del active[name]
                row = proposal_row(packet, output, name[1], timing)
                done.setdefault(name[0], []).append(row)
                if timing["status"] == "ERROR":
                    raise RuntimeError((ROOT / timing["log"]["path"]).read_text())
                checkpoint(report, status="RUNNING", cases=done)
            if active:
                time.sleep(.5)
    finally:
        for child, _, _ in active.values():
            child.poll(True)
    return done


def timing_config():
    launch_reader()
    parent = frozen.command

    def command(phase, cap, *args):
        argv = parent(phase, cap, *args)
        if phase == "joint":
            argv[5] = str(Path(__file__).resolve())
            argv[6] = "joint-worker"
            argv[7] = argv[1]
        return argv

    frozen.command = command


def toy():
    from dataclasses import asdict
    from itertools import permutations
    from cl1466_engine import LayoutCase
    from ds1484_packets import encrypt, legal_row
    from ji1728_joint import Ranker, STARTS, floor_scope, search
    import wt1694_solver

    n, a, readers = 5, 2, [0, 2]
    truth = dict(q=[3, 0, 1, 4, 2], T=[list(range(n)), [3, 1, 4, 0, 2]])
    assert all(legal_row(row, letter, readers, n) for letter, row in enumerate(truth["T"]))
    rng = random.Random(1728)
    plaintext = [[rng.randrange(a) for _ in range(24)] for _ in range(4)]
    cipher = encrypt(plaintext, truth["q"], truth["T"], readers)
    case = LayoutCase(n, a, {}, {0: truth["T"][0]}, cipher, plaintext, "-", "-", readers)
    legal = [t for t in permutations(range(n)) if legal_row(t, 1, readers, n)]
    exact = [(q, t) for q in permutations(range(n)) for t in legal
             if encrypt(plaintext, q, [truth["T"][0], t], readers) == cipher]
    assert exact == [(tuple(truth["q"]), tuple(truth["T"][1]))]
    wt1694_solver.BINARY = ARCHIVE / "assets/rank.dylib"
    native, scope = Ranker(), floor_scope(case)
    controls = []
    for spec in STARTS:
        best = []

        def saved(result, *_):
            best[:] = [result]

        before = time.process_time()
        progress = search(case, None, spec, scope, native, before + 10, saved)
        hits, q, _, moves, _, _ = best[0]
        matches_truth = q.tolist() == truth["q"] and moves == truth["T"]
        target = sum(map(len, plaintext))
        assert hits <= target and (hits < target or matches_truth)
        controls.append(dict(index=spec["index"], hits=hits, true_mode_hits=target,
                             matches_truth=matches_truth, progress=progress))
    return dict(legal_keys=len(legal) * math.factorial(n), true_mode_unique=True,
                starts=controls)


def audit_start(tag, rows):
    from ji1728_oracle import diagnostics

    data, truth = read(old_case(tag)[0]), answer(tag)
    return [dict(index=row["index"], **diagnostics(data, read(checked(row["proposal"])), truth))
            for row in rows if "hits" in row]


def grade_read(tag, pair, selected, truth):
    from nj1606_common import grade

    choice = dict(proposal=selected["proposal"], soft=selected["soft"])
    outcome = frozen.read_case(tag, 1, pair, choice)
    if outcome is None:
        return dict(status="STEP_TIME_LIMIT", cpu_seconds=0.0)
    if outcome["witness"] is not None and truth is not None:
        outcome["grade"] = grade(read(pair[0]), truth, read(checked(outcome["witness"])), "L1249")
    return outcome


def opened():
    from ji1728_joint import STARTS, START_CPU, PROPOSAL_CPU

    design = declared()
    assert read(OUT / "STAGE1.json")["status"] == "COMPLETE"
    checkpoint("STAGE2_START", status="RUNNING", free_bytes=free_disk(), design=design)
    timing_config()
    toy_result = toy()
    tags = ("fi0", "en1", "en0", "en-shuffle")
    old = {}
    for tag in tags:
        old[tag], _ = archived(tag)

    def jobs(tags):
        return [(tag, "joint", old_case(tag), spec["index"], START_CPU)
                for tag in tags for spec in STARTS]

    control = batch(jobs(("fi0",)), end() - CLOSEOUT, "STAGE2_CONTROL_PROGRESS")
    fi0_audit = audit_start("fi0", control["fi0"])
    assert len(fi0_audit) == len(STARTS)
    fi0_eligible, _, _ = admit_archived(old["fi0"], control["fi0"])
    fi0_choice = choose(fi0_eligible + control["fi0"])
    fi0_true = answer("fi0")
    from ss1686_moves import prefix_hits

    true_hits = prefix_hits(read(old_case("fi0")[0]), fi0_true)
    assert true_hits == 960 and all(row["hits"] <= true_hits for row in fi0_audit)
    fi0_read = None
    if fi0_choice["index"] >= 16:
        fi0_read = grade_read("fi0", old_case("fi0"), fi0_choice, fi0_true)
    control_pass = fi0_read is None or (fi0_read["status"] == "CERTIFIED" and
                                         fi0_read["grade"]["correct"] >= 1007)
    checkpoint("STAGE2_CONTROL", status="PASS" if control_pass else "FAIL", toy=toy_result,
               fi0_true_mode_hits=true_hits, fi0_joint=fi0_audit, fi0_selected=fi0_choice,
               fi0_outcome=fi0_read)
    if not control_pass:
        checkpoint("STAGE2", status="CONTROL_FAILED", cases=control)
        return False

    new = control | batch(jobs(tags[1:]), end() - CLOSEOUT - 1600, "STAGE2_OPEN_PROGRESS")
    by_case = {}
    for tag in tags:
        assert len(new[tag]) == len(STARTS)
        baseline = choose(old[tag])
        legacy, logical_charge, cut = admit_archived(old[tag], new[tag])
        selected = choose(legacy + new[tag])
        checked(selected["proposal"])
        checked(selected["soft"])
        charge = sum(row["timing"]["cpu_seconds"] for row in new[tag])
        assert charge <= logical_charge <= PROPOSAL_CPU
        by_case[tag] = dict(baseline=baseline, selected=selected, joint=new[tag],
                            proposal_budget_charged_cpu_s=logical_charge, v3_budget_cut_indices=cut,
                            proposal_cpu_s=charge,
                            oracle_audit=audit_start(tag, new[tag]) if tag != "en-shuffle" else None)
    checkpoint("STAGE2_SELECTION", status="COMPLETE", cases=by_case)

    # Only one memory-intensive read runs at once.
    outcomes = {}
    for tag in ("en-shuffle", "en0", "en1"):
        choice = by_case[tag]["selected"]
        if tag == "en1" and choice["index"] < 16:
            outcomes[tag] = dict(status="ARCHIVED_SELECTION_UNCHANGED", cpu_seconds=0.0)
        else:
            assert remaining() > CLOSEOUT
            outcomes[tag] = grade_read(tag, old_case(tag), choice,
                                       None if tag == "en-shuffle" else answer(tag))
        checkpoint("STAGE2_READ_PROGRESS", status="RUNNING", outcomes=outcomes)

    null = outcomes["en-shuffle"]
    passes = (by_case["en0"]["selected"]["hits"] >= 900 and
              outcomes["en0"]["status"] == "CERTIFIED" and null.get("witness") is None
              and null["status"] == "TIME_CAP" and null["cpu_seconds"] >= 1499.5 and
              outcomes["en1"]["status"] in {"ARCHIVED_SELECTION_UNCHANGED", "CERTIFIED"})
    checkpoint("STAGE2", status="PASS" if passes else "FAIL", outcomes=outcomes,
               fi0=fi0_read, proposal_cpu_s=sum(r["proposal_cpu_s"] for r in by_case.values()),
               reading_cpu_s=sum(r["cpu_seconds"] for r in outcomes.values()) +
               (fi0_read["cpu_seconds"] if fi0_read else 0.0))
    return passes


def main():
    environment(WORK / "tmp")
    interruptible()
    if sys.argv[1] == "joint-worker":
        limit, packet, root, output, index, cap = sys.argv[2:]
        worker_joint(int(limit), *map(Path, (packet, root, output)), int(index), float(cap))
    elif sys.argv[1] == "opened":
        opened()
    elif sys.argv[1] in {"fresh", "seal-inputs"}:
        from ji1728_fresh import fresh, seal_inputs

        (fresh if sys.argv[1] == "fresh" else seal_inputs)()
    else:
        raise ValueError(sys.argv[1])


if __name__ == "__main__":
    main()
