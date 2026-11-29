"""Frozen solver intake and receipts for the support-ranking experiment."""

from pathlib import Path
import shutil
import sys

from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write
import sr2099_pilot as previous
import sr2099_runtime as runtime
import tr2087_model as model

OUT = ROOT / "results/supportseed_2104_20261130"
WORK = OUT / "generated"
BUILD = WORK / "build"
PRIOR = ROOT / "results/scramblerestart_2099_20261129"
DEV = ROOT / "results/jointmove_2096_20261129"
ROOT_SEED = "step-2104/2026-11-30/support-seeded"


def checkpoint(stage, **fields):
    start = read(OUT / "START.json")
    receipt = dict(utc=utc(), awake_s=round(awake() - start["awake_start"], 3), **fields)
    write(OUT / f"{stage}.json", receipt)
    print(stage, receipt.get("status"), receipt["awake_s"], flush=True)
    return receipt


def check(end):
    if awake() >= end:
        raise TimeoutError("Step 2104 reached its measured awake cutoff")


def begin(stage):
    start = read(OUT / "START.json")
    end = start["awake_start"] + start["hard_awake_s"] - 120
    check(end)
    checkpoint(f"{stage}_START", status="RUNNING", deadline_awake=end, free_bytes=free_disk())
    return end


def configure():
    environment(WORK / "tmp")
    interruptible()
    runtime.WORK, runtime.BUILD, runtime.SEED = WORK, BUILD, ROOT_SEED
    runtime.setup()
    runtime.build.pinned_file = copy_local
    previous.WORK, previous.BUILD, previous.PROGRAM = WORK, BUILD, BUILD / "jm2099-v1"


def copy_local(spec, destination):
    source = ROOT / verify(spec)["path"]
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, destination)
    return dict(source=str(source.relative_to(ROOT)), copy=verify(spec, destination))


def book_source(book):
    spec = model.books()[book]["file"]
    basename = f"pg{model.books()[book]['id']}.txt"
    candidates = (ROOT / spec["path"], PRIOR / "generated/books" / basename,
                  DEV / "generated/books" / basename)
    for path in candidates:
        if path.is_file():
            return verify(spec, path)
    raise FileNotFoundError(f"Pinned book absent from the named local archives: {basename}")


def intake(end):
    protocol = read(PRIOR / "PILOT_PROTOCOL.json")
    for spec in protocol["pins"]:
        if Path(spec["path"]).parent == Path("scripts"):
            verify(spec)
    built = runtime.build.build(end)
    core = (ROOT / "scripts/sm2092_v1.cpp").read_text().split("\nint main()", 1)[0]
    (BUILD / "jm2096_sm_core.hpp").write_text(core + "\n")
    runtime.joint.compile_joint(end)
    previous.assemble(end)
    pinned = {Path(spec["path"]).name: spec for spec in protocol["pins"]
              if Path(spec["path"]).parent == PRIOR.relative_to(ROOT) / "generated/build"}
    names = ("tr2087-v1", "jm2099-v1", "sr2099_k24.hpp", "sr2099_reader.cpp")
    matches = {name: verify(pinned[name], BUILD / name) for name in names}

    entry = read(PRIOR / "STAGE2_INPUTS.json")["cases"]["P-EN2"]
    archived = read(PRIOR / "STAGE2_SEAL.json")["outputs"][entry["label"]]
    packet, previous_result = map(runtime.pinned_json, (entry["packet"], archived))
    replay = previous.run(packet, WORK / "intake", "archived-p-en2", end)
    fields = ("score", "deck", "pull", "names")
    assert all(replay["chosen"][key] == previous_result["chosen"][key] for key in fields)
    sheet = model.load_sheet(ROOT / verify(entry["answer"])["path"])
    chosen = replay["chosen"]
    grade = model.grade(dict(packet, extra_pull=chosen["pull"]), dict(chosen, site=packet["extra"]), sheet)
    assert grade["correct"] == model.CELLS and grade["certificate"]["exact_bodies"] == 9

    book = model.books()["G-EN1"]
    book_copy = copy_local(book_source("G-EN1"), WORK / "books" / f"pg{book['id']}.txt")
    label = "known-key"
    fresh = model.draw("STAGE0", label, "G-EN1", lambda: check(end))
    known = model.packet(fresh, "STAGE0", label, true=True)
    fresh_file = WORK / "intake/roundtrip.json"
    write(fresh_file, fresh)
    path, miss = model.tm.physical_replay(fresh["key"], glyphs=known["glyphs"])
    assert miss is None and path == fresh["plain"]
    exact_bodies = len(model.tm.verify_replay(fresh["key"], path, known["glyphs"]))
    result = runtime.native_trial(known, "K", 90, end, WORK / "intake", label, pull=known["extra_pull"])
    score = model.reference(known["glyphs"], known["deck"], known["space"], known["space_pull"],
                            known["extra"], known["extra_pull"])[0]
    assert result["chosen"]["score"] == score == 0 and exact_bodies == 9
    checkpoint("STAGE0", status="PASS", builds=matches, dependencies=built, roundtrip_book=book_copy,
               replay=dict(label=entry["label"], fields=fields, correct=grade["correct"], exact_bodies=9,
                           archived=archived, **{k: replay[k] for k in ("cpu_s", "input", "output", "stderr")}),
               known_key=dict(correct=model.CELLS, exact_bodies=exact_bodies, score=score,
                              sheet=pin(fresh_file), **{k: result[k] for k in ("cpu_s", "input", "output", "stderr")}))


if __name__ == "__main__":
    assert sys.argv[1:] == ["intake"]
    configure()
    try:
        intake(begin("STAGE0"))
    except Exception as error:
        checkpoint("STAGE0", status="ERROR", error=f"{type(error).__name__}: {error}")
        raise
