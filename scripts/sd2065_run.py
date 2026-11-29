"""Run the step 2065 synthetic Separator scout and descent experiment."""
import argparse
from random import Random
import subprocess

from dr2012_model import (CELLS, LENGTHS, MIN_CORRECT, N, SPACE, replay,
                         shuffle_control, split, trace, w4_control)
from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write
from md2062_model import Native, cpu, descend, distance, support
from pl1988_model import Sheets
from pr2058_frames import generate
from sd2065_build import ARCHIVE, CO, DLL, EXACT, HERE, MODELS, READER, SCOUT, rebuild
from sd2065_descent import alternate, audit_alternation, child_cpu, load_scorer, name_result
from sd2065_probe import SCOUT_CAP, SEED_NAMESPACE, scout_panel, seed, wire

WORK = HERE / "generated"
TAGS = ("en1", "en2", "fi1", "fi2")
PILOT_SIZES = (11, 14, 10, 13)
GATE_SIZES = (13, 10, 14, 11)
RUN_CAP = 900
NAMING_RESERVE = 12
START = read(HERE / "START.json")
HARD_END = START["uptime_s"] + START["hard_awake_s"]
END = HARD_END - 90


def check():
    if awake() >= END:
        raise TimeoutError("Measured awake limit reached with closeout time reserved")


def checkpoint(label, **fields):
    row = dict(utc=utc(), awake_s=round(awake() - START["uptime_s"], 3), **fields)
    write(HERE / f"{label}.json", row)
    print(label, row["awake_s"], fields.get("status", ""), flush=True)
    return row


def begin(stage):
    check()
    checkpoint(f"{stage}_START", status="RUNNING", research_deadline_awake=END, hard_deadline_awake=HARD_END)


def packet(case, label, deck=None):
    key = case["key"]
    return dict(glyphs=case["glyphs"], deck=key["physical"] if deck is None else deck,
                advance=key["advance"], space=key["sites"][SPACE],
                scout_seed=seed(label, "scout"), naming_seed=seed(label, "naming"))


def recorded_sheets():
    path = EXACT / "generated/stage1/sheets.json"
    spec = next(spec for spec in read(EXACT / "RETAINED.json")["files"]
                if spec["path"] == str(path.relative_to(ROOT)))
    verify(spec)
    cases = read(path)
    return {tag: cases[tag] for tag in TAGS}, spec


def known_round_trip(case):
    key, plain, glyphs = (case[k] for k in ("key", "plain", "glyphs"))
    assert trace(key, glyphs) == plain and replay(key, plain, glyphs) == LENGTHS
    packet_path, output = (WORK / f"known.{suffix}" for suffix in ("in", "out"))
    packet_path.write_text(wire([
        [-1, key["advance"], seed("known"), 20, END],
        key["physical"], *([len(row), *row] for row in glyphs), key["sites"], key["row"],
    ]))
    child_before = child_cpu()
    with packet_path.open() as stdin, output.open("w") as stdout:
        subprocess.run([str(CO), *map(str, MODELS)], stdin=stdin, stdout=stdout, check=True, timeout=20)
    used = child_cpu() - child_before
    header, decoded = output.read_text().splitlines()
    assert header.startswith(f"decode {CELLS} ") and split(list(map(int, decoded.split())), glyphs) == plain
    dll = load_scorer(DLL)
    with Native(dll, glyphs, N, key["sites"][SPACE]) as native:
        assert key["advance"] == 1 and native.score(key["physical"], key["row"]) == 0
    return dict(bodies=9, correct=CELLS, exact_score=0, cpu_s=round(used, 6),
                input=pin(packet_path), output=pin(output))


