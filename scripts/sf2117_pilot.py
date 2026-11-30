"""Freeze and test a fork support constraint on generated Noita puzzle sheets."""

from argparse import ArgumentParser
from collections import Counter
from datetime import datetime, timezone
from functools import cache
from itertools import pairwise
import json
import os
from pathlib import Path
from random import Random
import shutil
import sys
import time
from unittest.mock import patch

from sf2117_stat import WIDTHS, fork_nodes, score, toy

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/secondfire_2117_20261130"
WORK = OUT / "generated"
GEOMETRY = "results/windowmove_2068_20261129/GEOMETRY.json"
BOOK_INDEX = "results/windowmove_2068_20261129/INTAKE_BUILD.json"
SEED = "step-2117/2026-11-30/secondfire-v1"
PANEL = {
    "EN1": ("G-EN1", "early"), "EN2": ("G-EN2", "late"),
    "EN3": ("G-EN1", "early"), "EN4": ("G-EN2", "late"), "EN5": ("G-EN1", "early"),
    "FI1": ("G-FI1", "late"), "FI2": ("G-FI2", "early"),
    "FI3": ("G-FI1", "late"), "FI4": ("G-FI2", "early"), "FI5": ("G-FI1", "late"),
}
CONTROL = ("G-EN1", "round-trip")
CAP = 64


def setup():
    scratch = WORK / "tmp"
    scratch.mkdir(parents=True, exist_ok=True)
    sys.dont_write_bytecode = True
    os.environ.update({k: str(scratch) for k in ("TMPDIR", "TMP", "TEMP", "XDG_CACHE_HOME")})
    for library in ("OMP", "OPENBLAS", "MKL", "NUMEXPR", "BLIS", "RAYON", "VECLIB_MAXIMUM"):
        os.environ[f"{library}_NUM_THREADS"] = "1"


def read(path):
    return json.loads(path.read_text())


def restore_sheet(sheet):
    moves = sheet["key"]["moves"]
    sheet["key"]["moves"] = {int(letter): row for letter, row in moves.items()}
    return sheet


def checkpoint(name, start, **data):
    from ft1578_runtime import write

    elapsed = time.clock_gettime(time.CLOCK_UPTIME_RAW) - start
    write(OUT / (name + ".json"), dict(
        utc=datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
        awake_s=round(elapsed, 3), **data))
    print(name, data["status"], round(elapsed, 3), flush=True)


def freeze(start):
    from ft1578_runtime import pin, verify, write
    from wm2068_sheets import seed

    assert not (OUT / "FREEZE.json").exists()
    books = read(ROOT / BOOK_INDEX)["inputs"]["books"]
    for name in {name for name, _ in PANEL.values()}:
        spec = books[name]["file"]
        origin = ROOT.with_name("NoitaEyePuzzle") / spec["path"]
        dest = WORK / "books" / origin.name
        dest.parent.mkdir(exist_ok=True)
        verify(spec, origin)
        shutil.copyfile(origin, dest)
        verify(spec, dest)
    sources = {name: dict(id=books[name]["id"], lex_limit=books[name]["lex_limit"],
                          file=pin(WORK / "books" / Path(books[name]["file"]["path"]).name))
               for name in sorted({name for name, _ in PANEL.values()})}
    inputs = ("scripts/sf2117_stat.py", "scripts/sf2117_pilot.py", "scripts/tm2073_sheets.py",
              "scripts/wc2048_sheets.py", "scripts/wl2011_cases.py", "scripts/wm2068_sheets.py",
              "scripts/ra1941_practice.py", GEOMETRY, BOOK_INDEX)
    plan = dict(
        status="FROZEN", statistic="sf2117-v1", pins=[pin(ROOT / path) for path in inputs],
        books=sources, widths=WIDTHS, clock="one-based emission; the triggered move follows advance",
        statistic_inputs=["glyph bodies", "pairwise common prefix lengths", "clock", "83 slots"],
        statistic_rule=(
            "At a fork, mark each child that reads any fork glyph one clock later. "
            "If two children are marked, the second support contains one entire marked "
            "glyph set, identified by its advanced origin slots at that fork. "
            "More than two marked children makes the two-mover model incompatible and "
            "the statistic abstains. Otherwise absence of a clause also abstains. "
            "Sheet width is the smallest per-clause subset-universe count, without "
            "combining glyph identities across clocks. Abstention gives full width."),
        rationale=("All children start the fork on the same deck. The advanced origin of "
                   "any fork glyph is one behind a reader, outside the separated bank. "
                   "It can be read at the next clock only if the child moves it. "
                   "Different fork glyphs mean different letters, so a space-only model "
                   "can mark at most one child. A same-clock rejoin on a third child's "
                   "fork glyph can force that card into both supports."),
        seed_root=SEED, panel=PANEL, draw_cap_per_stratum=CAP, round_trip=CONTROL,
        candidate_seed_rule="Use the frozen root plus tag and zero-based rejection index. Pick first matching timing stratum.",
        early_rule="At least five bodies first emit the second mover by one-based clock 20.",
        matching=("One-mover and two-mover sheets share plaintext, readers, reset and the same exact "
                  "16-card space permuter. tm2073's extra=1 supplies the 4–12-card move, "
                  "and its paired extra=0 draw supplies the exact 16-card space permuter. "
                  "Each shuffle permutes beyond the last fork of each body, keeps literal "
                  "fork prefixes and body glyph counts, and rejects adjacent doubles."),
        bars=dict(correct_two_mover=8, narrower_than_matched_shuffle=8,
                  max_confident_one_mover=2, max_confident_shuffle=2, cohort_size=10,
                  correct="Confident and every reported clause contains a full true second footprint.",
                  narrower="Strictly smaller single-clause subset-universe count."),
        synthetic_shuffle_seeds={tag: seed(SEED, tag, "shuffle") for tag in PANEL},
        eye_shuffle_seeds=[seed(SEED, "eye-shuffle", i) for i in range(20)],
        handoff_order=list(PANEL)[:4], workers=1)
    hand_check = toy()
    write(OUT / "FREEZE.json", plan)
    checkpoint("STAGE0", start, status="PASS", freeze=pin(OUT / "FREEZE.json"), toy=hand_check)


