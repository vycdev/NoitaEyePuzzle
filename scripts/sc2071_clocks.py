"""Check the estimator design, then run the frozen rung-B clock gate."""

import argparse
from random import Random
from resource import RUSAGE_CHILDREN, getrusage
from time import process_time
from unittest.mock import patch

from sc2071_common import (ARCHIVE, OUT, ROOT, WORK, check, checkpoint, deadline, enter, environment,
                          opened, pin, read, sheet_tags, source_pin, verify, write)

from sc2071_est import BEAM, BOOTSTRAPS, FORCER_CAP, REFIT_ROUNDS, build, estimate, word_hazard

DESIGN_ROOT = "step-2071/2026-11-29/sc2071-v1/estimator-design"
CLOCK_ROOT = "step-2071/2026-11-29/sc2071-v1/gate-C"
SLICES = (0, 20, 40, 60, 80, 100, 144)
ROLES = ("near", "shuffle", "random_deck", "prior_only")


def child_cpu():
    who = getrusage(RUSAGE_CHILDREN)
    return who.ru_utime + who.ru_stime


def errors(candidate, expected):
    if candidate is None:
        return None
    claimed = [set(row) for row in candidate["claims"]]
    true = [set(row) for row in expected]
    dropped = [a - b for a, b in zip(true, claimed, strict=True)]
    inserted = [b - a for a, b in zip(true, claimed, strict=True)]
    missed, extra, n = (sum(map(len, rows)) for rows in (dropped, inserted, true))
    bins = []
    for lo, hi in zip(SLICES, SLICES[1:]):
        counts = [sum(lo <= t < hi for row in data for t in row)
                  for data in (true, dropped, inserted)]
        bins.append(dict(start=lo, end_exclusive=hi, true=counts[0],
                         dropped=counts[1], inserted=counts[2]))
    return dict(space_count=n, dropped=missed, inserted=extra, drop_fraction=missed / n,
                insert_fraction=extra / n, balanced_error=(missed + extra) / (2 * n),
                slices=bins,
                bodies=[dict(true=len(a), dropped=len(b), inserted=len(c))
                        for a, b, c in zip(true, dropped, inserted, strict=True)])


def timed(packet, **kwargs):
    process = process_time()
    children = child_cpu()
    candidate = estimate(packet, **kwargs)
    return candidate, dict(main_cpu_s=process_time() - process, child_cpu_s=child_cpu() - children)


def design():
    enter("ESTIMATOR_DESIGN_START")
    from sc2071_tolerance import events
    import wm2068_sheets as archive

    native = build()
    geometry = archive.layout()
    parts = archive.source_parts(geometry)
    books = read(ARCHIVE / "INTAKE_BUILD.json")["inputs"]["books"]
    reports = {}
    for tag, width in (("P-EN1", 10), ("P-FI1", 14)):
        with patch.object(archive, "check", check):
            answer = archive.draw(geometry, parts, books[tag], DESIGN_ROOT, tag, width)
        key = answer["key"]
        deck = archive.scramble(key["physical"], DESIGN_ROOT, tag, 16)
        packet = dict(glyphs=answer["glyphs"], space=key["sites"][26], deck=deck)
        guess, used = timed(packet)
        oracle, oracle_cpu = timed(packet, oracle_move=key["row"])
        expected = events(answer)
        target = WORK / f"design-{tag}.json"
        write(target, dict(input=packet, estimate=guess, true_move_oracle=oracle,
                           true_clocks=expected, source=answer["source"]))
        reports[tag] = dict(errors=errors(guess, expected), oracle_errors=errors(oracle, expected),
                            guess_is_planted_move=guess["move"] == key["row"],
                            estimate_timing=used, oracle_timing=oracle_cpu, trace=pin(target))
        print(tag, reports[tag]["errors"]["drop_fraction"],
              reports[tag]["errors"]["insert_fraction"], flush=True)
    checkpoint("ESTIMATOR_DESIGN", status="COMPLETE", build=native,
               language_hazard=word_hazard(), design_root=DESIGN_ROOT, sheets=reports)