def archived_read():
    label = "en2-d4-0"
    archived = read(EXACT / "PILOT_INPUTS.json")["jobs"][label]
    inp = read(ROOT / verify(archived["input"])["path"])
    answer = read(ROOT / verify(archived["answer"])["path"])["answer"]
    archive_result = read(EXACT / "STAGE1.json")["rows"][label]
    assert archive_result["read"] and distance(inp["move"], answer["key"]["row"]) == 4
    since = cpu()
    with Native(load_scorer(DLL), inp["glyphs"], N, inp["space"]) as native:
        result = descend(native, inp["deck"], inp["move"], inp["joint"], since + inp["cpu_budget_s"], END)
    used = cpu() - since
    old_spec = read(EXACT / "PILOT_SEAL.json")["jobs"][label]
    old = read(ROOT / verify(old_spec)["path"])
    assert result["path"] == old["path"] and result["move"] == old["move"]
    result.update(name_result(WORK / "archived-d4", inp, result, inp["cpu_budget_s"] - used, END))
    result["cpu_s"] += used
    selected = result["selected"]
    assert selected["plain"] == old["selected"]["plain"] == answer["plain"]
    assert replay(selected["key"], selected["plain"], inp["glyphs"]) == LENGTHS
    write(WORK / "archived-d4-final.json", result)
    return dict(label=label, correct=CELLS, bodies=9, initial_distance=4, final_score=result["final_score"],
                cpu_s=round(result["cpu_s"], 6), identical_path=True, input=archived["input"],
                output=pin(WORK / "archived-d4-final.json"))


def stage0():
    begin("STAGE0")
    builds = rebuild(END)
    cases, sheets = recorded_sheets()
    known = known_round_trip(cases["en1"])
    archived = archived_read()
    scout_dir = WORK / "stage0"
    scout_dir.mkdir(exist_ok=True)
    jobs = {tag: packet(case, f"stage0/{tag}") for tag, case in cases.items()}
    checkpoint("STAGE0_REPLAY", status="PASS", builds=builds, known=known, archived=archived,
               development_sheets=sheets, scout_cpu_cap_s=SCOUT_CAP)
    output = scout_panel(jobs, scout_dir, END)
    rows = {}
    for tag, scout in output.items():
        path = scout_dir / f"{tag}-scout.json"
        write(path, scout)
        best = scout["candidates"][0] if scout["candidates"] else scout["fallback"]
        truth = cases[tag]["key"]["row"]
        rows[tag] = dict(cpu_s=scout["cpu_s"], support=best["width"], prefix=best.get("prefix"),
                         covered=best.get("covered"), move_distance=distance(best["move"], truth),
                         exact_move=best["move"] == truth, output=pin(path))
    successes = sum(row["exact_move"] for row in rows.values())
    return checkpoint("STAGE0", status="PASS" if successes >= 3 else "TRUE_DECK_SCOUT_WALL",
                      exact_moves=successes, total_cpu_s=round(sum(r["cpu_s"] for r in rows.values()), 6),
                      rows=rows)


def new_sheets(phase, sizes, prior, tags=TAGS):
    pins = read(ARCHIVE / "STAGE0.json")["builds"]
    local = ARCHIVE / "generated/archive-inputs"
    framing_path = local / "results/peelrepair_2058_20261129/generated/framing.json"
    pools = tuple(local / path for path in pins["prior_pools"])
    source_specs = (framing_path, *pools, *(local / pins["books"][t]["raw"]["path"] for t in tags))
    for path in source_specs:
        verify(next(spec for spec in pins["copied_inputs"] if ROOT / spec["path"] == path))
    framing = read(framing_path)
    taken = set(framing["known_fragments"])
    for pool in (*pools, *prior):
        taken.update(read(pool))
    factory = Sheets(framing["frame"], taken)
    cases = {tag: generate(factory, pins["books"][tag], local, f"step2065/{phase}/{tag}",
                           size, check)
             for tag, size in zip(tags, sizes, strict=True)}
    folder = WORK / phase
    folder.mkdir(exist_ok=True)
    write(folder / "fresh-sheets.json", cases)
    write(folder / "fragments.json", sorted(factory.known_fragments))
    return cases


def scramble(deck, errors, label):
    """Apply the step 2059 scramble law with a step 2065 seed."""
    rng = Random(seed(label, "scramble"))
    wrong = rng.sample(range(N), errors)
    source = wrong[:]
    while any(a == b for a, b in zip(wrong, source, strict=True)):
        rng.shuffle(source)
    changed = deck[:]
    for a, b in zip(wrong, source, strict=True):
        changed[a] = deck[b]
    assert sum(a != b for a, b in zip(deck, changed, strict=True)) == errors
    return changed, list(zip(wrong, source, strict=True))


