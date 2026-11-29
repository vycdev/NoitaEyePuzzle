"""Checkpoint and grade the step 2070 synthetic Separator panels."""

import argparse
from random import Random
import subprocess

from dr2012_model import CELLS, LENGTHS, MIN_CORRECT, N, SPACE, replay, shuffle_control, w4_control
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from md2062_model import Native, cpu, distance
from pl1988_model import Sheets
from pr2058_frames import generate
from sd2065_build import ARCHIVE, EXACT, HERE
import sd2065_run as previous
from sd2065_probe import seed as old_seed
from sr2070_build import BUILD, CO, MODELS, OUT, READER, REPAIR, SCOUT, SCORE, WORK, build_short_scout, rebuild
from sr2070_loop import (DECK_SWAPS, REPAIR_CAP, RESCOUT_CAP, RUN_CAP, SCOUT_CAP,
                         SECOND_RESCOUT_CAP, exposed_edge_conflict, run, schedule)
from sr2070_scout import prelude, temporary_decks, toy_checks
from sd2065_descent import load_scorer

START = read(OUT / "START.json")
END = START["uptime_s"] + START["hard_awake_s"] - 180
TAGS = ("en1", "en2", "fi1", "fi2")
WIDTHS = (10, 13, 14, 12)
NULLS = ("W4", "shuffle", "random-deck")
PILOT = tuple(f"{age}-{tag}-e8" for age in ("archived", "fresh") for tag in TAGS)
EN2 = tuple(f"P9-en2-seed-{i}" for i in range(1, 4))
NAMESPACE = "step2070/sr2070-v1"


def check():
    if awake() >= END:
        raise TimeoutError("Measured awake deadline reached with three minutes reserved")


def checkpoint(label, **fields):
    row = dict(utc=utc(), awake_s=round(awake() - START["uptime_s"], 3), **fields)
    write(OUT / f"{label}.json", row)
    print(label, row["awake_s"], fields.get("status", ""), flush=True)
    return row


def begin(label):
    check()
    checkpoint(f"{label}_START", status="RUNNING", research_deadline_awake=END,
               free_bytes=free_disk())


def load_spec(item):
    return read(ROOT / verify(item)["path"])


def seed(*parts):
    return old_seed(NAMESPACE, *parts)


def packet(case, label, deck):
    key = case["key"]
    return dict(glyphs=case["glyphs"], deck=deck, advance=key["advance"], space=key["sites"][SPACE],
                scout_seed=seed(label, "scout"), naming_seed=seed(label, "naming"))


def original_jobs(phase):
    specs = read(HERE / f"{phase}_INPUTS.json")["jobs"]
    labels = PILOT if phase == "STAGE1" else ("en2",)
    return {tag: (load_spec(specs[tag]["solver"]), specs[tag]["evaluator"]) for tag in labels}


def prepare_stage0():
    begin("STAGE0")
    info = rebuild(END)
    previous.WORK, previous.END, previous.CO = WORK, END, CO
    previous.DLL, previous.MODELS = SCORE, MODELS
    cases, sheets = previous.recorded_sheets()
    known = previous.known_round_trip(cases["en1"])
    write(OUT / "BUILDS.json", dict(builds=info, sheets=sheets, known=known))
    folder = WORK / "stage0"
    folder.mkdir(exist_ok=True)
    for tag, case in cases.items():
        write(folder / f"{tag}-input.json", previous.packet(case, f"stage0/{tag}"))
    import sd2065_probe as probe
    probe.SCOUT, probe.MODELS = SCOUT, MODELS
    outputs = probe.scout_panel({t: read(folder / f"{t}-input.json") for t in TAGS}, folder, END)
    for tag, result in outputs.items():
        write(folder / f"{tag}-scout.json", result)
    stage0()


