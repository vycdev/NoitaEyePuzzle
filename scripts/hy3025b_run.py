"""Run the unchanged 30-card puzzle launcher with a measured memory pilot."""
from datetime import datetime, timezone
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
import shutil
import subprocess
import sys

import hy1497_watch as watch
from hy1497_io import pin, read, verify
from hy1497_run import publish, published
import hy3025_run as launcher

WORK = Path("generated/hy3025b_1511")
OUT = Path("results/hybrid30_25b_1511_20261120")
PRIOR = Path("results/hybrid30_25_1509_20261120")
FREEZE_COMMIT = "e11ebd12d"
GIB = 1 << 30
SMOKE_CEILING = 3 * GIB


def setup():
    launcher.WORK, launcher.OUT = WORK, OUT
    launcher.setup()


def original_freeze():
    for name in ("FREEZE.json", "INPUTS.json"):
        path = PRIOR / name
        assert path.read_bytes() == subprocess.check_output(
            ["git", "show", f"{FREEZE_COMMIT}:{path}"], timeout=30), path
    freeze = read(PRIOR / "FREEZE.json")
    for group in ("source", "frozen_hy1497", "selector", "baseline_sources",
                  "dependencies", "generator_sources", "provenance"):
        for spec in freeze[group]:
            verify(spec)
    for package, frozen in freeze["versions"].items():
        assert version(package) == frozen, package
    assert sys.version.split()[0] == freeze["python"]
    assert (freeze["cards"], freeze["known"], freeze["smoke_seconds"], freeze["search_seconds"],
            freeze["texts_per_arm"], freeze["watchdog_gib"], freeze["workers"], freeze["disk_floor_gib"]) == (
                30, 410, 300, 1200, 400, 4, 2, 6)
    return freeze


def inputs():
    data = read(PRIOR / "INPUTS.json")
    allowed = {
        Path.cwd().with_name("NoitaEyePuzzle-lane2") / "generated/u3025_1501",
        Path.cwd().with_name("NoitaEyePuzzle-lane3") / "results/eagersuffix30_1487_20261120/generated",
    }
    for row in (*data["cases"].values(), *data["archives"].values()):
        for file in row.values():
            item = file["output"] if "output" in file else file
            if item is not None:
                assert any(Path(item["path"]).resolve().is_relative_to(base.resolve()) for base in allowed)
                verify(item)
    (WORK / "assets").mkdir(exist_ok=True)
    for spec in (*data["assets"], data["root_exporter"]):
        source = Path(verify(spec)["path"])
        target = (WORK / "assets" if spec in data["assets"] else WORK) / source.name
        if not target.exists():
            shutil.copy2(source, target)
        spec.update(verify(dict(spec, path=str(target))))
    return data


def memory_references():
    r1497 = launcher.HYBRID
    r1503 = Path("results/pinsolve38_1503_20261120")
    size, old, pinned = r1497 / "SIZE.json", r1497 / "CLOSEOUT.json", r1503 / "RESOURCES.json"
    estimate = max(read(size)["estimated_peak_rss_bytes"].values())
    observations = [
        ("1497 hybrid searches", read(old)["solver_peak_rss_bytes"], "published 1497 full-route estimate"),
        ("1503 pinned E+P companion", read(pinned)["overall"]["max_peak_rss_bytes"],
         "1497 estimate as comparison reference; 1503 did not publish its own estimate"),
    ]
    path = PRIOR / "SIZE.json"
    return dict(historical=[dict(run=run, estimate_bytes=estimate, observed_bytes=peak,
                                 observed_over_estimate=peak / estimate, estimate_basis=basis)
                            for run, peak, basis in observations],
                estimate_1509=read(path)["estimated_peak_rss_bytes"],
                receipts=[pin(p) for p in (size, old, pinned, path)])


def run_searches(stage, tag, entry, arms, cap, solver=None):
    jobs = [launcher.search_job(stage, tag, entry, arm, cap, solver) for arm in arms]
    for job in jobs:
        assert not any(launcher.output(job.name + suffix).exists()
                       for suffix in ("", ".timing")), job.name
    timing = launcher.batch(jobs)
    return {arm: dict(output=pin(path) if path.exists() else None, timing=timing[job.name])
            for arm, job in zip(arms, jobs, strict=True)
            for path in (launcher.output(job.name),)}


