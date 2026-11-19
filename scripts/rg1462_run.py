"""Bounded stage controller and compact research checkpoints."""
import sys

from er1459_inputs import DEVELOPMENT, OPENED
from er1459_panel import CONTROLS, LABELS
from rg1462_common import OUT, check_time, checkpoint, child, output, setup, watchdog
from sc1409_replay_io import pin, read


def batch(jobs):
    pending = iter(jobs)

    def lane():
        receipts = {}
        for item in pending:
            receipts[item.name] = yield item
            print(item.name, receipts[item.name]["watchdog"],
                  round(receipts[item.name]["awake_seconds"], 1), flush=True)
        return receipts

    if not jobs:
        return {}
    return {key: value for group in watchdog.supervise(
        **{str(i): lane() for i in range(min(2, len(jobs)))}
    ).values() for key, value in group.items()}


def stage0():
    check_time("0")
    checkpoint("STAGE0_START", status="VERIFYING")
    jobs = [child("pins", 120, "pins"), child("opened_archive", 300, "opened"),
            child("dev_archive", 180, "dev")]
    jobs += [child(f"replay_{label}", 240, "replay", label) for label in LABELS]
    timings = batch(jobs)
    assert all(x["returncode"] == 0 and x["watchdog"] is None for x in timings.values())
    rows = {label: read(output(f"replay_{label}")) for label in LABELS}
    assert sum(rows[label]["pass_98"] for label in OPENED) == 2
    assert all(rows[label]["pass_98"] for label in DEVELOPMENT)
    assert all(rows[label]["c1"] is None for label in CONTROLS)
    checkpoint("STAGE0", status="PASS", opened=2, dev=4, controls_clean=4,
               round_trip=rows["dev_EN_a"]["known_key_round_trip"],
               cases={label: {key: row[key] for key in ("c1", "pass_98", "message_checks")}
                      for label, row in rows.items()},
               dependencies=read(output("dependencies")), sources={
                   "opened_lane3": read(output("opened_archive")), "development_lane1": read(output("dev_archive")),
               }, timings=timings)


def arm_jobs(arm, mode, tags):
    from rg1462_bench import spec_path

    return [child(f"{arm}_{tag}", 600, "solve", f"{arm}_{tag}", mode, spec_path(tag)) for tag in tags]


def diagnostic_baseline():
    from rg1462_bench import BENCHMARK, name_for

    check_time("1 baseline")
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    checkpoint("STAGE1_START", status="BENCHMARK_BASELINE")
    jobs = [child("prepare_benchmark", 120, "prepare")]
    prepare = batch(jobs)
    assert prepare["prepare_benchmark"]["returncode"] == 0
    tags = [name_for(*row) for row in BENCHMARK]
    # Reserve the fixed pilot, fi1 record and closeout even if every arm caps.
    if check_time("1 after prepare") < 8 * 600 + 1200 + 600:
        tags = tags[:6]
    runs = batch(arm_jobs("baseline", "baseline", tags))
    outputs = {tag: pin(output(f"baseline_{tag}")) for tag in tags}
    checkpoint("BASELINE_SEAL", status="SEALED_BEFORE_COMPARISON", tags=tags,
               inputs=read(output("bench_prepare")), outputs=outputs, timings=runs,
               prepare=prepare["prepare_benchmark"])


def diagnose():
    from collections import Counter
    from rg1462_bench import compare_benchmark
    from rg1462_search import HINT, RESCORE
    from sc1409_replay_io import verify

    check_time("1 diagnosis")
    seal = read(OUT / "BASELINE_SEAL.json")
    for item in seal["outputs"].values():
        verify(item)
    timings = batch([child("panel_diagnosis", 300, "diagnose"),
                     child("pin_recheck", 120, "pins"),
                     child("off_opened_en1", 100, "off", "opened_en1"),
                     child("off_opened_fi0", 100, "off", "opened_fi0")])
    assert all(t["returncode"] == 0 for t in timings.values())
    bench = compare_benchmark("baseline", seal["timings"], seal["tags"])
    panel = read(output("panel_diagnosis"))
    bench_counts = Counter(r["classification"] for r in bench.values())
    panel_counts = Counter(a["classification"] for r in panel.values() if not r.get("control")
                           for a in r.get("attempts", []))
    totals = bench_counts + panel_counts
    unsolved = totals.total() - totals["solved"]
    mode = HINT if 2 * totals["search_limited"] > unsolved else RESCORE
    checkpoint("DIAGNOSIS", status="ANSWERS_COMPARED", choice=mode, benchmark=bench, panel=panel,
               benchmark_counts=dict(bench_counts), panel_counts=dict(panel_counts),
               counts=dict(totals), unsolved=unsolved, timings=timings, dependencies=read(output("dependencies")), off={
                   label: read(output(f"off_check_{label}")) for label in ("opened_en1", "opened_fi0")
               })