def stage0():
    check()
    info = build_short_scout(END)
    dll = load_scorer(SCORE)
    toys = toy_checks(dll)
    old_stage0 = read(HERE / "STAGE0.json")["rows"]
    cases, _ = previous.recorded_sheets()
    rows = {}
    for tag, case in cases.items():
        folder = WORK / "stage0"
        inp = read(folder / f"{tag}-input.json")
        assert not prelude(inp["glyphs"], inp["deck"], inp["space"]).conflict
        scout = read(folder / f"{tag}-scout.json")
        candidate = scout["candidates"][0]
        assert exposed_edge_conflict(inp, scout["candidates"]) is None
        dist = distance(candidate["move"], case["key"]["row"])
        rows[tag] = dict(distance=dist, previous_distance=old_stage0[tag]["move_distance"],
                         cpu_s=scout["cpu_s"], prefix=candidate["prefix"],
                         output=pin(folder / f"{tag}-scout.json"), branch="unchanged scout")
    exact = sum(row["distance"] == 0 for row in rows.values())
    designs = {}
    for tag, (params, _) in original_jobs("STAGE1").items():
        if not prelude(params["glyphs"], params["deck"], params["space"]).conflict:
            continue
        start = cpu()
        with Native(dll, params["glyphs"], N, params["space"]) as native:
            admitted, detail = temporary_decks(native, params)
        # A hole can hide the first visit to space, so count only opening
        # observations before the first hole in each independently reset body.
        deck, glyphs = params["deck"], params["glyphs"]
        holes = {deck[i] for i in detail["initial"]["conflict"]}
        known_slots = {card: i for i, card in enumerate(deck)}
        retained = 0
        for body in glyphs:
            for i, card in enumerate(body):
                if card in holes:
                    break
                retained += 1
                if (known_slots[card] - i) % N == params["space"]:
                    break
        designs[tag] = dict(cpu_s=round(cpu() - start, 6), admissible=len(admitted),
                            admitted_cells=[row[3].cells for row in admitted], hole_retained=retained,
                            singles=detail["singles"], pairs=detail["pairs"])
    archived_code = [verify(item) for item in read(HERE / "FREEZE.json")["code"]]
    return checkpoint("STAGE0", status="PASS" if exact >= 3 else "FAIL", builds=info,
                      build_replay=pin(OUT / "BUILDS.json"), archived_code=archived_code,
                      toy_checks=toys, design=designs,
                      exact_moves=exact, rows=rows, total_cpu_s=round(sum(r["cpu_s"] for r in rows.values()), 6))


def errors(deck, truth):
    return sum(a != b for a, b in zip(deck, truth, strict=True))


def summarize(inp, answer, output, baseline=None, report_only=False):
    case = answer["case"]
    truth = case.get("key")
    has_move = truth is not None and "row" in truth
    chosen, named = output["selected"], output["named"]
    scout = output["scout"]
    distances = [distance(s["move"], truth["row"]) if has_move else None for s in output["seeds"]]
    trial = []
    for row in output["rounds"]:
        fixed = row["repair"]
        detail = dict(seed=row["seed"] + 1, distance=distances[row["seed"]],
                      wrong_after_repair=errors(fixed["deck"], truth["physical"]) if truth else None,
                      temporary_swaps=output["seeds"][row["seed"]]["deck_edits"],
                      repair_initial_S=fixed["initial_score"], repair_S=fixed["score"],
                      repair_stop=fixed["stop"], repair_cpu_s=round(fixed["cpu_s"], 6),
                      rescout_refusal=bool(row["rescout_prelude"]["conflict"]) if "rescout_prelude" in row else None,
                      rescout_cpu_s=row.get("rescout", {}).get("cpu_s"),
                      best_S=row.get("best", {}).get("score"))
        if "best" in row and has_move:
            best = row["best"]
            detail.update(best_distance=distance(best["move"], truth["row"]),
                          best_wrong_cards=errors(best["deck"], truth["physical"]))
        trial.append(detail)
    diff, correct = None, None
    if named is not None:
        assert replay(named["key"], named["plain"], inp["glyphs"]) == LENGTHS
        if "plain" in case:
            assert replay(truth, case["plain"], inp["glyphs"]) == LENGTHS
            diff = [[b, i, a, t] for b, (got, want) in enumerate(zip(named["plain"], case["plain"], strict=True))
                    for i, (a, t) in enumerate(zip(got, want, strict=True)) if a != t]
            correct = CELLS - len(diff)
    row = dict(cpu_s=output["cpu_s"], initial_refusal=bool(scout["initial"]["kind"]) if scout else None,
               refusal=scout["refusal"] if scout else None, seed_distances=distances,
               initial_wrong_cards=errors(inp["deck"], truth["physical"]) if truth else None,
               seed_widths=[sum(i != p for i, p in enumerate(s["move"])) for s in output["seeds"]],
               seed_exact_S=[s["score"] for s in output["seeds"]],
               final_S=output["final_score"], rounds=trial,
               final_distance=distance(chosen["move"], truth["row"]) if chosen and has_move else None,
               final_wrong_cards=errors(chosen["deck"], truth["physical"]) if chosen and truth else None,
               final_source=chosen["source"] if chosen else None,
               accepted_deck_swaps=sum(p["kind"] == "deck" for p in chosen["path"]) if chosen else None,
               positive_zero_edits=chosen["source"] == "supplied" and not chosen["path"] if chosen else False,
               legal_key=output["final_score"] == 0, named=named is not None, correct_chars=correct,
               certified_differences=diff, read=None if report_only else correct is not None and correct >= MIN_CORRECT)
    if baseline is not None:
        row.update(baseline_refusal=not baseline["supplied_site_admitted"],
                   baseline_distances=[v["distance"] for v in baseline["scout"][:3]] or
                   [baseline["fallback"]["distance"]], baseline_read=baseline["read"])
    return row


