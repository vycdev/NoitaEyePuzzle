"""Preserve and grade the frozen LONG31 practice panel without running a solver."""
import argparse
from contextlib import contextmanager
from copy import deepcopy
from datetime import datetime, UTC
from hashlib import sha256
import os
from pathlib import Path
import shutil
import subprocess
import time

from sc1409_replay_io import pin, read, text_hash, write

ROOT = Path(__file__).resolve().parent.parent
JOB = ROOT.parent / "NoitaEyePuzzle-longjob-long31_1532_20261120"
JOB_STATE = Path.home() / "eyeloop/longjob"
JOB_RUNNER = JOB_STATE.parent / "longjob_runner.sh"
OUT = ROOT / "results/long31grade_1546_20261121"
WORK = ROOT / "generated/lg1546"
COPY = WORK / "long31_copy"
REL = Path("results/long31_1532_20261120")
BULK = REL / "generated"
PLAN_PATH = REL / "PLAN.json"
FREEZE_COMMIT = "ba026ee4dace396b0381787f4a5192b54c5ff16f"
FIELDS = ("sha256", "bytes")
LIMIT = 14400
WAIT_UNTIL = datetime(2026, 11, 21, 7, 45, tzinfo=UTC)
GRADE_RESERVE = 2100


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def origin():
    return read(OUT / "START.json")["awake_origin"]


def utc():
    return datetime.now(UTC)


def checkpoint(name, **fields):
    elapsed = awake() - origin()
    row = dict(utc=utc().isoformat(), awake_seconds=round(elapsed, 3),
               remaining_seconds=round(LIMIT - elapsed, 3),
               free_bytes=shutil.disk_usage(ROOT).free, **fields)
    write(OUT / f"{name}.json", row)
    print(f"{row['utc']} {name} {row.get('status', '')} at {elapsed:.1f} awake seconds", flush=True)
    return row


def start(stage, limit):
    elapsed = awake() - origin()
    assert 0 <= elapsed < LIMIT, f"Awake limit reached before stage {stage}"
    return checkpoint(f"STAGE{stage}_START", status="RUNNING",
                      deadline_awake_seconds=round(min(elapsed + limit, LIMIT), 3))


@contextmanager
def from_job():
    previous = Path.cwd()
    os.chdir(JOB)
    try:
        yield
    finally:
        os.chdir(previous)


def verify(entry, path=None):
    selected = Path(path) if path is not None else JOB / entry["path"]
    observed = pin(selected)
    if any(observed[f] != entry[f] for f in FIELDS):
        raise ValueError(f"Pin mismatch: {selected}")
    return {**entry}


def local_plan():
    plan_pin = read(OUT / "STAGE0.json")["plan"]
    return read(ROOT / verify(plan_pin, ROOT / PLAN_PATH)["path"])


def load_grade_inputs(plan):
    return read(ROOT / plan["scale31_freeze"]["path"])


