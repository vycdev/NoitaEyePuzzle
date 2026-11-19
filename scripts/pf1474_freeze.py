"""Freeze C1-P after the correctness controls and before any opened selection."""
from importlib.metadata import version

from pf1474_common import (
    ASSETS, DISTANCE, FE, OUT, PROOF_CAP, ROOT, WORK, checkpoint, load, pin, setup, verify_pin, write,
)
from rv1454_grade import GUARDS


def freeze():
    output = OUT / "FREEZE.json"
    assert not output.exists()
    assert load(OUT / "STAGE0.json")["status"] == load(OUT / "STAGE1.json")["status"] == "PASS"
    tables = []
    for item in load(FE / "PINS.json")["files"]:
        path = ROOT / item["path"]
        if path.parent == ASSETS and path.name in {"lm_en.bin", "lm_fi.bin", "S_en.bin", "S_fi.bin"}:
            tables.append(verify_pin(item))
    assert len(tables) == 4
    correction = WORK / "safety/en0/wrong_control"
    if (correction / "child.json").exists():
        checkpoint("STAGE1_MODEL_READER_CORRECTION", status="CORRECTED",
                   prior_child=pin(correction / "child.json"), prior_log=pin(correction / "log"),
                   detail="The 1466 development probe reached SAT. Its model reader needed the fixed-values handle, not the clause-counter wrapper. The four opened 1470 controls used the corrected reader.")
    code = [pin(ROOT / "scripts" / name) for name in (
        "pf1474_common.py", "pf1474_archives.py", "pf1474_engine.py", "pf1474_stage1.py",
        "pf1474_toys.py", "pf1474_select.py", "pf1474_pilot.py",
        "lf1458_grade.py", "ld1460_grade.py", "lr1434_score.py", "rv1454_grade.py",
    )]
    write(output, dict(
        rule="C1-P", C1="Unchanged top-20 R2 followed by guarded R0. Preserve any C1 return.",
        ranking="Descending frozen C1 S score, then original encounter rank.",
        fallback="For the first three distinct C1-ranked pool texts after abstention, skip any with a verified far pool mate. Otherwise run a proof query. Return the first UNSAT case; abstain after exhausting the three candidates.",
        formula="Full eager compact transport with every hard crib and emission. No language phases, language floor, text cap, or key blocking.",
        distance=dict(over="hidden positions", radius=DISTANCE, require_at_least=DISTANCE+1,
                      cardinality="PySAT sequential counter, a term per hidden position including repeat visits"),
        proof_budget_seconds=PROOF_CAP, root_cap_seconds=90, max_candidates=3, maximum_workers=2,
        safety="Fixed witness literals for wrong-reference membership only. Production never passes a witness.",
        success="A certified legal candidate within 20 of every legal text; equivalent residuals use its nine-message legal key.",
        stage2_admission="At least one proved original abstention and zero proofs on truth-removed copies.",
        opens_only="Use only named already-graded synthetic archives.",
        solver=dict(python_sat=version("python-sat"), solver="CaDiCaL 3.0.0", seed=1409,
                    conflict_chunk=2000, watchdog_rss_bytes=4<<30, launch_disk_floor=6<<30),
        pins=pin(OUT / "PINS.json"), checks=[pin(OUT / (n + ".json")) for n in ("STAGE0", "TOYS", "STAGE1")],
        guards=pin(GUARDS), scoring=tables, implementation=code))


if __name__ == "__main__":
    setup()
    freeze()
