"""Replay frozen Noita practice selectors and record the comparison checkpoints."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
RESULT = ROOT / "results/selectfi2_1422_20261118"
WORK = ROOT / "generated/sf1422"
OLD = Path("results/selectfi_1419_20261118")
FREEZE = "93d627285"
REPORT = "163515cce"
RULES = ("R2", "C1")

# The imported selector supplies its frozen one-thread numeric environment.
from sf1419_common import decide, load, returns
from sf1419_pools import longbudget

for variable in ("TMPDIR", "TEMP", "TMP", "XDG_CACHE_HOME"):
    os.environ[variable] = str(WORK / "tmp")


def save(path, value):
    temporary = WORK / f"{path.name}.tmp"
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")
    temporary.replace(path)


def checkpoint(label):
    start = load(RESULT / "START.json")
    now = datetime.now(timezone.utc)
    elapsed = (time.clock_gettime(time.CLOCK_UPTIME_RAW) - start["uptime_raw"]
               + start["conservative_initial_seconds"])
    row = dict(label=label, utc=now.isoformat(), awake_seconds=elapsed,
               free_bytes=shutil.disk_usage(ROOT).free)
    with (WORK / "clock.jsonl").open("a") as log:
        log.write(json.dumps(row) + "\n")
    if elapsed >= start["awake_limit_seconds"] or row["free_bytes"] < 6 * 2**30:
        raise RuntimeError(row)
    if now >= datetime.fromisoformat("2026-11-18T20:30:00+00:00"):
        raise RuntimeError(row)
    return row


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, timeout=30)


def pin_at(revision, relative):
    committed = git("show", f"{revision}:{relative}")
    current = (ROOT / relative).read_bytes()
    if committed != current:
        raise ValueError(f"{relative} differs from {revision}")
    return dict(path=str(relative), revision=revision, sha256=hashlib.sha256(current).hexdigest())


def rule_pins():
    freeze_paths = (OLD / "PROTOCOL.json", "scripts/lb1394_common.py", "scripts/lb1394_job.py",
                    "scripts/fg1412_grade.py", "scripts/gd1404_guard.py", "scripts/mc1383_run.py",
                    "results/select38_1403_20261118/SELECTION_FREEZE.json",
                    "results/guard38_1404_20261118/GUARD_THRESHOLDS.json")
    report_paths = ("scripts/sf1419_common.py", "scripts/sf1419_pools.py",
                    "scripts/sf1419_run.py", OLD / "STAGE2.json")
    return [pin_at(revision, path) for revision, paths in
            ((FREEZE, freeze_paths), (REPORT, report_paths)) for path in paths]


def replay():
    begin = checkpoint("Stage 0 replay begins")
    pins = rule_pins()
    stored = {(r["cohort"], r["case"], r["cutoff"]): r["grades"]
              for r in load(ROOT / OLD / "STAGE2.json")["rows"]}
    sample = {
        ("1389_en1", 1200), ("1389_en1", 14400), ("1389_en0", 14400),
        ("1389_fi1", 1200), ("1389_fi1", 3600), ("1389_fi1", 14400),
        ("1389_null_en0", 14400), ("fresh0_en", 1200), ("fresh1_en", 14400),
        ("1378_en1", 14400),
    }
    matched = []
    for pool in longbudget():
        if (pool.tag, pool.cutoff) not in sample:
            continue
        pool.annotate()
        picks, _ = decide(pool.rows, pool.packet, first=False)
        actual = returns({rule: picks[rule] for rule in RULES}, pool.packet, pool.family)
        expected = {rule: stored[pool.identity()][rule] for rule in RULES}
        if actual != expected:
            raise ValueError((pool.identity(), actual, expected))
        matched.append(dict(case=pool.tag, cutoff=pool.cutoff, decisions=actual))
    assert len(matched) == len(sample) == 10
    save(RESULT / "REPLAY.json", dict(begin=begin, end=checkpoint("Stage 0 replay complete"),
                                     pins=pins, matches=matched, per_rule=10))


def freeze():
    begin = checkpoint("Stage 1 freeze begins")
    checked = load(RESULT / "REPLAY.json")
    assert checked["per_rule"] == 10 and checked["pins"] == rule_pins()
    original = load(ROOT / OLD / "PROTOCOL.json")
    save(RESULT / "PROTOCOL.json", dict(
        step=1422, begin=begin, prior_protocol_commit=FREEZE, prior_implementation_commit=REPORT,
        rule_pins=checked["pins"], rules={name: original["rules"][name] for name in RULES},
        language="Use the packet's model language for the guard and floor, the same language "
                 "used for the native scores consumed by R2 and the fg1412 grader. "
                 "R2 receives precomputed scores and does not independently classify language. "
                 "For saved controls without a native packet, use the explicitly pinned model language.",
        scope="Re-score all 1419 rows; add the 13 previously unscored nonempty 1388/1396 pools, "
              "other saved distinct 1388/1396 full-size pool endpoints with known plants or matched nulls, "
              "1415 bankexact, 1416 clause practice including its proposals and checkpoints, and 1418 "
              "indexed practice/profile/control outputs. Keep saved time cutoffs and distinguish "
              "uncertified proposals, unrun stages, and missing witnesses. No puzzle solver.",
        inventory="Roster and file/receipt metadata may be checked in Stage 0. Hold out certificate "
                  "payloads and per-selection scoring until this protocol is published. Grade "
                  "correct-certificate presence when the payloads are first replayed under the freeze.",
        truth_removal="For each row with a correct certificate remove every certificate at or above "
                      "1007/1027. Where witnesses are missing, use only saved data or exact "
                      "logical bounds. Count a control resolved only when both rules are determined "
                      "on that input, with an exact false-accept/abstention determination.",
        grade=original["grade"], eligibility={
            "a": "Every matched null, old and new, makes C1 abstain.",
            "b": "Over 1419 pools, H, every truth-removal control and the 1404 hard negatives, "
                 "C1 makes no false accept that R2 does not also make on the same input.",
            "c": "At least 15 of the 20 unresolved 1419 truth-removal controls are resolved; "
                 "give the identity and reason for every remaining unresolved control.",
            "d": "C1 loses no R2 return.",
            "e": "H adds no Finnish false accept of any kind, including held-out truth-removal controls.",
        }, interpretation="Development evidence. This comparative bar was set after the 1419 results. "
                          "Pools H never scored in 1419 are the check against that reuse.",
        stage3="Amend only if every item passes and fg1412 remains unaccepted with no fresh output. "
               "Use four cutoffs at 1200, 3600, 7200 and 14400 seconds; preserve the gate criteria "
               "and report R2 in parallel."))
    save(RESULT / "FREEZE_CHECKPOINT.json", checkpoint("Stage 1 protocol written"))


def published():
    path = RESULT / "PROTOCOL.json"
    relative = path.relative_to(ROOT)
    assert git("show", f"origin/main:{relative}") == path.read_bytes()
    return git("log", "-1", "--format=%H", "origin/main", "--", str(relative)).decode().strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("replay", "freeze", "score"))
    stage = parser.parse_args().stage
    if stage == "score":
        from sf1422_score import score
        score()
    else:
        {"replay": replay, "freeze": freeze}[stage]()


if __name__ == "__main__":
    main()