def check_archive(plan, scale):
    from cl1466_engine import load_case
    from ds1484_packets import encrypt, legal_row, replay
    from nm1399_run import physical
    from sc1527_measure import assess, candidates

    archived = read(plan["scale31_c1_archive"]["path"])["runs"]["31_fi1"]
    pool_pin = verify(archived["output"])
    raw = read(pool_pin["path"])
    records = candidates(raw, archived["timing"]["budget_seconds"], scale["watchdog_bytes"])
    entry = scale["cases"]["31_fi1"]
    pick = assess(entry, records, scale, include_text=False)["C1"]
    assert archived["evaluable"] and pick == archived["C1"]
    selected, = (row["witness"] for row in records if row["text_sha256"] == pick["sha256"])
    case = load_case(entry["clause"]["path"])
    packet = case.packet()
    answer = read(entry["answer"]["path"])
    truth = replay(packet, answer)
    text = replay(packet, selected)
    physical(packet, selected, selected["plaintext"], case.names, case.moves)
    differences = [i for i, (a, b) in enumerate(zip(text, truth, strict=True)) if a != b]
    assert len(text) == 1027 and len(case.ciphertext) == 9
    assert len(text) - len(differences) == pick["correct"] == 1024
    assert differences == pick["residual_positions"]
    assert text_hash(selected["plaintext"]) == pick["sha256"]

    # Replace a single used move row with another row that is legal at its destination.
    used = set(text)
    altered = deepcopy(selected)
    replacement = None
    for letter in sorted(used - set(case.moves)):
        for donor, row in enumerate(selected["T"]):
            if row == selected["T"][letter] or not legal_row(row, letter, case.readers, case.n):
                continue
            altered["T"][letter] = row
            changed = encrypt(altered["plaintext"], altered["q"], altered["T"], case.readers)
            if changed != case.ciphertext:
                replacement = dict(row=letter, donor_row=donor, legal=True,
                                   messages_mismatched=sum(a != b for a, b in zip(changed, case.ciphertext, strict=True)))
                break
        if replacement:
            break
    assert replacement
    try:
        replay(packet, altered)
    except AssertionError:
        replacement["replay_rejected"] = True
    else:
        raise AssertionError("Altered row unexpectedly replayed")
    return dict(selected=pick, certificates=len(records), replayed_messages=9, output=pool_pin,
                negative_control=replacement)


def stage0():
    expected = subprocess.check_output(
        ["git", "show", f"{FREEZE_COMMIT}:{PLAN_PATH}"], cwd=ROOT
    )
    plan_pin = dict(path=str(PLAN_PATH), bytes=len(expected), sha256=sha256(expected).hexdigest())
    verify(plan_pin)
    verify(plan_pin, ROOT / PLAN_PATH)
    plan = read(ROOT / PLAN_PATH)
    linked = [plan[name] for name in ("scale31_freeze", "scale31_timings", "scale31_c1_archive",
                                     "scale31_solver_stack")]
    for entry in linked:
        verify(entry)
    for entry in linked[:3]:
        verify(entry, ROOT / entry["path"])
    scale = load_grade_inputs(plan)
    c1 = scale["c1"]
    stack = read(JOB / plan["scale31_solver_stack"]["path"])["solver_stack"]
    pinned = (list(stack) + scale["source_pins"] + scale["generators"] + c1["code_and_guard"] +
              c1["score_assets"] + [c1["threshold_manifest"]])
    for entry in pinned:
        verify(entry)
        if entry["path"].startswith("scripts/"):
            verify(entry, ROOT / entry["path"])
    for parts in scale["cases"].values():
        for entry in filter(None, parts.values()):
            verify(entry)
    with from_job():
        archive = check_archive(plan, scale)
    assert awake() - origin() < 1200, "Stage 0 exceeded its awake limit"
    checkpoint("STAGE0", status="PASS", plan=plan_pin, plan_commit=FREEZE_COMMIT, linked_pins=linked,
               c1_pins=c1["code_and_guard"] + c1["score_assets"] + [c1["threshold_manifest"]],
               solver_and_source_pins_verified=len(pinned), archived_31_fi1=archive)


def copy_files():
    """Copy only the exact requested job subtree, accepting an atomic live snapshot."""
    source = JOB / BULK
    manifest = []
    for folder, dirs, names in os.walk(source):
        dirs[:] = sorted(d for d in dirs if d != "tmp" and not d.endswith(".lock"))
        for name in sorted(names):
            if name == "lock" or name.endswith((".lock", ".tmp")):
                continue
            original = Path(folder) / name
            assert original.is_file() and not original.is_symlink(), original
            relative = original.relative_to(source)
            target = COPY / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            for _ in range(5):
                first = pin(original)
                shutil.copy2(original, target)
                second = pin(original)
                copied = pin(target)
                if all(first[k] == second[k] == copied[k] for k in FIELDS):
                    manifest.append({"path": relative.as_posix(), **{k: copied[k] for k in FIELDS}})
                    break
            else:
                raise RuntimeError(f"Job file did not stabilize during copy: {relative}")
    assert manifest, "No job files copied"
    manifest.sort(key=lambda entry: entry["path"])
    return dict(source=str(source), copy=str(COPY.relative_to(ROOT)), files=manifest,
                bytes=sum(entry["bytes"] for entry in manifest))