def job(case, label, errors):
    deck, slots = scramble(case["key"]["physical"], errors, label)
    return packet(case, label, deck), dict(case=case, errors=errors, changed_slots=slots)


def solve(stem, params, scout, dll):
    since = cpu()
    assert params["advance"] == 1
    if scout is None:  # Supplied deck and move control.
        seeds = [dict(width=len(support(params["control_move"])), move=params["control_move"],
                      source="supplied-positive-control")]
    else:
        seeds = scout["candidates"][:3]
        if not seeds and scout["fallback"] is not None:
            seeds = [scout["fallback"] | {"source": "identity-fallback"}]
    spent = scout["cpu_s"] if scout else 0
    limit = since + RUN_CAP - spent
    runs = []
    with Native(dll, params["glyphs"], N, params["space"]) as native:
        for index, init in enumerate(seeds):
            check()
            now = cpu()
            end = now + max(0, (limit - NAMING_RESERVE - now) / (len(seeds) - index))
            result = alternate(native, params["deck"], init["move"], end, END)
            runs.append(dict(**result, source=init["source"], seed_width=init["width"], rank=index + 1,
                             cpu_s=round(cpu() - now, 6)))
    valid = [r for r in runs if r["final_score"] >= 0]
    best = min(valid, key=lambda r: (r["final_score"], r["rank"]), default=None)
    if best:
        finish = name_result(stem, params, best, max(0, limit - cpu()), END)
    else:
        finish = dict(legal_key=None, selected=None, naming=None, coverage=None)
    naming_cpu = finish["naming"]["cpu_s"] if finish["naming"] else 0
    total = spent + (cpu() - since) + naming_cpu
    assert total < RUN_CAP + 0.1
    return dict(best=best, runs=runs, scout=scout, **(finish | {"cpu_s": round(total, 6)}))


def grade(params, evaluator, solution):
    case = evaluator["case"]
    truth = case["key"]
    scout, best = solution["scout"], solution["best"]
    summary = dict(errors=evaluator.get("errors"), cpu_s=solution["cpu_s"],
                   scout_cpu_s=scout["cpu_s"] if scout else 0,
                   supplied_site_admitted=scout["supplied_site_admitted"] if scout else None,
                   legal_key=solution["legal_key"] is not None, coverage=solution["coverage"],
                   correct_chars=None, read=False)
    if scout is not None:
        summary["scout"] = [{k: c[k] for k in ("width", "prefix", "covered")}
                            | {"distance": distance(c["move"], truth["row"]) if "row" in truth else None}
                            for c in scout["candidates"]]
        if scout["fallback"] is not None:
            fallback = scout["fallback"]
            summary["fallback"] = {k: v for k, v in fallback.items() if k != "move"}
            if "row" in truth:
                summary["fallback"]["distance"] = distance(fallback["move"], truth["row"])
    if best:
        summary["winner"] = describe(best, truth)
    summary["tried"] = [describe(r, truth) for r in solution["runs"]]
    selected = solution["selected"]
    if selected is not None:
        glyphs = params["glyphs"]
        assert replay(selected["key"], selected["plain"], glyphs) == LENGTHS
        summary["replayed_bodies"] = 9
        if "plain" in case:
            assert replay(truth, case["plain"], glyphs) == LENGTHS
            differences = [[b, i, a, t] for b, (decoded, planted) in
                           enumerate(zip(selected["plain"], case["plain"], strict=True))
                           for i, (a, t) in enumerate(zip(decoded, planted, strict=True)) if a != t]
            correct = CELLS - len(differences)
            summary.update(correct_chars=correct, read=correct >= MIN_CORRECT,
                           certified_differences=differences)
    return summary


def describe(result, truth):
    fields = ("initial_score", "final_score", "rank", "seed_width", "source", "stop", "evaluations", "cpu_s")
    row = {k: result[k] for k in fields}
    row.update(final_support=len(support(result["move"])), accepted_edits=len(result["path"]),
               accepted_deck_swaps=sum(edit["edit"] == "deck" for edit in result["path"]),
               terminal=result["terminal"])
    if "row" in truth:
        row.update(distance=distance(result["move"], truth["row"]),
                   wrong_cards=sum(a != b for a, b in zip(result["deck"], truth["physical"], strict=True)))
    return row


