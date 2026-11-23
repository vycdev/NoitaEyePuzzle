"""Run the opened gates and, if they pass, seal the 37-card English panel."""

import argparse
import os
from pathlib import Path
from time import sleep

from ft1578_runtime import Child, interruptible, verify
from hp1668_run import commit_seal, select_case
from sn1674_preflight import (
    FREEZE, MANIFEST, OUT, RESERVE, ROOT, TIMER, WORK, awake, begin, checkpoint,
    configure, free_disk, pin, read, remaining, write,
)
from hp1668_runtime import committed
from nj1606_common import grade

OUTPUT = WORK / "solver"
EN = ("en0-960", "en1-960")
EN_SHUFFLES = tuple(f"{tag}-shuffle" for tag in EN)
PASS_SCORE = 1007
FROZEN_CAP = 1800


def make_paths(tag):
    return (OUTPUT / f"{tag}.snapshot.json", OUTPUT / f"{tag}.clauses.jsonl", OUTPUT / f"{tag}.log")


def launch(tag, packet, cap):
    packet_path, root_path = (ROOT / verify(packet[k])["path"] for k in ("packet", "root"))
    snapshot, clauses, log = make_paths(tag)
    if any(path.exists() for path in (snapshot, clauses, log)):
        raise FileExistsError(f"Existing {tag} artifacts require inspection")
    return Child("sn1674_worker.py",
                 lambda started: (packet_path, root_path, FREEZE, TIMER, snapshot, clauses,
                                  started, cap, os.getpid(), packet["supplied"]), log, cap)


def decision(tag, packet, timing):
    snapshot, clauses, log = make_paths(tag)
    raw = read(snapshot) or {}
    status = raw.get("status")
    if timing["watchdog"] == "time" and status in (None, "RUNNING", "TIME_CAP"):
        status = "TIME_CAP"
    elif timing["watchdog"] == "memory":
        status = "MEMORY_CAP"
    elif timing["watchdog"] or timing["returncode"] or status not in {"TIME_CAP", "REPLAY", "PREFIX_EXHAUSTED"}:
        status = "ERROR"

    counters = (
        "elapsed", "build_seconds", "partition_finished_s", "root_total", "root_closed", "root_open",
        "root_solved", "leaf_closed", "leaf_open", "leaf_solved", "proofs", "prefix_models", "sat",
        "unreadable_prefix_models", "prefix_models_per_awake_s", "prefix_model_extract_and_replay_s",
        "explanation_and_clause_s", "conflicts_by_depth",
    )
    result = dict(status=status, packet=packet["packet"], search_seal=pin(snapshot) if raw else None,
                  clause_log=pin(clauses) if clauses.exists() else None, log=pin(log), timing=timing,
                  counters={k: raw[k] for k in counters if k in raw}, profile=raw.get("profile"))
    if status == "REPLAY":
        result["witness_awake_s"] = raw["certificate"]["seconds"]
        if tag.endswith("-shuffle"):
            path = OUTPUT / f"{tag}.c1.json"
            if remaining() <= RESERVE + 30:
                return result | dict(status="C1_NOT_RUN_TIME")
            child = Child("sn1674_run.py", (
                "c1", ROOT / packet["packet"]["path"], snapshot, packet["language"], path,
            ), OUTPUT / f"{tag}.c1.log", 30)
            timing = child.wait()
            result["c1_timing"] = timing
            scored = read(path)
            if timing["returncode"] or timing["watchdog"] or not scored:
                result["status"] = "C1_ERROR"
            else:
                result.update(status=scored["status"], c1=scored, c1_seal=pin(path))
    return result