def plan():
    enter("ESTIMATOR_PLAN_START")
    stage = read(OUT / "STAGE0.json")
    assert stage["status"] == "PASS"
    admissible = [int(tag.split("_")[-1]) for tag, count in stage["exact_or_equivalent_first"].items()
                  if tag.startswith("noise_") and count >= 6]
    checkpoint("ESTIMATOR_PLAN", status="FROZEN_BEFORE_RUN",
               sheet_tags=sheet_tags(), design=pin(OUT / "ESTIMATOR_DESIGN.json"), seed_root=CLOCK_ROOT,
               scripts=[source_pin(name) for name in
                        ("sc2071_est.cpp", "sc2071_est.py", "sc2071_clocks.py")],
               shared_prefix="Build from identical glyph paths. Count common cells once in bank fitting "
                             "and pool conflicting space decisions across shared prefixes.",
               settings=dict(beam=BEAM, bootstraps=BOOTSTRAPS, refit_rounds=REFIT_ROUNDS,
                             force_cpu_s_per_call=FORCER_CAP, worker_count=1),
               controls=dict(shuffle="Preserve glyph counts, body lengths, openings and no adjacent double glyphs.",
                             random_deck="Uniform derangement relative to the plant (83 wrong slots).",
                             prior_only="Ignore glyph values and deck coordinates in emissions. "
                                        "Use the same shared opening counts and marginal word-gap prior."),
               bands=SLICES, roles=ROLES,
               gate=dict(tolerance_percent=max(admissible), required_sheets=5,
                         per_sheet="Each of dropped and inserted counts at most the same rounded fraction "
                                   "of true spaces used by Gate O.",
                         controls="Near-deck pooled drop-plus-insert count below each pooled control count."))


def clock_gate():
    enter("STAGE1_START")
    from cz1759_model import prefix_lengths
    from ra1941_practice import shuffle_match
    from sc2071_tolerance import events
    from wm2068_sheets import scramble, seed

    frozen = read(OUT / "ESTIMATOR_PLAN.json")
    design_spec = read(ROOT / verify(frozen["design"])["path"])
    verify(design_spec["build"]["binary"])
    for spec in frozen["scripts"]:
        verify(spec)

    store = WORK / "clock_gate"
    store.mkdir(exist_ok=True)
    saved = {}
    for tag in sheet_tags():
        packet, answer = opened(tag)
        shuffle, attempts = shuffle_match(packet["glyphs"], (), prefix_lengths(packet["glyphs"]),
                                          seed(CLOCK_ROOT, tag, "shuffle"))
        controls = dict(near=packet, shuffle=packet | {"glyphs": shuffle},
                        random_deck=packet | {"deck": scramble(answer["key"]["physical"],
                                                               CLOCK_ROOT, tag, 83)},
                        prior_only=packet)
        del answer
        saved[tag] = {}
        for role, current in controls.items():
            check()
            inputs = store / f"{tag}-{role}.in.json"
            write(inputs, current)
            estimate_result, timing = timed(current, prior_only=role == "prior_only")
            output = store / f"{tag}-{role}.out.json"
            write(output, estimate_result)
            saved[tag][role] = dict(input=pin(inputs), output=pin(output), cpu=timing)
            print(tag, role, round(sum(timing.values()), 3), "CPU seconds", flush=True)
        checkpoint("ESTIMATOR_IN_PROGRESS", status="RUNNING", completed=saved)
    checkpoint("ESTIMATOR_SEAL", status="SEALED_BEFORE_GRADING", cases=saved)

    totals = {role: dict(true=0, dropped=0, inserted=0) for role in ROLES}
    scores = {}
    limit = frozen["gate"]["tolerance_percent"]
    for tag, sealed in saved.items():
        _, answer = opened(tag)
        expected = events(answer)
        scores[tag] = {}
        for role, data in sealed.items():
            candidate = read(ROOT / verify(data["output"])["path"])
            row = errors(candidate, expected)
            if row is None:
                raise RuntimeError(f"Estimator returned no schedule for {tag}/{role}")
            tolerated = (row["space_count"] * limit + 50) // 100
            row.update(qualified=row["dropped"] <= tolerated and row["inserted"] <= tolerated,
                       estimated_move_distance=sum(a != b for a, b in
                                                   zip(candidate["move"], answer["key"]["row"], strict=True)))
            scores[tag][role] = row
            for total_name, name in (("true", "space_count"), ("dropped", "dropped"), ("inserted", "inserted")):
                totals[role][total_name] += row[name]
        print(tag, {r: (row["dropped"], row["inserted"]) for r, row in scores[tag].items()}, flush=True)

    near = totals["near"]["dropped"] + totals["near"]["inserted"]
    qualifies = sum(row["near"]["qualified"] for row in scores.values())
    controls = {r: near < row["dropped"] + row["inserted"] for r, row in totals.items() if r != "near"}
    cpu = sum(sum(case["cpu"].values()) for sheet in saved.values() for case in sheet.values())
    checkpoint("STAGE1", status="PASS" if qualifies >= 5 and all(controls.values()) else "FAIL",
               gate="C", counts=totals, sheets=scores, tolerance_percent=limit,
               qualified=qualifies, near_beats_control=controls, cpu_s=cpu)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("design", "plan", "run"))
    args = parser.parse_args()
    {"design": design, "plan": plan, "run": clock_gate}[args.action]()
