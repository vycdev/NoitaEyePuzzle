"""Freeze, run, seal and evaluate the step 2076 practice panels."""

import argparse
import os
from random import Random
import subprocess
import sys

from dr2012_model import MIN_CORRECT, N, SPACE, shuffle_control, w4_control
from ft1578_runtime import ROOT, awake, environment, pin, read, verify, write
from md2062_model import distance, literal
from pl1988_model import Sheets
from pr2058_frames import generate
from sd2065_probe import seed as prior_seed
import sr2070_loop as old

from rr2076_loop import CONTROLLER_RESERVE, NAMING, REPAIR, RESCOUT, RESERVE, TOTAL, run
from rr2076_run import END, HISTORY, OUT, PILOT, WORK, begin, checkpoint, configure_builds, exact_grade
from rr2076_run import load, pilot_pins, wrong

NAMESPACE = "step2076/rr2076-v1"
WIDTHS = dict(en1=10, en2=13, fi1=14, fi2=12)
NULLS = ("W4", "shuffle", "random-deck")
ARCHIVE = ROOT / "results/movedescent_2062_20261129"
ARCHIVE_ROOT = ARCHIVE / "generated/archive-inputs"
PUBLIC_FRAME = "results/peelrepair_2058_20261129/generated/framing.json"
SOURCE_POOLS = {
    ROOT / "results/exactmove_2064_20261129": ("stage1",),
    ROOT / "results/scoutdescent_2065_20261129": ("stage1", "stage2"),
}
RECEIPT_FILES = (
    "rr2076_loop.py", "rr2076_panel.py", "rr2076_run.py", "sr2070_loop.py", "sr2070_scout.py",
    "sr2070_build.py", "sd2065_build.py", "sd2065_probe.py", "sd2065_descent.py", "dr2012_model.py",
    "md2062_model.py", "pl1988_model.py", "pr2058_frames.py", "ft1578_runtime.py",
)


def check():
    if awake() >= END:
        raise TimeoutError("Measured research deadline reached")


def source_inputs():
    previous = read(ARCHIVE / "STAGE0.json")["builds"]
    paths = [PUBLIC_FRAME, *previous["prior_pools"],
             *(book["raw"]["path"] for book in previous["books"].values())]
    pins = {item["path"]: item for item in previous["copied_inputs"]}
    for path in paths:
        verify(pins[str((ARCHIVE_ROOT / path).relative_to(ROOT))])
    pools = [ARCHIVE_ROOT / path for path in previous["prior_pools"]]
    for base, phases in SOURCE_POOLS.items():
        manifest = {item["path"]: item for item in read(base / "RETAINED.json")["files"]}
        for stage in phases:
            path = base / "generated" / stage / "fragments.json"
            verify(manifest[str(path.relative_to(ROOT))])
            pools.append(path)
    return previous["books"], ARCHIVE_ROOT / PUBLIC_FRAME, pools