def grade_cell(cell, plan_pin, scale):
    from cl1466_engine import load_case
    from lj1532_job import VALID_SOLVER_STATES
    from nm1399_run import physical
    from sc1527_measure import assess, candidates

    name = cell["case"]
    path = COPY / "cells" / f"{name}.json"
    if not path.is_file():
        return None
    saved = read(path)
    assert saved["cell"] == dict(cell, id=name) and saved["plan"] == plan_pin
    timing = saved["timing"]
    assert timing["reaped"] and timing["budget_seconds"] == cell["cap_seconds"]
    sealed = saved["sealed_output"]
    raw = {}
    if sealed:
        path = COPY / Path(sealed["path"]).relative_to(BULK)
        verify(sealed, path)
        raw = read(path)
        assert raw["arm"] == scale["arm"]
    log = timing["log"]
    verify(log, COPY / Path(log["path"]).relative_to(BULK))
    records = candidates(raw, saved["collection_cutoff_seconds"], scale["watchdog_bytes"])
    first = raw["solver_startup_seconds"] + records[0]["seconds"] if records else None
    if records:
        cutoff = min(cell["cap_seconds"], first + 1200)
        assert saved["collection_cutoff_seconds"] == cutoff
    status = raw.get("status", "BEFORE_SNAPSHOT")
    stop = timing["watchdog"]
    evaluable = (status in VALID_SOLVER_STATES and raw.get("replay_rejections") == 0
                 and (stop in {"time", "collection"} or (stop is None and timing["returncode"] == 0)))
    entry = scale["cases"][name]
    with from_job():
        info = assess(entry, records, scale, include_text=False)
        pick = info["C1"]
        if pick:
            selected, = (row["witness"] for row in records if row["text_sha256"] == pick["sha256"])
            case = load_case(entry["clause"]["path"])
            physical(case.packet(), selected, selected["plaintext"], case.names, case.moves)
    planted = entry["answer"] is not None
    qualified = bool(evaluable and planted and pick and pick["correct"] >= scale["minimum_characters"]
                     and pick["equivalent"] and pick["exact_messages"] == 9)
    audit = dict(info, cell=saved["cell"], status=status, evaluable=evaluable,
                 first_certificate_seconds=first, qualified=qualified,
                 wrong_pick=bool(planted and pick and not qualified))
    assert all(value == saved[field] for field, value in audit.items()), name
    return dict(audit, stopped_by=stop, end_seconds=timing["awake_seconds"], sealed_output=sealed,
                cell_record={**pin(COPY / "cells" / f"{name}.json"), "path": f"cells/{name}.json"})


def stage1():
    started = start(1, 2400)
    plan = local_plan()
    scale = load_grade_inputs(plan)
    manifest = copy_files()
    plan_pin = read(OUT / "STAGE0.json")["plan"]
    grades = {}
    for cell in plan["cells_in_launch_order"]:
        name = cell["case"]
        if name != "31_fi0":
            grades[name] = grade_cell(cell, plan_pin, scale)
            assert grades[name] is not None, name
    write(OUT / "INITIAL_COPY_MANIFEST.json", manifest)
    assert awake() - origin() < started["deadline_awake_seconds"], "Stage 1 exceeded its awake limit"
    checkpoint("STAGE1", status="SIX_CELLS_GRADED", grades=grades,
               copy_files=len(manifest["files"]), copy_bytes=manifest["bytes"])