def smoke_measurements(seals):
    rows = {}
    for arm, seal in seals.items():
        timing = seal["timing"]
        trace = read(verify(timing["rss_trace"])["path"])
        raw = read(verify(seal["output"])["path"]) if seal["output"] else {}
        reached_search = bool(raw.get("sat", {}).get("decisions", 0)
                              or raw.get("status") in ("UNSAT", "UNSAT_ROOT", "EXHAUSTED", "TEXT_LIMIT"))
        peak = timing["peak_rss_bytes"]
        rows[arm] = dict(peak_rss_bytes=peak, reached_search=reached_search, status=raw.get("status"),
                         certificates=len(raw.get("certificates", [])),
                         admitted=bool(reached_search and timing["reaped"] and timing["watchdog"] != "memory"
                                       and peak <= SMOKE_CEILING),
                         rss_elapsed_peak_samples=[[t, p] for t, _, p in trace[::30]],
                         final_sample=trace[-1] if trace else None,
                         maximum_sample_gap_seconds=max((b[0] - a[0] for a, b in zip(trace, trace[1:])),
                                                        default=None),
                         **seal)
    return rows


def check_job(name, mode, cap, *args):
    return watch.Job(name, cap, lambda _: [watch.PYTHON, "-B", "scripts/hy3025_checks.py",
                                           mode, launcher.output(name), PRIOR / "INPUTS.json", *args])


def stage0():
    launcher.at_stage("STAGE0", inherited_freeze=FREEZE_COMMIT, memory=memory_references(),
                      smoke_ceiling_bytes=SMOKE_CEILING, watchdog_bytes=4 * GIB,
                      cutoff_rule="FI0 search reaches SAT, no memory-watchdog stop, and peak RSS at most 3 GiB")
    spec = original_freeze()
    data = inputs()
    retry = WORK / "preflight_path_retry"
    if retry.is_dir():
        launcher.checkpoint("PREFLIGHT_PATH_RETRY", status="CORRECTED",
                            reason="Initial control wrapper pointed to the new output folder for INPUTS.json. "
                                   "Both owned children exited or were stopped and reaped during import. "
                                   "The retry passes the original manifest path explicitly.",
                            files=[pin(path) for path in sorted(retry.iterdir())])
    jobs = [check_job("archive_replay", "replay", 300)]
    for mode, cap, tags in (("toys", 420, [None]), ("plant", 180, launcher.PLANTS), ("wrong", 180, [None])):
        for tag in tags:
            for arm in launcher.ARMS:
                name = "_".join(filter(None, (mode, tag, arm)))
                jobs.append(check_job(name, mode, cap, *filter(None, (tag, arm))))
    timing = launcher.batch(jobs)
    checks = {job.name: read(path) for job in jobs if (path := launcher.output(job.name)).exists()}
    ok = len(checks) == len(jobs) and all(row["returncode"] == 0 and row["watchdog"] is None
                                          for row in timing.values())
    launcher.checkpoint("CONTROLS", status="PASS" if ok else "FAIL", checks=checks, timing=timing)
    smoke = {}
    if ok:
        launcher.at_stage("SMOKE", case=spec["smoke_case"], seconds=spec["smoke_seconds"])
        smoke = smoke_measurements(run_searches("smoke", spec["smoke_case"], data["cases"][spec["smoke_case"]],
                                                launcher.ARMS, spec["smoke_seconds"]))
    admitted = [arm for arm, row in smoke.items() if row["admitted"]]
    launcher.checkpoint("STAGE0", status="PASS" if admitted else "STOP",
                        arms=smoke, admitted_arms=admitted, controls_clean=ok)
    paths = [Path(__file__).relative_to(Path.cwd()) if Path(__file__).is_absolute() else Path(__file__)]
    paths += [OUT / (name + ".json") for name in ("START", "STAGE0_START", "PREFLIGHT_PATH_RETRY", "CONTROLS", "SMOKE_START", "STAGE0")
              if (OUT / (name + ".json")).exists()]
    publish(paths, "Measure 30-card Noita hybrid puzzle search memory")
    published(OUT / "STAGE0.json")


if __name__ == "__main__":
    setup()
    stage0()
