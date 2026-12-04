"""Repeat the measured W197 experiment on fresh disjoint cue streams."""

import argparse
from functools import partial
from time import perf_counter

import cue_tables as grid
import endpoint_screen as model
import no_repeat_cues as transfer
import overhang_certificates as certificates
from audit import independent_index
from verify_cues import load_and_replay
from verify_screen import grades

w177 = model.w177
PRIMARY = ("corrected_primary", 202612032300000, 202612032301999)
TRANSFER = {
    "corrected_no_repeat_a": (202612032302000, 202612032303999),
    "corrected_no_repeat_b": (202612032304000, 202612032305999),
}


def primary():
    generated = model.generate(*PRIMARY, separate_cues=True)
    sealed = model.seal(PRIMARY[0])
    report = grades(*PRIMARY, separate_cues=True)
    return {"generated": generated, "sealed": sealed, "primary_pass": report["primary_pass"],
            "exact": {k: v["two"]["exact_dual_unique_true"] for k, v in report["tallies"].items()},
            "criteria": report["criteria"]}


def alternate_paths():
    for field in ("CHALLENGES", "GRADE", "SOLVED", "REPORT"):
        prior = getattr(certificates, field)
        setattr(certificates, field, prior.with_name("corrected_" + prior.name))


def overhangs():
    alternate_paths()
    prepared = certificates.prepare(PRIMARY[0], restricted_mode="tolerance2")
    certificates.solve(chart_seed=202612032310000, bank_seed=202612032312000)
    return {"prepared": prepared, "replayed": certificates.verify(PRIMARY[0])}


def gen_no_repeat(cohort):
    stats = transfer.generate(cohort, TRANSFER[cohort], separate_cues=True)
    return {"draws": stats, "sealed": transfer.seal(cohort, separate_cues=True)}


def stream_census():
    legacy = {}
    disjoint = []
    for stem in ("primary", *grid.COHORTS, *transfer.COHORTS):
        source = w177.read(model.paths(stem)["truth"])["packets"]
        seeds = {p["seed"] for p in source}
        draws = [s + 600000 + leg for s in seeds for leg in range(2)]
        legacy[stem] = len(draws) - len(set(draws))
    for stem in (PRIMARY[0], *TRANSFER):
        source = w177.read(model.paths(stem)["truth"])["packets"]
        seeds = {p["seed"] for p in source}
        disjoint.extend(2 * s + 600000 + leg for s in seeds for leg in range(2))
        if stem in TRANSFER:
            disjoint.extend(2 * s + 800000 + leg for s in seeds for leg in range(2))
    assert len(disjoint) == len(set(disjoint)) == 480
    return {"legacy_aliases_by_cohort": legacy, "distinct_corrected_streams": len(disjoint)}


def verify_transfer():
    index = independent_index()
    reports = {}
    check = partial(transfer.check_sampling, separate_cues=True)
    for cohort, seeds in TRANSFER.items():
        packets, evidence = load_and_replay(cohort, index, seeds, check)
        baseline = sum(g["two"]["baseline"] == g["two"]["truth"] for g in packets.values())
        needed = max(36, baseline + 12)
        report = transfer.compare_high(cohort, packets, needed, separate_cues=True)
        actual = report["actual"][90]
        curve = next(row for row in report["conditional"] if row["p"] == 0.9)
        qualifies = actual[0] >= needed and max(actual[1:]) <= 4 and curve["above_90"]
        reports[cohort] = {**evidence, **report, "baseline_exact": baseline, "required": needed,
                           "p90_pass": qualifies, "p90_probability": curve["probability"]}
    stream_counts = stream_census()
    summary = {"p90_transfer": all(r["p90_pass"] for r in reports.values()),
               "high_actual": {k: v["actual"] for k, v in reports.items()},
               "baselines": {k: v["baseline_exact"] for k, v in reports.items()},
               "p90_probability": {k: v["p90_probability"] for k, v in reports.items()},
               "streams": stream_counts}
    w177.write(model.RESULTS / "corrected_transfer.json",
               {"protocol": grid.section_pin(7), **summary, "cohorts": reports})
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("primary", "overhangs", "no-repeat", "transfer"))
    parser.add_argument("cohort", nargs="?", choices=TRANSFER)
    args = parser.parse_args()
    task = {"primary": primary, "overhangs": overhangs, "transfer": verify_transfer}
    start = perf_counter()
    if args.stage == "no-repeat":
        if args.cohort is None:
            parser.error("no-repeat needs a cohort")
        report = gen_no_repeat(args.cohort)
    else:
        report = task[args.stage]()
    print(w177.json.dumps({"result": report, "wall_seconds": perf_counter() - start}, indent=2))
