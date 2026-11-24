"""Verify frozen source pins, fresh round trip, archived FI1 replay and memory control."""
import c43_1735_runtime as rt
from c43_1735_inputs import known_draw
import ld1719_runtime as ladder


def precheck():
    rt.start()
    end = rt.begin(0, 900)
    free = rt.free_disk()
    ladder.match_commit("ca5ddf1c3", rt.PROTOCOL)
    protocol = rt.read(rt.PROTOCOL)
    pipeline = rt.at(protocol["pipeline"])
    ladder.match_commit("dbf3ff04f", pipeline)
    freeze = rt.read(pipeline)
    specs = {spec["path"]: spec for spec in (
        protocol["pipeline"], protocol["memory_guard"], protocol["opened"],
        *protocol["pipeline_dependencies"], *protocol["pipeline_assets"].values(),
        *protocol["controller_dependencies"], *protocol["wrappers"],
        *(freeze[name] for name in ("parent", "reranker", "reranker_registration", "opened")),
        *freeze["dependencies"], *freeze["assets"].values(),
    )}
    for spec in specs.values():
        rt.verify(spec)
    parent = rt.read(rt.at(freeze["parent"]))
    rt.verify(parent["pysolvers"])
    for name, spec in parent["native"].items():
        rt.verify(spec, ladder.ASSETS / name)
    revisions = {
        "42cd10ce5": ("cover57_1732_20261124/MENU_RULE.json",
                      ("menu.py", "trial.py", "audit.py", "close.py", "rows.cpp",
                       "stage1.py", "exec.py", "run.py")),
        "a05dc5a45": ("top8_57_1734_20261124/MENU_RULE_V6.json",
                      ("order.py", "oracle.py", "engine.py", "exec.py", "study.py",
                       "packets.py", "run.py")),
    }
    checked = {}
    for rev, (receipt, entries) in revisions.items():
        path = rt.ROOT / "results" / receipt
        ladder.match_commit(rev, path)
        if rev == "a05dc5a45":
            ladder.match_commit(rev, path.with_name("STAGE1.json"))
        paths = [rt.ROOT / "scripts" / f"c57_{'1732' if rev == '42cd10ce5' else '1734'}_{name}"
                 for name in entries]
        for path in paths:
            ladder.match_commit(rev, path)
        checked[rev] = [rt.pin(path) for path in paths]
    ladder.match_commit("42cd10ce5", rt.ROOT / "scripts/l57_1729_coverage.py")

    caps = rt.bind()
    rt.compile_guard(end)
    rt.compile_rows(end)
    guard = rt.launch("limits", (), "limits", 15, end)
    rt.check(guard)
    reject = rt.launch("guard-probe", (), "over-limit", 15, end)
    assert reject["returncode"] == 86 and reject["watchdog"] == "memory", reject
    versions_path = rt.output("versions")
    timing = rt.launch("ld1719_worker.py", ("versions", versions_path), "versions", 30, end)
    rt.check(timing)
    versions = rt.read(versions_path)
    assert versions == rt.read(rt.HISTORY / "STAGE0_S3.json")["versions"]

    from nj1606_common import replay
    from sc1409_replay_io import text_hash

    tag = "sealed-fi1-720"
    archived = rt.HISTORY / f"{tag}.json"
    grades = rt.HISTORY / "STAGE2_S3_GRADE.json"
    ladder.match_commit("9e1e748e8", archived)
    ladder.match_commit("5c15cda71", grades)
    decision = rt.read(archived)
    grade = rt.read(grades)["grades"]
    grade = grade.get("fi1", grade.get(tag))
    packet = rt.read(rt.at(decision["input"]["packet"]))
    witness = rt.read(rt.at(decision["witness"]))
    raw = rt.read(rt.at(decision["case"]["primary"]["raw"]))
    assert raw["certificate"]["witness"] == witness == rt.read(rt.at(grade["key"]))
    assert decision["key"] == {name: witness[name] for name in ("q", "T")}
    assert text_hash(witness["plaintext"]) == grade["text_sha256"]
    assert grade["correct"] == 1027 and not grade["residuals"]
    replayed = replay(packet, witness, "L1249")
    assert replayed == decision["physical"]
    known = known_draw(end)
    return rt.checkpoint("STAGE0", status="PASS", free_bytes=free, budgets=caps,
                         revision="ca5ddf1c3", pinned_frozen_files=len(specs) + 1 + len(parent["native"]),
                         verified_menu_code=checked, guard=rt.pin(rt.GUARD), rows=rt.pin(rt.ROWS),
                         guard_load=guard, over_limit=reject, versions=versions,
                         fresh_round_trip=known, witness=dict(tag=tag, replay=replayed,
                         exact_key=True, text_sha256=grade["text_sha256"], pin=decision["witness"]))


if __name__ == "__main__":
    try:
        precheck()
    except Exception as exc:
        rt.checkpoint("STAGE0", status="STOPPED", reason=f"{type(exc).__name__}: {exc}")
        raise