def score_and_grade(plant, single, shuffled, forks):
    from tm2073_sheets import SPACE, verify_replay

    assert plant["plain"] == single["plain"]
    assert all(plant["key"][k] == single["key"][k] for k in ("sites", "physical", "advance"))
    assert plant["key"]["moves"][SPACE] == single["key"]["moves"][SPACE]
    assert plant["glyphs"] != shuffled
    assert all(Counter(a) == Counter(b) for a, b in zip(plant["glyphs"], shuffled, strict=True))
    assert list(map(len, plant["glyphs"])) == list(map(len, shuffled))
    assert not any(a == b for row in shuffled for a, b in pairwise(row))
    for sample in (plant, single):
        verify_replay(sample["key"], sample["plain"], sample["glyphs"])

    two_out, one_out, null_out = [score(bodies, forks) for bodies in (
        plant["glyphs"], single["glyphs"], shuffled)]
    for i, (original, bodies) in enumerate(zip(
            (two_out, one_out, null_out), (plant["glyphs"], single["glyphs"], shuffled), strict=True)):
        perm = Random(211700 + i).sample(range(83), 83)
        renamed = score([[perm[g] for g in row] for row in bodies], forks)
        assert (renamed["confident"], renamed["candidates"]) == (
            original["confident"], original["candidates"])
        assert renamed["forks"] == original["forks"]

    s2 = plant["movers"][1]
    row = plant["key"]["moves"][s2]
    support = {i for i, source in enumerate(row) if i != source}
    audit = []
    coincidence = []
    for t, children in fork_nodes(forks, len(plant["glyphs"])):
        split_letters = {plant["plain"][child[0]][t] for child in children}
        if {SPACE, s2} <= split_letters:
            coincidence.append(t + 1)
    for clause in two_out["clauses"]:
        t = clause["clock"] - 1
        first_child = clause["branches"][0]["bodies"]
        node = next(x for x in two_out["forks"] if x["clock"] == t + 1 and first_child in x["children"])
        origin = {plant["glyphs"][child[0]][t]:
                  (plant["key"]["sites"][plant["plain"][child[0]][t]] - 1) % 83
                  for child in node["children"]}
        possible = [sorted(origin[g] for g in branch["glyphs"]) for branch in clause["branches"]]
        firing = [plant["plain"][branch["bodies"][0]][t] for branch in clause["branches"]]
        assert sorted(firing) == sorted([SPACE, s2])
        for a, footprint in zip(firing, possible, strict=True):
            physical = plant["key"]["moves"][a]
            assert all(physical[p] != p for p in footprint)
        audit.append(dict(clock=t + 1, alternatives=possible,
                          satisfied_by_true_support=any(set(slots) <= support for slots in possible)))

    assert not two_out["incompatible_clocks"] and not one_out["incompatible_clocks"]
    return dict(two_mover=two_out, one_mover=one_out, shuffle=null_out,
                both_movers_at_fork_clocks=coincidence, clause_audit=audit,
                correct=two_out["confident"] and all(x["satisfied_by_true_support"] for x in audit),
                narrower=two_out["candidates"] < null_out["candidates"])


