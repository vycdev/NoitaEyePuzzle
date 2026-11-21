"""Stages and replay for the sealed 330-known-letter Noita practice gate."""
from dataclasses import replace
from pathlib import Path
import shutil
import subprocess
import sys
from unittest.mock import patch

from ug1560_runtime import (CAP, HARD, LANES, OUT, PREFLIGHT, PYTHON, RESERVE, WORK,
                           Job, awake, batch, checked, checkpoint, pin, read, start, verify, worker, write)
from cs1464_engine import prefix_packet
from sc1409_replay_io import native_input
from ug1560_worker import local_case

CORE = Path("results/tiecore360_1549_20261121")
OLD = Path("results/tietrim360_1554_20261121")
LADDER = LANES[2] / "results/tieladder_1559_20261121"
GEOMETRY = Path("results/eyegeom_1279_20261110/EYE_GEOMETRY.json")
PLANTS = ("en0", "en1", "fi1", "fi0")
PAIRS = (("en0", "fi0"), ("en1", "fi1"))
PILOT = "pilot-fi1"
NULL = "en0-shuffle"
MINIMUM = 1007
EXPORT = WORK / "assets/root_export"


def copy_pin(source, dest, spec):
    shutil.copyfile(source, dest)
    return verify(dict(spec, path=str(dest)))


def prefixes(total=330):
    from fd1530_run import lengths
    # The 1554 360 vector is already rounded. Reuse the 1559 baseline
    # allocation and verify that it also reproduces the 1554 vector.
    assert lengths(360) == read(OLD / "COHORT.json")["prefixes"]
    return lengths(total)


def paths(label):
    folder = WORK / "packets" / label
    folder.mkdir(exist_ok=True)
    return [folder / name for name in ("full.txt", "prefix.txt", "root.json")]


def root_job(label, prefix, root):
    return Job(f"{label}-root", 95, (EXPORT, prefix, root, "root"))


def frame(label, case):
    packet, prefix, root = paths(label)
    native_input(case, packet, CAP)
    prefix_packet(case, prefix, 90)
    assert local_case(packet) == case
    return packet, prefix, root


def root_pin(path):
    result = read(path)
    assert result["status"] == "ROOT_COMPLETE" and result["root_consistent"]
    return pin(path)


def keyed_job(label, packet, root, answer, mode):
    dest = WORK / "outputs" / f"{label}-keyed.json"
    return dest, worker(f"{label}-keyed", 180, "keyed", packet, root, answer, dest, mode)


def pins():
    core = read(CORE / "PINS.json")
    sources = [*core["dependencies"], *read(OLD / "PINS.json")["verified"]]
    files = {}
    for spec in sources:
        name = spec["path"]
        if name.startswith("generated/"):
            continue
        assert name not in files or files[name] == spec, name
        files[name] = verify(spec)
    assets = {}
    for asset in core["assets"]:
        spec = asset["local"]
        name = Path(spec["path"]).name
        assets[name] = copy_pin(LANES[3] / "generated/tt1554/assets" / name,
                                WORK / "assets" / name, spec)
    extras = [
        "scripts/tl1559_worker.py", "scripts/tl1559_run.py", "scripts/bg1557_run.py",
        "scripts/k391_1525_run.py",
        "scripts/tt1554_run.py", "scripts/tt1554_fresh.py", "scripts/cr1558_fresh.py",
        "scripts/cr1558_rules.py", "scripts/cr1558_sources.py", "scripts/tw1550_checks.py",
        "scripts/ds1484_checks.py", "scripts/kn25_1493_checks.py", "scripts/cl1466_checks.py",
        "results/editcells_1267_20261110/REPAIRED_CONTRACT.json",
    ]
    files.update({p: pin(p) for p in extras})
    return dict(assets=assets, frozen=files, arm="E+P", seed=1409, certificate_limit=400,
                controller=files["scripts/tc1549_run.py"], selector="C1", copy_ties=0)


def stage0():
    checkpoint("STAGE0_BEGIN", status="RUNNING")
    end = start()+PREFLIGHT
    cohort = read(OLD / "COHORT.json")
    committed = pins()
    exporter = cohort["exporter"]
    committed["exporter"] = copy_pin(Path(exporter["path"]), EXPORT, exporter)
    EXPORT.chmod(0o700)
    prior = cohort["plants"]["fi1"]
    copies = {k: copy_pin(LANES[3] / prior[k]["path"], WORK / "archive" / Path(prior[k]["path"]).name, prior[k])
              for k in ("packet", "answer")}
    Path(copies["answer"]["path"]).chmod(0o600)
    reference = LADDER / "STAGE0.json"
    ref = read(reference)["checks"]["fi1-330-untied-check"]["formula"] if reference.exists() else None
    write(OUT / "PINS.json", dict(committed, archive=copies))
    case = local_case(copies["packet"]["path"])
    cuts = prefixes()
    assert [row.index(None) for row in case.crib] == cohort["prefixes"]
    packet, prefix, root = frame(PILOT, replace(case, crib=[
        row[:k]+[None]*(len(row)-k) for row, k in zip(case.crib, cuts, strict=True)]))
    toy = WORK / "outputs/toy.json"
    timings = checked([root_job(PILOT, prefix, root), worker("seven-card", 90, "toy", toy)], end)
    root_spec = root_pin(root)
    digest_path, digest_job = keyed_job(PILOT, packet, root, copies["answer"]["path"], "digest")
    timings.update(checked([digest_job], end))
    check = read(digest_path)
    if ref is not None:
        assert check["formula"] == ref, (check["formula"], ref)
        archived_root = read(LADDER / "INPUTS.json")["packets"]["fi1-330"]["root"]

    toy_result = read(toy)
    timings["seven-card"]["solver_conflicts"] = toy_result["solver_conflicts"]
    timings[digest_job.label]["solver_conflicts"] = check["solver_conflicts"]
    checkpoint("STAGE0", status="PASS", pilot=dict(packet=pin(packet), prefix=pin(prefix), root=root_spec,
               answer=copies["answer"]), check=check, toy=toy_result, timings=timings,
               prefixes=cuts, ladder_formula_match=True if ref is not None else None,
               ladder_root_hash=archived_root["sha256"] if ref is not None else None,
               ladder_reference=pin(reference) if ref is not None else None)


def source_stage():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    checkpoint("STAGE1_START", status="RESERVING_WORKS")
    cap = 1200
    row = checked([Job("sources", cap, (PYTHON, "-B", Path("scripts/ug1560_sources.py"),
                                       awake()+cap))])["sources"]
    checkpoint("STAGE1_SOURCES", status="RESERVED", timing=row,
               reservation=pin(OUT / "SOURCE_RESERVATION.json"))


def prefreeze():
    assert read(OUT / "STAGE1_SOURCES.json")["status"] == "RESERVED"
    from ug1560_cohort import prepare
    prepare()


def stage1():
    from ug1560_cohort import draw
    checkpoint("STAGE1_DRAW", status="RUNNING", prefreeze=pin(OUT / "PREFREEZE.json"))
    draw()
    checkpoint("STAGE1", status="SEALED", cohort=pin(OUT / "COHORT.json"), answers_opened_by_decoder=False)


if __name__ == "__main__":
    action, = sys.argv[1:]
    try:
        if action in {"stage2", "stage3", "stage4"}:
            import ug1560_decode
            getattr(ug1560_decode, action)()
        elif action == "stage5":
            from ug1560_followup import stage5
            stage5()
        else:
            globals()[action]()
    except Exception as exc:
        checkpoint(f"{action.upper()}_ERROR", status="STOPPED", error=repr(exc))
        raise
