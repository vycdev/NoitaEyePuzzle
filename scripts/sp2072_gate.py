"""Freeze and grade support-only space-clock estimates on practice sheets."""

import argparse
from random import Random
from time import process_time

from cz1759_model import prefix_lengths
from ra1941_practice import shuffle_match
from sc2071_clocks import child_cpu, errors
from sc2071_common import ARCHIVE, opened, sheet_tags
from sc2071_tolerance import events
from sp2072_common import (OUT, PREVIOUS, ROOT, WORK, check, checkpoint, enter, historical_programs,
                           pin, previous_design, read, verify, write)
from sp2072_est import BEAM, CONFIGURATIONS, RELIABILITY, build, estimate
from wm2068_sheets import seed

ROOT_SEED = "step-2072/2026-11-29/sp2072-v1/gate-S"
ROLES = ("true_support", "wrong_support", "glyph_shuffle", "prior_only")


def moved(row):
    return [slot for slot, source in enumerate(row) if slot != source]


def elapsed_cpu():
    return process_time() + child_cpu()


def timed(packet, conditioning, prior=False):
    start = elapsed_cpu()
    result = estimate(packet, conditioning, prior)
    return result, elapsed_cpu() - start


def seal(store, tag, packet, result, cpu_s):
    store.mkdir(parents=True, exist_ok=True)
    incoming, output = (store / f"{tag}.{extension}.json" for extension in ("in", "out"))
    write(incoming, packet)
    write(output, result)
    return dict(input=pin(incoming), output=pin(output), cpu_s=cpu_s)


def design():
    enter("DESIGN")
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    program = build()
    trials = {str(cfg): {} for cfg in CONFIGURATIONS}
    for tag, _, trace in previous_design():
        packet = trace["input"] | dict(support=moved(trace["true_move_oracle"]["move"]), errors=16)
        for cfg in CONFIGURATIONS:
            result, cpu_s = timed(packet, cfg)
            files = seal(WORK / "design", f"{tag}-condition-{cfg}", packet, result, cpu_s)
            row = errors(result, trace["true_clocks"])
            trials[str(cfg)][tag] = dict(files=files, errors=row)
            print(tag, cfg, row["dropped"], row["inserted"], round(cpu_s, 3), flush=True)

    def order(cfg):
        rows = [row["errors"] for row in trials[str(cfg)].values()]
        drops = sum(row["dropped"] for row in rows)
        return drops + sum(row["inserted"] for row in rows), drops, -cfg

    choice = min(CONFIGURATIONS, key=order)
    checkpoint("DESIGN", status="COMPLETE", native=program, trials=trials, selected=choice,
               selection="Minimize pooled drop plus insert then drops, favor conditioning in a tie.")
    checkpoint("STAGE1_PLAN", status="FROZEN_BEFORE_GRADING", conditioning=choice,
               settings=dict(beam=BEAM, reliability=RELIABILITY, one_worker=True),
               roles=ROLES, seed_root=ROOT_SEED, cohort=sheet_tags(),
               supplied=["glyphs", "near deck", "space site", "moved slots", "deck error count"],
               hidden=["move permutation", "identities of wrong cards", "all letters", "space clocks"],
               score="Pooled drop and insertion counts each divided by true spaces, as in step 2071.",
               pass_rule="Both fractions at most .10 on at least 5/8, and a strict lower "
                         "drop plus insert count than same-size wrong support on at least 6/8.",
               controls=dict(wrong_support="One uniform same-size support distinct from truth.",
                             glyph_shuffle="Original support and deck with form-matched shuffled glyphs.",
                             prior_only="Represent word gaps and shared paths without deck or glyph emissions."),
               previous_clock_results=pin(PREVIOUS / "STAGE1.json"),
               source_inputs=pin(ARCHIVE / "STAGE0.json"), design=pin(OUT / "DESIGN.json"),
               sources=[pin(ROOT / "scripts" / file) for file in
                        ("sp2072_est.cpp", "sp2072_est.py", "sp2072_common.py", "sp2072_gate.py")])


