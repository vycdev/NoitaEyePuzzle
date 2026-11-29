"""Freeze before drawing the new practice sheets, then run P2 and conditional G."""

import argparse
import subprocess
import sys

import dh2054_run as run
from dh2054_run import BUILD, MODELS, OLD, OUT, REPAIRED, ROOT, RUNGS, TAGS, WORK, check, checkpoint
from ft1578_runtime import awake, pin, read, verify, write
from dr2012_model import CELLS, MIN_CORRECT, N, draw, make_key, replay, shuffle_control, w4_control

from dh2050_run import GEOMETRY, Sheets, dependencies, partial_deck, remember_fragments, word_legal
from hashlib import sha256
from random import Random

# dh2050_run's import sets its historical sandbox before dh2054_run resets it.
FREEZE_NAME = "FREEZE_REPAIR" if REPAIRED else "FREEZE"
SEED_ROOT = run.SEED_ROOT + "/bounded-move-draw" if REPAIRED else run.SEED_ROOT


def derive(label):
    return int.from_bytes(sha256(f"{SEED_ROOT}/{label}".encode()).digest()[:8], "big")


def freeze():
    check(2)
    diagnostic = read(OUT / "STAGE1.json")
    correctness_path = OUT / ("CORRECTNESS_REPAIRED.json" if REPAIRED else "CORRECTNESS.json")
    correctness = read(correctness_path)
    assert diagnostic["status"] == "COMPLETE" and correctness["status"] == "PASS"
    previous = read(OLD / "FREEZE.json")
    plans = {}
    for stage in (2, 3):
        plans[str(stage)] = {}
        for tag in TAGS:
            stem = f"stage{stage}/{tag}"
            plans[str(stage)][tag] = {
                "draw": f"{SEED_ROOT}/{stem}",
                **{name: derive(f"{stem}/{name}") for name in ("size", "holes", "W4", "shuffle", "wrong")},
                "work": {str(h): {role: derive(f"{stem}/{h}/{role}/worker")
                                  for role in ("plant", "W4", "shuffle", "wrong")} for h in RUNGS},
            }
    source_dir = ROOT / "scripts"
    native = [source_dir / name for name in ("dr2012_v1.cpp", "dh2050_reader.patch", "dh2050_replay.hpp",
                                            "dh2050_search.hpp", "dh2050_toy.cpp")]
    current = sorted(source_dir.glob("dh2054_*"))
    abort = OUT / "ABORTED_P2.json"
    checkpoint(FREEZE_NAME, status="FROZEN_BEFORE_DRAWS", reader="dh2054-v1",
               family="Separator16 geometry; one space permutation; shared unit advance; nine resets",
               decision=diagnostic["wall"], native_change=correctness["native_change"],
               interrupted_attempt=pin(abort) if REPAIRED else None,
               termination_repair=("Skip an impossible size-2 support and bound the permutation draw"
                                   if REPAIRED else None),
               sources=[pin(p) for p in [*native, *current, *dependencies()]],
               builds=[pin(BUILD / item) for item in ("dh2054-v1", "dh2054-v1.cpp", "dh2054-toy",
                                                       "dh2054_prefix_replay.hpp", "dh2054_search.hpp")],
               assets=[pin(p) for p in [*MODELS, ROOT / GEOMETRY, correctness_path,
                                        OUT / "STAGE1.json", OLD / "STAGE1.json", run.prior.OLD / "STAGE3.json",
                                        *([abort] if REPAIRED else [])]],
               books=previous["books"], seed_root=SEED_ROOT, plans=plans,
               framing=previous["framing"],
               tools=dict(python=sys.version.split()[0],
                          clang=subprocess.check_output(["clang++", "--version"], text=True).splitlines()[0]),
               search=dict(widths=[2, 35], prefix_binding_limit=96, prefix_cache_entries=8192,
                           per_mutation_prefix_trials=3, fresh_row_attempt_limit=128,
                           cpu_slice_initial=.25, cpu_slice_maximum=32, cpu_slice_multiplier=2,
                           small_move_budget=18, full_probe_binding_limits=[192, 2048],
                           permutation_draw_limit=128 if REPAIRED else None,
                           prelude_binding_limit=16384),
               generator=dict(source="Step 2012 dr2012_model.draw and the step 2050 word filter",
                              exact_fragment_exclusions="2012 fresh starts, 2050 attempted windows and "
                                                        "all preceding 2054 attempts",
                              attempts=128, max_word=20, no_double=True, sizes=[2, 11],
                              hole_draw="Nested prefixes of uniform Random(seed).sample(range(83), 83)"),
               stage2=dict(rungs=list(RUNGS), budget_cpu_s=600, pass_reads=3,
                           stop_sheet="On its first timed cap",
                           controls="At largest rung with a selected read, otherwise 16: W4, count/opening/"
                                    "zero-double shuffle, EN2 and FI2 with disjoint swaps at four known positions"),
               stage3=dict(rung="largest common P2 passing rung", budget_cpu_s=1200, pass_reads=3,
                           controls="one W4 and one count/opening/zero-double shuffle"),
               control_sources="W4 first feasible tag in EN1, EN2, FI1, FI2 order; shuffle FI1",
               scoring=dict(known_letters=0, withheld_move=True, minimum_correct=MIN_CORRECT, cells=CELLS,
                            replays=9, controls_must_have_zero_legal_keys=True,
                            residuals="Independent physical and coordinate replays for both texts",
                            select="Last strict score improvement among all complete replay witnesses",
                            seal="Hash every solver input and output before plaintext disclosure"),
               worker_limit=2, max_awake_s=12600)