def dispatch(batch, manifest):
    """Wait for both owned workers to exit before any selector is launched."""
    batch = tuple(batch)
    assert 1 <= len(batch) <= 2
    if remaining() < max(cap for _, cap in batch) + RESERVE:
        return {tag: dict(status="SKIPPED_TIME", remaining_awake_s=round(remaining(), 3))
                for tag, _ in batch}
    active, finished = {}, {}
    try:
        for tag, cap in batch:
            active[tag] = launch(tag, manifest["inputs"][tag], cap)
            print(f"{tag} started with {cap} awake seconds", flush=True)
        while active:
            for tag, child in tuple(active.items()):
                timing = child.poll("threads" if child.peak_threads > 1 else None)
                if timing is not None:
                    finished[tag] = timing
                    del active[tag]
                    print(f"{tag} finished in {timing['awake_seconds']:.3f} s", flush=True)
            if active:
                sleep(0.4)
    finally:
        for child in active.values():
            if child.result is None:
                child.poll("interrupted")
    results = {}
    for tag, _ in batch:
        row = decision(tag, manifest["inputs"][tag], finished[tag])
        write(OUTPUT / f"{tag}.decision.json", row)
        results[tag] = row
    return results


def grade_decisions(rows, manifest):
    results = {}
    for tag, decision in rows.items():
        status = decision["status"]
        if tag.endswith("-shuffle"):
            results[tag] = dict(outcome=status, silent=status in {"PREFIX_EXHAUSTED", "C1_ABSTAIN"})
        elif status == "REPLAY":
            label = tag.removesuffix("-960")
            packet, snapshot = (read(ROOT / verify(decision[k])["path"]) for k in ("packet", "search_seal"))
            answer = read(ROOT / verify(manifest["answers"][label])["path"])
            result = grade(packet, answer, snapshot["certificate"]["witness"], "L1249")
            qualifies = result["correct"] >= PASS_SCORE and result["ciphertext_equivalent"]
            for field in ("reset_edits", "move_edits"):
                result.pop(field)
            results[tag] = dict(outcome="READ" if qualifies else "REPLAY_BELOW_THRESHOLD",
                                qualifies=qualifies, **result)
        else:
            results[tag] = dict(outcome=status)
    return results


def opened(name, batch, manifest):
    if (OUT / f"{name}.json").exists():
        return read(OUT / f"{name}.json")
    begin(name)
    rows = dispatch(batch, manifest)
    seal = f"{name}_DECISIONS"
    checkpoint(seal, status="SEALED", decisions=rows)
    grades = grade_decisions(rows, manifest)
    if name == "STAGE2A":
        passed = grades["fi0-960"]["outcome"] == "READ" and grades["fi0-960"].get("correct") == 1027
        passed &= grades["fi0-960-shuffle"]["outcome"] == "PREFIX_EXHAUSTED"
    else:
        passed = grades["pilot-en-960"].get("qualifies", False)
        passed &= grades["fi1-960-shuffle"]["outcome"] == "PREFIX_EXHAUSTED"
    return checkpoint(name, status="PASS" if passed else "STOP",
                      decision_receipt=pin(OUT / f"{seal}.json"), grades=grades)


def record_freeze(manifest):
    path = OUT / "FREEZE.json"
    assert not path.exists()
    checkpoint("FREEZE", status="FROZEN_BEFORE_SEALED_SEARCH", cards=37, known=960,
               inherited_split=pin(FREEZE), release_manifest=pin(MANIFEST),
               inherited_decoder=read(OUT / "STAGE0.json")["frozen"]["historical_decoder"],
               scripts=[pin(ROOT / f"scripts/sn1674_{name}.py") for name in ("replay", "worker", "run")],
               opened_decisions=[pin(OUT / f"STAGE2{part}_DECISIONS.json") for part in ("A", "B")],
               inputs={k: manifest["inputs"][k] for k in (*EN, *EN_SHUFFLES,
                       "fi0-960", "fi0-960-shuffle", "fi1-960", "fi1-960-shuffle")},
               answer_commitments=manifest["answers"], awake_cap_per_case=FROZEN_CAP, workers=2,
               rule="First legal replay. Failure uses selected arc cells from the first failing message "
                    "through its first failed hidden read, anchored at a known or certified emission. "
                    "Reuse the FI0 read from the stricter 900-second cap and the two opened 1,800-second shuffles.",
               read_rule="At least 1,007 correct and nine exact independent replays, with all differences "
                         "certified by legal ciphertext equivalence. At least three qualifying plants.",
               shuffle_rule="All four must exhaust the partition or receive C1 abstention on their first "
                            "legal replay. Caps and skips are unresolved.",
               scope="Two opened Finnish plants and two sealed English plants. Synthetic practice only.")
    return commit_seal(path, "Freeze step 1674 sealed 37-card practice protocol")