def panel(phase, jobs):
    folder = WORK / phase.lower()
    solver_dir, evaluator_dir = folder / "solver", folder / "evaluator"
    for path in (solver_dir, evaluator_dir):
        path.mkdir(parents=True, exist_ok=True)
    input_seal, solver_only = {}, {}
    for label, (params, answer) in jobs.items():
        solver_file, evaluator_file = solver_dir / f"{label}.json", evaluator_dir / f"{label}.json"
        write(solver_file, params)
        write(evaluator_file, answer)
        input_seal[label] = dict(solver=pin(solver_file), evaluator=pin(evaluator_file))
        solver_only[label] = read(ROOT / verify(input_seal[label]["solver"])["path"])
    checkpoint(f"{phase}_INPUTS", status="PINNED_BEFORE_RUN", jobs=input_seal)
    del jobs
    scouts = scout_panel({label: p for label, p in solver_only.items() if "control_move" not in p},
                         solver_dir, END)
    dll = load_scorer(DLL)
    seals = {}
    for label, params in solver_only.items():
        check()
        final = solve(solver_dir / f"{label}-naming", params, scouts.get(label), dll)
        path = solver_dir / f"{label}-final.json"
        write(path, final)
        seals[label] = pin(path)
        print(phase, label, "S", final["best"]["final_score"] if final["best"] else None,
              "CPU", final["cpu_s"], flush=True)
    checkpoint(f"{phase}_SEAL", status="SEALED_BEFORE_GRADING", jobs=seals)
    return {label: grade(params, read(ROOT / verify(input_seal[label]["evaluator"])["path"]),
                         read(ROOT / verify(seals[label])["path"]))
            for label, params in solver_only.items()}


def stage1():
    assert read(HERE / "STAGE0.json")["status"] == "PASS"
    begin("STAGE1")
    audit = audit_alternation(load_scorer(DLL), END)
    checkpoint("DESCENT_CHECK", status="PASS", **audit)
    minutes_at_start = (END - awake()) / 60
    report_only_e4 = minutes_at_start >= 50
    checkpoint("STAGE1_PLAN", status="FIXED_BEFORE_PILOT",
               atlas="four step 2064 dev sheets plus four fresh sheets, sizes 11,14,10,13",
               cap_cpu_s=RUN_CAP, scout_cpu_s=SCOUT_CAP, rank="strict prefix, then coverage, then width",
               descent="three ranked widths; alternate full move then deck sweeps; minimum final S wins",
               fallback="identity, then steepest legal first move edit; no fallback counted as a basin seed",
               e4=report_only_e4, gate_minimum=5)
    archive, _ = recorded_sheets()
    fresh = new_sheets("stage1", PILOT_SIZES, [prior_fragments()])
    cases = {f"{prefix}-{tag}": case for prefix, cohort in (("archived", archive), ("fresh", fresh))
             for tag, case in cohort.items()}
    jobs = {f"{tag}-e8": job(case, f"pilot/{tag}/e8", 8) for tag, case in cases.items()}
    if report_only_e4:
        for tag in ("archived-en1", "archived-fi1"):
            jobs[f"{tag}-e4"] = job(cases[tag], f"pilot/{tag}/e4", 4)
    rows = panel("STAGE1", jobs)
    by_errors = {}
    for errors in sorted({row["errors"] for row in rows.values()}):
        group = [row for row in rows.values() if row["errors"] == errors]
        distances = [row["scout"][0]["distance"] if row["scout"] else None for row in group]
        by_errors[str(errors)] = dict(runs=len(group), reads=sum(row["read"] for row in group),
                                     legal=sum(row["legal_key"] for row in group),
                                     native_seeds=len([d for d in distances if d is not None]),
                                     distances=distances, scout_cpu_s=round(sum(r["scout_cpu_s"] for r in group), 6),
                                     top_three_in_basin=sum(any(s["distance"] <= 8 for s in r["scout"][:3])
                                                            for r in group),
                                     cpu_s=round(sum(row["cpu_s"] for row in group), 6))
    pilot = by_errors["8"]
    status = ("PASS" if pilot["reads"] >= 5 else
              "SEED_WALL" if pilot["top_three_in_basin"] < 4 else "DESCENT_WALL")
    return checkpoint("STAGE1", status=status, by_errors=by_errors, rows=rows)


