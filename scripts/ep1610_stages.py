"""Checkpoint diagnosis, the frozen toy panel, and supplied-reader trials."""
from itertools import zip_longest
from pathlib import Path
import subprocess
import sys

from ep1610_runtime import OUT, WORK, before, checkpoint, remaining, timed
from ep1610_run import CAPS, grade
from ep1610_solve import MODES
from fm1577_common import ROOT, read, replay, write
from hr1604_runtime import pin

BENCH_CAP = 900
PLAN = OUT / "PLAN.md"
FROZEN_CODE = OUT / "REMEDY_PINS.json"


def tops(mapping, size=5):
    return sorted(mapping.items(), key=lambda row: (-row[1], row[0]))[:size]


def diagnosis():
    before("DIAGNOSIS")
    baseline = read(OUT / "BASELINE.json")
    assert baseline["status"] == "COMPLETE"
    rows = baseline["rows"]
    english_caps = [r for r in rows if "-en" in r["label"] and r["baseline"]["status"] in CAPS]
    regressions = [r for r in rows if r["baseline"]["status"] == "SAT"]
    if len(english_caps) < 2:
        checkpoint("STAGE1", status="NO_WALL" if all(
            r["baseline"]["status"] in CAPS | {"SAT"} for r in rows) else "INCOMPLETE",
                   baseline=pin(OUT / "BASELINE.json"), caps=[r["label"] for r in english_caps],
                   regressions=[r["label"] for r in regressions])
        return
    eligible_fi = [r for r in regressions if "-fi" in r["label"]]
    if eligible_fi:
        comparison = min(eligible_fi, key=lambda row: row["baseline"]["awake_seconds"])
    else:
        # The alternate Finnish case is also explicitly authorized. Confirm the
        # first qualifying regression and use the fastest successful comparison.
        from ep1610_archive import export
        comparison = export("1605-fi0-770")
        label = comparison["label"]
        tag = f"baseline-{label}"
        result, raw = timed(tag, BENCH_CAP, "lg1603_prefix.py",
                            ROOT / comparison["inputs"][label]["prefix"]["path"])
        comparison |= dict(baseline=result, grade=grade(comparison, raw | dict(run_tag=tag)))
        rows.append(comparison)
        checkpoint("BASELINE", status="COMPLETE", rows=rows)
        if result["status"] == "SAT":
            regressions.append(comparison)
    library = WORK / "cache/ep1610_learned.dylib"
    compile_run, _ = timed("compile-learner", 45, None, native=[
        "/usr/bin/clang++", "-std=c++17", "-O2", "-dynamiclib",
        str(ROOT / "scripts/ep1610_learned.cpp"), "-o", str(library)])
    measurements = []
    for row in (english_caps[0], comparison):
        label = row["label"]
        timing, data = timed(f"attribution-{label}", 90, "ep1610_diagnose.py",
                             ROOT / row["inputs"][label]["prefix"]["path"], library)
        assert data.get("sat") and data["callbacks"] > 0, timing
        meta = {}
        for name, table in (("decisions", data["decisions"]), ("learned", data["learned"]["attribution"])):
            meta[name] = {group: tops(values) if group != "variables" else values
                          for group, values in table.items()}
        compact = dict(sat=data["sat"], callbacks=data["callbacks"], assignments=data["samples"],
                       learned_clauses=data["learned"]["clauses"],
                       learned_mean_size=data["learned"]["mean_size"], attribution=meta)
        write(OUT / f"TRACE_{label}.json", data)
        measurements.append(dict(label=label, timing=timing, **compact))
    by_rung = [[r["label"] for r in english_caps if r["known"] == count]
               for count in (960, 770, 640)]
    caps = [label for round_ in zip_longest(*by_rung) for label in round_ if label]
    checkpoint("STAGE1", status="COMPLETE", baseline=pin(OUT / "BASELINE.json"),
               caps=caps, regressions=[r["label"] for r in regressions],
               diagnostic=measurements, compiler=compile_run, helper=pin(library))


def toy_panel(modes):
    before("STAGE2")
    grades = []
    for mode in modes:
        assert mode in MODES
        try:
            run, data = timed(f"toys-{mode}", 300, "ep1610_toys.py", mode)
        except RuntimeError:
            run = read(OUT / f"RUN_toys-{mode}.json")
            log = (WORK / f"logs/toys-{mode}.log").read_text()
            status = "UNSOUND" if "AssertionError:" in log and f"('{mode}'," in log else "ERROR"
            checkpoint("STAGE2", status=status, checked=grades, failed=run,
                       error=log[-2000:])
            return
        if run["status"] != "PASS" or data.get("cases") != 84:
            checkpoint("STAGE2", status="INCOMPLETE", checked=grades, failed=run)
            return
        grades.append(dict(mode=mode, timing=run, cases=data["cases"],
                           keys=data["prefix_keys"], impossible=data["impossible"],
                           exercised=data["exercised"], displaced_branches=data["displaced_branches"]))
    checkpoint("STAGE2", status="PASS", checked=grades)


def check_freeze():
    for path in (PLAN, FROZEN_CODE):
        relative = path.relative_to(ROOT)
        source = subprocess.check_output(["git", "show", f"HEAD:{relative}"], cwd=ROOT, timeout=15)
        assert source == path.read_bytes()
    record = read(FROZEN_CODE)
    assert record["plan"] == pin(PLAN)
    assert record["baseline"] == pin(OUT / "BASELINE.json")
    assert record["diagnosis"] == pin(OUT / "STAGE1.json")
    assert record["toys"] == pin(OUT / "STAGE2.json")
    for spec in record["files"]:
        p = ROOT / spec["path"]
        assert pin(p) == spec
        frozen = subprocess.check_output(["git", "show", f"HEAD:{spec['path']}"], cwd=ROOT, timeout=15)
        assert frozen == p.read_bytes()
    return record