def aggregate(rows):
    totals = {key: sum(row[key] for row in rows) for key in ("space_count", "dropped", "inserted")}
    totals["drop_fraction"] = totals["dropped"] / totals["space_count"]
    totals["insert_fraction"] = totals["inserted"] / totals["space_count"]
    for section in ("slices", "bodies"):
        totals[section] = []
        for group in zip(*(row[section] for row in rows), strict=True):
            row = {key: sum(item[key] for item in group) for key in ("true", "dropped", "inserted")}
            row.update({key: group[0][key] for key in ("start", "end_exclusive") if key in group[0]})
            totals[section].append(row)
    return totals


def confirmed_plan():
    plan = read(OUT / "STAGE1_PLAN.json")
    for source in plan["sources"]:
        verify(source)
    design_report = read(ROOT / verify(plan["design"])["path"])
    verify(design_report["native"]["binary"])
    return plan


def gate():
    enter("STAGE1")
    frozen = confirmed_plan()
    assert not (OUT / "STAGE1_SEAL.json").exists()
    finished = {}
    for tag in frozen["cohort"]:
        check()
        packet, answer = opened(tag)
        support = moved(answer["key"]["row"])
        del answer
        rng = Random(seed(ROOT_SEED, tag, "wrong-support"))
        wrong = sorted(rng.sample(range(83), len(support)))
        while wrong == support:
            wrong = sorted(rng.sample(range(83), len(support)))
        glyphs, attempts = shuffle_match(packet["glyphs"], (), prefix_lengths(packet["glyphs"]),
                                        seed(ROOT_SEED, tag, "shuffle"))
        packet |= dict(support=support, errors=16)
        controls = dict(true_support=packet, wrong_support=packet | {"support": wrong},
                        glyph_shuffle=packet | {"glyphs": glyphs}, prior_only=packet)
        results = {}
        for role in ROLES:
            value = controls[role]
            result, cpu_s = timed(value, frozen["conditioning"], role == "prior_only")
            results[role] = seal(WORK / "gate-S", f"{tag}-{role}", value, result, cpu_s)
            print(tag, role, round(cpu_s, 3), "CPU seconds", flush=True)
        finished[tag] = dict(arms=results, wrong_support_distance=len(set(support) ^ set(wrong)),
                             shuffle_attempts=attempts)
        write(WORK / "gate-S-progress.json", finished)
    checkpoint("STAGE1_SEAL", status="SEALED_BEFORE_GRADING", cases=finished)

    sheets = {}
    for tag, outcome in finished.items():
        _, answer = opened(tag)
        expected = events(answer)
        sheets[tag] = {}
        for role, files in outcome["arms"].items():
            value = read(ROOT / verify(files["output"])["path"])
            row = errors(value, expected)
            row["qualified"] = row["drop_fraction"] <= .10 and row["insert_fraction"] <= .10
            sheets[tag][role] = row
        print(tag, {role: (row["dropped"], row["inserted"]) for role, row in sheets[tag].items()},
              flush=True)
    qualified = sum(value["true_support"]["qualified"] for value in sheets.values())
    beats = sum(value["true_support"]["balanced_error"] < value["wrong_support"]["balanced_error"]
                for value in sheets.values())
    by_role = {role: sum(case["arms"][role]["cpu_s"] for case in finished.values()) for role in ROLES}
    checkpoint("STAGE1", gate="S", status="PASS" if qualified >= 5 and beats >= 6 else "FAIL",
               qualified=qualified, beats_wrong_support=beats, sheets=sheets,
               totals={role: aggregate([row[role] for row in sheets.values()]) for role in ROLES},
               cpu_s=sum(by_role.values()), cpu_by_arm=by_role)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("design", "run"))
    args = parser.parse_args()
    {"design": design, "run": gate}[args.action]()
