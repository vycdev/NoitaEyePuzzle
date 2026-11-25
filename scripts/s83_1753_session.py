"""Verify the sealed 720-letter practice handoff and run its two blind cases."""
import argparse
import sys

from ft1578_runtime import awake, environment, free_disk, interruptible, pin, read, write
from s83_1739_panel import ORDER, PLANTS
from s83_1739_work import proposal_signature
from s83_1749_checks import FREEZE_PATH, OUT, WORK, audit_freeze, checkpoint, deadline, footprint_controls
from s83_1749_run import Runner
from se1731_panel import checked, confirm_pushed, git, publish
import sh1723_run as frozen

SESSION = 2
CLOCK = OUT / "SESSION2_START.json"
STAGE0 = OUT / "STAGE2_SESSION2_START.json"
STAGE1 = OUT / "SESSION2_STAGE2.json"
PROTOCOL = OUT / "SEALED_PROTOCOL.json"
INTAKE = OUT / "SEALED_INPUTS.json"
HANDOFF = OUT / "STAGE2.json"
PREFIXES = ("5afb16cb6", "48e2f57ac", "a81d828ad", "07f04a954", "357577b29", "9d2410731")
EN_PROPOSAL = "94af6b068fce715bf626a027a70a75263015f1dd3ae5e0c9c5f17cf5000ac2de"
EN_STARTS = "7c9a4f924f488d276e71ab80af3ab2ff2b1d7e009afd34a351bc25f63e12633e"


def decision_path(tag):
    return OUT / f"DECISION_{tag}.json"


def require_time(allocation=0):
    if awake() + allocation >= deadline(SESSION):
        raise TimeoutError("The 9,000-second awake limit cannot fit this stage")


def commitments(intake):
    return intake["answer_commitments"] | {"seeds": intake["private_seed_commitment"]}


def decisions_pushed(intake, intake_commit, order):
    votes, rows = {}, {}
    for tag in order:
        path = decision_path(tag)
        row = read(path)
        assert row["case"] == tag and row["prior_case_commits"] == votes, tag
        assert row["intake_commit"] == intake_commit and row["evaluator_answer_reopens"] == 0, tag
        assert all(row[k] == intake["inputs"][tag][k] for k in ("packet", "root")), tag
        votes[tag], rows[tag] = confirm_pushed(path), row
    return votes, rows