def freeze():
    stage1 = read(OUT / "STAGE1.json")
    assert stage1["status"] == "PASS" and stage1["choice"] == "supplied"
    begin("FREEZE")
    books, frame, pools = source_inputs()
    stage0 = read(OUT / "STAGE0.json")
    solver_pins = [pilot_pins()[label]["solver"] for label in PILOT]
    for item in solver_pins:
        verify(item)
    checkpoint("FREEZE", status="FROZEN_BEFORE_PILOT_AND_P20",
               code=[pin(ROOT / "scripts" / path) for path in RECEIPT_FILES],
               builds=[record["result"] for record in stage0["builds"].values()],
               inputs=[pin(ARCHIVE / "STAGE0.json"), pin(frame), *map(pin, pools),
                       *(pin(ARCHIVE_ROOT / book["raw"]["path"]) for book in books.values()),
                       *solver_pins],
               diagnostic_choice=stage1["choice"], diagnostic=pin(OUT / "STAGE1.json"),
               namespace=NAMESPACE, family="Separator, 83 cards, unit advance, supplied space site",
               withheld=["letter names", "plaintext", "wrong slots", "move", "width"],
               known_letters=0, pilot=list(PILOT), fresh_widths=WIDTHS, plant_errors=8,
               budget=dict(total_s=TOTAL, scout_s=old.SCOUT_CAP, repair_s=REPAIR,
                           rescout_s=RESCOUT, naming_s=NAMING, total_reserve_s=RESERVE,
                           controller_reserve_s=CONTROLLER_RESERVE, workers=2),
               selection=("Unchanged tolerant scout returns up to three seeds. Select the seed with "
                          "lowest exact S on the restart deck, with scout order breaking ties. "
                          "Each K/top-24 repair starts from the supplied deck and has 600 CPU s or "
                          "the remaining case budget. Re-scout on its output with the pinned "
                          "supplied-site co2012 short ladder. Choose lowest exact S among its "
                          "width candidates, with existing scout order breaking ties. "
                          "Stop on independently verified S=0, repeated move, refusal, or budget. "
                          "Keep the earliest lowest-S state across the selected seed and states visited."),
               read_rule=dict(bodies=9, minimum_correct=MIN_CORRECT, certified_residuals=True),
               pilot_minimum=6, gate_minimum=3,
               controls=dict(positive="true deck and move on EN1, zero edits, qualifying read",
                             W4="matched EN2 W4 glyphs, deranged deck e=83",
                             shuffle="matched FI1 glyph shuffle, parent e=8 deck",
                             random_deck="FI2 glyphs, deranged deck e=83"),
               gate="All three negatives keyless. Seal every output before grading.",
               extension=dict(language="en1", width=11, errors=16, report_only=True))


def verify_frozen():
    path = OUT / "FREEZE.json"
    relative = path.relative_to(ROOT)
    show = subprocess.check_output(["git", "show", f"origin/main:{relative}"], cwd=ROOT, timeout=20)
    assert show == path.read_bytes(), "Push the exact freeze to origin/main before running"
    plan = read(path)
    for item in (*plan["code"], *plan["builds"], *plan["inputs"]):
        verify(item)
    configure_builds()
    return plan


def seed(*parts):
    return prior_seed(NAMESPACE, *parts)


def scramble(deck, n, label):
    rng = Random(seed(label, "scramble"))
    changed = deck[:]
    slots = rng.sample(range(N), n)
    shuffled = slots[:]
    for _ in range(128):
        rng.shuffle(shuffled)
        if all(a != b for a, b in zip(slots, shuffled, strict=True)):
            break
    else:
        raise RuntimeError("Deck derangement did not draw within 128 attempts")
    for dst, src in zip(slots, shuffled, strict=True):
        changed[dst] = deck[src]
    assert wrong(changed, deck) == n
    return changed


def packet(case, label, deck, *, geometry=None):
    key = case["key"] if geometry is None else geometry
    return dict(glyphs=case["glyphs"], deck=deck, advance=1, space=key["sites"][SPACE],
                scout_seed=seed(label, "scout"), naming_seed=seed(label, "naming"))


def draw(phase, widths):
    books, frame, paths = source_inputs()
    framing = read(frame)
    taken = set(framing["known_fragments"])
    if phase == "E16":
        paths.append(WORK / "evaluator/stage3/fragments.json")
    for path in paths:
        taken.update(read(path))
    factory = Sheets(framing["frame"], taken)
    cases = {tag: generate(factory, books[tag], ARCHIVE_ROOT, f"{NAMESPACE}/{phase}/{tag}", width,
                           check) for tag, width in widths.items()}
    directory = WORK / "evaluator" / phase.lower()
    directory.mkdir(parents=True, exist_ok=True)
    write(directory / "sheets.json", cases)
    write(directory / "fragments.json", sorted(factory.known_fragments))
    return cases


def fresh_case(case, errors, label):
    return packet(case, label, scramble(case["key"]["physical"], errors, label)), dict(case=case)


