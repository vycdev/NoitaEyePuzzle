"""Run and publish the sealed 800-letter v6 puzzle decisions in frozen order."""

import argparse
from functools import partial
import os
from pathlib import Path
from random import Random
import stat
import sys

import c57_1734_run as runtime
import c57_1734_study as study
from c57_1732_run import frozen_context
from ft1578_runtime import ROOT, Child, awake, environment, free_disk, interruptible, pin, read, utc, verify, write
from hf1715_run import match_commit
from hl1712_run import witness
import l57_1729_panel as publication
import l57_1729_run as ladder
from nj1606_common import check_packet, mask, replay
from s57_1738_worker import VAULT, WORK
from sc1409_replay_io import text_hash

OUT = ROOT / "results/sealed57_800_1738_20261124"
START = OUT / "START.json"
PRECHECK = OUT / "STAGE0.json"
RUN = OUT / "RUN.json"
HIST = runtime.OUT
FREEZE = HIST / "SEALED_800_FREEZE.json"
INPUTS = HIST / "SEALED_800_INPUTS.json"
INTAKE = VAULT.parent.parent / "sealed-800-intake.json"
REV = "a05dc5a45dd8e7e57652148e2dc3b98a1a57de1b"
FREEZE_COMMIT = "eb65fbef08e24fc60179dc768775bcb839638eb6"
INPUT_COMMIT = "727844165"
ORDER = ("en0", "fi0", "en-shuffle", "fi-shuffle", "en1", "fi1")
HARD = 14400
RESERVE = 1500


def start_clock(path):
    start = read(path)
    if start is None:
        start = dict(start_utc=utc(), start_awake=awake(), clock="CLOCK_UPTIME_RAW",
                     hard_awake_seconds=HARD, free_bytes=free_disk())
        write(path, start)
    return start["start_awake"]


def checkpoint(path, **fields):
    return ladder.checkpoint(path.stem, **fields)


def worker(entry, args, log, cap):
    assert entry == "c57_1734_exec.py"
    return Child("s57_1738_worker.py", args, log, cap)


def setup(session):
    for directory in (OUT, WORK / "runs", WORK / "tmp"):
        directory.mkdir(parents=True, exist_ok=True)
    environment(WORK / "tmp")
    interruptible()
    start = start_clock(START if session == 1 else OUT / f"SESSION{session}_START.json")
    ladder.WORK, ladder.OUT, ladder.TMP, ladder.RUNS = WORK, OUT, WORK / "tmp", WORK / "runs"
    ladder.HARD = HARD
    ladder.hard_end = lambda: start + HARD
    runtime.WORK, runtime.TMP, runtime.Child = WORK, ladder.TMP, worker
    return start


def load_contract():
    match_commit(FREEZE_COMMIT, FREEZE)
    match_commit(INPUT_COMMIT, INPUTS)
    freeze, intake = read(FREEZE), read(INPUTS)
    assert freeze["revision"] == REV and tuple(freeze["ordering"]) == ORDER
    assert freeze["status"] == "FROZEN_BEFORE_DRAWS" and freeze["workers"] == 1
    assert intake["status"] == "COMMITTED_WITHOUT_SOLVER_RUNS" and intake["solver_runs"] == 0
    assert freeze["cards"] == intake["cards"] == 57
    assert freeze["supplied"] == intake["supplied"] == 800
    assert freeze["cuts"] == intake["cuts"] and intake["protocol_commit"] == FREEZE_COMMIT
    assert study.RULE == ROOT / verify(freeze["rule"])["path"]
    match_commit(REV, study.RULE)
    rule = read(study.RULE)
    assert rule["caps"] == freeze["caps"] and rule["variant"] == "reset-suffix-interleave"
    return freeze, intake, rule


def tag(label):
    return publication.goal(label, rung=800)


def pair(intake, label):
    specs = intake["inputs"][tag(label)]
    paths = ladder.pair_of(specs)
    assert paths == tuple(VAULT.parent / "solver" / f"{tag(label)}.{kind}.json"
                          for kind in ("packet", "root"))
    return paths