def shuffle_control(row, mode, parent_run):
    label = row["label"]+"-shuffle"
    profile = row["inputs"][label]
    identical = profile["prefix"]["sha256"] == row["inputs"][row["label"]]["prefix"]["sha256"]
    packet_path = ROOT / profile["full"]["path"]
    prior = ROOT / parent_run["output"]["path"] if identical else "-"
    if not identical:
        prefix = ROOT / profile["prefix"]["path"]
        time, _ = timed(f"null-prefix-{mode}-{label}", 60, "lg1603_prefix.py", prefix)
        if time["status"] in {"UNSAT", "UNSAT_ROOT"}:
            return dict(silent=True, identical_prefix=False, outcome="UNSAT", prefix_check=time)
        if time["status"] == "SAT":
            prior = ROOT / time["output"]["path"]
    else:
        time = None
    result, raw = timed(f"null-{mode}-{label}", BENCH_CAP, "ep1610_null.py", packet_path, prior)
    if raw.get("certificate"):
        packet = read(packet_path)
        cert = raw["certificate"]
        assert replay(packet, cert, "W4") == 9
        where = WORK / f"certificates/null-{mode}-{label}.json"
        write(where, cert)
        return dict(outcome="CERTIFICATE", silent=False, prefix_check=time, timing=result,
                    identical_prefix=identical, certificate=pin(where))
    return dict(silent=result["status"] in CAPS | {"UNSAT", "UNSAT_ROOT"}, outcome=result["status"],
                prefix_check=time, identical_prefix=identical, timing=result)


def benchmark():
    freeze = check_freeze()
    before("STAGE3")
    stage1, stage2 = (read(OUT / f"STAGE{i}.json") for i in (1, 2))
    assert stage2["status"] == "PASS"
    assert [m["mode"] for m in stage2["checked"]] == freeze["modes"]
    index = {r["label"]: r for r in read(OUT / "BASELINE.json")["rows"]}
    caps, regressions = stage1["caps"], stage1["regressions"]
    assert caps == freeze["caps"] and regressions == freeze["regressions"]
    modes = freeze["modes"]
    panels = {}
    unsound = False
    for i, mode in enumerate(modes):
        panel = panels[mode] = dict(rows={}, stopped=None)
        if i == 2 and remaining() < 2*BENCH_CAP+360:
            panel["stopped"] = "TIME_LIMIT_THIRD_REMEDY"
            break
        early_caps = 0
        for j, label in enumerate(caps+regressions):
            if remaining() < BENCH_CAP+180:
                panel["stopped"] = "TIME_LIMIT_BEFORE_" + label
                break
            row = index[label]
            tag = f"{mode}-{label}"
            run, raw = timed(tag, BENCH_CAP, "ep1610_solve.py", mode,
                             ROOT / row["inputs"][label]["prefix"]["path"])
            if run["status"] != "SAT":
                raw.pop("certificate", None)
            result = panel["rows"][label] = dict(timing=run, details=raw.get("details"),
                                                grade=grade(row, raw | dict(run_tag=tag)))
            checkpoint("STAGE3", status="RUNNING", panels=panels)
            if result["grade"]["passed"] and label in caps:
                result["shuffle"] = shuffle_control(row, mode, run)
                if result["shuffle"]["outcome"] == "CERTIFICATE":
                    unsound = True
                    panel["stopped"] = "SHUFFLE_CERTIFICATE"
                    break
            if j < 2 and run["status"] in CAPS:
                early_caps += 1
            if j == 1 and early_caps == 2:
                panel["stopped"] = "FIRST_TWO_CAPS"
                break
        if unsound:
            break
        checkpoint("STAGE3", status="RUNNING", panels=panels)
    winners = []
    for mode, panel in panels.items():
        rows = panel["rows"]
        new = [row for tag, row in rows.items() if tag in caps and row["grade"]["passed"]]
        silent = all(row.get("shuffle", {}).get("silent") for row in new)
        held = any("-fi" in label for label in regressions) and all(
            rows.get(label, {}).get("timing", {}).get("status") == "SAT"
            and (not index[label]["grade"]["passed"] or rows[label]["grade"]["passed"])
            for label in regressions)
        panel.update(reads=len(new), shuffle_silence=silent, regression_preserved=held)
        if len(new) >= 2 and silent and held:
            winners.append((len(new), mode))
    best = max((p["reads"] for p in panels.values()), default=0)
    winner = max(winners, key=lambda item: (item[0], -modes.index(item[1]))) if winners else None
    verdict = ("UNSOUND" if unsound else f"ENPREFIX-READS-{winner[0]}of{len(caps)}" if winner
               else "ENPREFIX-PARTIAL" if best else "ENPREFIX-CAPS")
    checkpoint("STAGE3", status=verdict, panels=panels, winner=winner,
               capped_english=caps, regressions=regressions)


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    if action == "diagnosis":
        diagnosis()
    elif action == "toys":
        toy_panel(args)
    elif action == "benchmark":
        benchmark()
    else:
        raise SystemExit("Use diagnosis, toys, or benchmark.")