def fires(case):
    a = case["movers"][1]
    return [body.index(a) + 1 if a in body else None for body in case["plain"]]


def generated(plan, checks, keep):
    from cz1759_model import prefix_lengths
    from ft1578_runtime import pin, verify, write
    from ra1941_practice import shuffle_match
    from tm2073_sheets import Lexicon, SPACE, audit_sheet, draw, physical_replay, verify_replay
    import tm2073_sheets as sheets

    layout = read(ROOT / GEOMETRY)
    forks = layout["opening_pairs"]

    @cache
    def books(name):
        spec = plan["books"][name]
        path = ROOT / verify(spec["file"])["path"]
        return spec, Lexicon(path, spec["lex_limit"])

    def emit(path, record):
        if keep:
            write(path, record)
        return record

    folder = WORK / "sheets"
    if keep:
        folder.mkdir(exist_ok=True)
    with patch.object(sheets, "book_assets", books):
        checks()
        name, tag = plan["round_trip"]
        intake = draw(SEED + "/intake", tag, name, checks)
        cells = sum(verify_replay(intake["key"], intake["plain"], intake["glyphs"]))
        assert cells == 1027
        emit(folder / "roundtrip.json", intake)
        if keep:
            print("Known-key two-mover round trip:", cells, "glyphs", flush=True)
        records = {}
        for tag, (name, timing) in plan["panel"].items():
            for index in range(plan["draw_cap_per_stratum"]):
                checks()
                root = f"{SEED}/panel/{tag}/{index}"
                plant = draw(root, tag, name, checks)
                clocks = fires(plant)
                early = sum(t is not None and t <= 20 for t in clocks) >= 5
                if early == (timing == "early"):
                    break
            else:
                raise RuntimeError(f"Frozen timing rejection cap exhausted for {tag}")

            single = draw(root, tag, name, checks, extra=0)
            assert plant["plain"] == single["plain"] and single["sizes"] == [16]
            row = single["key"]["moves"][SPACE]
            plant["key"]["moves"][SPACE] = row
            plant["sizes"][0] = 16
            plant["move_draws"][0] = single["move_draws"][0]
            plant["glyphs"], error = physical_replay(plant["key"], plain=plant["plain"])
            assert error is None and 4 <= plant["sizes"][1] <= 12
            audit_sheet(layout, plant["plain"], plant["glyphs"])
            seed = plan["synthetic_shuffle_seeds"][tag]
            shuffled, attempts = shuffle_match(plant["glyphs"], (), [tuple(row) for row in forks], seed)
            assert prefix_lengths(shuffled) == [tuple(row) for row in forks]
            row = score_and_grade(plant, single, shuffled, forks)
            path = folder / f"{tag}.json"
            packet = dict(two_mover=plant, one_mover=single, shuffle=shuffled)
            emit(path, packet)
            records[tag] = row | dict(timing=timing, first_fire=clocks, sizes=plant["sizes"],
                                      book=plant["book"], accepted_draw=index,
                                      shuffle_attempts=attempts,
                                      retained=pin(path) if keep else None)
            if keep:
                print(tag, timing, row["correct"], row["narrower"], flush=True)
    return records, cells, pin(folder / "roundtrip.json") if keep else None


