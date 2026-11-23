"""Dispatch the frozen solver without answers, then seal and grade each practice rung."""

import argparse
import os
from pathlib import Path
from time import sleep

from ft1578_runtime import Child, interruptible
from hp1668_runtime import (CLOSEOUT_RESERVE, EXTENSION_FLOOR, FREEZE, MIN_CORRECT, OUT, PANEL,
                            PILOT_CAP, ROOT, TIMER, UNIT_CAP, WORK, awake, begin, checkpoint,
                            committed, configure, free_disk, git, pin, read, remaining,
                            run_child, verify, verify_frozen, write)
from nj1606_common import grade, replay

SEARCH = WORK / "solver"
ASSETS = WORK / "assets"
PACKETS = OUT / "PACKETS.json"
POLICY = OUT / "PROTOCOL.json"


def commit_seal(path, message):
    import subprocess
    import sys

    if not git("diff", "--cached", "--name-only"):
        git("add", "--", path.relative_to(ROOT))
    assert git("diff", "--cached", "--name-only") == str(path.relative_to(ROOT))
    subprocess.run([sys.executable, "-B", "scripts/check_artifact_budget.py"], cwd=ROOT, check=True)
    git("diff", "--cached", "--check")
    git("commit", "-m", message)
    return committed(path)


def select_case(packet_path, search_path, language, output):
    from cl1466_engine import load_case
    from lg1603_worker import restrict
    from lr1434_score import Model
    import pf1474_select as c1
    from sc1409_replay_io import text_hash

    c1.ASSETS = ASSETS
    restrict([packet_path, search_path, output, output.with_suffix(".json.tmp"), Path(c1.GUARDS),
              *map(Path, c1.paths(language))])
    case = load_case(packet_path)
    case.lm, case.source_model = c1.paths(language)
    candidate = read(search_path)["certificate"]["witness"]
    physical = replay(read(packet_path), candidate, "L1249")
    text = candidate["plaintext"]
    model = Model(case)
    entry = dict(rank=1, flat=bytes(x for body in text for x in body), witness=candidate,
                 text_sha256=text_hash(text), old4=model.score(text, 4), S=model.score(text))
    pool = c1.Pool(packet_path, case, [entry], {})
    chosen, rule = c1.choose_c1(pool, c1.ranked(pool))
    write(output, dict(status="C1_PICK" if chosen else "C1_ABSTAIN", rule=rule, pool_size=1,
                       scores={k: entry[k] for k in ("old4", "S", "worst")},
                       candidate_sha256=entry["text_sha256"], physical=physical))


def launch(tag, packet, cap):
    packet_path, root_path = (ROOT / verify(packet[k])["path"] for k in ("packet", "root"))
    snapshot = SEARCH / f"{tag}.snapshot.json"
    assert not snapshot.exists(), f"Existing search snapshot requires review: {snapshot}"
    pilot_checkpoint = SEARCH / f"{tag}.unused-pilot.json"
    free_disk()
    return Child("sp1665_worker.py",
                 lambda started: (packet_path, root_path, FREEZE, TIMER, snapshot, pilot_checkpoint,
                                  started, cap, os.getpid(), packet["supplied"]),
                 SEARCH / f"{tag}.log", cap)


def decision(tag, packet, timing, *, control):
    snapshot = SEARCH / f"{tag}.snapshot.json"
    raw = read(snapshot) or {}
    status = raw.get("status")
    if timing["watchdog"] == "time" and status in (None, "RUNNING", "TIME_CAP"):
        status = "TIME_CAP"
    elif timing["watchdog"] == "memory":
        status = "MEMORY_CAP"
    elif timing["watchdog"] or timing["returncode"] != 0:
        status = "ERROR"
    elif status not in {"TIME_CAP", "REPLAY", "PREFIX_EXHAUSTED"}:
        status = "ERROR"

    answer_free = dict(status=status, solver_status=raw.get("status"), packet=packet["packet"],
                       search_seal=pin(snapshot) if raw else None, timing=timing,
                       log=pin(SEARCH / f"{tag}.log"), counters={k: raw[k] for k in
                           ("root_total", "root_closed", "root_open", "root_solved", "leaf_closed",
                            "leaf_open", "leaf_solved", "unreadable", "sat", "elapsed") if k in raw})
    if status == "REPLAY":
        answer_free["witness_awake_s"] = raw["certificate"]["seconds"]
        if control:
            path = SEARCH / f"{tag}.c1.json"
            cap = min(30, remaining() - CLOSEOUT_RESERVE)
            if cap <= 0:
                answer_free["status"] = "C1_NOT_RUN_TIME"
                return answer_free
            run = run_child("hp1668_run.py", ("c1", ROOT / packet["packet"]["path"], snapshot,
                                               packet["language"], path), f"{tag}-C1", cap, SEARCH)
            scored = read(path)
            answer_free["c1_timing"] = run
            if run["returncode"] or run["watchdog"] or not scored:
                answer_free["status"] = "C1_ERROR"
            else:
                answer_free.update(status=scored["status"], c1=scored, c1_seal=pin(path))
    return answer_free