def stage2_poll():
    assert awake() - origin() < LIMIT, "Awake limit reached"
    status = subprocess.check_output([JOB_RUNNER, "status"], text=True, timeout=15).strip()
    log = subprocess.check_output(["tail", "-n", "12", JOB_STATE / "job.log"], text=True, timeout=15)
    progress = read(JOB / BULK / "PROGRESS.json")
    active = progress["active"].get("31_fi0", {})
    finished = "31_fi0" in progress["finished"]
    cutoff = utc() >= WAIT_UNTIL or awake() >= origin() + LIMIT - GRADE_RESERVE
    previous_path = WORK / "wait.json"
    polls = read(previous_path) if previous_path.is_file() else []
    row = dict(utc=utc().isoformat(), awake_seconds=round(awake() - origin(), 3), launcher=status,
               log_tail=log, progress_utc=progress["utc"], progress_state=progress["status"],
               finished=progress["finished"], fi0_awake_seconds=active.get("awake_seconds"),
               fi0_certificates=active.get("snapshot_certificates"))
    polls.append(row)
    write(previous_path, polls)
    print(status, row["fi0_awake_seconds"], row["fi0_certificates"], flush=True)
    if finished or cutoff:
        checkpoint("STAGE2", status="FINISHED" if finished else "PENDING_AT_DEADLINE", polls=polls,
                   utc_cutoff=WAIT_UNTIL.isoformat(), reserve_seconds=GRADE_RESERVE)
        return 0
    return 3


def stage2_start():
    reserve_deadline = origin() + LIMIT - GRADE_RESERVE
    utc_seconds_left = (WAIT_UNTIL - utc()).total_seconds()
    start(2, min(utc_seconds_left, reserve_deadline - awake()))


def stage3():
    from lj1532_job import summary

    start(3, LIMIT)
    wait = read(OUT / "STAGE2.json")
    plan = local_plan()
    scale = load_grade_inputs(plan)
    initial = read(OUT / "STAGE1.json")["grades"]
    manifest = copy_files()
    for grade in initial.values():
        entry = grade["cell_record"]
        verify(entry, COPY / entry["path"])
        entry = grade["sealed_output"]
        if entry:
            verify(entry, COPY / Path(entry["path"]).relative_to(BULK))
    grades = dict(initial)
    if wait["status"] == "FINISHED":
        cell, = (row for row in plan["cells_in_launch_order"] if row["case"] == "31_fi0")
        grades["31_fi0"] = grade_cell(cell, read(OUT / "STAGE0.json")["plan"], scale)
        assert grades["31_fi0"] is not None
    result = summary(grades, plan)
    final = COPY / "RESULT.json"
    if final.is_file() and len(grades) == len(plan["cells_in_launch_order"]):
        assert read(final)["grade"] == result
    write(OUT / "BULK_MANIFEST.json", dict(manifest, regeneration=[
        "/Users/vycdev/eyeloop/venv/bin/python", "-B", "scripts/lg1546_grade.py", "copy"]))
    checkpoint("STAGE3", status="GRADED" if "31_fi0" in grades else "FI0_PENDING", grades=grades,
               verdict=result, copy_files=len(manifest["files"]), copy_bytes=manifest["bytes"],
               agrees_with_job_result=final.is_file() and "31_fi0" in grades,
               prior_scale31_censored=read(ROOT / plan["scale31_timings"]["path"])["measured_seconds"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("0", "1", "2-start", "2-poll", "3", "copy"))
    action = parser.parse_args().stage
    routines = {"0": stage0, "1": stage1, "2-start": stage2_start,
                "2-poll": stage2_poll, "3": stage3, "copy": copy_files}
    try:
        result = routines[action]()
    except Exception as error:
        checkpoint(f"ERROR_{action}", status="ERROR", detail=repr(error))
        raise
    return result if isinstance(result, int) else 0


if __name__ == "__main__":
    raise SystemExit(main())