def prior_fragments():
    path = "results/exactmove_2064_20261129/generated/stage1/fragments.json"
    spec = next(spec for spec in read(EXACT / "RETAINED.json")["files"] if spec["path"] == path)
    return ROOT / verify(spec)["path"]


def freeze():
    assert read(HERE / "STAGE1.json")["status"] == "PASS"
    begin("STAGE2_FREEZE")
    inherited = read(ARCHIVE / "STAGE0.json")["builds"]["copied_inputs"]
    corpus_inputs = [verify(spec) for spec in inherited
                     if any(part in spec["path"] for part in ("/books/", "fragments.json", "framing.json"))]
    sources = [ROOT / "scripts" / f"sd2065_{name}" for name in
               ("build.py", "descent.py", "probe.py", "run.py", "scout.hpp")]
    sources += [ROOT / "scripts" / name for name in
                ("dr2012_v1.cpp", "dr2012_model.py", "md2062_model.py", "em2064_score.cpp",
                 "em2064_bank.hpp", "em2064_scorer.hpp", "pl1988_model.py", "pr2058_frames.py",
                 "ft1578_runtime.py")]
    return checkpoint("FREEZE", status="READY_FOR_COMMIT_BEFORE_DRAW",
                      code=list(map(pin, sources)), builds=list(map(pin, [SCOUT, DLL, READER, *MODELS])),
                      inputs=[*corpus_inputs, pin(prior_fragments()), pin(WORK / "stage1/fragments.json")],
                      family="Separator, 83 cards, unit advance, nine reset bodies, 27 independent readers",
                      known_letters=0, plants=dict(zip(TAGS, GATE_SIZES, strict=True)), errors=8,
                      seed_namespace=SEED_NAMESPACE, labels="stage2 and P9 per code",
                      budget=dict(scout_cpu_s=SCOUT_CAP, total_cpu_s=RUN_CAP, naming_reserve=NAMING_RESERVE,
                                  worker_limit=2),
                      withheld=["plaintext", "letter names", "space move", "size", "wrong deck slots"],
                      positive_control="true deck and move on EN1, zero accepted edits, qualifying replay",
                      nulls=["count-matched W4 on EN2 with an e=83 deck",
                             "count-matched glyph shuffle on FI1 with the parent deck",
                             "FI2 with an e=83 deck"],
                      selection="best scout width by strict prefix sum then forced bank hits; "
                                "at most three descents; keep lowest final S then earlier scout rank",
                      gate="at least 3 of 4 plants with at least 1007/1027 correct, nine exact replays "
                           "and all residuals certified equivalent; positive control passes and all three nulls keyless")


def remote_freeze():
    relative = (HERE / "FREEZE.json").relative_to(ROOT)
    frozen = subprocess.check_output(["git", "show", f"origin/main:{relative}"], timeout=30)
    assert frozen == (ROOT / relative).read_bytes()
    protocol = read(ROOT / relative)
    for spec in (*protocol["code"], *protocol["builds"], *protocol["inputs"]):
        verify(spec)
    return protocol


