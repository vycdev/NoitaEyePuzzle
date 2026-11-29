"""Run the P32 two-mover practice reader with one native worker."""

import argparse
from datetime import datetime
from functools import partial
from pathlib import Path
import shutil
import subprocess
from unittest.mock import patch

import ft1578_runtime as runtime
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

OUT = ROOT / "results/readgate_2098_20261129"
BULK = OUT / "generated"
ASSETS = BULK / "assets"
PRIOR = ROOT / "results/readfix_2095_20261129"
LANE1 = ROOT.with_name("NoitaEyePuzzle")
ARCHIVE = LANE1 / "results/twomoversite_2084_20261129"
PROGRAM = BULK / "rf2095-v1"
CPU = 900
RESERVE = 18
HARD_CAP = 12600
CLOSEOUT = 150
REPLAY = "EN2-1"

# Keep prior controllers' import-time setup out of the original run directories.
environment(BULK / "tmp")
with patch.object(runtime, "environment", lambda _: None):
    import rf2095_run as archived
    from rf2095_pilot import grader, search_seed

from tm2073_sheets import BOOK_NAMES, draw, verify_replay
from dr2012_model import CELLS, LENGTHS, split


def mark(name, **details):
    start = read(OUT / "START.json")
    row = dict(utc=utc(), awake_s=round(awake() - start["start_awake_s"], 3), **details)
    write(OUT / f"{name}.json", row)
    print(name, row["awake_s"], details.get("status", ""), flush=True)
    return row


def check(end):
    if awake() >= end:
        raise TimeoutError("Measured awake deadline reached")


def remaining():
    return read(OUT / "START.json")["start_awake_s"] + HARD_CAP - awake()


def begin(stage, cap=HARD_CAP):
    now = awake()
    end = min(now + cap, now + remaining() - CLOSEOUT)
    if stage == "STAGE0":
        end = min(end, read(OUT / "START.json")["start_awake_s"] + cap)
    check(end)
    mark(stage + "_START", status="RUNNING", free_bytes=free_disk(),
         deadline_awake_s=end, remaining_awake_s=round(remaining(), 3))
    return end


def native(tag, wire, stage, end):
    with patch.object(archived, "ASSETS", ASSETS):
        return archived.run(tag, PROGRAM, wire, BULK / stage, end)


def draw_sheet(root, tag, book, end, extra=1):
    from tm2073_sheets import Lexicon, source_assets

    _, _, books = source_assets()
    spec = books[book]
    local = ASSETS / Path(spec["file"]["path"]).name
    verify(spec["file"], local)
    with patch("tm2073_sheets.book_assets", lambda _: (spec, Lexicon(local, spec["lex_limit"]))):
        return draw(root, tag, book, partial(check, end), extra=extra)


def original(tag):
    record = read(PRIOR / "STAGE3.json")["rows"][tag]
    case = archived.unpack_case(ROOT / verify(record["evaluator"])["path"])
    wire = (ROOT / verify(record["run"]["input"])["path"]).read_text()
    mode, _, seed, cpu, _ = wire.splitlines()[0].split()
    assert (int(mode), int(seed), int(cpu)) == (5, search_seed(tag), CPU)
    assert wire.splitlines()[1:] == archived.pack(
        case, 5, seed, CPU, 0, archived.supplied(case)).splitlines()[1:]
    return record, case, int(seed)


def copy_pinned(spec, target, source=None):
    source = ROOT / spec["path"] if source is None else source
    verify(spec, source)
    shutil.copyfile(source, target)
    return verify(spec, target)


def intake(start_utc):
    assert not (OUT / "START.json").exists()
    now = utc()
    anchor = datetime.fromisoformat(start_utc)
    start = awake() - (datetime.fromisoformat(now) - anchor).total_seconds()
    write(OUT / "START.json", dict(utc=anchor.isoformat(), clock_anchor_utc=now,
                                  start_awake_s=start, hard_awake_s=HARD_CAP, workers=1,
                                  initial_free_bytes=shutil.disk_usage(ROOT).free))
    try:
        end = begin("STAGE0", 1200)
        freeze_path = PRIOR / "SOLVER_FREEZE.json"
        freeze = read(freeze_path)
        assert (freeze["status"], freeze["solver"], freeze["cpu_s"],
                freeze["naming_reserve_cpu_s"]) == ("FROZEN", "rf2095-v1", CPU, RESERVE)
        pins = {Path(spec["path"]).name: spec for spec in freeze["pins"]}
        ASSETS.mkdir(exist_ok=True)
        inputs = [copy_pinned(pins[name], ASSETS / name)
                  for name in ("dr2012_v1.cpp", "en.lm", "fi.lm", "pg1260.txt", "pg1400.txt",
                               "pg65928.txt", "pg43000.txt")]
        race = freeze["optional_race"]["code"]
        race_spec = next(item for item in read(ARCHIVE / "SOLVER_FREEZE.json")["sources"]
                         if Path(item["path"]).name == "tm2084_race.inc")
        assert race["sha256"] == race_spec["sha256"]
        inputs.append(copy_pinned(race, ASSETS / "tm2084_race.inc", LANE1 / race_spec["path"]))
        source = PROGRAM.with_suffix(".cpp")
        inputs.append(copy_pinned(pins[source.name], source))
        subprocess.run([*freeze["flags"], "-I", str(ASSETS), "-I", str(ROOT / "scripts"),
                        str(source), "-o", str(PROGRAM)], check=True, timeout=min(90, end - awake()))
        binary = verify(pins[PROGRAM.name], PROGRAM)
        mark("BUILD", status="MATCH", program=binary, inputs=inputs, flags=freeze["flags"],
             archived_freeze=pin(freeze_path), race_freeze=pin(ARCHIVE / "SOLVER_FREEZE.json"))

        root = "step2098/intake/v1"
        audit = draw_sheet(root, "audit", BOOK_NAMES[0], end)
        key = audit["key"]
        round_trip = native("audit", archived.pack(
            audit, 3, 0, 30, end, key["sites"], [audit["movers"][1]],
            *(key["moves"][a] for a in audit["movers"])), "intake", end)
        label, plain = round_trip.output.read_text().splitlines()[-2:]
        assert round_trip.receipt["exit"] == 0 and label == "audit 1"
        assert split(list(map(int, plain.split())), audit["glyphs"]) == audit["plain"]
        assert verify_replay(key, audit["plain"], audit["glyphs"]) == LENGTHS
        mark("STAGE0_ROUND_TRIP", status="PASS", root=root, book=BOOK_NAMES[0],
             bodies=len(LENGTHS), cells=CELLS, run=round_trip.receipt)

        expected, case, seed = original(REPLAY)
        replay = native(REPLAY, archived.pack(case, 5, seed, CPU, end, archived.supplied(case)),
                        "intake", end)
        assert replay.receipt["exit"] == 0
        grade = grader(case, replay.output, "plant", False)
        fields = ("read", "exact", "legal_keys", "correct_chars", "coverage", "replayed_bodies")
        observed = {k: grade.get(k) for k in fields}
        wanted = {k: expected.get(k) for k in fields}
        assert observed == wanted, (observed, wanted)
        check(end)
        mark("STAGE0", status="PASS", tag=REPLAY, replay=replay.receipt,
             archived=wanted, observed=observed, audit_cpu_s=round_trip.receipt["cpu_s"])
    except Exception as error:
        mark("STAGE0", status="FAIL", reason=str(error))
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("start_utc")
    args = parser.parse_args()
    runtime.interruptible()
    intake(args.start_utc)