def freeze():
    from importlib.metadata import version
    from pathlib import Path

    from rg1462_search import HINT, RESCORE

    check_time("1 fixed exactness and freeze")
    choice = read(OUT / "DIAGNOSIS.json")["choice"]
    assert choice in (HINT, RESCORE)
    timings = batch([child("fixed_toys", 480, "toys", choice)])
    assert timings["fixed_toys"]["returncode"] == 0
    toys = read(output("fixed_toys"))
    assert toys["status"] == "PASS" and toys["distinct_fillings_summed"] == 2295
    checkpoint("STAGE1", status="PASS", choice=choice, toys=toys, timings=timings,
               diagnosis=pin(OUT / "DIAGNOSIS.json"))
    checkpoint("FREEZE", status="FROZEN_BEFORE_PILOT", choice=choice,
               protocol=pin(OUT / "DIAGNOSTIC_PROTOCOL.md"), checks=pin(OUT / "STAGE1.json"),
               benchmark_seal=pin(OUT / "BASELINE_SEAL.json"),
               panel_pins=pin(OUT / "STAGE0.json"),
               implementation=[pin(path) for path in sorted(Path("scripts").glob("rg1462_*.py"))],
               runtime=dict(python=sys.version.split()[0], ortools=version("ortools"), numpy=version("numpy")),
               budgets=dict(pilot=600, panel=1200, awake=12600, workers=2, cp_workers=1,
                            rss_bytes=4 << 30, free_disk_bytes=6 << 30), seed=144203)


def verified_fix():
    from cf1453_data import publish_check
    from sc1409_replay_io import verify

    path = OUT / "FREEZE.json"
    publish_check(path, "HEAD")
    freeze = read(path)
    for spec in [freeze["protocol"], freeze["checks"], freeze["benchmark_seal"],
                 freeze["panel_pins"], *freeze["implementation"]]:
        verify(spec)
    return freeze["choice"]


def pilot():
    from rg1462_bench import compare_benchmark

    check_time("2")
    mode = verified_fix()
    old = read(OUT / "BASELINE_SEAL.json")
    tags = old["tags"]
    checkpoint("STAGE2_START", status="FIXED_PILOT", choice=mode, tags=tags)
    timings = batch(arm_jobs("fix", mode, tags))
    checkpoint("PILOT_SEAL", status="SEALED_BEFORE_COMPARISON", outputs={
        tag: pin(output(f"fix_{tag}")) for tag in tags}, timings=timings)
    fixed = compare_benchmark("fix", timings, tags)
    baseline = read(OUT / "DIAGNOSIS.json")["benchmark"]
    gained = [tag for tag in tags if fixed[tag]["pass_98"] and not baseline[tag]["pass_98"]]
    lost = [tag for tag in tags if baseline[tag]["pass_98"] and not fixed[tag]["pass_98"]]
    go = len(gained) >= 2 and not lost
    checkpoint("STAGE2", status="GO" if go else "STOP", go=go, gains=gained, losses=lost,
               baseline_pass=sum(r["pass_98"] for r in baseline.values()),
               fix_pass=sum(r["pass_98"] for r in fixed.values()),
               baseline_exact=sum(r["selected_exact"] for r in baseline.values()),
               fix_exact=sum(r["selected_exact"] for r in fixed.values()),
               baseline_any=sum(r["any_98"] for r in baseline.values()),
               fix_any=sum(r["any_98"] for r in fixed.values()), fix=fixed)


def panel_lane(label, mode):
    from rg1462_bench import spec_path
    from rg1462_common import awake
    from sc1409_replay_io import write

    began = awake()

    def run(width, budget, spec):
        name = f"panel_{label}_{width}"
        timing = yield child(name, budget, "solve", name, mode, spec)
        path = output(name)
        data = read(path) if path.is_file() else {}
        return dict(timing=timing, output=pin(path) if data else None,
                    width=width, status=data.get("status", "BEFORE_SNAPSHOT"),
                    message=data.get("message"), start=data.get("start"),
                    candidates=len(data.get("candidates", [])),
                    objective=max((r["objective"] for r in data.get("candidates", [])), default=None),
                    best_bound=data.get("best_bound"), branches=data.get("branches"),
                    guide=data.get("guide"), selection=data.get("selection"))

    whole = yield from run("whole", 1200, spec_path(label))
    attempts = [whole]
    if whole["timing"]["watchdog"] == "memory" or whole["status"] == "ROOT_CAPPED":
        cap = min(1200 - (awake() - began) - 2, watchdog.remaining() - watchdog.RESERVE - 4)
        if cap > 7:
            spec = spec_path(label).with_name(f"{label}_32.spec.json")
            write(spec, read(spec_path(label)) | {"width": "32"})
            attempts.append((yield from run("32", cap, spec)))
    return dict(status=attempts[-1]["status"], message=whole["message"], attempts=attempts)


