"""Check every archived pipeline pin and independently replay the archived witness."""

import subprocess
import sys

import bk1726_runtime as rt
import ld1719_runtime as archived


def preflight(start):
    rt.initialize(start)
    end = rt.begin(0, 900)
    subprocess.run(["clang", "-dynamiclib", "-O2", "-o", rt.GUARD,
                    rt.ROOT / "scripts/lp1722_memory.c"], check=True, timeout=45)
    guard = rt.launch("guard-probe", (), "allocation-guard", 15, end)
    assert guard["returncode"] == 86 and guard["watchdog"] == "memory", guard

    archived.match_commit("dbf3ff04f", rt.FREEZE1719)
    freeze = rt.read(rt.FREEZE1719)
    specs = [*(freeze[name] for name in ("parent", "reranker", "reranker_registration", "opened")),
             *freeze["dependencies"], *freeze["assets"].values()]
    for spec in specs:
        rt.verify(spec)
    parent = rt.read(archived.at(freeze["parent"]))
    rt.verify(parent["pysolvers"])
    for name, spec in parent["native"].items():
        rt.verify(spec, archived.ARCHIVE / "sp1710_assets" / name)
        rt.verify(spec, archived.ASSETS / name)

    versions_path = rt.output("versions")
    versions_timing = rt.launch("ld1719_worker.py", ("versions", versions_path), "versions", 30, end)
    assert archived.good(versions_timing), versions_timing
    versions = rt.read(versions_path)
    for field in ("python", "numpy", "scipy", "pysolvers"):
        assert versions[field] == parent[field], (field, versions[field], parent[field])
    change = rt.read(archived.at(freeze["reranker"]))
    assert versions["rerank"] == [change[k] for k in
                                  ("extra_awake_cap", "candidates", "sweeps", "tested_per_row")]
    assert versions["repair"] == [freeze["budgets"][k] for k in ("exact_row_bound", "branch_cap")]
    rt.bind()

    from nj1606_common import replay
    from sc1409_replay_io import text_hash

    case = rt.read(archived.at(freeze["opened"]))["cases"]["opened-en0-840"]
    packet, root = (archived.at(case["input"][k]) for k in ("packet", "root"))
    known_path = rt.output("known")
    known = rt.launch("ld1719_worker.py", ("known", known_path, packet, root, archived.at(case["answer"])),
                      "known-43", 170, end)
    assert archived.good(known) and rt.read(known_path)["status"] == "PASS", known

    history = rt.ROOT / "results/sealed43_840_1724_20261124"
    tag = "sealed-en0-840"
    decision_path = history / f"{tag}.json"
    archived.match_commit("368439630", decision_path)
    decision = rt.read(decision_path)
    grade = rt.read(history / "STAGE2.json")["grades"][tag]
    packet = rt.read(archived.at(decision["input"]["packet"]))
    raw = rt.read(archived.at(decision["case"]["primary"]["raw"]))
    witness = rt.read(archived.at(decision["witness"]))
    assert raw["certificate"]["witness"] == witness == rt.read(archived.at(grade["key"]))
    assert decision["key"] == {key: witness[key] for key in ("q", "T")}
    assert text_hash(witness["plaintext"]) == grade["text_sha256"]
    assert replay(packet, witness, "L1249") == decision["physical"]
    assert grade["correct"] == 1027 and not grade["residuals"]
    assert rt.awake() < end
    return rt.checkpoint("STAGE0", status="PASS", verified_hashes=len(specs) + 1 + 2 * len(parent["native"]),
                         freeze=rt.pin(rt.FREEZE1719), guard=guard, known=rt.read(known_path),
                         known_timing=known, versions=versions, versions_timing=versions_timing,
                         witness=dict(case=tag, hash=decision["witness"], replay=decision["physical"],
                                      text_sha256=grade["text_sha256"], key_and_text_exact=True))


if __name__ == "__main__":
    try:
        preflight(sys.argv[1])
    except Exception as exc:
        rt.checkpoint("STAGE0", status="STOPPED", reason=repr(exc))
        raise