def frozen():
    path = OUT / f"{FREEZE_NAME}.json"
    assert path.read_bytes() == subprocess.check_output(["git", "show", f"HEAD:{path.relative_to(ROOT)}"])
    data = read(path)
    for item in (*data["sources"], *data["builds"], *data["assets"],
                 *(book["local"] for book in data["books"].values())):
        verify(item)
    return data


def generate(stage, freeze_data):
    plans = freeze_data["plans"][str(stage)]
    factory = Sheets(read(ROOT / GEOMETRY)["geometry"]["frame"], ())
    previous = read(run.prior.OLD / "STAGE3.json")
    old_attempts = read(OLD / "STAGE1.json")["attempted_source_windows"]
    excluded = [previous["rows"][tag]["source"] for tag in TAGS] + old_attempts
    if freeze_data.get("interrupted_attempt"):
        excluded += read(ROOT / freeze_data["interrupted_attempt"]["path"])["attempted_source_windows"]
    if stage == 3:
        excluded += read(OUT / "STAGE2.json")["attempted_source_windows"]
    remember_fragments(factory, freeze_data, excluded)
    plants, attempts = {}, []
    for tag in TAGS:
        plan, book = plans[tag], freeze_data["books"][tag[:2]]
        size = Random(plan["size"]).randint(2, 11)
        for attempt in range(128):
            check(stage)
            case = draw(factory, book["spec"], ROOT / book["local"]["path"],
                        f'{plan["draw"]}/word-legal/{attempt}', size, lambda: check(stage))
            attempts.append(case["source"])
            if word_legal(case["plain"]):
                break
        else:
            raise RuntimeError(f"Word-legal draw exhausted its frozen attempts for {tag}")
        key = case["key"]
        reset = [key["physical"][i * key["advance"] % N] for i in range(N)]
        case["key"] = make_key(reset, 1, key["sites"], key["row"])
        replay(case["key"], case["plain"], case["glyphs"])
        plants[tag] = case
    return plants, attempts


def controls(stage, plants, plans):
    for tag in TAGS:
        try:
            w4 = w4_control(plants[tag], plans[tag]["W4"], lambda: check(stage))
        except RuntimeError as exc:
            if str(exc) != "W4 exact-count control generator ran out of its fixed completion attempts":
                raise
        else:
            break
    else:
        raise RuntimeError("Every frozen W4 parent exhausted its completion attempts")
    return {"W4": (w4, tag), "shuffle": (shuffle_control(plants["fi1"], plans["fi1"]["shuffle"]), "fi1")}


def archive_abort():
    check(2)
    assert not (OUT / "STAGE2.json").exists()
    aborted = WORK / "aborted_stage2"
    (WORK / "stage2").rename(aborted)
    start = OUT / "STAGE2_ABORTED_START.json"
    (OUT / "STAGE2_START.json").rename(start)
    files = sorted(aborted.iterdir())
    assert all("\nsearch " not in p.read_text() and "\nexact " not in p.read_text()
               for p in files if p.suffix == ".out")
    checkpoint("ABORTED_P2_SEAL", status="INTERRUPTED_BEFORE_ANY_COMPLETE_OUTPUT",
               start=pin(start), files=[pin(p) for p in files])
    original = read(OUT / "FREEZE.json")
    plants, attempts = generate(2, original)
    for tag in TAGS:
        plan = original["plans"]["2"][tag]
        deck, _, _ = partial_deck(plants[tag], plan, 16)
        original_wire = (aborted / f"{tag}-h16.in").read_text().splitlines()
        rebuilt = run.prior.wire(plants[tag]["glyphs"], deck, 1, 600, plan["work"]["16"]["plant"], 0)
        assert original_wire[1:] == rebuilt.splitlines()[1:]
    checkpoint("ABORTED_P2", status="UNSCORED_IMPLEMENTATION_INTERRUPTION", completed_outputs=0,
               last_en1_log=(aborted / "en1-h16.log").read_text().splitlines()[-1],
               cause="An impossible size-2 support has only one derangement and that move "
                     "maps the preceding site to space. The rejection loop could never exit.",
               attempted_source_windows=attempts, seal=pin(OUT / "ABORTED_P2_SEAL.json"))