def panel(label, jobs, old=None, report_only=False):
    folder = WORK / label.lower()
    inputs, solvers = {}, {}
    for tag, (inp, answer) in jobs.items():
        stem = folder / tag
        stem.mkdir(parents=True, exist_ok=True)
        in_file, out_file = stem / "packet.json", stem / "final.json"
        write(in_file, inp)
        if "path" in answer:
            answer_pin = answer
        else:
            ans_file = folder / "evaluator" / f"{tag}.json"
            ans_file.parent.mkdir(exist_ok=True)
            write(ans_file, answer)
            answer_pin = pin(ans_file)
        inputs[tag] = dict(solver=pin(in_file), evaluator=answer_pin)
        solvers[tag] = (run(inp, stem, END), out_file)
    del jobs
    checkpoint(f"{label}_INPUTS", status="SEALED_INPUTS", jobs=inputs)
    schedule(solvers, END)
    finished = {tag: pin(folder / tag / "final.json") for tag in inputs}
    checkpoint(f"{label}_SEAL", status="SEALED_BEFORE_GRADING", jobs=finished)
    return {tag: summarize(load_spec(rec["solver"]), load_spec(rec["evaluator"]),
                           load_spec(finished[tag]), old.get(tag) if old else None, report_only)
            for tag, rec in inputs.items()}


def stage1():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    begin("STAGE1")
    jobs = original_jobs("STAGE1")
    for inp, _ in jobs.values():
        # Replay historical scout trajectories with the same seed. Also keep
        # the pinned historical naming seeds for an answer-independent check.
        assert "scout_seed" in inp and "naming_seed" in inp
    base = read(HERE / "STAGE1.json")["rows"]
    checkpoint("STAGE1_PLAN", status="FIXED_BEFORE_PILOT", inputs=list(jobs),
               baseline=pin(HERE / "STAGE1.json"), minimum_reads=6, maximum_refusals=1,
               scout_cap=SCOUT_CAP, repair_cap=REPAIR_CAP, repair_arm="K/top24",
               rescout_caps=[RESCOUT_CAP, SECOND_RESCOUT_CAP, SECOND_RESCOUT_CAP],
               total_cap=RUN_CAP, deck_swap_cap=DECK_SWAPS,
               read_rule=dict(minimum_correct=MIN_CORRECT, exact_bodies=9, all_residuals_equivalent=True))
    rows = panel("STAGE1", jobs, base)
    assert all(row["initial_wrong_cards"] == 8 for row in rows.values())
    n_read = sum(row["read"] for row in rows.values())
    n_refuse = sum(row["refusal"] for row in rows.values())
    n_rescout = sum(any(r["rescout_refusal"] is False for r in row["rounds"]) for row in rows.values())
    checkpoint("STAGE1", status="PASS" if n_read >= 6 and n_refuse <= 1 else "FAIL",
               reads=n_read, refusals=n_refuse, original_refusals=sum(r["initial_refusal"] for r in rows.values()),
               rescout_admitted=n_rescout, rows=rows, baseline_reads=5, baseline_refusals=3,
               total_cpu_s=round(sum(r["cpu_s"] for r in rows.values()), 6))


