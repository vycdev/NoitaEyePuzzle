"""Clock, frozen builds and replay for the scramble-restart puzzle study."""

from pathlib import Path
import sys

from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write
import jm2096_run as joint
import tr2087_build as build
import tr2087_model as model
import sm2092_run as sm

OUT = ROOT / "results/scramblerestart_2099_20261129"
WORK = OUT / "generated"
BUILD = WORK / "build"
ARCHIVE = ROOT / "results/jointmove_2096_20261129"
SEED = "step-2099/2026-11-29/scramble-restart"
CPU_RESERVE = .25


def checkpoint(label, **fields):
    start = read(OUT / "START.json")
    row = dict(utc=utc(), awake_s=round(awake() - start["awake_start"], 3), **fields)
    write(OUT / f"{label}.json", row)
    print(label, row.get("status", ""), row["awake_s"], flush=True)
    return row


def begin(label):
    start = read(OUT / "START.json")
    end = start["awake_start"] + start["hard_awake_s"] - 120
    sm.check(end)
    checkpoint(f"{label}_START", status="RUNNING", free_bytes=free_disk(), deadline_awake=end)
    return end


def setup():
    environment(WORK / "tmp")
    interruptible()
    build.WORK, build.BUILD = WORK, BUILD
    build.PROGRAM, build.LEGACY, build.API = (
        BUILD / name for name in ("tr2087-v1", "br2061-v1", "tr2087-score.dylib"))
    model.WORK, model.API, model.ROOT_SEED = WORK, build.API, SEED
    joint.BUILD, joint.PROGRAM = BUILD, BUILD / "jm2096-v1"


def pinned_json(spec):
    return read(ROOT / verify(spec)["path"])


def archive_specs(book):
    cases = read(ARCHIVE / "STAGE1_INPUTS.json")["cases"]
    inputs = cases[book]
    output = read(ARCHIVE / "STAGE1_SEAL.json")["outputs"][f"{inputs['label']}-joint"]
    return dict(packet=inputs["packet"], answer=inputs["answer"], chosen=output)


def native_trial(packet, arm, cap, end, folder, name, pull=None, size=0):
    if arm == "K":
        daemon = build.PROGRAM
        wire = model.wire(dict(packet, extra_pull=pull), packet["deck"], packet["extra"],
                          arm, cap - CPU_RESERVE, end)
    else:
        daemon = joint.PROGRAM
        wire = sm.wire(packet, arm, cap - CPU_RESERVE, end, size=size)
    out, timing = sm.native([str(daemon), *map(str, build.models())], wire, folder, name, end)
    assert timing["cpu_s"] <= cap, (name, timing["cpu_s"], cap)
    if arm == "K":
        result = joint.parse_repair(out, packet["extra"], cap, timing["cpu_s"], arm, False)
    else:
        result = joint.parse_joint(out)
    return dict(chosen=result, **timing)


def intake(end):
    frozen = read(ARCHIVE / "PROTOCOL.json")
    for spec in frozen["pins"]:
        if Path(spec["path"]).parent == Path("scripts"):
            verify(spec)
    built = build.build(end)
    core = (ROOT / "scripts/sm2092_v1.cpp").read_text().split("\nint main()", 1)[0]
    (BUILD / "jm2096_sm_core.hpp").write_text(core + "\n")
    joint.compile_joint(end)
    paths = ("tr2087-v1", "jm2096-v1", "jm2096_reader.cpp", "jm2096_sm_core.hpp")
    archived = {Path(spec["path"]).name: spec for spec in frozen["pins"]
                if Path(spec["path"]).parent == ARCHIVE.relative_to(ROOT) / "generated/build"}
    matches = {name: verify(archived[name], BUILD / name) for name in paths}
    book = "P-FI1"
    specs = archive_specs(book)
    packet, archived_result = pinned_json(specs["packet"]), pinned_json(specs["chosen"])
    sheet = model.load_sheet(ROOT / verify(specs["answer"])["path"])
    replay = native_trial(packet, "J", 1800, end, WORK / "intake", "archived-p-fi1")
    result = replay["chosen"]
    same = ("score", "deck", "pull", "names")
    assert all(result[field] == archived_result["chosen"][field] for field in same)
    grade = model.grade(dict(packet, extra_pull=result["pull"]), dict(result, site=packet["extra"]), sheet)
    assert grade["read"] and grade["certificate"]["exact_bodies"] == 9
    spec = model.books()["G-EN1"]["file"]
    book_copy = build.pinned_file(spec, WORK / "books" / f"pg{model.books()['G-EN1']['id']}.txt")
    fresh = model.draw("STAGE0", "roundtrip", "G-EN1", lambda: sm.check(end))
    known = model.packet(fresh, "STAGE0", "roundtrip", true=True)
    path, miss = model.tm.physical_replay(fresh["key"], glyphs=known["glyphs"])
    assert miss is None and path == fresh["plain"]
    assert model.tm.verify_replay(fresh["key"], path, known["glyphs"]) == model.LENGTHS
    score, _, _ = model.reference(known["glyphs"], known["deck"], known["space"], known["space_pull"],
                                  known["extra"], known["extra_pull"])
    assert score == 0
    roundtrip = native_trial(known, "K", 90, end, WORK / "intake", "known-key", pull=known["extra_pull"])
    assert roundtrip["chosen"]["score"] == 0
    fresh_file = WORK / "intake/roundtrip.json"
    write(fresh_file, fresh)
    checkpoint("STAGE0", status="PASS", build_hashes=matches, upstream_builds=built, roundtrip_book=book_copy,
               replay=dict(book=book, archives=specs, matching_fields=same, correct=grade["correct"],
                           exact_bodies=9, output=replay["output"], cpu_s=replay["cpu_s"]),
               known_key=dict(correct=model.CELLS, exact_bodies=9, score=0, sheet=pin(fresh_file),
                              output=roundtrip["output"], cpu_s=roundtrip["cpu_s"]))


if __name__ == "__main__":
    setup()
    try:
        intake(begin("STAGE0"))
    except Exception as error:
        checkpoint("STAGE0", status="ERROR", error=f"{type(error).__name__}: {error}")
        raise
