"""Freeze and run the dr2003-v1 synthetic Separator16 deck-repair ladder."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import pairwise
from math import ceil
from pathlib import Path
from random import Random
import shutil
from subprocess import Popen, TimeoutExpired, run
import sys

from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write

OUT = ROOT / "results/deckrepair_2003_20261128"
WORK = OUT / "generated"
HISTORY = ROOT / "results/cipheronly_2000_20261128"
environment(WORK / "tmp")
sys.dont_write_bytecode = True

from cz1759_model import prefix_lengths
from dr2003_grade import (CELLS, IDENTITY, N, SPACE, WIDTH, audit_advance_residues, comparison,
                          evaluate_candidate, legal, make_key, manual_trace, model_path,
                          q_from_physical, replay, score, split)
from sv1998_practice import Sheets, seed as generator_seed
from sz1996_practice import BOOKS, BOOK_PROTOCOL, GEOMETRY, book_specs, digest, geometry
from ws1993_cases import separator_key

SRC = ROOT / "scripts/dr2003_v1.cpp"
EXE = WORK / "dr2003-v1"
BUILD = ["clang++", "-O3", "-std=c++20", "-Wall", "-Wextra", "-Werror"]
START = read(OUT / "START.json")
DEADLINE = START["start_awake"] + START["hard_awake_seconds"] - 180
TAGS = ("en1", "en2", "fi1", "fi2")
NEAR_CPU, BLIND_CPU = 900, 1800
MATCH_BAR = ceil(.98 * CELLS)


def checkpoint(name, **fields):
    path = OUT / f"{name}.json"
    if path.exists():
        raise FileExistsError(path)
    row = dict(utc=utc(), awake_s=round(awake() - START["start_awake"], 3), **fields)
    write(path, row)
    print(name, row.get("status"), row["awake_s"], flush=True)
    return row


def check_clock():
    if awake() >= DEADLINE:
        raise TimeoutError("Four-hour awake cap, with 180 seconds reserved for closeout")


def begin(stage, **fields):
    check_clock()
    checkpoint(f"{stage}_START", status="RUNNING", free_bytes=free_disk(), **fields)


def seed(label):
    return int.from_bytes(sha256(f"dr2003-v1/{label}".encode()).digest()[:8], "big")


def lang(tag):
    return tag[:2]


def draw(sheets, tag, stage):
    glyphs, metadata, parent = sheets.draw(f"dr2003-v1/{stage}/{tag}", lang(tag), WIDTH,
                                           ordered=False, audit=True)
    plain, reset, sites = parent
    label = metadata["label"]
    _, rows, checked = separator_key(generator_seed(f"{label}/bank"),
                                      generator_seed(f'{label}/move/{metadata["move_rejections"]}'), WIDTH)
    assert sites == checked
    key = make_key(reset, metadata["advance"], sites, rows[SPACE])
    assert legal(key)
    assert digest([key["physical"], rows, list(sites), key["advance"]]) == metadata["key_sha256"]
    return dict(glyphs=glyphs, key=key, plain=plain, draw=metadata, role="plant"), parent


def control(sheets, plant, parent, law, tag, stage):
    label = f"dr2003-v1/{stage}/{tag}/matched"
    if law == "shuffle":
        glyphs, meta = sheets.shuffle(label, plant["glyphs"])
        assert all(Counter(a) == Counter(b) for a, b in zip(glyphs, plant["glyphs"], strict=True))
    else:
        glyphs, meta = sheets.control(label, law, parent)
    assert prefix_lengths(glyphs) == prefix_lengths(plant["glyphs"])
    assert all(a != b for row in glyphs for a, b in pairwise(row))
    return dict(glyphs=glyphs, key=plant["key"], role=law, draw=meta, parent_draw=plant["draw"])


def packet_file(folder, tag, glyphs, key, budget, stage, mode):
    check_clock()
    wire = folder / f"{tag}.in"
    fields = [[mode, key["advance"], seed(f"search/{stage}/{tag}"), budget, DEADLINE], key["physical"]]
    fields.extend([len(row), *row] for row in glyphs)
    if mode < 0:
        fields.extend([key["sites"], key["row"]])
    wire.write_text("".join(" ".join(map(str, row)) + "\n" for row in fields))
    return wire


def native_decode(folder, tag, glyphs, key, stage, *, exe=EXE, audit=False):
    wire = packet_file(folder, tag, glyphs, key, 0, stage, -2 if audit else -1)
    check_clock()
    free_disk()
    with wire.open() as stdin:
        proc = run([str(exe), str(model_path(lang(tag)))], stdin=stdin, cwd=folder,
                   check=True, capture_output=True, text=True, timeout=20)
    header, body = proc.stdout.splitlines()
    label, coverage, bits = header.split()
    assert label == "decode" and int(coverage) == CELLS
    text = split(list(map(int, body.split())), glyphs)
    assert abs(score(text, lang(tag)) - float(bits)) < 1e-6
    return text, float(bits), proc.stderr


def historical_replay(folder, history_protocol):
    rebuilt = WORK / "co2000-v1"
    free_disk()
    run([*BUILD, str(ROOT / "scripts/co2000_v1.cpp"), "-o", str(rebuilt)],
        cwd=ROOT, timeout=60, check=True)
    verify(history_protocol["executable"], rebuilt)
    for language, model in history_protocol["model_pins"].items():
        original = ROOT / model["pin"]["path"]
        verify(model["pin"])
        shutil.copyfile(original, model_path(language))
        verify(model["pin"], model_path(language))
    historical = read(HISTORY / "STAGE1_SEAL.json")["cases"]["en1"]
    verify(historical["input"])
    verify(historical["output"])
    lines = (ROOT / historical["output"]["path"]).read_text().splitlines()
    name, coverage, expected_bits = lines[2].split()
    assert name == "selected" and int(coverage) == CELLS
    reset, readers, row = [list(map(int, field.split())) for field in lines[3:6]]
    key = make_key(reset, historical["advance"], readers, row)
    wire = (ROOT / historical["input"]["path"]).read_text().splitlines()
    glyphs = []
    for line in wire[2:]:
        count, *values = map(int, line.split())
        assert len(values) == count
        glyphs.append(values)
    assert len(glyphs) == 9 and digest(glyphs) == historical["glyph_sha256"]
    text, bits, _ = native_decode(folder, "en1", glyphs, key, "historical", exe=rebuilt)
    assert text == manual_trace(glyphs, key)[0]
    assert abs(bits - float(expected_bits)) < 1e-6
    replay(glyphs, key, text)
    return dict(rebuilt=pin(rebuilt), frozen=history_protocol["executable"],
                sealed_input=historical["input"], sealed_output=historical["output"],
                reencrypted_bodies=len(glyphs), characters=CELLS, selected_model_bits=bits)


def oracle():
    begin("STAGE0")
    folder = WORK / "oracle"
    folder.mkdir()
    history = read(HISTORY / "PROTOCOL.json")
    intake = historical_replay(folder, history)
    free_disk()
    run([*BUILD, str(SRC), "-o", str(EXE)], cwd=ROOT, check=True, timeout=60)
    sheets = Sheets("intake", check_clock)
    rows = {}
    for language in ("en", "fi"):
        for i in range(1, 5):
            tag = f"{language}{i}"
            sheet, _ = draw(sheets, tag, "oracle")
            glyphs, key, plain = (sheet[field] for field in ("glyphs", "key", "plain"))
            text, bits, log = native_decode(folder, tag + "-oracle", glyphs, key, "oracle", audit=True)
            assert text == plain == manual_trace(glyphs, key)[0]
            replay(glyphs, key, text)
            label, transpositions, blocks, displaced, required = log.split()
            assert label == "oracle" and int(transpositions) == N * (N - 1) // 2
            assert int(blocks) == sum((N - size) * (N - size + 1) for size in (2, 3, 4))
            rows[tag] = dict(draw=sheet["draw"], exact_replay=CELLS, model_bits=bits,
                             transpositions=int(transpositions), block_relocations=int(blocks),
                             composed_perturbation_displaced=int(displaced), forced_sites=int(required))
    write(WORK / "oracle_fragments.json", sorted(sheets.source_factory.known_fragments))
    return checkpoint("STAGE0", status="PASS", historical=intake, rows=rows,
                      replayed_fresh_characters=CELLS * len(rows), binary=pin(EXE))


def freeze():
    audit = oracle()
    check_clock()
    libraries = {}
    for module in sys.modules.values():
        path = getattr(module, "__file__", None)
        if path is not None and Path(path).is_relative_to(ROOT / "scripts") and path.endswith(".py"):
            pinning = pin(path)
            libraries[pinning["path"]] = pinning
    historical = read(HISTORY / "PROTOCOL.json")
    books = book_specs()
    assert not ({b["id"] for b in books.values()} & {int(b) for v in historical["training_pins"].values() for b in v})
    for spec in books.values():
        raw = next(p for p in (spec["raw"], spec["source_pin"]) if (ROOT / p["path"]).is_file())
        verify(raw)
    checkpoint(
        "PROTOCOL", status="FROZEN", task="dr2003-v1", synthetic_only=True, workers=2,
        frame=dict(geometry=pin(ROOT / GEOMETRY), lengths=geometry()["frame"]["lengths"],
                   openings=geometry()["frame"]["opening_pairs"], known_letters=0),
        source=dict(plan=pin(ROOT / BOOK_PROTOCOL), books=books, phases=BOOKS,
                    historical_model_protocol=pin(HISTORY / "PROTOCOL.json"),
                    training_pins=historical["training_pins"],
                    oracle_fragments=pin(WORK / "oracle_fragments.json")),
        code=sorted(libraries.values(), key=lambda r: r["path"]) + [pin(SRC)],
        model={language: pin(model_path(language)) for language in ("en", "fi")},
        build=BUILD, executable=audit["binary"],
        compiler=run(["clang++", "--version"], capture_output=True, text=True, check=True).stdout.splitlines()[0],
        solver_fields=["nine synthetic glyph bodies", "language table", "seed",
                       "starting proposal deck", "supplied advance in mode 1"],
        initializer="For each of 83 candidate space sites, anneal 1024 transpositions "
                    "against the first 24 undisturbed reads or the first space per body. "
                    "Reward small positive hit times and distinct forced sites, penalize "
                    "adjacent required sites and missing hits. In mode 1 charge 0.60 "
                    "per changed slot. Interleave unmodified and repaired ranked seed lists. "
                    "The initializer-alone measurement uses its best proposal.",
        search="24 CPU-timed epochs with full structural, progressive structural "
               "(12/24/48/83/full) and joint scores. Reader-bank dynamic programming "
               "refits deck proposals, keeping names where possible. Use exact first-space "
               "required sites when feasible, else allow partial coverage. Transpositions "
               "include a move toward the input deck. Relocate blocks of 2–4 cards "
               "up to 12 slots. Cool deck moves independently and regularize mode 1 "
               "toward its input deck. Save the highest language-score exact candidate, "
               "else highest combined score, and retain coverage/letter maxima.",
        advance="Supplied in modes 1 (Stages 1–2). Stage 3 searches the unit-advance "
                "representative and enumerates all 83 residue values for the selected "
                "key, rejecting zero and checking the 82 constructive scale equivalents. "
                "Arbitrary physical decks and reader sites make these the same unit problem.",
        seeds=dict(operator="first 8 SHA-256 bytes big endian of dr2003-v1/{label}",
                   draw_label="dr2003-v1/{stage}/{tag} under pinned Sheets generator",
                   perturbation="transpositions/{stage}/{tag}; two distinct slots per draw, "
                                "with replacement across draws",
                   random_deck="random-deck/{stage}/{tag}", solver="search/{stage}/{tag}",
                   control_label="dr2003-v1/{stage}/{tag}/matched"),
        stages=dict(stage1=dict(tags=list(TAGS), matching={"en": "shuffle", "fi": "W4"}, k=16,
                                 books="development", budget_cpu_seconds=NEAR_CPU, rule="0/4 exact"),
                    stage2=dict(tags=list(TAGS), books="pilot", budget_cpu_seconds=NEAR_CPU,
                                order="k=16, then k=40 on same sheets if >=3 of 4 read, "
                                      "else k=4 and stop; open Stage 3 only if k=40 reads >=2"),
                    stage3=dict(tags=list(TAGS), books="pilot with fresh disjoint fragments",
                                controls={"en1": "shuffle", "fi1": "W4"},
                                budget_cpu_seconds=BLIND_CPU,
                                rule="Feasibility only; >=2/4 reads and zero exact controls "
                                     "qualifies these settings for proposing a future owner panel.")),
        grade=dict(coverage=CELLS, minimum_chars=MATCH_BAR,
                   plant_renaming="Maximize matched characters over one bijection of non-space "
                                  "names, leave space fixed, and replay the renamed legal key. "
                                  "Record raw named matches as well.",
                   acceptance="Whole legal exact replay, with the 98% agreement rule for plants. "
                              "Classify incomplete budgets separately.",
                   score_flag="For each language use the highest optimized Stage 1 full-candidate "
                              "model score in bits plus 10% of its magnitude. Diagnostic only."),
        output_storage="Only glyphs, seed, starting deck/advance and model enter native worker. "
                       "Worker cwd is solver directory, answers in a separate evaluator tree. "
                       "Pin every output before evaluator grades the complete batch.",
        rebuild="python -B scripts/dr2003_run.py --rebuild copies pinned Step 2000 models "
                "and verifies the rebuilt dr2003-v1 executable.",
    )


def rebuild():
    protocol = read(OUT / "PROTOCOL.json")
    historical = read(HISTORY / "PROTOCOL.json")
    for language, model in protocol["model"].items():
        verify(historical["model_pins"][language]["pin"])
        shutil.copyfile(ROOT / historical["model_pins"][language]["pin"]["path"], model_path(language))
        verify(model)
    free_disk()
    run([*protocol["build"], str(SRC), "-o", str(EXE)], cwd=ROOT, timeout=60, check=True)
    verify(protocol["executable"])


def verify_freeze():
    protocol = read(OUT / "PROTOCOL.json")
    assert protocol["status"] == "FROZEN"
    source = protocol["source"]
    pins = [*protocol["code"], protocol["executable"], *protocol["model"].values(),
            protocol["frame"]["geometry"], source["plan"], source["oracle_fragments"],
            source["historical_model_protocol"]]
    for spec in pins:
        verify(spec)
    return protocol


def initial_deck(answer, stage, tag, k):
    if k is None:
        rng = Random(seed(f"random-deck/{stage}/{tag}"))
        return dict(physical=rng.sample(IDENTITY, N), advance=1, mode=2)
    rng = Random(seed(f"transpositions/{stage}/{tag}"))
    deck = answer["key"]["physical"].copy()
    for _ in range(k):
        i, j = rng.sample(IDENTITY, 2)
        deck[i], deck[j] = deck[j], deck[i]
    return dict(physical=deck, advance=answer["key"]["advance"], mode=1)


def run_pairs(work):
    finished = {}
    for start in range(0, len(work), 2):
        check_clock()
        running = []
        try:
            for tag, wire, stdout, stderr in work[start:start + 2]:
                check_clock()
                available = free_disk()
                launched = awake()
                with wire.open() as s_in, stdout.open("x") as s_out, stderr.open("x") as s_err:
                    proc = Popen([str(EXE), str(model_path(lang(tag)))], cwd=wire.parent,
                                 stdin=s_in, stdout=s_out, stderr=s_err)
                running.append((tag, proc, launched, available, stderr))
            for tag, proc, launched, available, stderr in running:
                status = proc.wait(timeout=max(1, DEADLINE - awake() + 3))
                if status:
                    raise RuntimeError(f"{tag}: exit {status}. {stderr.read_text()[-1500:]}")
                finished[tag] = dict(free_bytes_before=available, reaped=True,
                                     elapsed_awake_at_reap=round(awake() - launched, 3))
                print(f"{tag} output closed", flush=True)
        finally:
            for _, proc, _, _, _ in running:
                if proc.poll() is None:
                    proc.terminate()
                    try:
                        proc.wait(timeout=3)
                    except TimeoutExpired:
                        proc.kill()
                        proc.wait()
    return finished


def unpack(out, log, advance):
    lines = out.read_text().splitlines()
    header, original, value_before, space, value_after, feasible = lines[0].split()
    assert header == "initializer"
    proposed = list(map(int, lines[1].split()))
    assert sorted(proposed) == IDENTITY
    header, cpu, tried, evaluated, accepted, epochs, full, exacts, cap, dt, de, da = lines[2].split()
    assert header == "search"
    candidates = {}
    for i, expected in [(3, "selected"), (7, "coverage"), (11, "pure")]:
        name, coverage, bits = lines[i].split()
        assert name == expected
        reset, sites, row = [list(map(int, line.split())) for line in lines[i + 1:i + 4]]
        candidates[name] = dict(key=make_key(reset, advance, sites, row), coverage=int(coverage),
                                model_bits=float(bits))
    curve = []
    for line in log.read_text().splitlines():
        label, t, coverage, hit, moves = line.split()
        assert label == "coverage"
        curve.append([float(t), int(coverage), int(hit), int(moves)])
    assert curve[-1][1] == candidates["coverage"]["coverage"]
    assert all(a[1] <= b[1] for a, b in pairwise(curve))
    return dict(cpu_s=float(cpu), proposals=int(tried), evaluated=int(evaluated),
                accepted=int(accepted), epochs=int(epochs), full_scores=int(full),
                full_coverage_evaluations=int(exacts), deadline_cap=(cap == "1"),
                deck_proposals=int(dt), deck_evaluations=int(de), deck_accepted=int(da),
                curve=curve, candidates=candidates,
                initializer=dict(space_before=int(original), space_after=int(space),
                                 score_before=float(value_before), score_after=float(value_after),
                                 full_prefix_bank_feasible=bool(int(feasible)), proposed=proposed))


def grade(search, answer, packet, language, budget, cutoff):
    glyphs = answer["glyphs"]
    graded = {}
    for name, candidate in search.pop("candidates").items():
        result, text = evaluate_candidate(glyphs, candidate, language, answer, packet)
        graded[name] = result
        if name == "selected" and packet["mode"] == 2:
            search["advance_equivalence"] = audit_advance_residues(glyphs, candidate["key"], text)
    full = graded["selected"]["legal_exact_replay"]
    assert full == bool(search["full_coverage_evaluations"])
    hits = graded["selected"].get("correct_after_equivalent_renaming")
    complete = not search["deadline_cap"] and search["cpu_s"] >= budget
    init = search["initializer"]
    proposed = init.pop("proposed")
    start = q_from_physical(packet)
    init["changed_positions"] = sum(a != b for a, b in zip(start, proposed, strict=True))
    if answer["role"] == "plant":
        target = q_from_physical(answer["key"])
        after = comparison(proposed, start, target, packet["mode"] == 2)
        init.update(deck=after, fixed_any=after["corrected"] > 0,
                    start_positions=sum(a == b for a, b in zip(start, target, strict=True)))
    bits = graded["pure"]["model_bits"]
    return dict(search, candidates=graded, exact_legal_replay=full, budget_complete=complete,
                read=bool(complete and full and hits is not None and hits >= MATCH_BAR),
                role=answer["role"], draw=answer["draw"], parent_draw=answer.get("parent_draw"),
                cutoff_bits=cutoff, above_secondary_flag=None if cutoff is None else bits > cutoff)


def packets(stage, cases, budget, k, cutoffs):
    folder = WORK / stage.lower()
    solver, evaluator = folder / "solver", folder / "evaluator"
    solver.mkdir(parents=True)
    evaluator.mkdir()
    work, manifest = [], {}
    for tag, case in cases.items():
        truth = evaluator / f"{tag}.json"
        write(truth, case)
        packet = initial_deck(case, stage, tag, k)
        args = [solver, tag, case["glyphs"], packet, budget, stage, packet["mode"]]
        wire = packet_file(*args)
        out, log = solver / f"{tag}.out", solver / f"{tag}.log"
        work.append((tag, wire, out, log))
        manifest[tag] = dict(input=pin(wire), evaluator=pin(truth), advance=packet["advance"],
                             seed=seed(f"search/{stage}/{tag}"), role=case["role"],
                             input_deck_sha256=digest(packet["physical"]), glyphs_sha256=digest(case["glyphs"]))
    reaped = run_pairs(work)
    for tag, _, out, log in work:
        manifest[tag].update(output=pin(out), progress=pin(log), child=reaped[tag])
    checkpoint(f"{stage}_SEAL", status="SEALED_BEFORE_GRADING", cases=manifest)
    rows = {}
    for tag, wire, out, log in work:
        sealed = manifest[tag]
        for field in ("input", "output", "progress", "evaluator"):
            verify(sealed[field])
        answer = read(ROOT / sealed["evaluator"]["path"])
        packet = initial_deck(answer, stage, tag, k)
        assert digest(packet["physical"]) == sealed["input_deck_sha256"]
        assert list(map(int, wire.read_text().splitlines()[1].split())) == packet["physical"]
        result = unpack(out, log, packet["advance"])
        cutoff = cutoffs.get(lang(tag))
        rows[tag] = grade(result, answer, packet, lang(tag), budget, cutoff)
    plants = [row for row in rows.values() if row["role"] == "plant"]
    controls = [row for row in rows.values() if row["role"] != "plant"]
    return dict(rows=rows, reads=sum(row["read"] for row in plants),
                exact_plant_replays=sum(row["exact_legal_replay"] for row in plants),
                exact_control_replays=sum(row["exact_legal_replay"] for row in controls),
                plants=len(plants), controls=len(controls), per_case_cpu_s=budget,
                total_cpu_s=sum(row["cpu_s"] for row in rows.values()),
                all_budgets_complete=all(row["budget_complete"] for row in rows.values()))


def make_cases(phase, stage, fragments, controls, *, controls_only=False):
    sheets = Sheets(phase, check_clock, fragments)
    cases = {}
    for tag in TAGS:
        plant, parent = draw(sheets, tag, stage)
        if not controls_only:
            cases[tag] = plant
        if tag in controls:
            law = controls[tag]
            cases[f"{tag}-{law}"] = control(sheets, plant, parent, law, tag, stage)
    return cases, sheets.source_factory.known_fragments


def run_stage1():
    begin("STAGE1", cpu_seconds_per_case=NEAR_CPU, k=16)
    fragments = read(WORK / "oracle_fragments.json")
    cases, fragments = make_cases("development", "STAGE1", fragments,
                                 {tag: "shuffle" if lang(tag) == "en" else "W4" for tag in TAGS},
                                 controls_only=True)
    result = packets("STAGE1", cases, NEAR_CPU, 16, {})
    passed = result["all_budgets_complete"] and not result["exact_control_replays"]
    score_limits = {}
    if passed:
        for language in ("en", "fi"):
            peak = max(r["candidates"]["pure"]["model_bits"]
                       for tag, r in result["rows"].items() if lang(tag) == language)
            score_limits[language] = peak + abs(peak) * .10
        write(WORK / "stage1_fragments.json", sorted(fragments))
    checkpoint("STAGE1", status="PASS" if passed else "STOP", secondary_flags_bits=score_limits,
               peak_optimized_bits={lang(t): max(r["candidates"]["pure"]["model_bits"]
                                     for s, r in result["rows"].items() if lang(t) == lang(s))
                                     for t in result["rows"]}, **result)


def run_stage2():
    nulls = read(OUT / "STAGE1.json")
    if not nulls or nulls["status"] != "PASS":
        raise RuntimeError("Stage 2 needs the complete Stage 1 control pass")
    cutoffs = nulls["secondary_flags_bits"]
    begin("STAGE2", cpu_seconds_per_case=NEAR_CPU)
    cases, fragments = make_cases("pilot", "STAGE2", read(WORK / "stage1_fragments.json"), {})
    write(WORK / "stage2_fragments.json", sorted(fragments))
    begin("STAGE2_K16", k=16)
    k16 = packets("STAGE2_K16", cases, NEAR_CPU, 16, cutoffs)
    checkpoint("STAGE2_K16", status="COMPLETE" if k16["all_budgets_complete"] else "INCOMPLETE", **k16)
    if not k16["all_budgets_complete"]:
        checkpoint("STAGE2", status="INCOMPLETE", stage3_open=False)
        return
    k = 40 if k16["reads"] >= 3 else 4
    stage = f"STAGE2_K{k}"
    begin(stage, k=k)
    second = packets(stage, cases, NEAR_CPU, k, cutoffs)
    complete = second["all_budgets_complete"]
    checkpoint(stage, status="COMPLETE" if complete else "INCOMPLETE", **second)
    opened = complete and k == 40 and second["reads"] >= 2
    read_counts = {16: k16["reads"], k: second["reads"]}
    checkpoint("STAGE2", status="COMPLETE" if complete else "INCOMPLETE", stage3_open=opened,
               read_counts=read_counts, total_cpu_s=k16["total_cpu_s"] + second["total_cpu_s"])


def run_stage3():
    basin = read(OUT / "STAGE2.json")
    if not basin or not basin["stage3_open"]:
        raise RuntimeError("Stage 3 needs the prescribed k=40 basin pass")
    begin("STAGE3", cpu_seconds_per_case=BLIND_CPU)
    cutoffs = read(OUT / "STAGE1.json")["secondary_flags_bits"]
    controls = {"en1": "shuffle", "fi1": "W4"}
    cases, _ = make_cases("pilot", "STAGE3", read(WORK / "stage2_fragments.json"), controls)
    result = packets("STAGE3", cases, BLIND_CPU, None, cutoffs)
    qualifies = result["all_budgets_complete"] and result["reads"] >= 2 and not result["exact_control_replays"]
    checkpoint("STAGE3", status="COMPLETE" if result["all_budgets_complete"] else "INCOMPLETE",
               freeze_for_next_panel=qualifies, **result)
    if qualifies:
        checkpoint("NEXT_PANEL_SETTINGS", status="FROZEN_FEASIBILITY_SETTINGS", eye_runs=0,
                   code_protocol=pin(OUT / "PROTOCOL.json"), feasibility=pin(OUT / "STAGE3.json"),
                   budget_cpu_s=BLIND_CPU, mode=2, solver_known_letters=0,
                   selected_advance_representative=1,
                   score_flags_bits=cutoffs, rule="Future owner panel uses fresh cases and the owner gate.")


def main():
    interruptible()
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group(required=True)
    actions.add_argument("--freeze", action="store_true")
    actions.add_argument("--rebuild", action="store_true")
    actions.add_argument("--stage", choices=("1", "2", "3"))
    args = parser.parse_args()
    if args.freeze:
        freeze()
    elif args.rebuild:
        rebuild()
    else:
        verify_freeze()
        {"1": run_stage1, "2": run_stage2, "3": run_stage3}[args.stage]()


if __name__ == "__main__":
    try:
        main()
    except (TimeoutError, TimeoutExpired) as error:
        checkpoint("TIME_LIMIT", status="INCOMPLETE", reason=str(error))
        raise SystemExit(2)
