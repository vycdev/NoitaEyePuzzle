"""Repair the supplied-reader input adapter on the two affected practice runs."""
from collections import deque
from pathlib import Path
from shutil import copy2
import subprocess
import sys

from lb1394_common import READERS
from lf1458_build import BASE, refill_adapter, replace_once
from lf1458_common import (ANSWERS, IN, NULL, OFF, OPENED, OUT, PYTHON, ROOT, WORK,
                           checkpoint, load, pin, setup, succeeded, verify_pin, write)
import lf1458_run as original

PATCH = OUT/"ADAPTER_CORRECTION.json"
FIX = WORK/"correction"
BIN = FIX/"refill_layout"
BUDGET = 1199
BEFORE = ("for(int x=1;x<a;++x)for(int j=0;j<a;++j)"
          "ok=reduce(ix(x,n*j/a),full&~(Mask(1)<<(n*x/a)))&&ok;")
AFTER = ("for(int x=1;x<a;++x)for(int r:readers)"
         "ok=reduce(ix(x,r),full&~(Mask(1)<<readers[x]))&&ok;")


def violations(witness, positions):
    return sum((row[r]+1) % 29 == positions[x]
               for x, row in enumerate(witness["T"]) if x for r in positions)


def prepare():
    checkpoint("CORRECTION_START")
    FIX.mkdir(exist_ok=True)
    intact = load(OUT/"STAGE0.json")["adapters"]["builds"][1]
    frozen_source = ROOT/intact["source"]["path"]
    verify_pin(intact["source"])
    source = FIX/"refill_layout.cpp"
    expected = refill_adapter((BASE/"fast.cpp").read_text())
    assert expected == frozen_source.read_text()
    source.write_text(replace_once(expected, BEFORE, AFTER))
    assert source.read_text().replace(AFTER, BEFORE) == expected
    # On the four floor-spaced controls both expressions visit the same
    # (move, destination, forbidden glyph) triples in the same order.
    assert [(x, 29*j//27, 29*x//27) for x in range(1, 27) for j in range(27)] == [
        (x, r, READERS[x]) for x in range(1, 27) for r in READERS]

    prior = {}
    for case in IN:
        p = OUT/f"PANEL_{case}.json"
        receipt = load(p)
        launch, = receipt["search"]
        assert (launch["native"]["status"], launch["native"]["expanded"]) == ("UNSAT", 0)
        assert launch["child"]["awake_seconds"] < 1
        native = ROOT/launch["output"]
        previous = OUT/f"UNADAPTED_{case}.json"
        copy2(p, previous)
        witness = load(ANSWERS/f"{case}.json")
        counts = dict(stale_floor_constraints=violations(witness, READERS),
                      corrected_supplied_constraints=violations(witness, witness["readers"]))
        assert counts["stale_floor_constraints"] > 0
        assert counts["corrected_supplied_constraints"] == 0
        prior[case] = dict(grade=pin(previous), native=pin(native), witness_violations=counts)
    copy2(OUT/"STAGE3.json", OUT/"STAGE3_UNCORRECTED.json")

    build = succeeded(["clang++", "-O3", "-std=c++17", "-Wno-deprecated-declarations",
                       "-I", ROOT/"scripts", source, "-o", BIN], FIX/"build", 120)
    checkpoint("ADAPTER_CORRECTION",
               scope="One legacy root-legality expression still used the fixed floor layout after loading a different reader layout. Both former returns stopped before search.",
               prior=prior, before=BEFORE, after=AFTER, correction=pin(Path(__file__).resolve()),
               source=pin(source), binary=pin(BIN), compile=build,
               repeats=list(IN), native_cap_per_repeat=BUDGET, grader_cap=300,
               budget="Charge one second per failed adapter attempt. Corrected allocation remains within 1,200 seconds per case.",
               fixed="Same layout survivors and order, seeds, move/name search, scoring tables, physical grading, and C1. The old expression is identical on all floor-00 packets.")



def resume_grades():
    """Finish disk-backed grading after a resource cap without rerunning a solver."""
    destination = OUT/"STAGE3.json"
    assert not destination.exists()
    complete = load(WORK/"PANEL_PROGRESS.json")
    checkpoint("GRADER_RESUME_START")
    attempts = []
    for label, records in complete.items():
        result_path = OUT/f"PANEL_{label}.json"
        if result_path.exists():
            continue
        scan = load(OUT/f"REFUTE_{label}.json")
        assert len(records) == len(scan["survivors"][:10])
        directory = WORK/"panel"/label
        first = directory/"grader/child.json"
        if first.exists():
            past = load(first)
            assert past["watchdog"] == "AWAKE_TIMEOUT", past
            attempts.append(dict(case=label, previous=past))
        replay = directory/"grade_resume"
        replay.mkdir(parents=True, exist_ok=True)
        manifest, outcome = replay/"jobs.json", replay/"grade.json"
        write(manifest, records)
        timing = succeeded([PYTHON, "-B", ROOT/"scripts/lf1458_grade.py", label, manifest, outcome],
                           replay/"grader", 300)
        result = load(outcome)
        write(result_path, dict(**result, search=records, grader=timing, true_layout=scan["true_layout"],
                                true_rank=scan["true_rank"], survivors=scan["survivors"],
                                refute_seconds=scan["seconds"],
                                search_seconds=sum(r["child"]["awake_seconds"] for r in records)))
    checkpoint("GRADER_RESUME", status="COMPLETE", recovered=attempts,
               settings="Same complete certificate streams, selector and grader. Grader wall only, unchanged search and cutoff.")
    summary("STAGE3", list(complete), [], grading_resume=pin(OUT/"GRADER_RESUME.json"))


def summary(stage, cases, dropped, **fields):
    grades = {case:load(OUT/f"PANEL_{case}.json") for case in cases}
    opened = sum(grades.get(label, {}).get("passes", False) for label in OPENED)
    replants = sum(grades.get(label, {}).get("passes", False) for label in IN)
    off_clean = all(label in grades and (grades[label]["C1"] == "abstain" or grades[label]["passes"])
                    for label in OFF)
    null_clean = grades[NULL]["C1"] == "abstain" and grades[NULL]["readable"] == 0
    checkpoint(stage, status="PASS" if opened >= 3 and replants >= 1 and off_clean and null_clean else "FAIL",
               opened_pass=opened, family_pass=replants, off_family_clean=off_clean,
               null_clean=null_clean, dropped=dropped, cases=cases, **fields)


def repeat():
    relative = PATCH.relative_to(ROOT)
    commit = subprocess.check_output(["git", "log", "-1", "--format=%H", "--", relative],
                                     cwd=ROOT, text=True, timeout=15).strip()
    assert commit
    subprocess.run(["git", "merge-base", "--is-ancestor", commit, "origin/main"],
                   check=True, cwd=ROOT, timeout=15)
    spec = load(PATCH)
    for key in ("source", "binary", "correction"):
        verify_pin(spec[key])
    checkpoint("CORRECTED_ENGINE_START", published_addendum=commit)
    by_id = {r["id"]:r["readers"] for r in load(OUT/"FAMILY.json")["29"]}
    jobs = {}
    for case in IN:
        survivors = load(OUT/f"REFUTE_{case}.json")["survivors"]
        layout, = survivors
        directory = FIX/"panel"/case/layout
        jobs[case] = deque([dict(id=layout, readers=by_id[layout], budget=BUDGET, directory=directory,
                                 output=str((directory/"native.json").relative_to(ROOT)))])
    original.REFILL = BIN
    completed = original.run_solvers(jobs, FIX/"PROGRESS.json")
    for label, records in completed.items():
        directory = FIX/"panel"/label
        manifest, outcome = directory/"jobs.json", directory/"grade.json"
        write(manifest, records)
        timing = succeeded([PYTHON, "-B", ROOT/"scripts/lf1458_grade.py", label, manifest, outcome],
                           directory/"grader", 300)
        result = load(outcome)
        scan = load(OUT/f"REFUTE_{label}.json")
        grade = dict(**result, search=records, grader=timing,
                     true_layout=scan["true_layout"], true_rank=scan["true_rank"],
                     survivors=scan["survivors"], refute_seconds=scan["seconds"],
                     search_seconds=sum(r["child"]["awake_seconds"] for r in records),
                     repaired_adapter=True, original_invalid_seconds=load(
                       OUT/f"UNADAPTED_{label}.json")["search_seconds"])
        write(OUT/f"PANEL_{label}.json", grade)
    provisional = load(OUT/"STAGE3_UNCORRECTED.json")

    fields = {key:provisional[key] for key in ("grading_resume",) if key in provisional}
    summary("STAGE3", provisional["cases"], provisional["dropped"],
            corrected_adapter=pin(PATCH), correction_commit=commit, **fields)


if __name__ == "__main__":
    setup()
    arg, = sys.argv[1:]
    {"freeze":prepare, "repeat":repeat, "resume-grades":resume_grades}[arg]()
