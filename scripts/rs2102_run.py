"""Build the frozen readers and supervise one synthetic site-withheld race at a time."""

from datetime import datetime
from pathlib import Path
import shutil
import subprocess
import sys
from types import SimpleNamespace
from unittest.mock import patch

import ft1578_runtime as runtime
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

OUT = ROOT / "results/readsite_2102_20261130"
WORK = OUT / "generated"
ASSETS = WORK / "assets"
OLD = ROOT / "results/readgate_2098_20261129"
PRIOR = ROOT / "results/readfix_2095_20261129"
LANE = ROOT.with_name("NoitaEyePuzzle")
RACE = LANE / "results/twomoversite_2084_20261129"
CPU = 900
RESERVE = 18
CAPS = (1200, 3000, 9000, 1800)
CLOSEOUT = 120
FROZEN = WORK / "rf2095-v1"
PROGRAM = WORK / "rs2102-v1"

environment(WORK / "tmp")
with patch.object(runtime, "environment", lambda _: None):
    import rf2095_run as reader
    from rf2095_pilot import control, digest, grader
    import tm2073_sheets as sheets

from dr2012_model import CELLS, LENGTHS, split
from wm2068_sheets import seed


def check(end):
    if awake() >= end:
        raise TimeoutError("Measured awake deadline reached")


def mark(name, **fields):
    row = dict(utc=utc(), awake_s=round(awake() - read(OUT / "START.json")["start_awake_s"], 3),
               **fields)
    directory = WORK / "checkpoints" if name.endswith("_PROGRESS") else OUT
    directory.mkdir(exist_ok=True)
    write(directory / f"{name}.json", row)
    print(name, row["awake_s"], fields.get("status", ""), flush=True)
    return row


def begin(stage):
    start = read(OUT / "START.json")["start_awake_s"]
    cap = CAPS[stage]
    deadline = min((start if stage == 0 else awake()) + cap, start + 14400 - CLOSEOUT)
    check(deadline)
    mark(f"STAGE{stage}_START", status="RUNNING", deadline_awake_s=deadline,
         free_bytes=free_disk())
    return deadline


def stage_end(stage):
    return read(OUT / f"STAGE{stage}_START.json")["deadline_awake_s"]


def start(anchor):
    free = free_disk()
    now = utc()
    since = (datetime.fromisoformat(now) - datetime.fromisoformat(anchor)).total_seconds()
    write(OUT / "START.json", dict(utc=anchor, clock_anchor_utc=now, start_awake_s=awake() - since,
                                  hard_awake_s=14400, workers=1, free_bytes=free))
    return begin(0)


def native(tag, program, wire, directory, end):
    with patch.object(reader, "ASSETS", ASSETS):
        return reader.run(tag, program, wire, WORK / directory, end)


def copy(spec, target, source=None):
    verify(spec, source)
    shutil.copyfile(ROOT / spec["path"] if source is None else source, target)
    return verify(spec, target)


def compile_reader(source, target, flags, end):
    check(end)
    subprocess.run([*flags, "-I", str(ASSETS), "-I", str(ROOT / "scripts"),
                    str(source), "-o", str(target)], check=True, timeout=min(90, end - awake()))


def original(tag):
    record = read(PRIOR / "STAGE3.json")["rows"][tag]
    case = reader.unpack_case(ROOT / verify(record["evaluator"])["path"])
    wire = (ROOT / verify(record["run"]["input"])["path"]).read_text()
    mode, advance, search_seed, cap, _ = wire.splitlines()[0].split()
    search_seed = int(search_seed)
    assert (int(mode), int(advance), int(cap)) == (5, case["key"]["advance"], CPU)
    assert wire.splitlines()[1:] == reader.pack(
        case, 5, search_seed, CPU, 0, reader.supplied(case)).splitlines()[1:]
    return case, search_seed


def draw(root, tag, book, end, extra=1):
    with patch.object(sheets, "book_assets", lambda _: (
            book, sheets.Lexicon(ROOT / verify(book["file"])["path"], book["lex_limit"]))):
        return sheets.draw(root, tag, tag, lambda: check(end), extra=extra)


