"""Verify and reuse frozen step 2087 code with task-local write paths."""

import shutil
import sys
import time

import tr2087_build as build
import tr2087_model as model
import tr2087_run as runner
from dh2050_build import FLAGS
from dr2012_model import CELLS, LENGTHS
from ft1578_runtime import environment, interruptible, verify, write
from sm2092_runtime import ARCHIVE, BUILD, OUT, ROOT, SEED, WORK, begin, check, checkpoint, pin, program_pins, read


def configure():
    build.WORK, build.BUILD = WORK, BUILD
    build.PROGRAM, build.LEGACY, build.API = (
        BUILD / name for name in ("tr2087-v1", "br2061-v1", "tr2087-score.dylib"))
    model.WORK, model.API = WORK, build.API
    runner.WORK, runner.PROGRAM, runner.LEGACY, runner.OUT = WORK, build.PROGRAM, build.LEGACY, OUT
    # The frozen runner's graders call this function by name.
    runner.checkpoint = checkpoint


def archived_repair(end):
    sealed = read(ARCHIVE / "STAGE1_SEAL.json")["results"]["P-EN2"]
    trial = read(ROOT / verify(sealed)["path"])["chosen"]
    header, *rows = (ROOT / verify(trial["input"])["path"]).read_text().splitlines()
    fields = header.split()
    fields[4] = str(end)
    raw = "\n".join([" ".join(fields), *rows]) + "\n"
    expected = (ROOT / verify(trial["output"])["path"]).read_text()
    result = build.command([str(build.PROGRAM), *map(str, build.models())], end, input=raw,
                           text=True, capture_output=True).stdout
    stable = lambda value: [line for line in value.splitlines() if not line.startswith("cpu ")]
    assert stable(result) == stable(expected)
    assert "final 0 1027 0\n" in result
    inp, out = WORK / "archived-2087.in", WORK / "archived-2087.out"
    inp.write_text(raw)
    out.write_text(result)
    return dict(case="P-EN2", stable=True, archived=sealed, trial=trial["output"],
                input=pin(inp), output=pin(out))


def known_key(end):
    sheet = model.draw("stage0", "known", "G-EN1", lambda: check(end))
    supplies = model.packet(sheet, "stage0", "known", true=True)
    args = (supplies["glyphs"], supplies["deck"], supplies["space"], supplies["space_pull"],
            supplies["extra"], supplies["extra_pull"])
    assert model.scores(*args)[0] == model.reference(*args)[0] == 0
    readback, miss = model.tm.physical_replay(sheet["key"], glyphs=sheet["glyphs"])
    assert miss is None and readback == sheet["plain"]
    assert model.tm.verify_replay(sheet["key"], readback, sheet["glyphs"]) == LENGTHS
    data = model.wire(supplies, supplies["deck"], supplies["extra"], "A", 45, end)
    result = build.command([str(build.PROGRAM), *map(str, build.models())], end,
                           input=data, text=True, capture_output=True).stdout
    assert "final 0 1027 0\n" in result
    key, output = WORK / "known-key.json", WORK / "known-key.out"
    write(key, sheet)
    output.write_text(result)
    return dict(score=0, correct=CELLS, bodies_reencrypted=len(LENGTHS), key=pin(key), output=pin(output))


def stage0_checks(end):
    frozen = read(ARCHIVE / "GATE_PROTOCOL.json")
    for spec in frozen["pins"]:
        verify(spec)
    rebuilt = build.build(end)
    frozen_pins = program_pins()
    dylib = frozen_pins[build.API.name]
    # Preserve the archived Mach-O install ID while writing into our own tree.
    build.command([*FLAGS, "-I", str(BUILD), "-dynamiclib", "-install_name", str(ROOT / dylib["path"]),
                   str(ROOT / "scripts/tr2087_score_api.cpp"), "-o", str(build.API)], end)
    rebuilt["builds"] = [pin(BUILD / name) for name in sorted(frozen_pins)]
    write(WORK / "BUILD.json", rebuilt)
    checked = {name: verify(spec, BUILD / name) for name, spec in frozen_pins.items()}
    replay = archived_repair(end)
    model.ROOT_SEED = SEED
    books = model.ingest_books()
    roundtrip = known_key(end)
    checkpoint("STAGE0_CHECKS", status="PASS", frozen_builds=checked, build=rebuilt,
               archived_repair=replay, known_key=roundtrip, books=books)


def p26(end):
    if read(OUT / "STAGE0_CHECKS.json")["status"] != "PASS":
        raise RuntimeError("Stage 0 checks need to pass first")
    frozen = read(ARCHIVE / "GATE_PROTOCOL.json")
    assert frozen["cap_cpu_s"] == runner.SWEEP_CAP == 1800
    assert frozen["second_site_withheld"] and frozen["decision"] == "PASS_FIXED"
    label = "random-deck"
    existing = read(ARCHIVE / "STAGE3_INPUTS.json")["cases"][label]
    directory = WORK / "p26"
    for sub in ("solver", "graded"):
        (directory / sub).mkdir(parents=True, exist_ok=True)
    local = directory / "solver" / f"{label}.json"
    shutil.copyfile(ROOT / verify(existing["packet"])["path"], local)
    row = dict(existing, packet=verify(existing["packet"], local))
    run = runner.Run(directory, label, row, frozen["cap_cpu_s"])
    try:
        while run.completed is None:
            check(end)
            if run.process is None:
                run.next_request(end)
            else:
                time.sleep(.2)
                run.poll()
    finally:
        run.terminate()
    rows = runner.assess("P26_RANDOM", directory, {label: row},
                         {label: pin(run.folder / "COMPLETE.json")})
    row = rows[label]
    partial = read(ARCHIVE / "STAGE3_PARTIAL.json")
    original = partial["rows"]
    for name, receipt in read(ARCHIVE / "STAGE3_PARTIAL_SEAL.json")["results"].items():
        assert name in original
        verify(receipt)
    plants = sum(graded["read"] for graded in original.values() if graded["role"] == "plant")
    controls = {name: graded for name, graded in {**original, label: row}.items() if "keyless" in graded}
    assert len(controls) == 3
    if row["keyless"] and row["cpu_s"] < 1797:
        raise RuntimeError("Keyless random-deck control did not spend its frozen budget")
    checkpoint("P26", status="PASS" if plants >= 3 and all(r["keyless"] for r in controls.values()) else "FAIL",
               certified_plants=plants, plant_cases=4, controls=controls, random_budget_cpu_s=1800,
               historical_partial=pin(ARCHIVE / "STAGE3_PARTIAL.json"), frozen=pin(ARCHIVE / "GATE_PROTOCOL.json"),
               sealed_input=existing["packet"], parent_cpu_s=run.completed["scout_cpu_s"],
               native_cpu_s=sum(t["cpu_s"] for t in run.completed["trials"]),
               trials=[{k: trial[k] for k in ("site", "arm", "cap_cpu_s", "cpu_s", "score", "native_cap")}
                       for trial in run.completed["trials"]])


if __name__ == "__main__":
    environment(WORK / "tmp")
    interruptible()
    configure()
    action, = sys.argv[1:]
    entry = {"checks": stage0_checks, "p26": p26}[action]
    stage = "STAGE0_CHECKS" if action == "checks" else "P26"
    try:
        entry(begin(stage))
    except Exception as error:
        checkpoint(f"{stage}_ERROR", status="ERROR", error=repr(error))
        raise
