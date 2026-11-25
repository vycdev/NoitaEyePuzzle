"""Verify the archived synthetic practice inputs for MENU83."""

from datetime import datetime

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, write
from nj1606_common import replay
from s83_1749_checks import FREEZE_COMMIT, FREEZE_PATH, OUT as BRACKET, WORK as ARCHIVE
from s83_1749_checks import audit_freeze, footprint_controls
from sc1409_replay_io import text_hash
from se1731_panel import checked, confirm_pushed, git, publish

OUT = ROOT / "results/menu83_1756_20261125"
WORK = ROOT / "generated/menu83_1756"
MISSES = ("en0", "en1", "fi1")
REGRESSIONS = ("open-en720", "fi0")
CONTROL = "open-shuffle720"
START = "2026-11-25T03:25:43+00:00"
LIMIT = 12600


def deadline():
    return read(OUT / "START.json")["start_awake"] + LIMIT


def checkpoint(name, **fields):
    left = round(deadline() - awake(), 3)
    record = dict(utc=utc(), awake_seconds=round(LIMIT - left, 3), remaining_awake_seconds=left, **fields)
    write(OUT / f"{name}.json", record)
    print(name, record["status"], left, flush=True)
    return record


def begin(stage):
    if awake() >= deadline():
        raise TimeoutError(f"The awake limit expired before stage {stage}")
    checkpoint(f"STAGE{stage}_START", status="RUNNING", free_bytes=free_disk())


def verify_proposals(tag, decision, indices):
    spec = decision["proposal_summary"]
    path = checked(spec)
    proposal = read(path)
    assert proposal["case"] == tag and proposal["status"] == "SELECTED"
    assert tuple(row["index"] for row in proposal["starts"]) == indices
    progress = ARCHIVE / "workers" / f"{tag}.starts.json"
    assert sorted(read(progress), key=lambda row: row["index"]) == sorted(
        proposal["starts"], key=lambda row: row["index"]), tag
    if tag == "en1":
        assert checked(read(BRACKET / "STAGE2.json")["pending_proposal_progress"][tag]) == progress
    assert proposal["selection"] in proposal["starts"]
    assets = []
    for row in proposal["starts"]:
        for field in ("proposal", "soft", "trace"):
            if field in row:
                assets.append(checked(row[field]))
    return dict(proposal_summary=spec, worker_starts=pin(progress), starts=len(indices), verified_assets=len(assets))


def stage0():
    OUT.mkdir(exist_ok=True)
    start_path = OUT / "START.json"
    assert not start_path.exists()
    age = (datetime.fromisoformat(utc()) - datetime.fromisoformat(START)).total_seconds()
    write(start_path, dict(start_utc=START, start_awake=awake() - age, hard_awake_seconds=LIMIT,
                           clock="CLOCK_UPTIME_RAW", start_basis="First UTC observation on the awake Mac",
                           worker_limit=2, scope="Synthetic puzzle practice only"))
    begin(0)
    evidence = {}
    check = "frozen dependencies and native builds"
    try:
        git("fetch", "origin", "main")
        rule, native, count = audit_freeze()
        original = read(BRACKET / "STAGE0.json")
        checked(original["rebuilt"])
        assert original["rebuilt"]["sha256"] == native["sha256"]
        evidence.update(freeze_commit=FREEZE_COMMIT, v4w=pin(FREEZE_PATH), verified_dependencies=count,
                        native=native, archived_rebuild=original["rebuilt"])
        check = "pushed grades, saved input pairs, 19-start proposals and known-row witnesses"
        diagnostics_path = BRACKET / "SESSION2_DIAGNOSTICS.json"
        evidence.update(grade_commit=confirm_pushed(BRACKET / "GRADE.json"),
                        diagnostics_commit=confirm_pushed(diagnostics_path))
        diagnostics = read(diagnostics_path)
        evidence["cases"] = cases = {}
        for tag in (*MISSES, *REGRESSIONS, CONTROL):
            path = BRACKET / f"DECISION_{tag}.json"
            decision = read(path)
            assert decision["case"] == tag
            checked(decision["root"])
            packet = read(checked(decision["packet"]))
            assert packet["n"] == 83 and sum(x is not None for body in packet["crib"] for x in body) == 720
            row = cases[tag] = dict(decision=pin(path))
            if tag != CONTROL:
                row.update(verify_proposals(tag, decision, tuple(rule["start_order"])))
            spec = (diagnostics["misses"][tag]["true_row_reader"]["witness"] if tag in MISSES
                    else decision["witness"])
            if spec:
                key = read(checked(spec))
                physical = replay(packet, key, "L1249")
                assert physical["messages"] == 9 and physical["letters"] == 1027
                row.update(witness=spec, physical=physical, text_sha256=text_hash(key["plaintext"]))
        check = "known-key 83-card practice plant"
        from fp1737_opened import make_case

        source = rule["books"]["en0"]["source"]
        seeds = (1756001, 1756083)
        packet, key = make_case("1756-known-key", checked(source), seeds)
        physical = replay(packet, key, "L1249")
        assert physical["messages"] == 9 and physical["letters"] == 1027
        evidence["known_key"] = dict(source=source, seeds=seeds, physical=physical)
        check = "pre-exec 5 GiB and fatal 64 MiB controls"
        evidence["footprint"] = footprint_controls()
    except Exception as error:
        checkpoint("STAGE0", status="FAIL", failed_check=check, error=f"{type(error).__name__}: {error}",
                   **evidence)
    else:
        checkpoint("STAGE0", status="PASS", **evidence)
    publish("Verify saved 83-card practice runs for the menu study", [start_path, OUT / "STAGE0_START.json",
            OUT / "STAGE0.json", ROOT / "scripts/m83_1756_checks.py", ROOT / ".gitignore"])


if __name__ == "__main__":
    environment(WORK / "tmp")
    stage0()
