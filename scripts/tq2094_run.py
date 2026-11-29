"""Run the Separator16 copy-tie experiment through its preregistered stops."""

import argparse
from contextlib import ExitStack
import ctypes as ct
from pathlib import Path
from resource import RUSAGE_CHILDREN, RUSAGE_SELF, getrusage
import subprocess

from br2061_grade import literal
from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write
from md2062_model import Native as Exact
from sd2065_descent import load_scorer
from tq2094_audit import roundtrip, toys
from tq2094_build import build
from tq2094_data import (LAYOUT_PIN, Native, detect, dimensions, fixed_geometry, flat_pairs,
                         linked_sites, precision, scramble, shuffled_ties, verify_replay)
from wj1969_windows import Detector

OUT = ROOT / "results/tierepair_2094_20261129"
WORK = OUT / "generated"
BUILD = WORK / "build"
ARCHIVE = ROOT / "results/windowseed_2081_20261129"
WEIGHT = ("preflight-en1", "preflight-fi1")
POWER = tuple(f"dev-{lang}{i}" for lang in ("en", "fi") for i in range(1, 4))
ARCHIVED = (*WEIGHT, *POWER, "dev-en4", "dev-fi4")
DOSES = (0, 8, 24, 48, 64, 83)
WEIGHTS = (1, 2, 4, 8)
MODELS = (BUILD / "en.lm", BUILD / "fi.lm")


def total_cpu():
    usage = (getrusage(RUSAGE_SELF), getrusage(RUSAGE_CHILDREN))
    return sum(r.ru_utime + r.ru_stime for r in usage)


