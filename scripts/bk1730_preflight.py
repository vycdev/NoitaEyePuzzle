"""Check the frozen 720-letter practice inputs without opening their answers."""

from datetime import datetime
import os
from stat import S_IMODE
import subprocess
import sys

import bk1726_runtime as rt
from bk1726_sealed import ORDER, cases_for, locked, path
import ld1719_runtime as frozen
from ld1719_run import pair
from s4_1724_run import on_origin, origin

START = path("STAGE0_S2_START")
PREFLIGHT = path("STAGE0_S2")
SESSION1 = "23f3ad17f"
FREEZE = "ca5ddf1c30af6a008163d8fdb5e59981060bfe33"
INPUTS = "cd5c4650cf5a83932ea9724906b2638a66368ec6"


def evaluator_metadata(intake, session1):
    locked(intake)
    assert S_IMODE(frozen.EVALUATOR.stat().st_mode) == 0o700
    last_session = datetime.fromisoformat(session1["utc"]).timestamp()
    checks = {}
    for spec in (*intake["answer_commitments"].values(), intake["source_commitment"]):
        file = rt.ROOT / spec["path"]
        assert file.parent == frozen.EVALUATOR and not file.is_symlink()
        meta = file.stat()
        assert meta.st_size == spec["bytes"] and meta.st_nlink == 1
        assert max(meta.st_atime, meta.st_mtime, meta.st_ctime) <= last_session, file
        checks[file.name] = dict(mode="000", bytes=meta.st_size, atime=meta.st_atime,
                                 mtime=meta.st_mtime, ctime=meta.st_ctime)
    return checks