def panel():
    from rg1462_bench import spec_path
    from rg1462_common import PRIOR
    from sc1409_replay_io import verify

    available = check_time("3")
    mode = verified_fix()
    go = read(OUT / "STAGE2.json")["go"]
    targets = LABELS if go else ("opened_fi1",)
    checkpoint("STAGE3_START", status="FULL_PANEL" if go else "FI1_ONLY_AFTER_PILOT_STOP",
               choice=mode, targets=targets)
    prior = read(PRIOR / "STAGE3.json")["runs"]
    live = [label for label in targets if spec_path(label).exists()]
    results = {label: dict(status="NO_LEADER", message=None, attempts=[]) for label in targets if label not in live}
    # In time pressure preserve opened cells and both live controls.
    for label in ("dev_en1", "dev_EN_c", "dev_EN_a", "dev_fi0"):
        if go and available < ((len(live) + 1) // 2) * 1200 + 600:
            live.remove(label)
            results[label] = prior[label] | {"status": "REUSED_UNCHANGED_FOR_AWAKE_LIMIT"}

    pending = iter(live)

    def lane():
        rows = {}
        for label in pending:
            rows[label] = yield from panel_lane(label, mode)
            print(label, rows[label]["status"], flush=True)
        return rows

    results.update({tag: row for group in watchdog.supervise(
        **{str(i): lane() for i in range(min(2, len(live)))}
    ).values() for tag, row in group.items()})
    for label, row in results.items():
        assert row["message"] == prior[label]["message"]
    checkpoint("PANEL_SEAL", status="SEALED_BEFORE_C1", full_rerun=go, runs=results)
    timings = batch([child(f"panel_grade_{label}", 240, "panel_grade", label,
                           *(verify(attempt["output"])["path"] for attempt in row["attempts"]
                             if attempt["output"]))
                     for label, row in results.items()])
    assert all(t["returncode"] == 0 for t in timings.values())
    grade = {label: read(output(f"panel_grade_{label}")) for label in targets}
    old_grade = read(OUT / "STAGE0.json")["cases"]
    opened = sum(r["pass_98"] for label, r in grade.items() if label in OPENED)
    dev = sum(r["pass_98"] for label, r in grade.items() if label in DEVELOPMENT)
    clean = [label for label in CONTROLS if label in grade and grade[label]["c1"] is None]
    lost = [label for label in grade if old_grade[label]["pass_98"] and grade[label]["c1"] is None]
    eligible = go and opened >= 3 and dev == 4 and len(clean) == 4 and not lost
    checkpoint("STAGE3", status="HANDOFF_ELIGIBLE" if eligible else
               ("BELOW_HANDOFF" if go else "FI1_ONLY_PILOT_STOP"), eligible=eligible, cases=grade,
               opened_pass=opened, opened_run=sum(label in OPENED for label in grade),
               dev_pass=dev, dev_run=sum(label in DEVELOPMENT for label in grade),
               control_abstentions=clean, passes_turned_to_abstention=lost,
               timings=timings, reused=[label for label, row in results.items()
                                        if row["status"] == "REUSED_UNCHANGED_FOR_AWAKE_LIMIT"])


def manifest():
    from rg1462_common import WORK

    check_time("4")
    artifacts = [pin(p) for area in ("inputs", "outputs") for p in sorted((WORK / area).iterdir())
                 if p.is_file() and p.stat().st_size]
    checkpoint("BULK_MANIFEST", status="HASHED", artifacts=artifacts,
               regenerate={
                   "python": "/Users/vycdev/eyeloop/venv/bin/python -B",
                   "command": "scripts/rg1462_run.py {stage0,baseline,diagnose,freeze,pilot,panel,manifest}",
                   "inputs": "Step 1459 local pinned artifacts and the graded lane 1 and lane 3 archives.",
                   "procedure": "Create the local inputs, outputs, tmp and cache folders and START.json. "
                                "Use a new awake start for a reproduction. Commit FREEZE.json before pilot.",
                   "reproducibility": "Seed 144203. Time-capped outputs and clock fields can vary.",
               })
    checkpoint("STAGE4", status="CLOSEOUT", all_children_reaped=True, files=len(artifacts),
               generated_bytes=sum(row["bytes"] for row in artifacts),
               tracked=dict(framing="L1249, names unknown, 29 cards, 3/8 known",
                            handoff_eligible=read(OUT / "STAGE3.json")["eligible"]))


if __name__ == "__main__":
    setup()
    actions = dict(stage0=stage0, baseline=diagnostic_baseline, diagnose=diagnose,
                   freeze=freeze, pilot=pilot, panel=panel, manifest=manifest)
    actions[sys.argv[1]]()
