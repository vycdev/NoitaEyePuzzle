"""Verify and run the eight sealed P34 puzzle packets with the frozen reader."""

from argparse import ArgumentParser
from datetime import datetime
from pathlib import Path
import shutil
from unittest.mock import patch

import ft1578_runtime as runtime
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

OUT = ROOT / "results/p34gate_2109_20261130"
WORK = OUT / "generated"
ARCHIVE = ROOT / "results/readsite_2102_20261130"
PROGRAM = ARCHIVE / "generated/rs2102-v1"
MODELS = ARCHIVE / "generated/assets"
LANE1 = ROOT.with_name("NoitaEyePuzzle")
BF = LANE1 / "results/bankfreeopen_2107_20261130"
LONG_ROOT = ROOT.with_name("NoitaEyePuzzle-longjob-keydeckjob_2091")
LONG_LOG = ROOT.parent.parent / "eyeloop/longjob/job.log"
LIMIT = 14400
CLOSEOUT = 150
SEARCH_MIN_CPU = 881.85


def mark(name, **details):
    start = read(OUT / "START.json")["start_awake"]
    elapsed = awake() - start
    row = dict(utc=utc(), awake_s=round(elapsed, 3), remaining_awake_s=round(LIMIT - elapsed, 3),
               **details)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status"), row["awake_s"], flush=True)
    return row


def check(end):
    if awake() >= end:
        raise TimeoutError("Measured awake deadline reached")


def begin(stage, cap):
    start = read(OUT / "START.json")["start_awake"]
    end = min((start if stage == "STAGE0" else awake()) + cap, start + LIMIT - CLOSEOUT)
    check(end)
    assert not (OUT / f"{stage}_START.json").exists()
    mark(f"{stage}_START", status="RUNNING", deadline_awake=end, free_bytes=free_disk())
    return end


def initialize(anchor):
    environment(WORK / "tmp")
    runtime.interruptible()
    if anchor:
        assert not (OUT / "START.json").exists()
        now = utc()
        elapsed = (datetime.fromisoformat(now) - datetime.fromisoformat(anchor)).total_seconds()
        write(OUT / "START.json", dict(utc=anchor, start_awake=awake() - elapsed,
                                      limit_awake_s=LIMIT, workers=1, free_bytes=free_disk()))


def long_job():
    tail = LONG_LOG.read_text().splitlines()[-12:]
    base = "results/keydeckjob_2091/generated"
    clones = [LONG_ROOT, *sorted(ROOT.parent.glob(LONG_ROOT.name + "-*"))]
    for clone in clones:
        path = clone / base
        if (path / "RESULT.json").is_file():
            return dict(status="FINISHED", tail=tail, directory=str(path),
                        result=pin(path / "RESULT.json"), progress=pin(path / "PROGRESS.json"))
    progress = read(LONG_ROOT / base / "PROGRESS.json")
    return dict(status="NO_TERMINAL_RECEIPT", tail=tail,
                progress={k: progress[k] for k in ("phase", "stage", "done", "remaining")
                          if k in progress} if progress else None)


def load_bf():
    # Use the same source as 2107 and local copies of its frozen native library and lexicon.
    with patch.object(runtime, "environment", lambda _: None):
        import bf2107_search as bf
    bf.BUILD = WORK / "bf"
    bf.LEXICON = bf.BUILD / "lexicon.json.gz"
    return bf


def check_bf():
    freeze = read(BF / "BF2107_V1_SHA256.json")
    plan_pin = verify(freeze["protocol"], BF / "BF2107_V1.json")
    plan = read(BF / "BF2107_V1.json")
    assert plan["id"] == "bf2107-v1" and plan["sizes"] == [8, 16]
    sources = [spec for spec in plan["source"]
               if Path(spec["path"]).name in ("bf2107_search.py", "bf2107_pilot.py", "bf2107_refute.cpp")]
    assert len(sources) == 3
    verified = [verify(spec) for spec in sources]
    native_dir = WORK / "bf"
    native_dir.mkdir(exist_ok=True)
    for name, spec in (("build", plan["build"]), ("lexicon", plan["lexicon"]["file"])):
        upstream = LANE1 / spec["path"]
        verify(spec, upstream)
        local = native_dir / upstream.name
        shutil.copyfile(upstream, local)
        verified.append(verify(spec, local) | {"upstream": str(upstream), "role": name})
    return plan, dict(protocol=plan_pin, files=verified, geometry=verify(plan["geometry"]))