def dispatch(tags, manifest, cap, stage, control_tags=(), workers=2):
    decisions, active = {}, {}
    todo = iter(tags)
    next_tag = next(todo, None)
    try:
        while next_tag is not None or active:
            while next_tag is not None and len(active) < workers:
                tag = next_tag
                next_tag = next(todo, None)
                packet = manifest["inputs"][tag]
                saved = SEARCH / f"{tag}.decision.json"
                earlier = read(saved)
                if earlier:
                    assert earlier["packet"] == packet["packet"]
                    if earlier.get("search_seal"):
                        verify(earlier["search_seal"])
                    decisions[tag] = earlier
                elif remaining() < cap + CLOSEOUT_RESERVE + 5:
                    decisions[tag] = dict(status="SKIPPED_TIME", packet=packet["packet"],
                                          remaining_awake_s=round(remaining(), 3))
                else:
                    active[tag] = launch(tag, packet, cap)
                    print(tag, "started", flush=True)
            for tag, child in list(active.items()):
                timing = child.poll("threads" if child.peak_threads > 1 else None)
                if timing is None:
                    continue
                del active[tag]
                row = decision(tag, manifest["inputs"][tag], timing, control=tag in control_tags)
                write(SEARCH / f"{tag}.decision.json", row)
                decisions[tag] = row
                write(SEARCH / f"{stage}.progress.json", dict(decisions=decisions))
                print(tag, row["status"], round(timing["awake_seconds"], 3), flush=True)
            if active and (next_tag is None or len(active) == workers):
                sleep(0.4)
    finally:
        for child in active.values():
            if child.result is None:
                child.poll("interrupted")
    return decisions


def grade_stage(path, manifest):
    commit = committed(path)
    sealed = read(path)
    grades = {}
    for tag, decision_row in sealed["decisions"].items():
        status = decision_row["status"]
        if status in {"C1_PICK", "C1_ABSTAIN", "PREFIX_EXHAUSTED"} and tag.endswith("-shuffle"):
            grades[tag] = dict(outcome=status, silent=status in {"C1_ABSTAIN", "PREFIX_EXHAUSTED"})
        elif status == "REPLAY" and not tag.endswith("-shuffle"):
            packet, raw = (read(ROOT / verify(decision_row[k])["path"])
                           for k in ("packet", "search_seal"))
            label = tag.rsplit("-", 1)[0]
            answer = read(ROOT / verify(manifest["answers"][label])["path"])
            result = grade(packet, answer, raw["certificate"]["witness"], "L1249")
            qualify = result["correct"] >= MIN_CORRECT and result["ciphertext_equivalent"]
            for name in ("reset_edits", "move_edits"):
                result.pop(name)
            grades[tag] = dict(outcome="READ" if qualify else "REPLAY_BELOW_THRESHOLD",
                               qualifies=qualify, **result)
        else:
            grades[tag] = dict(outcome=status)
    return commit, grades


def seal_stage(stage, tags, manifest, cap, *, workers):
    path = OUT / f"{stage}_DECISIONS.json"
    if path.exists():
        committed(path)
        return path
    decisions = dispatch(tags, manifest, cap, stage,
                         control_tags=[tag for tag in tags if tag.endswith("-shuffle")], workers=workers)
    path = checkpoint(f"{stage}_DECISIONS", status="SEALED", decisions=decisions, order=tags,
                      frozen_packet_commit=committed(PACKETS))
    commit_seal(path, f"Seal step 1668 {stage.lower()} practice decisions")
    return path


def panel(stage, labels, rung, manifest):
    destination = OUT / f"{stage}.json"
    if destination.exists():
        return read(destination)
    begin(stage)
    plants = [f"{label}-{rung}" for label in labels]
    shuffles = [f"{label}-shuffle" for label in plants]
    path = seal_stage(stage, plants + shuffles, manifest, UNIT_CAP, workers=2)
    commit, grade_rows = grade_stage(path, manifest)
    reads = [p for p in plants if grade_rows[p].get("qualifies")]
    silence = [s for s in shuffles if grade_rows[s].get("silent")]
    passed = len(reads) >= 3 and len(silence) == len(shuffles) == 4
    checkpoint(stage, status="PASS" if passed else "DID_NOT_PASS", supplied=rung,
               decision_receipt=pin(path), decision_commit=commit, grades=grade_rows,
               read_count=len(reads), silent_count=len(silence), dispatched_plants=len(plants),
               scheduled_controls=len(shuffles), qualifying_reads=reads, silent_shuffles=silence,
               omitted_english=not any(label.startswith("en") for label in labels))
    return read(destination)


def run():
    configure()
    interruptible()
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    manifest = read(PACKETS)
    assert verify(manifest["protocol"]) == pin(POLICY)
    assert committed(POLICY) == manifest["pre_generation_commit"]
    assert committed(PACKETS)
    pins = verify_frozen()
    verify(pins["native_timer"], TIMER)
    for spec in manifest["dependencies"]["selector"]:
        verify(spec)
    if not (OUT / "STAGE1.json").exists():
        begin("STAGE1")
        path = seal_stage("STAGE1", ["pilot-en-960"], manifest, PILOT_CAP, workers=1)
        commit, grades = grade_stage(path, manifest)
        pilot = grades["pilot-en-960"]
        checkpoint("STAGE1", status="PASS" if pilot.get("qualifies") else "STOP",
                   grade=pilot, decision_commit=commit, decision_receipt=pin(path))
    passed = read(OUT / "STAGE1.json")["status"] == "PASS"
    stage2 = panel("STAGE2", PANEL if passed else PANEL[2:], 960, manifest)
    if (OUT / "STAGE3.json").exists():
        return
    if stage2["status"] != "PASS":
        checkpoint("STAGE3", status="SKIPPED", reason="960-letter panel did not pass")
    elif remaining() < EXTENSION_FLOOR:
        checkpoint("STAGE3", status="SKIPPED_TIME", reason="Less than 50 awake minutes remained after Stage 2")
    else:
        panel("STAGE3", PANEL, 899, manifest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("run")
    c1 = commands.add_parser("c1")
    for name in ("packet", "search"):
        c1.add_argument(name, type=Path)
    c1.add_argument("language", choices=("en", "fi"))
    c1.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.command == "c1":
        select_case(args.packet, args.search, args.language, args.output)
    else:
        run()
