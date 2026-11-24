"""Verify the session 2 boundary and replay the published synthetic controls."""

from datetime import datetime
import os
import sys

import bk1726_runtime as rt
from bk1726_sealed import ORDER, path
from bk1730_preflight import FREEZE, INPUTS
from bk1730_session import verify_continuation
import ld1719_runtime as frozen
from ld1719_run import pair

START = path("STAGE0_S3_START")
SESSION2 = "934945e01f27dd89d44194af8e4f10da8772479b"
EN0 = "4ca1d873892f6ecd2b535974803829ba3bc562b3"


def preflight(free, end):
    protocol, intake = map(rt.read, (path("FREEZE"), path("SEALED_INPUTS")))
    prior, remote, metadata = verify_continuation(3, protocol, intake)
    frozen.match_commit(SESSION2, path("SESSION2"))
    assert prior["finished"] == {"en0": EN0}
    assert prior["remaining"] == list(ORDER[1:])
    assert tuple(intake["order"]) == ORDER and set(intake["inputs"]) == set(protocol["tags"].values())
    assert intake["freeze_commit"] == FREEZE and protocol["supplied"] == 720
    assert protocol["reserve_awake_seconds"] == rt.RESERVE
    rt.verify(intake["protocol"], path("FREEZE"))
    for entry in intake["inputs"].values():
        assert entry["supplied"] == 720
        pair(entry)
    for name in prior["remaining"]:
        assert not path(protocol["tags"][name]).exists()

    en0 = rt.read(path(protocol["tags"]["en0"]))
    assert en0["status"] == "NO_KEY" and en0["key"] is None
    assert en0["input"] == intake["inputs"][protocol["tags"]["en0"]]
    assert en0["case"] == rt.read(rt.WORK / "sealed-en0-720.progress.json")
    assert metadata == rt.read(path("STAGE0_S2"))["evaluator_metadata"]
    os.environ["BK1726_CLOSED"] = str(frozen.EVALUATOR)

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
    guard_binary = rt.verify(rt.read(path("STAGE0_S2"))["guard_binary"], rt.GUARD)
    assert protocol["budgets"]["child_rss_bytes"] == 5 * rt.GIB and rt.awake() < end
    guard = rt.launch("guard-probe", (), "s3-allocation-guard", 15, end)
    assert guard["returncode"] == 86 and guard["watchdog"] == "memory", guard
    assert rt.bind() == protocol["budgets"]
    versions_path = rt.output("s3-versions")
    versions_timing = rt.launch("ld1719_worker.py", ("versions", versions_path), "s3-versions", 30, end)
    assert frozen.good(versions_timing)
    versions = rt.read(versions_path)
    assert versions == rt.read(path("STAGE0"))["versions"]

    case = rt.read(frozen.at(freeze["opened"]))["cases"]["opened-en0-840"]
    packet, root = pair(case["input"])
    known_path = rt.output("s3-known")
    timing = rt.launch("ld1719_worker.py", ("known", known_path, packet, root, frozen.at(case["answer"])),
                       "s3-known-43", 170, end)
    known = rt.read(known_path)
    assert frozen.good(timing) and known == rt.read(path("STAGE0"))["known"], timing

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
    assert decision["key"] == {field: witness[field] for field in ("q", "T")}
    assert text_hash(witness["plaintext"]) == grade["text_sha256"]
    assert replay(packet, witness, "L1249") == decision["physical"]
    assert grade["correct"] == 1027 and not grade["residuals"]
    _, _, after = verify_continuation(3, protocol, intake)
    assert metadata == after and rt.awake() < end
    return rt.checkpoint(
        "STAGE0_S3", status="PASS", free_bytes=free, origin_main=remote, freeze_commit=FREEZE,
        inputs_commit=INPUTS, previous_checkpoint_commit=SESSION2, en0_decision_commit=EN0,
        freeze=rt.pin(path("FREEZE")), inputs=rt.pin(path("SEALED_INPUTS")),
        previous_checkpoint=rt.pin(path("SESSION2")), en0_decision=rt.pin(path(protocol["tags"]["en0"])),
        packet_root_pairs=6, verified_frozen_pins=len(specs), evaluator_metadata=metadata,
        evaluator_locked=True, answer_contents_opened=False,
        checkpoint_revision_check=("The controller's first check used the superseded 38aa7878e copy. "
                                   "The specified 934945e01 publication corrected only the resume command. "
                                   "Its blob matches disk. No worker launched before this correction."),
        lock_evidence=("All five files had mode 000 and denied effective read access. Sizes match commitments. "
                       "Access, modification and change times equal the session 2 observations and predate "
                       "the session 1 checkpoint. These checks are metadata evidence."),
        guard=guard, guard_binary=guard_binary, versions=versions, versions_timing=versions_timing,
        known=known, known_timing=timing, witness=dict(case=tag, hash=decision["witness"],
        replay=decision["physical"], text_sha256=grade["text_sha256"], key_and_text_exact=True),
    )


def main(start):
    rt.initialize(start, START)
    try:
        free = rt.free_disk()
        end = rt.read(START)["start_awake"] + 900
        if rt.awake() >= end:
            raise TimeoutError("Stage 0 awake limit before control launch")
        preflight(free, end)
    except Exception as exc:
        rt.checkpoint("STAGE0_S3", status="STOPPED", reason=f"{type(exc).__name__}: {exc}")
        raise


if __name__ == "__main__":
    main(sys.argv[1])
