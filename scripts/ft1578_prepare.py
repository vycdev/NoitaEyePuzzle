"""Stage exactly the pinned whole-text packets and freeze the pilot and long job."""
from pathlib import Path
import shutil

from ft1578_job import LONG, PILOT
from ft1578_runtime import OUT, ROOT, STAGED, WORK, awake, checkpoint, environment, pin, read, stage_begin, verify, write

HISTORY = ROOT / "results/decktext83_1568_20261121"
COMPACT = ROOT / "results/compact83_1571_20261121/PLAN.md"
PILOT_NULL = ROOT / "results/decomp83_1573_20261121/STAGE2.json"
EPLUS = ROOT / "results/tiecore360_1549_20261121/PINS.json"


def stage(spec, name, *, evaluator=False):
    source = ROOT / spec["path"]
    target = STAGED / name
    if not evaluator:
        verify(spec)
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    row = dict(spec, path=str(target.relative_to(ROOT)))
    if not evaluator:
        verify(row)
    return row


def prepare():
    deadline = stage_begin(2, 4500)
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    assert read(OUT / "COPY.json")["status"] == "VERIFIED"
    assert read(OUT / "STAGE1.json")["status"] in ("REGRADE-AGREES", "REGRADE-DIFFERS")
    plants = read(HISTORY / "STAGE0.json")["plants"]
    nulls = {"43-fi-null": read(HISTORY / "NULL_INPUT.json"),
             "29-en-null": read(PILOT_NULL)["null"]["input"]}
    units = {}
    for unit in {unit for lane in LONG + PILOT for unit in lane}:
        name = unit.name
        plant = plants[name.removesuffix("-full")] if not unit.null else None
        files = plant["modes"]["full"]["files"] if plant else nulls[name]
        row = {field: stage(files[field], f"{name}{suffix}")
               for field, suffix in (("packet", ".json"), ("root", ".root.json"))}
        if plant:
            case = read(ROOT / row["packet"]["path"])
            assert len(case["crib"]) == 9 and sum(map(len, case["crib"])) == 1027
            assert all(letter is not None for body in case["crib"] for letter in body)
            assert case["sites"] == [case["n"] * x // case["a"] for x in range(case["a"])]
            row["answer"] = stage(plant["answer"], f"evaluator/{name}.json", evaluator=True)
        else:
            case = read(ROOT / row["packet"]["path"])
            assert sum(x is not None for body in case["crib"] for x in body) == 899
        units[name] = row
    stock = [verify(spec) for spec in read(EPLUS)["dependencies"]]
    compact = [pin(ROOT / "scripts" / path) for path in
               ("ck1571_transport.py", "ck1571_worker.py", "ck1571_runtime.py",
                "dt1568_paths.py", "dt1568_worker.py")]
    for spec in compact[:3]:
        assert spec["sha256"] in COMPACT.read_text(), spec
    job = [pin(ROOT / "scripts" / name) for name in
           ("ft1578_job.py", "ft1578_worker.py", "ft1578_runtime.py", "ft1578_pilot.py")]
    plan = pin(OUT / "PLAN.md")
    write(OUT / "INPUTS.json", dict(source_code=stock + compact, job_freeze=[plan, *job], units=units,
                                   staging_command="python -B scripts/ft1578_prepare.py"))
    assert awake() < deadline, "Stage 2 awake deadline"
    checkpoint("STAGE2", status="FROZEN", plan=plan, manifest=pin(OUT / "INPUTS.json"),
               large_encoder="compact", long_units=5, pilot_units=4,
               copied_bytes=sum(spec["bytes"] for row in units.values() for spec in row.values()),
               answer_access="The copies use committed digests. The job opens an answer after a certificate and child reap.")


if __name__ == "__main__":
    environment(WORK / "tmp")
    prepare()
