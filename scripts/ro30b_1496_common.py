"""Run the unmodified 1492 puzzle code in a step-1496 workspace."""
from collections import Counter
from importlib.metadata import version
from pathlib import Path
import os
import shutil
import subprocess
import sys

for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "MKL_NUM_THREADS",
                 "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS", "RAYON_NUM_THREADS", "UV_THREADPOOL_SIZE"):
    os.environ[variable] = "1"

import ro30_1492_pipeline as pipe
import ro30_1492_plants as plants
import ro30_1492_run as prior
import ro30_1492_sources as sources
import ro30_1492_watch as watch
from ro1475_grade import annotate, summarize
from ro1475_pipeline import select
from sc1409_replay_io import pin, read, write

OUT = Path("results/readersoff30b_1496_20261120")
WORK = OUT / "generated"
PARENT = Path("results/readersoff30_1492_20261120")
PRIOR_WORK = PARENT / "generated"
FREEZE = OUT / "FREEZE.json"
PYTHON = watch.PYTHON
GIB = watch.GIB
CAP = 12600
MINIMUM = 1007
LABELS = ("en0", "en1", "fi0", "fi1")
CASES = (*LABELS, "shuffle")


def remaining():
    return watch.started() + CAP - watch.awake()


def setup():
    # Rebind mutable workspace constants in the unchanged imported modules.
    watch.WORK, watch.OUT, watch.remaining = WORK, OUT, remaining
    watch.setup()
    for module in (pipe, prior, plants, sources):
        module.WORK = WORK
        if hasattr(module, "OUT"):
            module.OUT = OUT
    pipe.ASSETS, pipe.BUILD = WORK / "assets", WORK / "build"
    pipe.PROP, pipe.ROOT_BIN = pipe.BUILD / "prop1458", pipe.BUILD / "root_export"
    pipe.ps1472_pool.ASSETS = plants.ASSETS = pipe.ASSETS
    prior.BASE = WORK / "baseline"
    sources.audit.WORK = WORK
    sources.audit.CATALOG = WORK / "sources/GUTINDEX.ALL"
    sources.audit.FI_ARCHIVE = WORK / "sources/nlfcl-fi-vrt.zip"
    sources.audit.FI_MARKER = WORK / "sources/nlfcl-fi-vrt.zip.md5"
    assert read(OUT / "START.json") == read(WORK / "start.json")
    assert read(OUT / "START.json")["free_bytes_floor_at_start"] >= 6 * GIB


def checkpoint(name, **fields):
    return watch.checkpoint(name, **fields)


def git(*args):
    return prior.git(*args)


def blobs():
    historical = read(PARENT / "FREEZE.json")
    pinned = {}
    sections = ("files", "engine_dependencies", "refuter_and_pipeline", "selection_pins")
    for item in (x for section in sections for x in historical[section]):
        path = item["path"]
        pipe.checked(item)
        expected = git("rev-parse", f"6ebb942a7:{path}")
        assert git("hash-object", path) == expected
        pinned[path] = expected
    # Independently verify the exact allowlisted upstream blobs via git show.
    base = {}
    for path, expected in prior.BASELINE.items() | {"scripts/w4r1482_paths.py": prior.SUPPLEMENT_BLOB}.items():
        raw = subprocess.check_output(
            ["git", "-C", str(Path.home() / "code/NoitaEyePuzzle-lane3"), "show", f"{prior.REVISION}:{path}"],
            timeout=30)
        observed = subprocess.check_output(["git", "hash-object", "--stdin"], input=raw, timeout=30).decode().strip()
        assert observed == expected, path
        base[path] = expected
    return dict(revision_1492=git("rev-parse", "6ebb942a7"), blobs=pinned,
                upstream_revision=prior.REVISION, upstream_blobs=base, byte_changes=[])


def assets():
    for item in read(PARENT / "ASSETS.json").values():
        spec = item["copy"]
        target = WORK / Path(spec["path"]).relative_to(PRIOR_WORK)
        target.parent.mkdir(exist_ok=True)
        pipe.copy_pinned(spec, Path(spec["path"]), target, Path(spec["path"]).suffix == "")
    (WORK / "sources").mkdir(exist_ok=True)
    historical = read(PARENT / "SOURCES.json")
    for key in ("catalog", "national_archive"):
        spec = historical[key]
        path = Path(spec["path"])
        pipe.copy_pinned(spec, path, WORK / path.relative_to(PRIOR_WORK))
    marker = Path(historical["national_archive"]["path"] + ".md5")
    shutil.copyfile(marker, sources.audit.FI_MARKER)
    return [pin(path) for path in (
        pipe.ROOT_BIN, pipe.PROP, *(pipe.ASSETS / f"{stem}_{language}.bin"
                                    for stem in ("lm", "S") for language in ("en", "fi")))]


def family():
    data = read(PARENT / "FAMILY.json")
    assert len(data["layouts"]) == 26 and len(data["legal"]) == 3
    return {row["id"]: row for row in data["layouts"]}, data["legal"]


def decisions(pool, searches, survivors):
    """Use U only for a proved singleton union over every retained layout."""
    selected = select(pool)
    statuses = {name: searches[name]["state"] for name in survivors if name in searches}
    complete = bool(survivors) and set(statuses) == set(survivors) and all(
        state in {"EXHAUSTED", "UNSAT", "ROOT_UNSAT"} for state in statuses.values())
    # A nonempty, completely enumerated union must have an actual blocking proof.
    singleton = complete and "EXHAUSTED" in statuses.values() and len(pool.records) == 1
    selected["U"] = pool.grade(0, None) if singleton else None
    selected["route"] = next((key for key in ("C1", "C2", "U") if selected[key] is not None), None)
    selected["uniqueness"] = dict(all_survivors_exhausted_or_unsat=complete, distinct_texts=len(pool.records),
                                  layout_states=statuses, proved_singleton=singleton)
    return selected


def grade(pool, decision, truth):
    summary = summarize(pool, decision, truth)
    route = decision["route"]
    summary.update(U=annotate(pool, decision["U"], truth), route=route,
                   chain=annotate(pool, decision[route], truth) if route else None,
                   uniqueness=decision["uniqueness"])
    return summary


def scan_summary(scan):
    return dict(survivors=scan["survivors"], refuter_seconds=scan["seconds"],
                cuts=dict(Counter(row["layer"] for row in scan["rows"] if row["status"] == "UNSAT")),
                layouts={row["id"]: row["status"] for row in scan["rows"]},
                peak_rss_bytes=max((row.get(layer, {}).get("peak_rss_bytes", 0)
                                    for row in scan["rows"] for layer in ("prop", "clause")), default=0))


def versions():
    return dict(python=sys.version.split()[0], python_sat=version("python-sat"), numpy=version("numpy"))