def sealed(manifest):
    begin("STAGE3")
    freeze_commit = record_freeze(manifest)
    rows = dispatch(((tag, FROZEN_CAP) for tag in EN), manifest)
    # Reserve the complete Finnish plant cap before launching optional shuffles.
    if remaining() < 2 * FROZEN_CAP + RESERVE:
        rows.update({tag: dict(status="SKIPPED_TIME", remaining_awake_s=round(remaining(), 3))
                     for tag in EN_SHUFFLES})
    else:
        rows.update(dispatch(((tag, FROZEN_CAP) for tag in EN_SHUFFLES), manifest))
    rows.update(dispatch((("fi1-960", FROZEN_CAP),), manifest))
    for stage, tags in (("STAGE2A", ("fi0-960", "fi0-960-shuffle")), ("STAGE2B", ("fi1-960-shuffle",))):
        carry = read(OUT / f"{stage}_DECISIONS.json")["decisions"]
        rows.update({tag: carry[tag] for tag in tags})
    checkpoint("STAGE3_DECISIONS", status="SEALED", decisions=rows, freeze_commit=freeze_commit)
    decision_path = OUT / "STAGE3_DECISIONS.json"
    decision_commit = commit_seal(decision_path, "Seal step 1674 practice decisions before grading")
    assert committed(decision_path) == decision_commit
    grades = grade_decisions(rows, manifest)
    reads = sum(row.get("qualifies", False) for row in grades.values())
    silent = sum(row.get("silent", False) for row in grades.values())
    checkpoint("STAGE3", status="PASS" if reads >= 3 and silent == 4 else "DID_NOT_PASS",
               decision_receipt=pin(decision_path), decision_commit=decision_commit, grades=grades,
               qualifying_reads=reads, silent_shuffles=silent, opened_finnish=True,
               english_revealed=[tag for tag in EN if rows[tag]["status"] == "REPLAY"])


def run():
    configure()
    OUTPUT.mkdir(exist_ok=True)
    interruptible()
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    preflight = read(OUT / "STAGE0.json")
    verify(preflight["manifest"])
    manifest = read(MANIFEST)
    for name in ("freeze", "native_sat", "historical_decoder"):
        verify(preflight["frozen"][name])
    for spec in (preflight["bridge"], *preflight["frozen"]["scripts"], *preflight["selector"]):
        verify(spec)
    first = opened("STAGE2A", (("fi0-960-shuffle", 1800), ("fi0-960", 900)), manifest)
    if first["status"] != "PASS":
        checkpoint("STAGE2B", status="SKIPPED", reason="FI0 opened gate did not pass")
        checkpoint("STAGE3", status="SKIPPED", reason="FI0 opened gate did not pass")
        return
    second = opened("STAGE2B", (("pilot-en-960", 2400), ("fi1-960-shuffle", 1800)), manifest)
    if second["status"] != "PASS":
        checkpoint("STAGE3", status="SKIPPED", reason="Opened English pilot or FI1 shuffle did not pass")
        return
    sealed(manifest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("run")
    selector = commands.add_parser("c1")
    selector.add_argument("packet", type=Path)
    selector.add_argument("search", type=Path)
    selector.add_argument("language", choices=("en", "fi"))
    selector.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.command == "c1":
        select_case(args.packet, args.search, args.language, args.output)
    else:
        run()
