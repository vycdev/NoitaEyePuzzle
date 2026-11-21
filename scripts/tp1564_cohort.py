"""Build and seal the 1554 fresh practice cohort before any language search."""
from itertools import batched
from pathlib import Path
from unittest.mock import patch

from tp1564_runtime import (ARCHIVE, OUT, WORK, PYTHON, Job, awake, checked, checkpoint,
                            pin, read, utc, verify, worker, write)
from tp1564_ties import derive
import ug1560_cohort as generator
from ug1560_run import NULL
from cr1558_rules import pairs

PLANTS = ("en0", "en1", "fi0", "fi1")
PILOT = "pilot-fi0"
TIE_SEEDS = {tag: 1564000 + i for i, tag in enumerate((*PLANTS, NULL, PILOT))}


def reserve():
    checkpoint("STAGE1_START", status="RESERVING_WORKS")
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    cap = 1200
    timing = checked([Job("sources", cap, (PYTHON, "-B", "scripts/tp1564_sources.py", awake() + cap))])
    checkpoint("STAGE1_SOURCES", status="RESERVED", timing=timing["sources"],
               reservation=pin(OUT / "SOURCE_RESERVATION.json"))


def keyed_job(label, packet, root, answer, mode, ties="-"):
    path = WORK / "outputs" / f"{label}-keyed.json"
    return path, worker(f"{label}-keyed", 180, "keyed", packet, root, answer, path, ties, mode)


def prepare():
    protocol = OUT / "PROTOCOL.md"
    with patch.object(generator, "pin", lambda p: pin(protocol if p == OUT / "PLAN.md" else p)):
        generator.prepare()
    frozen = read(OUT / "PREFREEZE.json")
    frozen["wrapper"].extend(pin(Path("scripts") / f"tp1564_{name}.py") for name in (
        "runtime", "worker", "preflight", "ties", "sources", "cohort", "decode"))
    frozen["tie_seeds"] = TIE_SEEDS
    frozen["reservation"] = pin(OUT / "SOURCE_RESERVATION.json")
    write(OUT / "PREFREEZE.json", frozen)


def build():
    generator.SEED = WORK / "sealed/master-seed.json"
    assert read(OUT / "STAGE1_SOURCES.json")["status"] == "RESERVED"
    prepare()
    checkpoint("STAGE1_DRAW", status="RUNNING", prefreeze=pin(OUT / "PREFREEZE.json"))
    with patch.object(generator, "keyed_job", keyed_job):
        generator.draw()
    cohort = read(OUT / "COHORT.json")
    pilot = read(ARCHIVE / "COHORT.json")["plants"]["fi0"]
    specs = dict(cohort["plants"], **{NULL: cohort["null"], PILOT: pilot})
    records = {}
    for batch in batched(specs.items(), 2):
        records.update(derive([(tag, verify(spec["packet"])["path"], TIE_SEEDS[tag])
                               for tag, spec in batch]))
    for labels in batched(PLANTS, 2):
        jobs = []
        for tag in labels:
            row = specs[tag]
            tie = verify(records[tag]["ties"])["path"]
            answer = verify(row["answer_commitment"])["path"]
            text = read(answer)["plaintext"]
            groups = read(tie)["nonsingleton_classes"]
            row["wrong_tie_pairs"] = sum(text[b][t] != text[c][u] for (b, t), (c, u) in pairs(groups))
            row["tie_derivation"] = records[tag]
            jobs.append(keyed_job(f"{tag}-tied", row["packet"]["path"], row["root"]["path"],
                                  answer, "admit", tie))
        timings = checked([job for _, job in jobs])
        for tag, (path, job) in zip(labels, jobs, strict=True):
            result = read(path)
            timing = timings[job.label]
            timing["solver_conflicts"] = result["solver_conflicts"]
            specs[tag]["planted_key_sat_both"] = {
                "tied": result["planted_key_sat"], "untied": specs[tag].pop("planted_key_sat")
            }
            assert result["planted_key_sat"] == (specs[tag]["wrong_tie_pairs"] == 0)
            cohort["admission_timings"][job.label] = timing
    cohort["null"]["tie_derivation"] = records[NULL]
    cohort["pilot"] = dict(pilot, tie_derivation=records[PILOT])
    write(OUT / "COHORT.json", cohort)
    checkpoint("STAGE1", status="SEALED", cohort=pin(OUT / "COHORT.json"),
               answers_opened_by_decoder=False)
    plan = (OUT / "PROTOCOL.md").read_text()
    plan += "\n## Sealed packet commitments\n\n"
    plan += "| Packet | Full packet SHA-256 | Root SHA-256 | Tie set SHA-256 |\n"
    plan += "| --- | --- | --- | --- |\n"
    for tag, row in specs.items():
        plan += f"| {tag.upper()} | {row['packet']['sha256']} | {row['root']['sha256']} | {records[tag]['ties']['sha256']} |\n"
    plan += f"\nThe evaluator commitments and packet sizes are in [the cohort receipt](COHORT.json), sealed at {utc()}.\n"
    (OUT / "PLAN.md").write_text(plan)


if __name__ == "__main__":
    import sys
    action, = sys.argv[1:]
    try:
        {"reserve": reserve, "build": build}[action]()
    except Exception as error:
        checkpoint(f"STAGE1_{action.upper()}_ERROR", status="STOPPED", error=repr(error))
        raise