def precheck(start):
    from dt1568_prepare import make_context
    from fm1577_common import LENGTHS

    limit = start + 900
    checkpoint(OUT / "STAGE0_START.json", status="RUNNING", deadline_awake=limit, free_bytes=free_disk())
    freeze, intake, rule = load_contract()
    assert frozen_context()["caps"] == freeze["caps"]
    assert not publication.git("diff", "--name-only", "--diff-filter=CDMRTUXB", REV, "--", "scripts",
                               capture=True).stdout.strip(), "An inherited script differs from the frozen revision"
    for item in rule["code"]:
        match_commit(REV, ROOT / verify(item)["path"])
    for item in (rule["memory"], rule["order_library"]):
        verify(item)
    assert ROOT / rule["memory"]["path"] == runtime.GUARD
    assert ROOT / rule["order_library"]["path"] == runtime.ROWS

    assert set(intake["inputs"]) == {tag(label) for label in ORDER}
    for label in ORDER:
        packet_path, root_path = pair(intake, label)
        packet = read(packet_path)
        check_packet(packet, 57)
        assert [sum(x is not None for x in body) for body in packet["crib"]] == freeze["cuts"]
        assert read(root_path)["root_consistent"]
    for spec in intake["sources"].values():
        verify(spec["body"])

    # The original intake records were produced before the evaluator was locked.
    # Compare those records and their Git commitment without entering the vault.
    local = read(INTAKE)
    assert all(intake[field] == value for field, value in local.items())
    commits = intake["commitments"]
    assert set(commits) == {tag(label) for label in ORDER if not label.endswith("-shuffle")}
    for label, spec in commits.items():
        assert ROOT / spec["path"] == VAULT / f"{label}.answer.json"
        assert len(bytes.fromhex(spec["sha256"])) == 32 and spec["bytes"] > 0
    assert ROOT / intake["evaluator_checks"]["path"] == VAULT / "checks.json"
    assert stat.S_IMODE(VAULT.stat().st_mode) == 0 and not os.access(VAULT, os.X_OK)

    limit_file = ladder.output("limits")
    limits_run = runtime.launch("l57_1729_worker.py", ("limits", limit_file), "limits", 12, limit)
    runtime.check_worker(limits_run)
    limits = read(limit_file)
    oversized = runtime.launch("l57_1729_worker.py", ("over-limit",), "over-limit", 12, limit)
    assert not oversized["watchdog"]
    assert ((limits["allocation_guard_mib"] == 5120 and oversized["returncode"] == 86) or
            (limits["address_space"] == [5 << 30] * 2 and oversized["returncode"] != 0))

    seed = 1738057800
    rng = Random(seed)
    readers = [57 * x // 27 for x in range(27)]
    model = make_context(readers)
    key, _ = model["keygen"](seed, 57)
    key["plaintext"] = [[rng.randrange(27) for _ in range(length)] for length in LENGTHS]
    ciphertext = model["encrypt"](key["plaintext"], key, 57)
    packet = dict(n=57, a=27, sites=readers, names=[], moves=[[0, list(range(57))]],
                  crib=key["plaintext"], ciphertext=ciphertext)
    fresh = replay(mask(packet, freeze["cuts"]), key, "L1249")
    assert model["decrypt"](ciphertext, key, 57) == key["plaintext"]
    assert awake() < limit
    checkpoint(PRECHECK, status="PASS", freeze=pin(FREEZE), input_commitments=pin(INPUTS),
               code_revision=REV, rule=freeze["rule"], original_intake=pin(INTAKE),
               packet_root_pairs=6, evaluator_commitment_records=commits,
               evaluator_checks_commitment=intake["evaluator_checks"], evaluator_opens=0,
               evaluator_locked=True, memory=rule["memory"], limits=limits,
               limits_run=limits_run, oversized=oversized, round_trip=fresh | dict(seed=seed))
    return freeze


def decision_path(label):
    return OUT / f"DECISION_{label}.json"


def publish_run(freeze):
    if not RUN.exists():
        checkpoint(RUN, status="BLIND_RUN_FROZEN", revision=REV, freeze_commit=FREEZE_COMMIT,
                   inputs_commit=INPUT_COMMIT, freeze=pin(FREEZE), commitments=pin(INPUTS),
                   rule=freeze["rule"], budgets=freeze["caps"],
                   supplemental_awake_caps=dict(handoff=60, reset_names=180, v6_order=160),
                   proposal_starts=16, case_order=ORDER, workers=1, success=freeze["success"],
                   session_rule="Reserve 1,500 awake seconds for closeout. If the next case cannot "
                   "finish within the remaining search time, publish a session checkpoint with exact "
                   "resume commands. Continue in lane 3 with the same freeze. Grade only after all "
                   "six blind decisions have been pushed.",
                   shuffle_rule="Reuse each matched parent's supplied-prefix proposal and revise "
                   "its menu against the shuffle suffix. Allocate all 180 awake seconds.",
                   evaluator_opens=0)
    return publication.publish("Record the frozen 800-letter 57-card blind run", RUN, START,
                               OUT / "STAGE0_START.json", PRECHECK, WORK / ".gitignore",
                               Path(__file__).resolve(), ROOT / "scripts/s57_1738_worker.py")


def seal(label, intake, rule, caps, end):
    current = tag(label)
    paths = pair(intake, label)
    packet = read(paths[0])
    if label.endswith("-shuffle"):
        parent_label = label[:2] + "0"
        parent = tag(parent_label)
        parent_pick = read(ladder.output(parent + ".v3-selection"))
        assert parent_pick and publication.confirm(decision_path(parent_label))
        selected = study.revisions(current, paths, parent_pick, rule, end)
        search = study.null(parent, pair(intake, parent_label), paths, selected, caps, end)
        local = search["local"]
        trial = read(ladder.file_of(local))
        searches = dict(shuffle=publication.search_receipt(trial))
        assert trial["timing"]["cap_awake_seconds"] == caps["shuffle"]
        key = read(ladder.file_of(trial["raw"]))["key"] if trial["status"] == "LEGAL_KEY" else None
        route = "shuffle" if key is not None else None
        costs = dict(proposal=0, order=selected["menu"]["timing"]["cpu_seconds"],
                     shuffle=trial["timing"]["cpu_seconds"])
        selected_path = ladder.output(current + ".v6-selection")
    else:
        base = study.select(current, paths, caps, end)
        selected = study.revisions(current, paths, base, rule, end)
        trial, local = study.solve(current, paths, selected, caps, end)
        searches = dict(engine=publication.search_receipt(trial["primary"]),
                        repair=publication.search_receipt(trial.get("repair")))
        if "repair" in trial:
            assert trial["repair"]["timing"]["cap_awake_seconds"] == caps["repair"]
        route, key = witness(trial)
        timing = study.search_cost(trial)
        costs = dict(proposal=study.proposal_cost(base), **{k: timing[k] for k in ("engine", "repair", "order")})
        selected_path = ladder.output(current + ".v6-selection")

    if key is None:
        assert all(row["status"] in {"TIME_CAP", "PROVED_KEYLESS", "UNRUN"} for row in searches.values())
        status = "TIME_CAP" if any(row["status"] == "TIME_CAP" for row in searches.values()) else "PROVED_KEYLESS"
        certificate = None
    else:
        status = "LEGAL_KEY"
        exact = replay(packet, key, "L1249")
        certificate = dict(key={k: key[k] for k in ("q", "T")}, replay=exact,
                           text_sha256=text_hash(key["plaintext"]))
    checkpoint(decision_path(label), status=status, case=label, tag=current,
               packet=intake["inputs"][current]["packet"], root=intake["inputs"][current]["root"],
               route=route, certificate=certificate, searches=searches, selection=pin(selected_path),
               proposal=selected["proposal"], first=selected["first"], local_decision=local,
               supplied_replay=selected["prefix_hits"], cpu_seconds=costs,
               total_cpu_seconds=round(sum(costs.values()), 3), evaluator_opens=0)


def run(session):
    start = setup(session)
    session_path = OUT / f"SESSION{session}.json"
    if session_path.exists():
        return publication.publish("Publish the sealed 57-card session checkpoint", session_path)
    if session > 1:
        previous = OUT / f"SESSION{session - 1}.json"
        assert read(previous)["status"] == "SESSION_SPLIT"
        publication.confirm(previous)
    if not PRECHECK.exists():
        try:
            precheck(start)
        except Exception as exc:
            checkpoint(PRECHECK, status="FAIL", reason=f"{type(exc).__name__}: {exc}", evaluator_opens=0)
            raise
    assert read(PRECHECK)["status"] == "PASS"
    freeze, intake, rule = load_contract()
    run_commit = publish_run(freeze)
    caps = runtime.bind()
    assert caps == freeze["caps"]
    end = ladder.hard_end() - RESERVE
    stage = OUT / f"STAGE1_SESSION{session}_START.json"
    if not stage.exists():
        checkpoint(stage, status="RUNNING", run_commit=run_commit, deadline_awake=end, free_bytes=free_disk())
    commits = {}
    reason = None
    for label in ORDER:
        path = decision_path(label)
        if not path.exists():
            free_disk()
            needed = publication.single_case_limit(label, caps) + 160
            if end - awake() < needed:
                reason = f"{label} needs {needed} awake seconds to cover all remaining frozen subcaps and overhead"
                break
            print(f"Starting {label} with {end - awake():.1f} awake seconds before closeout", flush=True)
            try:
                seal(label, intake, rule, caps, end)
            except TimeoutError as exc:
                reason = str(exc)
                break
        first_commit_files = [stage, Path(__file__).resolve()] if label == ORDER[0] else []
        commits[label] = publication.publish(f"Seal the 800-letter 57-card {label} decision",
                                             path, *first_commit_files)
        print(f"Pushed {label} {commits[label]} {read(path)['status']}", flush=True)
    pending = [label for label in ORDER if label not in commits]
    assert stat.S_IMODE(VAULT.stat().st_mode) == 0
    command = f"{sys.executable} -B scripts/s57_1738_run.py --session {session + 1}"
    checkpoint(session_path, status="SESSION_SPLIT" if pending else "ALL_SIX_PUSHED",
               run_commit=run_commit, decision_commits=commits, pending=pending,
               evaluator_opens=0, evaluator_locked=True, reason=reason,
               resume_commands=[f"cd {ROOT}", "git pull --rebase origin main", command] if pending else [],
               grade_command=f"{sys.executable} -B scripts/s57_1738_grade.py --session {session}")
    return publication.publish("Checkpoint the sealed 57-card 800-letter blind run", session_path, stage)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--session", type=int, default=1)
    run(parser.parse_args().session)