def pilot(start, end):
    from ft1578_runtime import pin, verify, write

    cpu_start = time.process_time()
    plan = read(OUT / "FREEZE.json")
    for item in [*plan["pins"], *(spec["file"] for spec in plan["books"].values())]:
        verify(item)
    assert not (OUT / "STAGE1.json").exists()

    def check():
        if time.clock_gettime(time.CLOCK_UPTIME_RAW) >= end:
            raise TimeoutError("Step 2117 measured awake deadline reached")

    records, cells, roundtrip = generated(plan, check, keep=True)
    bar = plan["bars"]
    totals = dict(correct=sum(row["correct"] for row in records.values()),
                  narrower=sum(row["narrower"] for row in records.values()),
                  confident_one=sum(row["one_mover"]["confident"] for row in records.values()),
                  confident_shuffle=sum(row["shuffle"]["confident"] for row in records.values()),
                  confident_two=sum(row["two_mover"]["confident"] for row in records.values()),
                  both_at_fork=sum(bool(row["both_movers_at_fork_clocks"]) for row in records.values()))
    assert len(records) == bar["cohort_size"]
    passes = dict(correct=totals["correct"] >= bar["correct_two_mover"],
                  narrower=totals["narrower"] >= bar["narrower_than_matched_shuffle"],
                  one_mover=totals["confident_one"] <= bar["max_confident_one_mover"],
                  shuffle=totals["confident_shuffle"] <= bar["max_confident_shuffle"])
    checkpoint("STAGE1", start, status="PASS" if all(passes.values()) else "FAIL",
               roundtrip_cells=cells, rows=records, totals=totals, bars_passed=passes,
               cpu_s=round(time.process_time() - cpu_start, 6),
               freeze=pin(OUT / "FREEZE.json"), roundtrip=roundtrip)
    files = [roundtrip, *(row["retained"] for row in records.values()),
             *(source["file"] for source in plan["books"].values())]
    write(OUT / "RETAINED.json", dict(files=files, bytes=sum(row["bytes"] for row in files),
          dependencies="Python 3.12 macOS; repo's tm2073 generator and python-sat (CaDiCaL 1.9.5). "
                       "No native detector build is needed.",
          verify="python -B scripts/sf2117_pilot.py verify",
          regeneration="python -B scripts/sf2117_pilot.py regenerate"))


def replay(start, regenerate):
    from ft1578_runtime import verify
    from tm2073_sheets import verify_replay

    plan = read(OUT / "FREEZE.json")
    stage = read(OUT / "STAGE1.json")
    for item in [*plan["pins"], stage["freeze"]]:
        verify(item)
    assert json.loads(json.dumps(toy())) == read(OUT / "STAGE0.json")["toy"]
    for item in read(OUT / "RETAINED.json")["files"]:
        verify(item)
    forks = read(ROOT / GEOMETRY)["opening_pairs"]
    intake = restore_sheet(read(ROOT / stage["roundtrip"]["path"]))
    assert sum(verify_replay(intake["key"], intake["plain"], intake["glyphs"])) == 1027
    for tag, reference in stage["rows"].items():
        sheet = read(ROOT / reference["retained"]["path"])
        observed = score_and_grade(restore_sheet(sheet["two_mover"]), restore_sheet(sheet["one_mover"]),
                                   sheet["shuffle"], forks)
        assert all(reference[name] == json.loads(json.dumps(value)) for name, value in observed.items()), tag
    if regenerate:
        end = start + 10800

        def check():
            if time.clock_gettime(time.CLOCK_UPTIME_RAW) >= end:
                raise TimeoutError("Regeneration deadline reached")

        new, cells, _ = generated(plan, check, keep=False)
        assert cells == stage["roundtrip_cells"]
        for tag, row in new.items():
            assert all(stage["rows"][tag][key] == json.loads(json.dumps(value))
                       for key, value in row.items() if key != "retained"), tag
    print("Verified the toy, retained hashes, round trip and all 30 scores."
          + (" Regenerated all synthetic grades from their pinned seeds." if regenerate else ""))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "pilot", "verify", "regenerate"))
    stage = parser.parse_args().stage
    setup()
    from ft1578_runtime import environment

    environment(WORK / "tmp")
    clock = read(OUT / "START.json")
    now = time.clock_gettime(time.CLOCK_UPTIME_RAW)
    start = clock["start_awake_s"]
    end = start + clock["hard_awake_s"]
    if stage in ("freeze", "pilot"):
        if now >= end:
            raise TimeoutError("Step 2117 measured awake deadline reached")
        started = time.process_time()
        if stage == "freeze":
            freeze(start)
        else:
            pilot(start, end)
        print("CPU seconds for", stage, round(time.process_time() - started, 6), flush=True)
    else:
        replay(now, stage == "regenerate")


if __name__ == "__main__":
    main()