def report_en2():
    begin("EN2")
    inp, answer = original_jobs("STAGE2")["en2"]
    final = load_spec(read(HERE / "STAGE2_SEAL.json")["jobs"]["en2"])
    moves = [candidate["move"] for candidate in final["scout"]["candidates"][:3]]
    jobs = {tag: (dict(inp, retained_move=move), answer) for tag, move in zip(EN2, moves, strict=True)}
    rows = panel("EN2", jobs, report_only=True)
    return checkpoint("EN2", status="REPORT_ONLY", rows=rows,
                      total_cpu_s=round(sum(r["cpu_s"] for r in rows.values()), 6))


def source_inputs():
    local = ARCHIVE / "generated/archive-inputs"
    history = read(ARCHIVE / "STAGE0.json")["builds"]
    relevant = [verify(item) for item in history["copied_inputs"] if any(
        term in item["path"] for term in ("/books/", "fragments.json", "framing.json"))]
    pool = [previous.prior_fragments()]
    manifest = {line["path"]: line for line in read(HERE / "RETAINED.json")["files"]}
    for phase in ("stage1", "stage2"):
        path = HERE / "generated" / phase / "fragments.json"
        verify(manifest[str(path.relative_to(ROOT))])
        pool.append(path)
    return local, history, pool, [*relevant, *map(pin, pool)]


def freeze():
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    begin("FREEZE")
    _, _, _, inputs = source_inputs()
    code = [ROOT / "scripts" / name for name in (
        "sr2070_build.py", "sr2070_scout.py", "sr2070_loop.py", "sr2070_run.py",
        "dr2012_v1.cpp", "dr2012_model.py", "md2062_model.py", "ft1578_runtime.py",
        "em2064_score.cpp", "em2064_scorer.hpp", "em2064_bank.hpp",
        "sd2065_build.py", "sd2065_probe.py", "sd2065_run.py", "sd2065_scout.hpp",
        "sd2065_descent.py", "pl1988_model.py", "pr2058_frames.py",
    )]
    builds = [SCOUT, CO, SCORE, READER, REPAIR, BUILD / "sr2070-scout", *MODELS]
    return checkpoint("FREEZE", status="READY_FOR_COMMIT_BEFORE_DRAW", code=list(map(pin, code)),
                      inputs=inputs, builds=list(map(pin, builds)), namespace=NAMESPACE,
                      family="83-card Separator, nine resets, unit advance, supplied space site",
                      widths=dict(zip(TAGS, WIDTHS, strict=True)), controls=list(NULLS),
                      inputs_withheld=["letter names", "plaintext", "move", "width", "wrong slots"],
                      errors=8, known_letters=0, planted_reads_required=3, minimum_correct=MIN_CORRECT,
                      budget=dict(total=RUN_CAP, initial_scout=SCOUT_CAP, repair=REPAIR_CAP,
                                  first_rescout=RESCOUT_CAP, later_rescout=SECOND_RESCOUT_CAP,
                                  extra_joint_deck_swaps=DECK_SWAPS),
                      positive="same-format known deck and move, zero edits, qualifying read",
                      rule="Seal every solver output before grading. All three nulls must remain keyless.",
                      selection="Strict prefix seed ranking; repaired deck and final move chosen by exact S.")


def verify_remote_freeze():
    path = OUT / "FREEZE.json"
    relative = path.relative_to(ROOT)
    remote = subprocess.check_output(["git", "show", f"origin/main:{relative}"], timeout=20)
    assert path.read_bytes() == remote
    protocol = read(path)
    for item in (*protocol["code"], *protocol["inputs"], *protocol["builds"]):
        verify(item)
    return protocol


