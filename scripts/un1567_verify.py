"""Verify the published 1565 commitments without reading evaluator material."""
import re
import subprocess
import time

from bg1565_pins import PINS, pushed, replay_control
from bg1565_prepare import COHORT, PLAN, PREFREEZE, PROTOCOL, REHEARSAL
from bg1565_runtime import ARM, BULK, OUT, PLANTS, ROOT, RULE, SHUFFLES, SOLVER, WORK
from sc1409_replay_io import read
from un1567_common import awake, begin, checkpoint, local_pin, setup, verify_local

PLAN_SHA = "337f313854b0ad3c7a747f3d0e8c069d427cc35ecc19a4bdc63871d0ef566cf1"


def verify():
    public = ("PLAN.md", "PINS.json", "COHORT.json", "PROTOCOL.json", "PREFREEZE.json",
              "SOURCE_RESERVATION.json", "STAGE1.json", "STAGE2.json", "STAGE3.json",
              "STAGE4.json", "RETENTION.json")
    pins = {name: pushed((OUT / name).relative_to(ROOT)) for name in public}
    assert pins["PLAN.md"]["sha256"] == PLAN_SHA
    protocol, cohort, prefreeze, assets = map(read, (PROTOCOL, COHORT, PREFREEZE, PINS))
    launch, seal, rehearsal, disposition, retention = (read(OUT / name) for name in public[-5:])
    assert protocol["cohort"] == launch["cohort"] == retention["retained"]["cohort"] == pins["COHORT.json"]
    assert protocol["prefreeze"] == cohort["prefreeze"] == pins["PREFREEZE.json"]
    assert protocol["pins"] == prefreeze["pins"] == retention["retained"]["pins"] == pins["PINS.json"]
    assert seal["plan"] == pins["PLAN.md"] and seal["protocol"] == pins["PROTOCOL.json"]
    assert prefreeze["sources"] == pins["SOURCE_RESERVATION.json"]
    assert (prefreeze["rule"], protocol["rule"], prefreeze["arm"], protocol["arm"]) == (RULE, RULE, ARM, ARM)
    assert cohort["sealed_before_recovery"] and not launch["unknown_key_searches"]
    assert not disposition["request_written"] and not retention["fresh_recovery_output"]
    assert disposition["stage1"] == pins["STAGE1.json"] and disposition["stage3"] == pins["STAGE3.json"]
    assert launch["supplied_key_tied_sat"] == 3 and launch["supplied_key_untied_sat"] == 4
    assert cohort["roots"]["fi1"]["formula"]["arms"]["tied"]["planted_key"] == "UNSAT"
    assert rehearsal["resume_verified"] and rehearsal["result"]["cells"]["opened-tied"]["admitted"] == 0
    assert set(cohort["answers_sha256"]) == set(PLANTS)
    assert all(re.fullmatch(r"[0-9a-f]{64}", digest) for digest in
               [*cohort["answers_sha256"].values(), cohort["provenance_sha256"], prefreeze["seeds_sha256"]])

    for spec in (*assets["frozen"], *assets["solver_export"], *assets["assets"], assets["exporter"],
                 *protocol["program"], protocol["engine"], *prefreeze["search_code"], prefreeze["generator"]):
        path = verify_local(spec)
        if not path.is_relative_to(ROOT / "generated") and path.is_relative_to(ROOT):
            assert pushed(path.relative_to(ROOT)) == spec
    for spec in assets["pushed_receipts"]:
        original = subprocess.check_output(["git", "show", f"origin/main:{spec['path']}"], cwd=ROOT, timeout=30)
        from hashlib import sha256
        assert len(original) == spec["bytes"] and sha256(original).hexdigest() == spec["sha256"], spec["path"]
    for spec in (retention["retained"]["output_seal"], retention["retained"]["result"]):
        verify_local(spec)
    assert set(cohort["cells"]) == {*SHUFFLES, *(f"{root}-{arm}" for root in PLANTS for arm in ("tied", "untied"))}

    expected = set()
    for label, cell in cohort["cells"].items():
        expected.update(verify_local(cell[k]).name for k in ("packet", "root", "ties") if cell[k])
        for name, spec in cohort["roots"][cell["plant"]][
                "root_derivation" if cell["kind"] == "root" else "shuffle_derivation"].items():
            if name in {"repair", "ties"}:
                expected.add(verify_local(spec).name)
    inputs = SOLVER / "inputs"
    for name in PLANTS:
        expected.update((f"{name}-cipher.json", f"{name}-shuffle-cipher.json",
                         f"{name}.prefix.txt", f"{name}-shuffle.prefix.txt"))
        assert (inputs / f"{name}.prefix.txt").read_bytes() == (inputs / f"{name}-shuffle.prefix.txt").read_bytes()
        for suffix in ("expansions.jsonl", "texts.jsonl", "observation.json", "root.json"):
            leaf = inputs / f"{name}.root.json.{suffix}"
            expected.add(leaf.name)
            if suffix.endswith("jsonl"):
                assert leaf.stat().st_size == 0, leaf
    assert {p.name for p in inputs.iterdir()} == expected
    assert {p.name for p in SOLVER.iterdir()} == {"inputs", "assets", "scripts"}
    assert {p.name for p in BULK.iterdir()} == {"rehearsal"}
    assert not (WORK / "runs").exists() and not (WORK / "outputs").exists()
    assert not (ROOT / "results/untiedgate360_1567_20261121/generated/cells").exists()
    assert set(read(REHEARSAL)["cells"]) <= {"opened-tied", "opened-untied", "opened-shuffle"}
    assert {p.name for p in (BULK / "rehearsal/cells").iterdir()} <= set(read(REHEARSAL)["cells"])
    assert all(p.is_file() and (p.stat().st_size == 0 or p.name.startswith("rehearse-"))
               for p in (WORK / "tmp").iterdir())
    assert not (ROOT / "results/longjob/generated/REQUEST.json").exists()
    return pins, len(expected), len(assets["solver_export"])


if __name__ == "__main__":
    setup()
    begin("STAGE0")
    start = awake()
    try:
        pins, files, exports = verify()
        known = replay_control()
    except Exception as error:
        checkpoint("STAGE0", status="FAIL", error=repr(error))
        raise
    checkpoint("STAGE0", status="PASS", verified_public=pins, input_files=files,
               solver_exports=exports, fresh_recovery_output=False, envelopes_read=False,
               known_key=known, stage_seconds=round(awake() - start, 3))