def fresh_jobs():
    cases = draw("STAGE3", WIDTHS)
    jobs = {tag: fresh_case(cases[tag], 8, f"P20/{tag}") for tag in WIDTHS}
    parent = cases["en1"]
    key = parent["key"]
    jobs["positive"] = (dict(packet(parent, "P20/positive", key["physical"]), positive_move=key["row"]),
                        dict(case=parent))
    parent = cases["en2"]
    w4 = w4_control(parent, seed("P20", "W4"), check)
    jobs["W4"] = (packet(w4, "P20/W4", scramble(parent["key"]["physical"], N, "P20/W4"),
                         geometry=parent["key"]), dict(case=w4))
    parent = cases["fi1"]
    shuffled = shuffle_control(parent, seed("P20", "shuffle"))
    jobs["shuffle"] = (packet(shuffled, "P20/shuffle", jobs["fi1"][0]["deck"],
                              geometry=parent["key"]), dict(case=shuffled))
    jobs["random-deck"] = fresh_case(cases["fi2"], N, "P20/random-deck")
    return jobs


def seal_inputs(stage, jobs):
    evaluator = WORK / "evaluator" / stage.lower()
    evaluator.mkdir(parents=True, exist_ok=True)
    solvers, answers = {}, {}
    for tag, (inp, answer) in jobs.items():
        folder = WORK / "solver" / stage.lower() / tag
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / "packet.json"
        write(path, inp)
        solvers[tag] = pin(path)
        if "path" in answer:
            answers[tag] = answer
        else:
            path = evaluator / f"{tag}.json"
            write(path, answer)
            answers[tag] = pin(path)
    plan = dict(status="SEALED_INPUTS", solvers=solvers, answers=answers, order=list(jobs))
    return checkpoint(f"{stage}_INPUTS", **plan)


def solve(stage, inputs):
    # This controller receives only the solver packet manifest. Native children
    # receive the same glyphs, deck and supplied site, with no answer locations.
    directory = WORK / "solver" / stage.lower()
    os.chdir(directory)
    jobs = {}
    for tag, item in inputs.items():
        folder = directory / tag
        path = folder / "final.json"
        if not path.exists():
            jobs[tag] = run(load(item), folder, END), path
    try:
        old.schedule(jobs, END)
    except TimeoutError:
        if awake() < END:
            raise
    return {tag: pin(directory / tag / "final.json") for tag in inputs
            if (directory / tag / "final.json").exists()}


def evaluate(packet, answer, output):
    case = answer["case"]
    truth = case.get("key", {})
    true_deck, true_move = truth.get("physical"), truth.get("row")
    state, named = output["selected"], output["named"]
    with old.Native(old.load_scorer(old.SCORE), packet["glyphs"], N, packet["space"]) as native:
        repairs = []
        for row in output["rounds"]:
            fixed, resc = row["repair"], row.get("rescout")
            assert literal(packet["glyphs"], fixed["deck"], fixed["move"], packet["space"])[0] == fixed["score"]
            assert native.score(packet["deck"], fixed["move"]) == fixed["initial_score"]
            repairs.append(dict(
                wrong_cards=wrong(fixed["deck"], true_deck) if true_deck is not None else None,
                move_distance=distance(fixed["move"], true_move) if true_move is not None else None,
                initial_S=fixed["initial_score"], S=fixed["score"], native_S=fixed["br_score"],
                cpu_s=round(fixed["cpu_s"], 6), cap_s=round(row["repair_cap_s"], 6), stop=fixed["stop"],
                rescout_S=resc.get("selected_score") if resc else None,
                rescout_refused=not resc["supplied_site_admitted"] if resc else None,
                rescout_distance=distance(resc["selected_move"], true_move)
                if resc and "selected_move" in resc and true_move is not None else None,
                rescout_cpu_s=resc["cpu_s"] if resc else None,
            ))
    grade = exact_grade(packet, state, named, case)
    return grade | dict(
        cpu_s=output["cpu_s"], scout_cpu_s=output["scout"]["cpu_s"] if output["scout"] else None,
        stop=output["stop"], rounds=repairs, final_S=output["final_score"],
        selected_seed_distance=distance(output["first_move"], true_move)
        if output["first_move"] is not None and true_move is not None else None,
        seed_distances=[distance(row["move"], true_move) for row in output["seeds"]]
        if true_move is not None else None,
        final_distance=distance(state["move"], true_move) if state is not None and true_move is not None else None,
        initial_wrong_cards=wrong(packet["deck"], true_deck) if true_deck is not None else None,
        final_wrong_cards=wrong(state["deck"], true_deck) if state is not None and true_deck is not None else None,
        source=state["source"] if state is not None else None,
        zero_edits=state is not None and "positive_move" in packet and state["deck"] == packet["deck"]
        and state["move"] == packet["positive_move"] and not repairs,
    )