def new_sheets(phase, sizes, tags=TAGS):
    local, history, pool, _ = source_inputs()
    framing = read(local / "results/peelrepair_2058_20261129/generated/framing.json")
    taken = set(framing["known_fragments"])
    if phase == "STAGE3":
        pool.append(WORK / "stage2/fresh-fragments.json")
    for path in (*[local / p for p in history["prior_pools"]], *pool):
        taken.update(read(path))
    factory = Sheets(framing["frame"], taken)
    cases = {tag: generate(factory, history["books"][tag], local, f"{NAMESPACE}/{phase}/{tag}", size,
                           check) for tag, size in zip(tags, sizes, strict=True)}
    folder = WORK / phase.lower()
    folder.mkdir(exist_ok=True)
    write(folder / "fresh-sheets.json", cases)
    write(folder / "fresh-fragments.json", sorted(factory.known_fragments))
    return cases


def scramble(deck, count, label):
    rng = Random(seed(label, "scramble"))
    wrong = rng.sample(range(N), count)
    source = wrong[:]
    while any(a == b for a, b in zip(wrong, source, strict=True)):
        rng.shuffle(source)
    changed = deck[:]
    for a, b in zip(wrong, source, strict=True):
        changed[a] = deck[b]
    assert errors(changed, deck) == count
    return changed


def fresh_job(case, count, label):
    return packet(case, label, scramble(case["key"]["physical"], count, label)), dict(case=case)


def stage2():
    settings = verify_remote_freeze()
    begin("STAGE2")
    cases = new_sheets("STAGE2", tuple(settings["widths"][tag] for tag in TAGS))
    jobs = {tag: fresh_job(case, 8, f"P14/{tag}") for tag, case in cases.items()}
    parent = cases["en1"]
    key = parent["key"]
    jobs["positive"] = (dict(packet(parent, "P14/positive", key["physical"]), positive=key["row"]), dict(case=parent))
    parent = cases["en2"]
    w4 = w4_control(parent, seed("P14", "W4"), check)
    jobs["W4"] = (packet(dict(w4, key=parent["key"]), "P14/W4",
                         scramble(parent["key"]["physical"], N, "P14/W4")), dict(case=w4))
    parent = cases["fi1"]
    shuffled = shuffle_control(parent, seed("P14", "shuffle"))
    jobs["shuffle"] = (packet(dict(shuffled, key=parent["key"]), "P14/shuffle",
                              jobs["fi1"][0]["deck"]), dict(case=shuffled))
    jobs["random-deck"] = fresh_job(cases["fi2"], N, "P14/random-deck")
    rows = panel("STAGE2", jobs)
    reads = sum(rows[tag]["read"] for tag in TAGS)
    positive = rows["positive"]["read"] and rows["positive"]["positive_zero_edits"]
    nulls = all(not rows[tag]["legal_key"] for tag in NULLS)
    return checkpoint("STAGE2", status="PASS" if reads >= 3 and positive and nulls else "FAIL",
                      reads=reads, rows=rows, positive=positive, all_nulls_keyless=nulls,
                      total_cpu_s=round(sum(r["cpu_s"] for r in rows.values()), 6))


def stage3():
    assert read(OUT / "STAGE2.json")["status"] == "PASS"
    verify_remote_freeze()
    begin("STAGE3")
    cases = new_sheets("STAGE3", (11, 13), tags=("en1", "fi1"))
    rows = panel("STAGE3", {f"e{e}": fresh_job(cases[tag], e, f"P14/extension/{tag}")
                            for tag, e in (("en1", 16), ("fi1", 24))})
    return checkpoint("STAGE3", status="REPORT_ONLY", rows=rows,
                      total_cpu_s=round(sum(r["cpu_s"] for r in rows.values()), 6))


def closeout():
    files = [pin(p) for p in sorted(WORK.rglob("*")) if p.is_file() and "tmp" not in p.relative_to(WORK).parts]
    write(OUT / "RETAINED.json", dict(bytes=sum(f["bytes"] for f in files), files=files))
    return checkpoint("CLOSEOUT", status="RETAINED", count=len(files), bytes=sum(f["bytes"] for f in files),
                      hard_awake_s=START["hard_awake_s"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    stages = dict(prepare=prepare_stage0, stage0=stage0, stage1=stage1, en2=report_en2,
                  freeze=freeze, stage2=stage2, stage3=stage3, closeout=closeout)
    parser.add_argument("stage", choices=stages)
    args = parser.parse_args()
    environment(WORK / "tmp")
    stages[args.stage]()


if __name__ == "__main__":
    main()