def stage2():
    protocol = remote_freeze()
    begin("STAGE2")
    check()
    cases = new_sheets("stage2", tuple(protocol["plants"][t] for t in TAGS),
                       [prior_fragments(), WORK / "stage1/fragments.json"])
    jobs = {tag: job(case, f"P9/{tag}", protocol["errors"]) for tag, case in cases.items()}
    pos = cases["en1"]
    jobs["positive"] = (packet(pos, "P9/positive") | {"control_move": pos["key"]["row"]},
                        dict(case=pos, errors=0))
    parent = cases["en2"]
    w4 = w4_control(parent, seed("P9/W4"), check)
    deck, slots = scramble(parent["key"]["physical"], N, "P9/W4")
    jobs["W4"] = (packet(w4 | {"key": parent["key"]}, "P9/W4", deck),
                  dict(case=w4, errors=N, changed_slots=slots))
    parent = cases["fi1"]
    shuf = shuffle_control(parent, seed("P9/shuffle"))
    jobs["shuffle"] = (packet(shuf | {"key": parent["key"]}, "P9/shuffle"),
                       dict(case=shuf, errors=0))
    jobs["random-deck"] = job(cases["fi2"], "P9/random-deck", N)
    rows = panel("STAGE2", jobs)
    reads = sum(rows[tag]["read"] for tag in TAGS)
    nulls_keyless = all(not rows[tag]["legal_key"] for tag in ("W4", "shuffle", "random-deck"))
    positive = rows["positive"]["read"] and rows["positive"]["winner"]["accepted_edits"] == 0
    passed = reads >= 3 and nulls_keyless and positive
    return checkpoint("STAGE2", status="PASS" if passed else "FAIL", reads=reads, rows=rows,
                      positive=positive, all_nulls_keyless=nulls_keyless,
                      cpu_s=round(sum(r["cpu_s"] for r in rows.values()), 6))


def stage3():
    assert read(HERE / "STAGE2.json")["status"] == "PASS"
    remote_freeze()
    begin("STAGE3")
    cases = new_sheets("stage3", PILOT_SIZES, [prior_fragments(), WORK / "stage2/fragments.json"])
    stress = {tag: job(cases[tag], f"extension/e16/{tag}", 16) for tag in ("en1", "fi1")}
    e16 = panel("STAGE3_E16", stress)
    checkpoint("STAGE3_E16", status="REPORT_ONLY", rows=e16)
    withheld = {}
    for tag in ("en2", "fi2"):
        check()
        params, answer = job(cases[tag], f"extension/site/{tag}", 8)
        jobs = {str(site): (params | {"space": site, "scout_seed": seed("site", tag, site)}, answer)
                for site in range(N)}
        rows = panel(f"STAGE3_SITE_{tag.upper()}", jobs)
        winner = min(rows, key=lambda site: (rows[site].get("winner", {}).get("final_score", float("inf")),
                                              int(site)))
        withheld[tag] = dict(chosen_site=int(winner), true_site=params["space"], result=rows[winner],
                             attempted_sites=len(rows), cpu_s=round(sum(r["cpu_s"] for r in rows.values()), 6))
        checkpoint(f"STAGE3_SITE_{tag.upper()}", status="REPORT_ONLY", summary=withheld[tag], rows=rows)
    return checkpoint("STAGE3", status="REPORT_ONLY", larger_scramble=e16, hidden_site=withheld)


def closeout():
    assert awake() < HARD_END
    checkpoint("CLOSEOUT_START", status="RUNNING")
    files = [pin(path) for path in sorted(WORK.rglob("*"))
             if path.is_file() and not path.is_relative_to(WORK / "tmp")]
    size = sum(row["bytes"] for row in files)
    scratch = [path for path in (WORK / "tmp").rglob("*") if path.is_file()]
    scratch_bytes = sum(path.stat().st_size for path in scratch)
    removed = 0
    if size + scratch_bytes > 1 << 30:
        for path in scratch:
            removed += path.stat().st_size
            path.unlink()
    checkpoint("RETAINED", status="PINNED", files=files, bytes=size, scratch_bytes=scratch_bytes - removed,
               removed_scratch_bytes=removed)
    statuses = {}
    for stage in ("STAGE0", "STAGE1", "STAGE2", "STAGE3"):
        result = read(HERE / f"{stage}.json")
        statuses[stage] = result["status"] if result else "NOT_OPENED"
    return checkpoint("CLOSEOUT", status="COMPLETE", stages=statuses, eye_glyph_files_opened=0,
                      bytes_retained=size, hard_awake_seconds=START["hard_awake_s"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("stage0", "stage1", "freeze", "stage2", "stage3", "closeout"))
    stage = parser.parse_args().stage
    environment(WORK / "tmp")
    try:
        globals()[stage]()
    except (Exception, KeyboardInterrupt) as error:
        checkpoint(stage.upper(), status="INTERRUPTED", error=f"{type(error).__name__}: {error}")
        raise


if __name__ == "__main__":
    main()
