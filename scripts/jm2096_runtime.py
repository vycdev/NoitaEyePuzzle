"""Task-local clock and historical tool rebuild for step 2096."""

from pathlib import Path

from dh2050_build import FLAGS
from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write
import sm2092_run as sm
import tr2087_build as build
import tr2087_model as model

OUT = ROOT / "results/jointmove_2096_20261129"
WORK = OUT / "generated"
BUILD = WORK / "build"
ARCHIVE = ROOT / "results/secondmove_2092_20261129"
SEED = "step-2096/2026-11-29/jm2096-v1"
PROGRAM = BUILD / "jm2096-v1"


def checkpoint(label, **fields):
    start = read(OUT / "START.json")
    row = dict(utc=utc(), awake_s=round(awake() - start["awake_start"], 3), **fields)
    write(OUT / f"{label}.json", row)
    print(label, row.get("status", ""), row["awake_s"], flush=True)
    return row


def begin(label):
    start = read(OUT / "START.json")
    end = start["awake_start"] + start["hard_awake_s"] - 180
    if awake() >= end:
        raise TimeoutError("Step 2096 reached the closeout reserve")
    checkpoint(f"{label}_START", status="RUNNING", free_bytes=free_disk(), deadline_awake=end)
    return end


def configure():
    environment(WORK / "tmp")
    interruptible()
    build.WORK, build.BUILD = WORK, BUILD
    build.PROGRAM, build.LEGACY, build.API = (
        BUILD / name for name in ("tr2087-v1", "br2061-v1", "tr2087-score.dylib"))
    model.WORK, model.API, model.ROOT_SEED = WORK, build.API, SEED
    sm.PROGRAM = BUILD / "sm2092-v1"


def archived_case(label, arm):
    archived = read(ARCHIVE / "STAGE1_SEAL.json")["outputs"][f"{label}/{arm}"]
    packet = read(ARCHIVE / "STAGE1_INPUTS.json")["cases"][label]
    return (read(ROOT / verify(archived)["path"]), read(ROOT / verify(packet["packet"])["path"]),
            model.load_sheet(ROOT / verify(packet["answer"])["path"]))


def intake(end):
    frozen = read(ARCHIVE / "PROTOCOL.json")
    specs = {Path(spec["path"]).name: spec for spec in frozen["pins"]
             if Path(spec["path"]).parent == ARCHIVE.relative_to(ROOT) / "generated/build"}
    built = build.build(end)
    dylib = specs[build.API.name]
    build.command([*FLAGS, "-I", str(BUILD), "-dynamiclib", "-install_name", str(sm.ARCHIVE / "generated/build" / Path(dylib["path"]).name),
                   str(ROOT / "scripts/tr2087_score_api.cpp"), "-o", str(build.API)], end)
    sm.BUILD = BUILD
    sm.build_solver(end)
    matched = {name: verify(specs[name], BUILD / name)
               for name in ("tr2087-v1", "sm2092-v1", "tr2087-score.dylib")}
    matched["da2046-v1"] = built["scorer_2046"]
    archived, packet, sheet = archived_case("P-EN1", "residual")
    folder = WORK / "archive-replay"
    observed = sm.stage1_output(packet, folder, "S", end)
    replay = read(ROOT / observed["path"])
    assert replay["chosen"] == archived["chosen"]
    for name in ("score", "trials", "accepted", "seeds", "descents"):
        assert replay["moves"][name] == archived["moves"][name]
    grade = sm.grade_case(packet, replay, sheet)
    assert grade["read"] and grade["certificate"]["exact_bodies"] == 9
    checkpoint("INTAKE", status="PASS", builds=matched, model_files=list(map(pin, build.models())),
               archived_replay=observed, replay_correct=grade["correct"], replay_cpu_s=replay["cpu_s"],
               books=model.ingest_books())


if __name__ == "__main__":
    configure()
    intake(begin("INTAKE"))