def stage0(start_utc, start_awake):
    assert not STAGE0.exists() and not CLOCK.exists()
    write(CLOCK, dict(start_utc=start_utc, start_awake=start_awake, hard_awake_seconds=9000,
                      clock="CLOCK_UPTIME_RAW"))
    evidence = {}
    check = "awake clock and 6 GiB disk floor"
    try:
        require_time()
        evidence["free_bytes"] = free_disk()
        check = "pushed protocol, intake and ordered decision receipts"
        git("fetch", "origin", "main")
        paths = (PROTOCOL, INTAKE, *(decision_path(tag) for tag in ORDER[:4]))
        for path, prefix in zip(paths, PREFIXES, strict=True):
            commit = confirm_pushed(path)
            assert commit.startswith(prefix), (path.name, commit, prefix)
            git("merge-base", "--is-ancestor", commit, "origin/main")
        evidence["protocol_commit"] = confirm_pushed(PROTOCOL)
        evidence["intake_commit"] = confirm_pushed(INTAKE)
        protocol, intake, old = map(read, (PROTOCOL, INTAKE, HANDOFF))
        evidence["handoff_commit"] = confirm_pushed(HANDOFF)
        votes, _ = decisions_pushed(intake, evidence["intake_commit"], ORDER[:4])
        evidence["prior_case_commits"] = votes
        assert old["decision_commits"] == votes and old["pending"] == list(ORDER[4:])
        assert old["status"] == "HANDOFF" and old["session"] == 1
        assert old["protocol_commit"] == evidence["protocol_commit"]
        assert old["intake_commit"] == evidence["intake_commit"]
        check = "frozen v4w dependencies, 1737 native build and protocol settings"
        rule, native, count = audit_freeze()
        evidence.update(native_build=native, frozen_dependencies=count, frozen_v4w=pin(FREEZE_PATH))
        assert checked(protocol["frozen_v4w"]) == FREEZE_PATH
        checked(protocol["script"])
        for spec in read(OUT / "BRACKET_PROTOCOL.json")["scripts"]:
            checked(spec)
        assert tuple(protocol["order"]) == tuple(intake["order"]) == ORDER
        assert protocol["r_star"] == intake["r_star"] == 720
        assert protocol["reader"] == intake["reader"] == rule["reader"]
        assert protocol["qualification"] == intake["qualification"] == rule["qualification"]
        assert protocol["work_counts"] == intake["proposal_work"] == rule["work_counts"]
        assert protocol["workers"] == 2
        check = "18 sealed packet, root and projected packet hashes"
        for tag in ORDER:
            specs = intake["inputs"][tag]
            prefix = tuple(checked(specs[field]) for field in ("proposal_packet", "root"))
            checked(specs["packet"])
            assert proposal_signature(prefix) == specs["proposal_signature"], tag
        evidence["solver_input_pins"] = len(ORDER) * 3
        check = "saved EN1 proposal and 19-start worker receipt"
        saved, starts = old["pending_selected"]["en1"], old["pending_proposal_progress"]["en1"]
        assert saved["sha256"] == EN_PROPOSAL and starts["sha256"] == EN_STARTS
        saved_path, starts_path = checked(saved), checked(starts)
        assert saved_path == OUT / "PROPOSALS_en1.json"
        assert starts_path == WORK / "workers/en1.starts.json"
        confirm_pushed(saved_path)
        proposal, progress = read(saved_path), read(starts_path)
        assert proposal["status"] == "SELECTED" and proposal["case"] == "en1"
        assert proposal["input_signature"] == intake["inputs"]["en1"]["proposal_signature"]
        assert len(progress) == len(proposal["starts"]) == 19
        archived = {row["index"]: row for row in progress}
        for row in proposal["starts"]:
            assert all(row[k] == archived[row["index"]][k] for k in ("proposal", "soft", "hits", "loss"))
        for field in ("proposal", "soft"):
            checked(proposal["selection"][field])
        evidence.update(en1_proposal=saved, en1_worker_starts=starts)
        for tag in ORDER[4:]:
            assert not decision_path(tag).exists()
            for suffix in ("phases", "repair", "v2", "repair_v2", "engine", "witness"):
                assert not (WORK / "workers" / f"{tag}.{suffix}.json").exists(), (tag, suffix)
        assert not (OUT / "PROPOSALS_fi1.json").exists()
        assert not (WORK / "workers/fi1.starts.json").exists()
        check = "zero evaluator reopen receipts and locked evaluator paths"
        assert set(intake["answer_commitments"]) == set(PLANTS)
        assert old["evaluator_answer_reopens"] == intake["evaluator_answer_reopens"] == 0
        assert not (OUT / "GRADE.json").exists() and not (OUT / "STAGE3_START.json").exists()
        frozen.lock_check(commitments(intake))
        evidence.update(evaluator_answer_reopens=0, evaluator_paths_locked=5,
                        evaluator_check="Pushed zero-open receipts and unreadable mode with intact file sizes. "
                                        "No evaluator contents opened or hashed during preflight.")
        check = "pre-exec 5 GiB and fatal 64 MiB controls"
        require_time(120)
        evidence["footprint"] = footprint_controls()
        require_time()
    except Exception as error:
        detail = f"{type(error).__name__}: {error}"
        if isinstance(error, __import__("subprocess").CalledProcessError):
            detail += " " + (error.stderr or b"").decode(errors="replace").strip()
        checkpoint(STAGE0.stem, SESSION, status="FAIL", failed_check=check, error=detail, **evidence)
        publish("Record the sealed 720-letter continuation preflight failure", [CLOCK, STAGE0])
        return False
    checkpoint(STAGE0.stem, SESSION, status="PASS", **evidence)
    publish("Verify the sealed 720-letter continuation before blind search", [CLOCK, STAGE0])
    return True


