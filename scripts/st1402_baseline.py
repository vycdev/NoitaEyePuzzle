"""Observe the exact planted path under the archived search order."""
import hashlib
import json
import subprocess
import sys

from st1402_check import PAST, collect, kill_and_reap
from st1402_run import (
    FRESH, HIST, RESULTS, ROOT, WORK, checkpoint, input_pair, output, packet,
    pin, puzzle, read, run, suffix, verify_pin,
)

TARGETS = (("1398", "en1"), ("1393", "fi1"))
IGNORED = ("truth", "truth_rank", "truth_depth", "truth_decided", "truth_priority", "legal_rows")


def build():
    source = (WORK / "sweep.cpp").read_text()
    original = "auto it=use_sweep?sweep.select(frontier,expanded):prev(frontier.end());"
    assert source.count(original) == 1
    source = source.replace(original, "auto it=prev(frontier.end());")
    before = '   if(expansion_limit&&expanded>=expansion_limit){status="NODE_LIMIT";return;}'
    assert source.count(before) == 1
    source = source.replace(before, before + '''
   if(tracker&&expanded&&queued_planted<0){status="OBSERVATION_DONE";return;}
''')
    path = WORK / "frozen_observer.cpp"
    path.write_text(source)
    program = WORK / "frozen_observer"
    run("build_frozen_observer", ["clang++", "-O3", "-std=c++17", "-Wno-deprecated-declarations",
                                "-I", ROOT / "scripts", path, "-o", program], 45)
    return program, pin(path)


def archive(step, case):
    if step == "1398":
        files = read(FRESH / f"SEAL_{case}.json")["files"]
    else:
        manifest = read(HIST / "BULK_MANIFEST.json")
        files = [row for items in manifest.values() if isinstance(items, list)
                 for row in items if isinstance(row, dict) and "path" in row]
    segment = f"/{case}.json.expansions.jsonl" if step == "1398" else "/decode_fi1_1200.json.expansions.jsonl"
    entry, = [p for p in files if p["path"].endswith(segment)]
    return verify_pin(entry)


def confirm_prefix(actual, expected):
    count = 0
    digest = hashlib.sha256()
    with actual.open("rb") as left, expected.open("rb") as right:
        for line in left:
            assert line.endswith(b"\n")
            current, reference = json.loads(line), json.loads(right.readline())
            for key in IGNORED:
                current.pop(key)
                reference.pop(key)
            assert current == reference, (count, current, reference)
            count += 1
            digest.update(line)
    assert count > 0
    return dict(records=count, observed_sha256=digest.hexdigest())


def main(targets):
    scope = "_".join(f"{step}_{case}" for step, case in targets)
    checkpoint(f"BASELINE_START_{scope}",
               scope="Original queue order with observer-only early stop after planted-path closure")
    observer_path = WORK / "frozen_observer"
    source_path = WORK / "frozen_observer.cpp"
    observer, source_pin = (observer_path, pin(source_path)) if observer_path.exists() else build()
    jobs = []
    try:
        remaining = (read(RESULTS / "START.json")["start_awake"] +
                     read(RESULTS / "STAGE2_START.json")["awake_seconds"] + 3000 - puzzle.awake())
        cap = int(min(900, remaining - 70))
        assert cap > 0
        for step, case in targets:
            source, key = input_pair(FRESH if step == "1398" else PAST, case)
            tag = f"baseline_{step}_{case}"
            path = packet(tag, source, cap, tracker=read(key))
            log = (WORK / "tmp" / f"{tag}.log").open("w")
            try:
                child = subprocess.Popen([observer, path, output(tag), "--subtree-sweep"],
                                         cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
            finally:
                log.close()
            jobs.append(dict(step=step, case=case, tag=tag, cap=cap, child=child, started=puzzle.awake()))
        collected = collect(jobs, puzzle.awake() + cap + 15)
    finally:
        for job in jobs:
            kill_and_reap(job)
    for job in collected:
        step, case, tag = (job[k] for k in ("step", "case", "tag"))
        entry = archive(step, case)
        result = read(output(tag))
        tracking = read(suffix(tag, "sweep.json"))
        prefix = confirm_prefix(suffix(tag, "expansions.jsonl"), ROOT / entry["path"])
        closed = (result["status"] == "OBSERVATION_DONE" and tracking["queued_planted"] == -1
                  and not tracking["interrupted_planted"])
        checkpoint(f"BASELINE_{step}_{case}", depth=tracking["deepest_planted"],
                   bound="exact" if closed else "lower",
                   basis="Archived prefix replay with the same queue until planted path closed" if closed
                         else "Archived prefix replay observed through the diagnostic time cap",
                   observer=pin(observer), source=source_pin, archive=entry,
                   prefix=prefix, tracking=tracking, nodes=result["expanded"], elapsed_seconds=result["elapsed_seconds"],
                   native_status=result["status"], pid=job["child"].pid)
    entries = [f"{step}_{case}" for step, case in TARGETS]
    if all((RESULTS / f"BASELINE_{entry}.json").exists() for entry in entries):
        checkpoint("BASELINE", status="COMPLETE", cases=entries)


if __name__ == "__main__":
    selected = set(sys.argv[1:])
    targets = tuple((step, case) for step, case in TARGETS
                    if not selected or f"{step}_{case}" in selected)
    assert targets
    main(targets)