def preflight():
    end = rt.read(START)["start_awake"] + 900
    free = rt.free_disk()
    assert rt.awake() < end
    remote = origin()
    if frozen.git("cat-file", "-e", remote, check=False).returncode:
        frozen.git("fetch", "origin", "main")
    for revision, name in ((SESSION1, "SESSION1"), (FREEZE, "FREEZE"),
                           (INPUTS, "SEALED_INPUTS"), (SESSION1, "INPUT_PUSH")):
        assert on_origin(revision, remote), (revision, remote)
        frozen.match_commit(revision, path(name))

    previous, protocol, intake = map(rt.read, map(path, ("SESSION1", "FREEZE", "SEALED_INPUTS")))
    assert previous["status"] == "UNOPENED_CONTINUATION" and previous["evaluator_locked"]
    assert not previous["finished"] and previous["remaining"] == list(ORDER)
    assert previous["inputs_commit"] == rt.read(path("INPUT_PUSH"))["commit"] == INPUTS
    assert previous["freeze_commit"] == intake["freeze_commit"] == FREEZE
    assert all(tuple(row["order"]) == ORDER for row in (previous, intake, protocol))
    assert protocol["supplied"] == 720 and protocol["reserve_awake_seconds"] == rt.RESERVE
    tags = cases_for(720)
    assert previous["tags"] == protocol["tags"] == tags
    assert intake["tags"] == [tags[label] for label in ORDER if not label.endswith("-shuffle")]
    assert set(intake["inputs"]) == set(tags.values())
    assert not any(path(tag).exists() for tag in tags.values())
    assert intake["protocol"] == rt.verify(intake["protocol"], path("FREEZE"))
    for entry in intake["inputs"].values():
        pair(entry)
    checks = evaluator_metadata(intake, previous)
    os.environ["BK1726_CLOSED"] = str(frozen.EVALUATOR)

    progress = rt.WORK / f"{tags['en0']}.progress.json"
    assert [rt.verify(spec) for spec in previous["progress"]] == [rt.pin(progress)]
    saved = rt.read(progress)
    assert set(saved) == {"selection", "primary"} and saved["primary"]["status"] == "TIME_CAP"
    assert saved["selection"]["complete"] and len(saved["selection"]["scores"]) == len(protocol["starts"])
    for spec in (saved["selection"]["proposal"], saved["selection"]["first"], saved["primary"]["raw"]):
        rt.verify(spec)
    assert saved["primary"]["timing"]["cap_awake_seconds"] == protocol["budgets"]["primary_plant_cap"]

    frozen.match_commit("dbf3ff04f", rt.FREEZE1719)
    freeze = rt.read(rt.FREEZE1719)
    specs = {spec["path"]: spec for spec in (
        protocol["pipeline"], protocol["memory_guard"], protocol["opened"],
        *protocol["pipeline_dependencies"], *protocol["pipeline_assets"].values(),
        *protocol["controller_dependencies"], *protocol["wrappers"],
        *(freeze[name] for name in ("parent", "reranker", "reranker_registration", "opened")),
        *freeze["dependencies"], *freeze["assets"].values(),
    )}
    for spec in specs.values():
        rt.verify(spec)
    parent = rt.read(frozen.at(freeze["parent"]))
    rt.verify(parent["pysolvers"])
    for name, spec in parent["native"].items():
        rt.verify(spec, frozen.ASSETS / name)

    old_guard = rt.pin(rt.GUARD) if rt.GUARD.exists() else None
    subprocess.run(["clang", "-dynamiclib", "-O2", "-o", rt.GUARD,
                    rt.ROOT / protocol["memory_guard"]["path"]], check=True, timeout=45)
    guard = rt.launch("guard-probe", (), "s2-allocation-guard", 15, end)
    assert guard["returncode"] == 86 and guard["watchdog"] == "memory", guard
    rt.bind()
    versions_path = rt.output("s2-versions")
    version_timing = rt.launch("ld1719_worker.py", ("versions", versions_path), "s2-versions", 30, end)
    assert frozen.good(version_timing), version_timing
    versions = rt.read(versions_path)
    assert versions == rt.read(path("STAGE0"))["versions"], versions

    case = rt.read(frozen.at(freeze["opened"]))["cases"]["opened-en0-840"]
    packet, root = pair(case["input"])
    known_path = rt.output("s2-known")
    known = rt.launch("ld1719_worker.py", ("known", known_path, packet, root, frozen.at(case["answer"])),
                      "s2-known-43", 170, end)
    assert frozen.good(known) and rt.read(known_path) == rt.read(path("STAGE0"))["known"], known

    from nj1606_common import replay
    from sc1409_replay_io import text_hash

    history = rt.ROOT / "results/sealed43_840_1724_20261124"
    tag = "sealed-en0-840"
    decision_path = history / f"{tag}.json"
    frozen.match_commit("368439630", decision_path)
    decision = rt.read(decision_path)
    grade = rt.read(history / "STAGE2.json")["grades"][tag]
    packet = rt.read(frozen.at(decision["input"]["packet"]))
    raw = rt.read(frozen.at(decision["case"]["primary"]["raw"]))
    witness = rt.read(frozen.at(decision["witness"]))
    assert raw["certificate"]["witness"] == witness == rt.read(frozen.at(grade["key"]))
    assert decision["key"] == {key: witness[key] for key in ("q", "T")}
    assert text_hash(witness["plaintext"]) == grade["text_sha256"]
    assert replay(packet, witness, "L1249") == decision["physical"]
    assert grade["correct"] == 1027 and not grade["residuals"]
    assert evaluator_metadata(intake, previous) == checks
    assert rt.awake() < end
    rt.checkpoint("STAGE0_S2", status="PASS", free_bytes=free, origin_main=remote,
                  freeze_commit=FREEZE, inputs_commit=INPUTS, freeze=rt.pin(path("FREEZE")),
                  inputs=rt.pin(path("SEALED_INPUTS")), prior_session=rt.pin(path("SESSION1")),
                  progress=rt.pin(progress), verified_frozen_pins=len(specs),
                  precheck_retry="The first receipt parser expected the intake's plant-only tag list to be a map. "
                  "The published bytes matched, and the schema check was corrected before any worker launch.",
                  evaluator_metadata=checks, evaluator_locked=True, answer_contents_opened=False,
                  lock_evidence="Mode 000 and effective read denied on all five files. Sizes match commitments. "
                  "Access, modification and change timestamps predate the session 1 checkpoint. "
                  "The prior checkpoint recorded a lock. Metadata is not an access log.",
                  guard=guard, guard_binary=rt.pin(rt.GUARD), prior_guard_binary=old_guard,
                  versions=versions, versions_timing=version_timing, known=rt.read(known_path),
                  known_timing=known, witness=dict(case=tag, hash=decision["witness"],
                  replay=decision["physical"], text_sha256=grade["text_sha256"], key_and_text_exact=True))


if __name__ == "__main__":
    rt.initialize(sys.argv[1], START)
    try:
        preflight()
    except Exception as exc:
        rt.checkpoint("STAGE0_S2", status="STOPPED", reason=repr(exc))
        raise
