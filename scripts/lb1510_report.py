"""Collect the compact hash manifest for generated synthetic puzzle artifacts."""
from lb1510_run import OUT, WORK, checkpoint, headroom, pin, read
from lb1510_panel import (
    EVALUATOR, SOLVER, CASE_ORDER, DECISIONS, FAR_RADIUS, PLANTS, POOLS, answers_after_seal, pool_for,
)
from lo1505_common import physical


def report():
    headroom(60)
    grade = read(OUT / "STAGE2.json")
    packets, truths, _, _ = answers_after_seal()
    jobs = read(POOLS)["cases"]
    choices = read(DECISIONS)["cases"]
    leaders, pool_distances = {}, {}
    for label in PLANTS:
        top = choices.get(label, {}).get("m_top")
        if not top:
            leaders[label] = None
            continue
        case = packets[label]
        truth = physical(case, truths[label])
        arms, _ = pool_for(case, jobs[label])
        distances = {
            row["text_sha256"]: sum(a != b for a, b in zip(truth, row["flat"], strict=True))
            for row in arms["E+P"]
        }
        correct = len(truth) - distances[top["text_sha256"]]
        assert len(truth) - min(distances.values()) == grade["cases"][label]["best_pool_correct"]
        leaders[label] = dict(top, correct=correct, accepted=choices[label]["m_accepted"])
        pool_distances[label] = dict(maximum_distance=max(distances.values()),
                                     witnesses_above_40=sum(delta > FAR_RADIUS for delta in distances.values()))
    checkpoint("POOL_DIAGNOSTIC", status="POSTGRADE", pooled_leaders=leaders,
               pool_distances=pool_distances,
               note="Scores and leaders come from the pre-reveal decision seal. "
                    "This is a descriptive grade of the previously rejected leaders.")
    files = [WORK / "S_m.bin", WORK / "plant_candidates.json", WORK / "search_progress.json",
             WORK / "far_progress.json", EVALUATOR / "seed.bin"]
    files.extend((WORK / "sources").glob("pg*"))
    files.extend((WORK / "neutral").glob("*.bin"))
    files.extend((SOLVER / "scripts").glob("*.py"))
    files.extend(SOLVER / "inputs" / (label + ".json") for label in CASE_ORDER)
    files.extend(path for label in CASE_ORDER for path in (SOLVER / "runs" / label).rglob("*") if path.is_file())
    files.extend(path for label in PLANTS for path in (EVALUATOR / "far" / label).rglob("*") if path.is_file())
    files = [pin(path) for path in sorted(set(files)) if path.is_file()]
    paths = ["START", "STAGE0", "TRAINING", "STAGE1", "FREEZE", "STAGE2_PLAN", "STAGE2_INPUTS",
             "STAGE2_POOLS", "STAGE2_DECISIONS", "STAGE2", "STAGE3", "POOL_DIAGNOSTIC"]
    checkpoint("BULK_MANIFEST", status="COMPLETE", files=files,
               receipts=[pin(OUT / (name + ".json")) for name in paths if (OUT / (name + ".json")).is_file()],
               entry_point="~/eyeloop/venv/bin/python -B scripts/lb1510_run.py ACTION",
               ordered_actions=["stage0", "stage1", "freeze", "seal", "solve", "decide", "grade", "far", "report"],
               regeneration="Use the committed source URLs/hashes and candidate_lists in STAGE2_PLAN. "
                            "For exact input replay write the revealed seed bytes from STAGE2.json to "
                            "generated/lb1510/evaluator/seed.bin, then call the pinned generate function "
                            "through seal or answers_after_seal. Awake-time solver snapshots may vary.",
               revealed_seed_hex=grade["revealed_seed_hex"])