def precheck():
    end = begin("STAGE0", 900)
    seal = read(ARCHIVE / "P34_INPUT_SEAL.json")
    protocol = read(ARCHIVE / "PROTOCOL.json")
    freeze = read(ARCHIVE / "SOLVER_FREEZE.json")
    build = read(ARCHIVE / "BUILD.json")
    assert seal["status"] == "SEALED" and seal["arm"] == freeze["arm"] == "A"
    assert freeze["cpu_s"] == protocol["schedule"]["cpu_s"] == 900
    assert freeze["schedule"] == protocol["schedule"] and freeze["schedule"]["naming_reserve"] == 18
    assert freeze["pass_required"] == 3 and freeze["required_chars"] == 1007
    verify(seal["protocol"])
    verify(protocol["build"])
    assert freeze["builds"] == protocol["arms_build"]
    builds = [verify(spec) for spec in freeze["builds"]]
    tables = [verify(spec) for spec in build["inputs"] if Path(spec["path"]).suffix == ".lm"]
    assert [Path(spec["path"]).name for spec in tables] == ["en.lm", "fi.lm"]
    wires = {}
    for tag in seal["order"]:
        spec = verify(seal["packets"][tag]["public_wire"])
        lines = (ROOT / spec["path"]).read_bytes().splitlines()
        mode, advance, _, cpu, deadline = map(int, lines[0].split())
        assert (mode, advance, cpu, deadline) == (7, 1, 900, 0)
        assert len(lines) == 14 and lines[-3] == b"0" and lines[-1] == b"-1"
        wires[tag] = spec
    assert len(wires) == 8
    long_state = long_job()
    plan, bf_pins = check_bf()
    bf = load_bf()

    import cd2089_run as generator
    from cd2089_banks import tree_ok
    from dr2012_model import LENGTHS, encrypt, replay, support, trace
    from itertools import pairwise
    from wl2011_cases import source_parts

    geometry = read(ROOT / plan["geometry"]["path"])
    smoke_root = "step2109/known/v1"
    book = freeze["source_books"]["EN1"]
    with patch.object(generator, "check", lambda: check(end)):
        plain, source = generator.draw_plain(book, smoke_root, "smoke", geometry, source_parts(geometry))
        key, glyphs, draws = generator.draw_cipher(plain, smoke_root, "smoke", 16, align_glyph=False)
    assert tree_ok(plain, geometry) and tree_ok(glyphs, geometry)
    assert encrypt(key, plain) == glyphs and trace(key, glyphs) == plain
    assert support(key) == 16 and replay(key, plain, glyphs) == LENGTHS
    assert all(a != b for body in glyphs for a, b in pairwise(body))
    tree = bf.Tree.published(geometry)
    pattern = bf.canonical(tree.gather(plain), bf.SPACE)
    refute = bf.Refuter(tree, glyphs)
    assert all(not refute(pattern[:i]) for i in range(1, len(pattern) + 1))
    target = WORK / "known.json"
    write(target, dict(root=smoke_root, book=book, source=source, key=key,
                       plain=plain, glyphs=glyphs, move_draws=draws))
    check(end)
    mark("STAGE0", status="PASS", p34=dict(seal=pin(ARCHIVE / "P34_INPUT_SEAL.json"),
         freeze=pin(ARCHIVE / "SOLVER_FREEZE.json"), builds=builds, tables=tables, wires=wires),
         bf=bf_pins, known=dict(file=pin(target), bodies=9, cells=sum(LENGTHS),
         doubles=0, accepted_prefix_cells=len(pattern), clocks=30), long_job=long_state)


def open_answer(seal, tag):
    expected = seal["packets"][tag]["answer_sha256"]
    path = ARCHIVE / "generated/evaluator/P34" / (tag + ".json")
    assert pin(path)["sha256"] == expected
    fixture = read(path)
    moves = fixture["case"]["key"].get("moves")
    if moves is not None:
        fixture["case"]["key"]["moves"] = {int(k): value for k, value in moves.items()}
    return fixture