def trial(stage):
    check(stage)
    data = frozen()
    budget = data[f"stage{stage}"]["budget_cpu_s"]
    if stage == 2:
        rungs = RUNGS
    else:
        p2 = read(OUT / "STAGE2.json")
        assert p2["status"] == "PASS"
        rungs = (p2["largest_common_rung"],)

    checkpoint(f"STAGE{stage}_START", status="RUNNING", freeze=pin(OUT / f"{FREEZE_NAME}.json"),
               budget_cpu_s=budget, rungs=list(rungs))
    plants, attempts = generate(stage, data)
    plans = data["plans"][str(stage)]

    def create(name, tag, h, role, case):
        plan = plans[tag]
        deck, holes, swaps = partial_deck(case, plan, h, wrong=role == "wrong")
        seed = plan["work"][str(h)][role]
        job = run.task(name, case, deck, seed, role, budget, stage)
        job.update(parent=tag, holes=h, seed=seed, swaps=swaps, hole_positions=holes)
        return job

    def grade(jobs, phase):
        seals = run.seal(f"STAGE{stage}_{phase}_SEAL", jobs)
        rows = run.grade(jobs, seals, stage)
        for job in jobs:
            row = rows[job["name"]]
            row.update(parent=job["parent"], seed=job["seed"], wrong_card_swaps=job["swaps"])
            folder = WORK / f"stage{stage}"
            answer = folder / f'{job["name"]}.answer.json'
            write(answer, job["case"])
            row["answer"] = pin(answer)
        return rows

    eligible = list(TAGS)
    all_jobs = []
    for h in rungs:
        if not eligible or awake() >= run.deadline(stage):
            break
        jobs = [create(f"{tag}-h{h}", tag, h, "plant", plants[tag]) for tag in eligible]
        run.run(stage, jobs, "dh2054-v1")
        all_jobs.extend(jobs)
        eligible = [job["parent"] for job in jobs if "stats" in job and
                    job["stats"]["cpu_s"] < budget and not job["stats"]["awake_cap"]]
    plant_rows = grade(all_jobs, "PLANTS")
    reads = {h: sum(x["read"] and x["holes"] == h for x in plant_rows.values()) for h in rungs}
    tested = {h: sum(x.get("holes") == h for x in plant_rows.values()) for h in rungs}
    control_h = rungs[0] if stage == 3 else max((h for h in rungs if reads[h]), default=16)
    largest = max((h for h in rungs if reads[h] >= 3), default=None)

    control_jobs = []
    if awake() < run.deadline(stage):
        for role, (case, tag) in controls(stage, plants, plans).items():
            control_jobs.append(create(f"{role}-h{control_h}", tag, control_h, role, case))
        if stage == 2:
            control_jobs.extend(create(f"{tag}-wrong-h{control_h}", tag, control_h, "wrong", plants[tag])
                                for tag in ("en2", "fi2"))
        run.run(stage, control_jobs, "dh2054-v1")
    control_rows = grade(control_jobs, "CONTROLS")
    rows = plant_rows | control_rows
    legal_controls = sum(row["legal_key"] for row in control_rows.values())
    complete = (len({row["parent"] for row in plant_rows.values()}) == len(TAGS)
                and all("stats" in job and not job["stats"]["awake_cap"] for job in all_jobs + control_jobs)
                and (not eligible or any(job["holes"] == rungs[-1] for job in all_jobs))
                and len(control_jobs) == (4 if stage == 2 else 2))
    checkpoint(f"STAGE{stage}", status="INCOMPLETE" if not complete else
               "PASS" if largest and not legal_controls else "FAIL",
               gate="P2" if stage == 2 else "G", rows=rows, rungs=list(rungs),
               reads_by_h=reads, tested_by_h=tested, largest_common_rung=largest, control_h=control_h,
               controls_run=len(control_rows), legal_controls=legal_controls,
               exact_cards_required=N - largest if stage == 3 and complete and largest and not legal_controls else None,
               attempted_source_windows=attempts, cpu_s=sum(x.get("cpu_s", 0) for x in rows.values()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("archive_abort", "freeze", "stage2", "stage3"))
    action = parser.parse_args().action
    if action == "archive_abort":
        archive_abort()
    elif action == "freeze":
        freeze()
    else:
        trial(int(action[-1]))