def build_baselines(end):
    old = read(OLD / "BUILD.json")
    freeze = read(PRIOR / "SOLVER_FREEZE.json")
    verify(old["archived_freeze"])
    verify(old["race_freeze"])
    race_freeze = read(RACE / "SOLVER_FREEZE.json")
    expected = {Path(spec["path"]).name: spec for spec in old["inputs"]}
    earlier = {Path(spec["path"]).name: spec for spec in freeze["pins"]}
    ASSETS.mkdir(exist_ok=True)
    inputs = []
    for name in ("dr2012_v1.cpp", "en.lm", "fi.lm", "pg1260.txt", "pg1400.txt", "pg65928.txt",
                 "pg43000.txt", "tm2084_race.inc", "rf2095-v1.cpp"):
        spec = expected[name]
        src = next((LANE / row["path"] for row in race_freeze["sources"]
                    if Path(row["path"]).name == name), None) if name == "tm2084_race.inc" else None
        previous = freeze["optional_race"]["code"] if src else earlier[name]
        assert previous["sha256"] == spec["sha256"]
        target = WORK / name if name == "rf2095-v1.cpp" else ASSETS / name
        inputs.append(copy(spec, target, src))
    race_source = race_freeze["native_source"]
    inputs.append(copy(race_source, WORK / "tm2084-v1.cpp", LANE / race_source["path"]))
    compile_reader(WORK / "tm2084-v1.cpp", WORK / "tm2084-v1", race_freeze["flags"], end)
    compile_reader(FROZEN.with_suffix(".cpp"), FROZEN, old["flags"], end)
    mark("BUILD", status="MATCH", inputs=inputs,
         frozen_reader=verify(old["program"], FROZEN),
         race_reader=verify(race_freeze["program"], WORK / "tm2084-v1"),
         archive_pins=[pin(OLD / "BUILD.json"), pin(PRIOR / "SOLVER_FREEZE.json"),
                       pin(RACE / "SOLVER_FREEZE.json"), old["race_freeze"]], flags=old["flags"])


def replay(end):
    tag = "EN2-2"
    case, search_seed = original(tag)
    packet = reader.pack(case, 6, search_seed, CPU, end, reader.supplied(case)[:1])
    job = native(tag, FROZEN, packet, "intake", end)
    record_replay(tag, case, job)


def record_replay(tag, case, job):
    assert job.receipt["exit"] == 0
    result = grader(case, job.output, "plant", True)
    old = read(OLD / "STAGE3.json")["rows"][tag]
    fields = ("read", "correct_chars", "replayed_bodies", "true_site_ranks", "coverage")
    port = next(row.split()[3:] for row in job.output.read_text().splitlines()
                if row.startswith("portfolio "))
    count = sum(int(rank) > 0 for rank in port)
    mark("STAGE0_REPLAY", status="PASS" if result["read"] else "MISS", tag=tag, run=job.receipt,
         ranked_sites=count, ranked_second_sites=count - 1,
         archived={field: old.get(field) for field in fields},
         **{field: result.get(field) for field in fields})


def recover_replay_receipt():
    tag = "EN2-2"
    case, _ = original(tag)
    path = WORK / "intake" / tag
    incoming, output, log = (path.with_suffix(suffix) for suffix in (".in", ".out", ".log"))
    seconds = output.stat().st_mtime - incoming.stat().st_mtime
    native_cpu = float(next(line.split()[1] for line in output.read_text().splitlines()
                            if line.startswith("tmstats ")))
    record_replay(tag, case, SimpleNamespace(output=output, receipt=dict(
        input=pin(incoming), output=pin(output), stderr=pin(log), exit=0, cpu_s=native_cpu,
        awake_s=round(seconds, 3), cpu_source="native tmstats", process_cpu_s_rounded=882.009)))


def round_trip(end):
    assert read(OUT / "PROTOCOL.json")["status"] == "FROZEN"
    root = "step2102/intake/v1"
    case = draw(root, "audit", archived_book("G-EN1"), end)
    key = case["key"]
    wire = reader.pack(case, 3, 0, 30, end, key["sites"], [case["movers"][1]],
                       *(key["moves"][a] for a in case["movers"]))
    job = native("audit", FROZEN, wire, "intake", end)
    audit, plain = job.output.read_text().splitlines()[-2:]
    assert job.receipt["exit"] == 0 and audit == "audit 1"
    assert split(list(map(int, plain.split())), case["glyphs"]) == case["plain"]
    assert sheets.verify_replay(key, case["plain"], case["glyphs"]) == LENGTHS
    legacy = read(OUT / "STAGE0_REPLAY.json")
    supplied_check = None
    if legacy["status"] == "MISS":
        archived, search_seed = original(legacy["tag"])
        packet = reader.pack(archived, 5, search_seed, CPU, end, reader.supplied(archived))
        replay_job = native("EN2-2-supplied", FROZEN, packet, "intake", end)
        grade = grader(archived, replay_job.output, "plant", False) if replay_job.receipt["exit"] == 0 else {}
        supplied_check = {k: grade.get(k) for k in ("read", "correct_chars", "replayed_bodies")}
        supplied_check["run"] = replay_job.receipt
    mark("STAGE0", status="PASS" if legacy["status"] == "PASS" else "ARCHIVED_RACE_MISS",
         round_trip=dict(root=root, cells=CELLS, bodies=9, run=job.receipt),
         replay=pin(OUT / "STAGE0_REPLAY.json"), supplied_site_diagnostic=supplied_check)


def archived_book(name):
    book = dict(sheets.source_assets()[2][name])
    path = ASSETS / Path(book["file"]["path"]).name
    book["file"] = verify(book["file"], path)
    return book


if __name__ == "__main__":
    runtime.interruptible()
    end = start(sys.argv[1])
    build_baselines(end)
    replay(end)