def panel(stage, jobs):
    plan = read(OUT / f"{stage}_INPUTS.json")
    if plan is None:
        plan = seal_inputs(stage, jobs())
    public = {tag: plan["solvers"][tag] for tag in plan["order"]}
    # The separate solver process sees an input-only manifest. Grading runs
    # after that process exits and all completed outputs have been sealed.
    manifest = WORK / "solver" / stage.lower() / "inputs.json"
    write(manifest, dict(packets=public, order=plan["order"]))
    subprocess.run([sys.executable, "-B", __file__, "solve", stage], cwd=manifest.parent, check=True)
    seal = read(OUT / f"{stage}_SEAL.json")
    final = seal["outputs"]
    return {tag: evaluate(load(public[tag]), load(plan["answers"][tag]), load(final[tag]))
            for tag in plan["order"] if tag in final}


def pilot_jobs():
    inputs = pilot_pins()
    return {tag: (load(inputs[tag]["solver"]), inputs[tag]["evaluator"]) for tag in PILOT}


def stage2():
    verify_frozen()
    begin("STAGE2")
    rows = panel("STAGE2", pilot_jobs)
    assert all(row["initial_wrong_cards"] == 8 for row in rows.values())
    n = sum(row["read"] for row in rows.values())
    status = ("INCOMPLETE_TIME" if len(rows) != len(PILOT) else "PASS" if n >= 6 else "FAIL")
    before = read(HISTORY / "STAGE1.json")
    checkpoint("STAGE2", status=status, reads=n, rows=rows,
               total_cpu_s=round(sum(row["cpu_s"] for row in rows.values()), 6),
               baseline={"2065": {"reads": before["baseline_reads"], "cpu_s": 2056.059},
                         "2070": {"reads": before["reads"], "cpu_s": before["total_cpu_s"]}})


def stage3():
    assert read(OUT / "STAGE2.json")["status"] == "PASS"
    verify_frozen()
    begin("STAGE3")
    rows = panel("STAGE3", fresh_jobs)
    assert all(rows[tag]["initial_wrong_cards"] == 8 for tag in WIDTHS if tag in rows)
    n = sum(rows[tag]["read"] for tag in WIDTHS if tag in rows)
    positive = rows.get("positive", {})
    positive_ok = positive.get("read", False) and positive.get("zero_edits", False)
    nulls = {tag: tag in rows and not rows[tag]["legal_replay"] for tag in NULLS}
    complete = len(rows) == len(WIDTHS) + 1 + len(NULLS)
    status = "INCOMPLETE_TIME" if not complete else "PASS" if n >= 3 and positive_ok and all(nulls.values()) else "FAIL"
    checkpoint("STAGE3", status=status, reads=n, positive=positive_ok, keyless=nulls, rows=rows,
               total_cpu_s=round(sum(row["cpu_s"] for row in rows.values()), 6))


def extension():
    assert read(OUT / "STAGE3.json")["status"] == "PASS"
    verify_frozen()
    begin("E16")

    def jobs():
        case = draw("E16", {"en1": 11})["en1"]
        return {"e16": fresh_case(case, 16, "P20/e16")}

    rows = panel("E16", jobs)
    checkpoint("E16", status="REPORT_ONLY" if rows else "INCOMPLETE_TIME", rows=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("freeze", "stage2", "stage3", "extension", "solve"))
    parser.add_argument("panel", nargs="?", choices=("STAGE2", "STAGE3", "E16"))
    args = parser.parse_args()
    environment(WORK / "tmp")
    if args.command == "solve":
        configure_builds()
        inputs = read(WORK / "solver" / args.panel.lower() / "inputs.json")
        outputs = solve(args.panel, {tag: inputs["packets"][tag] for tag in inputs["order"]})
        checkpoint(f"{args.panel}_SEAL", status="SEALED_BEFORE_GRADING", outputs=outputs)
    else:
        globals()[args.command]()


if __name__ == "__main__":
    main()