def report(name, **fields):
    row = dict(utc=utc(), awake_s=round(awake() - read(OUT / "START.json")["uptime_s"], 3), **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status", ""), row["awake_s"], flush=True)
    return row


def start_stage(name, cap):
    start = read(OUT / "START.json")["uptime_s"]
    limit = min(start + 12600 - 120, (start if name == "STAGE0" else awake()) + cap)
    limit = min(limit, start + 1800) if name == "STAGE0" else limit

    def remaining():
        seconds = limit - awake()
        if seconds <= 0:
            raise TimeoutError(f"{name} reached its measured-awake limit")
        return seconds

    remaining()
    report(f"{name}_START", status="RUNNING", deadline_uptime_s=limit)
    return remaining, limit


def libraries():
    return ct.CDLL(str(BUILD / "tq2094-score.dylib")), load_scorer(BUILD / "em2064-v1.dylib")


def archive_sheet(tag):
    phase, label = tag.split("-")
    if phase == "preflight":
        spec = read(ARCHIVE / "STAGE0.json")["cases"][label]["sheet"]
    else:
        spec = read(ARCHIVE / f"STAGE1_{label}.json")["sheet"]
    verify(spec)
    return read(ROOT / spec["path"]), spec


def run_reader(label, binary, rows, remaining):
    folder = WORK / "search"
    folder.mkdir(exist_ok=True)
    packet, result = folder / f"{label}.in", folder / f"{label}.out"
    packet.write_text("".join(" ".join(map(str, row)) + "\n" for row in rows))
    before = getrusage(RUSAGE_CHILDREN)
    with packet.open() as source, result.open("w") as destination:
        subprocess.run([str(BUILD / binary), *map(str, MODELS)], stdin=source, stdout=destination,
                       check=True, timeout=remaining())
    after = getrusage(RUSAGE_CHILDREN)
    cpu = after.ru_utime + after.ru_stime - before.ru_utime - before.ru_stime
    return dict(path=result, input=pin(packet), output=pin(result), cpu_s=round(cpu, 6))


def stage0():
    remaining, _ = start_stage("STAGE0", 1800)
    before = total_cpu()
    portable = WORK / "build_receipt.json"
    if portable.exists():
        builds = read(portable)
        for item in [*builds["exact_hashes"], builds["tied"], builds["tie_api"]]:
            verify(item)
    else:
        builds = build(BUILD, remaining)
    detector = Detector(BUILD)
    library, em = libraries()
    toy = toys(library)
    results = {}
    for tag in ARCHIVED:
        remaining()
        sheet, spec = archive_sheet(tag)
        glyphs, deck, move, space = dimensions(sheet)
        inferred = detect(detector, glyphs, crosscheck=True)
        fixed = fixed_geometry(glyphs)
        edges = inferred["ties"]
        paths = verify_replay(sheet, sorted(set(edges) | set(fixed)))
        row = dict(sheet=spec, raw_windows=len(inferred["raw_windows"]),
                   trimmed_windows=len(inferred["windows"]), trims=len(inferred["trim_steps"]),
                   detected=precision(edges, sheet["plaintext"]),
                   fixed=precision(fixed, sheet["plaintext"]))
        with Native(library, glyphs, move, space, flat_pairs(glyphs, edges)) as instrument, \
                Exact(em, glyphs, len(deck), space) as exact:
            row["true_deck_tie_violations"] = instrument.score(deck)
            assert row["true_deck_tie_violations"] == len(edges) - row["detected"]["true_links"]
            assert instrument.score(deck, 1) == row["true_deck_tie_violations"]
            trial = scramble(deck, 64, "audit", tag)
            score, _, trial_paths = literal(glyphs, trial, move, space)
            assert exact.score(deck, move) == 0
            assert score == exact.score(trial, move)
            assert instrument.score(trial, 2) == instrument.score(trial) == score + linked_sites(trial_paths, edges)
        if tag == WEIGHT[0]:
            known = roundtrip(sheet, lambda a, b, c: run_reader(a, b, c, remaining),
                              library, em, edges, paths)
        results[tag] = row
        write(WORK / f"ties-{tag}.json", inferred)
        print(tag, row["detected"], flush=True)
    report("STAGE0", status="PASS", builds=builds, known_roundtrip=known, toy=toy,
           geometry_pin=pin(LAYOUT_PIN), detector=pin(BUILD / "eg1279_detector.dylib"),
           sheets=results, cpu_s=round(total_cpu() - before, 6))


def correlation(rows, field, dose_subset):
    from scipy.stats import spearmanr
    group = [row for row in rows if row["wrong"] in dose_subset]
    x, y = ([row[key] for row in group] for key in ("wrong", field))
    return float(spearmanr(x, y).statistic) if min(len(set(x)), len(set(y))) > 1 else None


def partial_correlation(rows, field, dose_subset):
    import numpy as np
    from scipy.stats import rankdata

    group = [row for row in rows if row["wrong"] in dose_subset]
    x, z, y = (rankdata([row[key] for row in group]) for key in ("wrong", "S", field))
    residuals = []
    design = np.column_stack((np.ones(len(z)), z))
    for rank in (x, y):
        residuals.append(rank - design @ np.linalg.lstsq(design, rank, rcond=None)[0])
    if any(np.linalg.norm(r) < 1e-8 for r in residuals):
        return None
    return float(np.corrcoef(*residuals)[0, 1])


def sample_scores(library, em, tag, remaining):
    sheet, _ = archive_sheet(tag)
    glyphs, truth, move, site = dimensions(sheet)
    detected = [tuple(edge) for edge in read(WORK / f"ties-{tag}.json")["ties"]]
    projected = fixed_geometry(glyphs)
    named = dict(T=detected, shuffled=shuffled_ties(glyphs, detected, tag, "detected"),
                 fixed=projected, fixed_shuffled=shuffled_ties(glyphs, projected, tag, "fixed"))
    rows = []
    with ExitStack() as stack:
        baseline = stack.enter_context(Exact(em, glyphs, len(truth), site))
        instruments = {label: stack.enter_context(Native(library, glyphs, move, site, flat_pairs(glyphs, group)))
                       for label, group in named.items()}
        for count in DOSES:
            remaining()
            for i in range(20):
                deck = scramble(truth, count, "power", tag, count, i)
                score = baseline.score(deck, move)
                row = dict(wrong=count, draw=i, S=score)
                for label, instrument in instruments.items():
                    row[label] = instrument.score(deck) - score
                    assert 0 <= row[label] <= len(named[label])
                rows.append(row)
    return rows, named


def stage1():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    remaining, _ = start_stage("STAGE1", 1200)
    before = total_cpu()
    library, em = libraries()
    calibration, results, drills, controls = {}, {}, {}, {}
    primary_doses = (48, 64)
    for tag in WEIGHT:
        rows, pairs = sample_scores(library, em, tag, remaining)
        drills[tag], controls[tag] = rows, pairs["shuffled"]
        values = {}
        for weight in WEIGHTS:
            for row in rows:
                row[f"weighted_{weight}"] = row["S"] + weight * row["T"]
            values[str(weight)] = correlation(rows, f"weighted_{weight}", primary_doses)
        calibration[tag] = values
    weight = max(WEIGHTS, key=lambda w: (sum(x[str(w)] for x in calibration.values()), -w))
    report("WEIGHT", status="FROZEN", weight=weight, sheets=calibration)

    for tag in POWER:
        rows, pairs = sample_scores(library, em, tag, remaining)
        for row in rows:
            row["weighted"] = row["S"] + weight * row["T"]
            row["weighted_shuffle"] = row["S"] + weight * row["shuffled"]
        drills[tag], controls[tag] = rows, pairs["shuffled"]
        scores = ("S", "T", "shuffled", "weighted", "weighted_shuffle", "fixed", "fixed_shuffled")
        results[tag] = dict(primary={key: correlation(rows, key, primary_doses) for key in scores},
                            extended={key: correlation(rows, key, (48, 64, 83)) for key in scores},
                            partial={key: partial_correlation(rows, key, primary_doses)
                                     for key in ("T", "shuffled", "fixed", "fixed_shuffled")},
                            score_ranges={k: [min(row["S"] for row in rows if row["wrong"] == k),
                                              max(row["S"] for row in rows if row["wrong"] == k)]
                                          for k in DOSES})
    positive = sum(r["primary"]["T"] is not None and r["primary"]["T"] >= .5 for r in results.values())
    null = sum(r["primary"]["shuffled"] is not None and abs(r["primary"]["shuffled"]) < .2
               for r in results.values())
    fixed_positive = sum(r["primary"]["fixed"] is not None and r["primary"]["fixed"] >= .5
                         for r in results.values())
    write(WORK / "power_draws.json", drills)
    write(WORK / "power_controls.json", controls)
    report("STAGE1", status="PASS" if positive >= 5 and null == len(POWER) else "POWER_FAIL",
           tie_passes=positive, shuffle_passes=null, projected_tie_passes=fixed_positive,
           tied_weight=weight, sheets=results, cpu_s=round(total_cpu() - before, 6),
           draws_per_sheet=len(DOSES) * 20, power_draws=pin(WORK / "power_draws.json"),
           power_shuffles=pin(WORK / "power_controls.json"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("stage0", "stage1"))
    stage = parser.parse_args().stage
    environment(WORK / "tmp")
    before = total_cpu()
    try:
        globals()[stage]()
    except (AssertionError, ValueError, RuntimeError, subprocess.SubprocessError, TimeoutError) as error:
        report(stage.upper(), status="FAIL", reason=repr(error), cpu_s=round(total_cpu() - before, 6))
        raise


if __name__ == "__main__":
    main()