def gate():
    precheck_receipt = read(OUT / "STAGE0.json")
    assert precheck_receipt["status"] == "PASS"
    end = begin("STAGE1", 9500)

    with patch.object(runtime, "environment", lambda _: None):
        from rs2102_pilot import reader
    seal = read(ROOT / verify(precheck_receipt["p34"]["seal"])["path"])
    for spec in (*precheck_receipt["p34"]["builds"], *precheck_receipt["p34"]["tables"]):
        verify(spec)
    directory = WORK / "p34"
    directory.mkdir(exist_ok=False)
    rows = {}
    for tag in seal["order"]:
        if awake() >= end:
            break
        spec = verify(seal["packets"][tag]["public_wire"])
        packet = (ROOT / spec["path"]).read_text()
        header, rest = packet.split("\n", 1)
        # The sealed zero field is the documented placeholder for this watchdog.
        header = header.rsplit(" ", 1)[0] + f" {end:.6f}"
        with patch.object(reader, "ASSETS", MODELS):
            job = reader.run(tag, PROGRAM, header + "\n" + rest, directory, end)
        rows[tag] = job.receipt
        write(directory / "progress.json", rows)
    full_seal = len(rows) == len(seal["order"])
    mark("P34_OUTPUT_SEAL", status="SEALED" if full_seal else "PARTIAL",
         order=seal["order"], rows=rows, missing=[x for x in seal["order"] if x not in rows])
    if not full_seal:
        mark("STAGE1", status="INCOMPLETE", reason="Awake deadline before all packet outputs were sealed",
             answers_opened=0, output_seal=pin(OUT / "P34_OUTPUT_SEAL.json"))
        return

    grade()


def grade():
    assert not (OUT / "STAGE1.json").exists()
    receipt = read(OUT / "STAGE0.json")
    seal = read(ROOT / verify(receipt["p34"]["seal"])["path"])
    output_receipt = read(OUT / "P34_OUTPUT_SEAL.json")
    assert output_receipt["status"] == "SEALED" and output_receipt["order"] == seal["order"]
    rows = output_receipt["rows"]
    assert set(rows) == set(seal["order"])
    with patch.object(runtime, "environment", lambda _: None):
        from rs2102_pilot import evaluate, wire

    # Check every output pin before touching the first evaluator file.
    for receipt in rows.values():
        verify(receipt["output"])
        verify(receipt["stderr"])
        verify(receipt["input"])
    output_seal = pin(OUT / "P34_OUTPUT_SEAL.json")
    graded = {}
    for tag in seal["order"]:
        fixture = open_answer(seal, tag)
        original = (ROOT / verify(seal["packets"][tag]["public_wire"])["path"]).read_text()
        assert wire(fixture["case"], fixture["search_seed"], fixture["site"], "A", 0) == original
        run = rows[tag]
        row = dict(label=fixture["label"], role=fixture["role"], cpu_s=run["cpu_s"],
                   native_exit=run["exit"])
        if run["exit"] == 0:
            result = evaluate(fixture, ROOT / run["output"]["path"])
            differences = result.pop("equivalent_differences", [])
            row.update(result)
            row["differences"] = len(differences) if row["legal_keys"] and row["role"] == "plant" else None
            row["full_search_budget"] = row["native_cpu_s"] >= SEARCH_MIN_CPU
        graded[tag] = row
    plants = [row for row in graded.values() if row["role"] == "plant"]
    controls = [row for row in graded.values() if row["role"] != "plant"]
    assert len(plants) == len(controls) == 4
    assert {row["role"] for row in controls} == {"W4", "separator16", "shuffle", "wrong-deck"}
    reads = sum(bool(row.get("read")) for row in plants)
    keyless = sum(bool(row.get("keyless")) for row in controls)
    full_controls = sum(bool(row.get("keyless") and row["full_search_budget"]) for row in controls)
    passed = reads >= 3 and full_controls == 4
    mark("STAGE1", status="PASS" if passed else "FAIL", reads=reads,
         exact=sum(bool(row.get("exact")) for row in plants), controls_keyless=keyless,
         controls_keyless_full_budget=full_controls, cases=graded, output_seal=output_seal,
         cpu_s=round(sum(row["cpu_s"] for row in graded.values()), 6),
         actual_input_recovery_authorized=False)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("precheck", "gate", "grade"))
    parser.add_argument("--start")
    args = parser.parse_args()
    initialize(args.start)
    {"precheck": precheck, "gate": gate, "grade": grade}[args.stage]()


if __name__ == "__main__":
    main()