def blind():
    require_time()
    assert read(STAGE0)["status"] == "PASS" and confirm_pushed(STAGE0)
    protocol, intake = read(PROTOCOL), read(INTAKE)
    intake_commit = confirm_pushed(INTAKE)
    locked = commitments(intake)
    frozen.lock_check(locked)
    votes, _ = decisions_pushed(intake, intake_commit, ORDER[:4])
    reserve = protocol["reserve_awake_s"]
    window = protocol["reader_admission_awake_s"]
    end = deadline(SESSION) - reserve
    runner = Runner(end, SESSION)
    pending_reason = None
    for tag in ORDER[4:]:
        if decision_path(tag).exists():
            votes, _ = decisions_pushed(intake, intake_commit, ORDER[:ORDER.index(tag) + 1])
            continue
        if tag == "fi1" and awake() + protocol["proposal_expected_awake_s"] + window >= end:
            pending_reason = "Remaining awake time did not fit the frozen FI1 proposal forecast, reader and closeout reserve."
            break
        if awake() + window >= end:
            pending_reason = f"Remaining awake time did not fit the full {tag} reader window and closeout reserve."
            break
        specs = intake["inputs"][tag]
        proposal_path = OUT / f"PROPOSALS_{tag}.json"
        if tag == "en1":
            assert pin(proposal_path)["sha256"] == EN_PROPOSAL
        else:
            prefix = tuple(checked(specs[field]) for field in ("proposal_packet", "root"))
            signature = proposal_signature(prefix)
            assert signature == specs["proposal_signature"]
            if runner.propose(tag, prefix, signature) is None:
                pending_reason = "Session cutoff while running the frozen FI1 proposal schedule."
                break
            if awake() + window >= end:
                pending_reason = "Remaining awake time after FI1 proposals did not fit the reader and closeout reserve."
                break
        result = runner.solve(tag, specs)
        if result is None:
            pending_reason = f"Session cutoff in the {tag} reader after full-window admission."
            break
        assert result["status"] in {"CERTIFIED", "PROVED_KEYLESS", "TIME_CAP", "MEMORY_CAP"}
        if tag == "en1":
            assert result["proposal_summary"]["sha256"] == EN_PROPOSAL
        frozen.lock_check(locked)
        path = decision_path(tag)
        checkpoint(path.stem, SESSION, **result, prior_case_commits=votes.copy(),
                   intake_commit=intake_commit, evaluator_answer_reopens=0)
        votes[tag] = publish(f"Seal the 83-card 720-letter {tag} decision", [proposal_path, path])[path.name]
    pending = [tag for tag in ORDER if tag not in votes]
    selected = {tag: pin(path) for tag in pending if (path := OUT / f"PROPOSALS_{tag}.json").exists()}
    checkpoint(STAGE1.stem, SESSION, status="HANDOFF" if pending else "ALL_SIX_PUSHED", pending=pending,
               pending_reason=pending_reason, decision_commits=votes, protocol_commit=confirm_pushed(PROTOCOL),
               intake_commit=intake_commit, evaluator_answer_reopens=0, pending_selected=selected,
               pending_proposal_progress={tag: pin(path) for tag in pending if
                                          (path := runner.directory / f"{tag}.starts.json").exists()},
               pending_interruption_receipts={tag: pin(path) for tag in pending if
                                               (path := runner.directory / f"{tag}.interrupted.json").exists()})
    publish("Checkpoint session two of the sealed 720-letter practice panel",
            [STAGE1, *(checked(spec) for spec in selected.values())])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("preflight", "blind"))
    parser.add_argument("--start-utc")
    parser.add_argument("--start-awake", type=float)
    args = parser.parse_args()
    environment(WORK / "tmp")
    interruptible()
    if args.stage == "preflight":
        assert args.start_utc and args.start_awake is not None
        if not stage0(args.start_utc, args.start_awake):
            sys.exit(1)
    else:
        blind()


if __name__ == "__main__":
    main()
