"""Run the frozen synthetic word-branching comparison and exact checks."""
from functools import lru_cache
import hashlib
import math
import subprocess
import sys

import bl1427_run as watchdog
from gf1430_inputs import WORK as OLD_WORK
import gf1430_inputs
from lb1394_common import FLOOR, ROOT, evaluate_witness, load, pin, rows, select_r2, verify_pin, write
from wf1431_build import materialize
from wf1431_inputs import CASES, NULL, OUT, PORT, PRIOR, WORK, coverage, model_path, pilot_packet, prepare, toy, train

BINARY = WORK / "wordfill"
R2 = ROOT / "results/multicert_1383_20261117/RULE_FREEZE.json"
GUARD = ROOT / "results/guard38_1404_20261118/GUARD_THRESHOLDS.json"
FROZEN = OUT / "FREEZE.json"
PANEL = [(case, case, 1800, True) for case in CASES]
PANEL += [(NULL, NULL, 1200, True), ("letters_EN_a", "EN_a", 900, False), ("letters_fi0", "fi0", 900, False)]

watchdog.WORK, watchdog.OUT = WORK, OUT
before, checkpoint, result = watchdog.before, watchdog.checkpoint, watchdog.result
gf1430_inputs.WORK = WORK


def packet_path(case):
    return WORK / "inputs" / f"{case}.json"


def answer_path(case):
    return WORK / "inputs" / f"{case}.witness.json"


def numeric_answer(case):
    path = WORK / "inputs" / f"{case}.letters"
    text = load(answer_path(case))["plaintext"]
    path.write_text("".join(" ".join(map(str, row)) + "\n" for row in text))
    return path


def job(tag, native, cap, *args):
    if result(tag).exists():
        raise FileExistsError(result(tag))
    return tag, [BINARY, native, result(tag), "--w4", "--w4-index", "--gf-l1249", *args], cap + 8


def practice_job(tag, case, cap, words, *args, key=None, keep=False):
    packet = load(packet_path(case))
    native = gf1430_inputs.packet_native(tag, packet, cap, key=key, keep=keep)
    if words:
        return job(tag, native, cap, "--wf-words", model_path(packet["language"]), *args)
    return job(tag, native, cap, "--wf-letters", *args)


def launch(jobs, *, continue_on_failure=False):
    try:
        watchdog.run(jobs)
    except (RuntimeError, TimeoutError) as error:
        if not continue_on_failure:
            raise
        # Preserve terminals from the other child and later independent batches.
        checkpoint("ERROR_" + jobs[0][0], error=str(error))


def stage0():
    before("STAGE0_START")
    historical = load(PRIOR / "STAGE0.json")
    previous = verify_pin(historical["source"], OLD_WORK / "gapfill.cpp")
    # Previous validator checked this exact materialized propagator against the
    # seven-card oracle, four full-size controls and 5,000 historical records.
    assert historical["status"] == "PASS" and historical["replay"]["records"] == 5000
    inputs = prepare()
    inventory = train()
    checkpoint("INPUTS", **inputs)
    checkpoint("CORPUS", **inventory)
    source = WORK / "wordfill.cpp"
    source.write_text(materialize((OLD_WORK / "gapfill.cpp").read_text()))
    watchdog.compile_native("wordfill", source, "-lcompression")

    packet, expected, expected_texts, tried, wrong = toy()
    toy_model = WORK / "sources/toy.txt"
    toy_model.write_text("2 0\nababbaab 2\nbbaab 1\n")
    native = gf1430_inputs.packet_native("toy", packet, 60, n=7, a=2, keep=True)
    wrong_native = gf1430_inputs.packet_native("wrong_row", packet, 30, n=7, a=2, key=wrong, keep=True)
    launch([job("toy", native, 60, "--wf-words", toy_model, "--all-keys"),
            job("wrong_row", wrong_native, 30, "--wf-words", toy_model, "--all-keys")])
    observed = load(result("toy"))
    observed_keys = [tuple(key) for key in observed["solutions"]]
    observed_texts = {bytes(sum(r["witness"]["plaintext"], [])) for r in rows(result("toy", "alltexts.jsonl"))}
    metrics = load(result("toy", "word.json"))
    assert observed["status"] == "ALL" and set(observed_keys) == expected
    assert len(observed_keys) == len(expected) and observed_texts == expected_texts
    assert metrics["word_children"] > 0 and metrics["letter_children"] > 0, metrics
    assert observed["certified_completions"] == len(expected)
    bad = load(result("wrong_row"))
    assert bad["status"] == "UNSAT" and bad["certified_completions"] == 0

    witnesses, paths = {}, {}
    for start in (0, 2):
        pair = CASES[start:start+2]
        launch([practice_job(f"round_{case}", case, 45, True, "--all-keys",
                             key=load(answer_path(case)), keep=True) for case in pair])
        for case in pair:
            tag = f"round_{case}"
            native = load(result(tag))
            certificate, = rows(result(tag, "alltexts.jsonl"))
            actual = certificate["witness"]
            assert native["status"] == "ALL" and native["certified_completions"] == 1
            assert actual["plaintext"] == load(answer_path(case))["plaintext"]
            assert len(evaluate_witness(actual, load(packet_path(case)))) == 1027
            witnesses[case] = dict(correct=1027, reencrypted_messages=9, result=pin(result(tag)),
                                   certificate=pin(result(tag, "alltexts.jsonl")))

        launch([practice_job(f"reach_{case}", case, 240, True, "--wf-reach", numeric_answer(case))
                for case in pair])
        for case in pair:
            path = result(f"reach_{case}")
            steps = [tuple(map(int, row.split())) for row in path.read_text().splitlines()]
            paths[case] = dict(path=pin(path), word_steps=sum(row[3] for row in steps),
                               fallback_steps=sum(1-row[3] for row in steps), all_1027_reached=True)

    pilot, provenance = pilot_packet()
    write(packet_path("pilot"), pilot)
    checkpoint("STAGE0", status="PASS", base_source=previous, source=pin(source), binary=pin(BINARY),
               reused_prior_validation=pin(PRIOR / "STAGE0.json"), word_coverage=coverage(),
               toy=dict(keys=len(expected), texts=len(expected_texts), brute_force_keys=tried,
                        metrics=metrics, output=pin(result("toy")), wrong_row="UNSAT",
                        wrong_output=pin(result("wrong_row"))), supplied_keys=witnesses,
               planted_paths=paths, pilot_packet=dict(provenance, packet=pin(packet_path("pilot"))))


def freeze():
    before("STAGE1_FREEZE_START")
    assert load(OUT / "STAGE0.json")["status"] == "PASS"
    r2 = load(R2)
    assert (r2["chosen_rule"], r2["k"], r2["R2_agreement"], r2["readability_floor"]) == ("R2", 20, .98, FLOOR)
    dependencies = ["mc1383_eval.h", "nc1393_fast.h", "w4x1414_moves.h", "wi1418_index.h",
                    "ro1421_trace.h", "ro1421_order.h", "bl1427_choice.h", "vf1428_value.h",
                    "gf1430_screen.h", "gf1430_inputs.py", "cr1413_common.py", "lb1394_common.py",
                    "bl1427_run.py", "ro1421_build.py"]
    checkpoint("FREEZE", status="FROZEN_BEFORE_PILOT_AND_PANEL", binary=pin(BINARY),
               stage0=pin(OUT / "STAGE0.json"), inputs=pin(OUT / "INPUTS.json"), corpus=pin(OUT / "CORPUS.json"),
               sources=[pin(ROOT / "scripts" / name) for name in dependencies] +
                       [pin(ROOT / "scripts" / f"wf1431_{name}") for name in
                        ("build.py", "inputs.py", "model.h", "run.py", "search.h")],
               r2=pin(R2), guarded_r0_cutoffs=pin(GUARD), pilot_seconds=600, ranking_seconds=380,
               pilot_success="Any in-budget independently replayed certificate at >=1007/1027. "
                             "Report C1 and component outputs separately. On failure run the identical "
                             "input with letter-only search for 600 s and close without Stages 2 and 3.",
               panel=PANEL, readability_floor=FLOOR, minimum_correct=1007,
               selection="One decision for each complete distinct certified pool: C1 uses R2 if "
                         "it returns, otherwise guarded R0. R2 uses the stable top 20 by order-5 S, "
                         "their symbol consensus medoid, all within 2% of it and mean unknown "
                         "order-4 score >= -2.46. R0 uses top S, strict frozen gap or singleton, "
                         "the same order-4 floor and the frozen per-language worst-message floor.",
               science_rule="C1 at >=1007/1027 in 3/4 practice sets, every return independently "
                            "legal and exact on all nine messages, and null has no in-budget "
                            "certificate at the readability floor and all rules abstain. Both legal "
                            "witnesses replay the same ciphertext, certifying residual equivalence. "
                            "A passing practice result permits only a proposed fresh gate.",
               language="Top 50000 observed normalized word types by frequency and lexical ties. "
                        "Unigram counts and bigram counts in each work separately. Interpolate "
                        "bigram counts with 10 unigram pseudo-observations; condition on the "
                        "already fixed word stem. Word score in bits is log2 probability minus 1. "
                        "A fallback letter is the language's frozen R2 order-4 natural log "
                        "probability converted to log2, minus 1 bit (factor 1/2). Word ends "
                        "with space or fixed message end. Forced letters add no scored decision.",
               search="Unpruned best-first queue ordered by cumulative log2 scores divided by "
                      "explicit characters plus 1.5 times hidden-character completion fraction. "
                      "Ties prefer more decided characters, greater depth, earlier enqueue. "
                      "Process earliest pending body. Try lexicon trie with exact propagation "
                      "per emission and closure after whole words. Fallback owns out-of-lexicon "
                      "tokens one character at a time. Letter-only removes word branch and the "
                      "out-of-lexicon restriction. Branch key cells after text when needed; "
                      "stop completing a text once an exact key is certified. "
                      "Diagnostics rank surviving children by raw bits, word first on ties, "
                      "then alphabet-symbol order. Prefer planted word when present. No rank gate.",
               optional_seconds=1200, optional_known=253, answers="Revealed practice only. "
                   "Timed solver argv has no answer or tracker. Seal before character grading.")


def frozen():
    rule = load(FROZEN)
    observed = subprocess.check_output(["git", "show", f"origin/main:{FROZEN.relative_to(ROOT)}"],
                                       cwd=ROOT, timeout=30)
    assert observed == FROZEN.read_bytes(), "the freeze must first reach origin/main"
    for spec in [rule["binary"], rule["stage0"], rule["inputs"], rule["corpus"], rule["r2"],
                 rule["guarded_r0_cutoffs"], *rule["sources"]]:
        verify_pin(spec)
    for spec in load(OUT / "INPUTS.json")["letter_tables"].values():
        verify_pin(spec)
    for model in load(OUT / "CORPUS.json")["models"].values():
        verify_pin(model["model"])
    return rule


@lru_cache
def score_table(language, order):
    import numpy as np
    return np.memmap(PORT / f"{'lm' if order == 4 else 'S'}_{language}.bin", mode="r", dtype="<f8")


def score(packet, text, order):
    table = score_table(packet["language"], order)
    offsets = [sum(27 ** k for k in range(1, i)) for i in range(1, order+1)]
    values, worst = [], math.inf
    for body, known in zip(text, packet["crib"], strict=True):
        count, total, code = 0, 0.0, 0
        for t, (x, clue) in enumerate(zip(body, known, strict=True)):
            code = (27*code+x) % 27**order
            if clue < 0:
                value = float(table[offsets[min(order-1, t)]+code])
                values.append(value)
                count += 1
                total += value
        if count:
            worst = min(worst, total/count)
    return sum(values)/max(1, len(values)), worst


def seal(tag):
    return [pin(path) for path in sorted(result(tag).parent.glob(result(tag).name + "*"))
            if path.is_file()]


def grade(tag, packet_case, truth_case, cap, rule):
    if not result(tag).is_file():
        return dict(status="NO_NATIVE_TERMINAL", certificates=0, expanded=None,
                    timeout_or_watchdog=True, selections=dict.fromkeys(("C1", "R2", "guarded_R0")))
    packet = load(packet_path(packet_case))
    terminal = load(result(tag))
    native = {field: terminal[field] for field in ("status", "elapsed_seconds", "expanded", "enqueued",
              "maximum_depth", "frontier_peak", "root_seconds", "root_consistent", "propagator_operations",
              "certified_completions", "distinct_texts", "first_certificate_seconds", "beam_pruned")}
    assert native["beam_pruned"] == 0
    if terminal["status"] not in ("CAPPED", "ALL", "UNSAT"):
        native["status"] = "INCOMPLETE_CHILD"
    records = []
    first = None
    best = None
    readable = 0
    total = 0
    truth = None if truth_case == NULL else load(answer_path(truth_case))
    target = None if truth is None else evaluate_witness(truth, packet)
    joined = zip(rows(result(tag, "certificates.jsonl")), rows(result(tag, "alltexts.jsonl")), strict=True)
    for metadata, record in joined:
        total += 1
        assert metadata["rank"] == total
        if metadata["seconds"] > cap:
            continue
        witness = record["witness"]
        assert list(map(len, witness["plaintext"])) == list(map(len, packet["ciphertext"]))
        text = evaluate_witness(witness, packet)
        assert hashlib.sha256(text).hexdigest() == metadata["text_sha256"]
        old4, worst = score(packet, witness["plaintext"], 4)
        five, _ = score(packet, witness["plaintext"], 5)
        assert math.isclose(old4, metadata["old4"], abs_tol=1e-11)
        assert math.isclose(five, metadata["S"], abs_tol=1e-11)
        first = metadata["seconds"] if first is None else first
        correct = None if target is None else sum(x == y for x, y in zip(target, text, strict=True))
        if correct is not None:
            best = correct if best is None else max(best, correct)
        row = dict(metadata, worst_message=worst, correct=correct, exact_nine=True,
                   equivalent=correct is not None, reaches_98=correct is not None and correct >= 1007)
        readable += row["old4"] >= FLOOR
        records.append((row, text))
    if terminal["status"] in ("CAPPED", "ALL", "UNSAT"):
        assert total == terminal["distinct_texts"]
    records.sort(key=lambda item: (-item[0]["S"], item[0]["rank"]))
    r2 = select_r2(records[:20])
    r0 = records[0][0] if records else None
    gap = load(ROOT / rule["r2"]["path"])["margin_R0"]
    worst_cutoff = load(ROOT / rule["guarded_r0_cutoffs"]["path"])["cutoffs"]["worst_message"][packet["language"]]
    if r0 and (r0["old4"] < FLOOR or r0["worst_message"] < worst_cutoff or
               (len(records) > 1 and r0["S"]-records[1][0]["S"] <= gap)):
        r0 = None
    choices = dict(C1=r2 or r0, R2=r2, guarded_R0=r0)
    stats = load(result(tag, "word.json")) if result(tag, "word.json").exists() else {}
    return dict(native, cap=cap, certificates=len(records), readable=readable, best_correct=best,
                first_in_budget=first, status=native["status"], word_stats=stats, selections=choices,
                null_clean=(not readable and all(x is None for x in choices.values()))
                           if truth_case == NULL and native["status"] != "INCOMPLETE_CHILD" else None)


def pilot():
    rule = frozen()
    cap = rule["pilot_seconds"]
    before("STAGE1_START", cap+30)
    verify_pin(load(OUT / "STAGE0.json")["pilot_packet"]["packet"])
    call = practice_job("pilot_words", "pilot", cap, True)
    launch([call], continue_on_failure=True)
    checkpoint("PILOT_WORD_SEAL", outputs=seal("pilot_words"), native=pin(call[1][1]))
    word = grade("pilot_words", "pilot", "EN_a", cap, rule)
    success = (word.get("best_correct") or 0) >= rule["minimum_correct"]
    letter = None
    if not success:
        call = practice_job("pilot_letters", "pilot", cap, False)
        launch([call], continue_on_failure=True)
        checkpoint("PILOT_LETTER_SEAL", outputs=seal("pilot_letters"), native=pin(call[1][1]))
        letter = grade("pilot_letters", "pilot", "EN_a", cap, rule)
    checkpoint("STAGE1", status="PASS" if success else "STOP_POWER_CHECK",
               known=642, word=word, letter_only=letter, rule=pin(FROZEN))


def ranks():
    rule = frozen()
    assert load(OUT / "STAGE1.json")["status"] == "PASS"
    cap = rule["ranking_seconds"]
    before("STAGE2_START", 2*(cap+10))
    previous = load(PRIOR / "STAGE1.json")
    result_rows = {}
    for start in (0, 2):
        pair = CASES[start:start+2]
        launch([practice_job(f"rank_{case}", case, cap, True, "--wf-rank", numeric_answer(case))
                for case in pair], continue_on_failure=True)
        for case in pair:
            tag = f"rank_{case}"
            child = load(OUT / f"CHILD_{tag}.json") if (OUT / f"CHILD_{tag}.json").exists() else {}
            file = result(tag)
            data = [tuple(map(int, line.split())) for line in file.read_text().splitlines()] if file.exists() else []
            assert all(1 <= row[4] <= row[5] for row in data)
            old_cost = previous["cases"][case]["left_control"]["cost_bits"]
            cost = sum(math.log2(row[4]) for row in data)
            result_rows[case] = dict(old_letter_bits=old_cost, word_bits=cost if child.get("returncode") == 0 else None,
                                     partial_bits=cost, complete=child.get("returncode") == 0,
                                     choices=len(data), word_choices=sum(r[3] for r in data),
                                     fallback_choices=sum(1-r[3] for r in data),
                                     coverage=load(OUT / "STAGE0.json")["word_coverage"][case],
                                     path=pin(file) if file.exists() else None)
    checkpoint("STAGE2", status="DESCRIBED", cases=result_rows)


def panel():
    rule = frozen()
    assert load(OUT / "STAGE1.json")["status"] == "PASS"
    before("STAGE3_START", 5750)
    base = load(OUT / "INPUTS.json")["cases"]
    calls = []
    for tag, case, cap, words in rule["panel"]:
        verify_pin(base[case]["packet"])
        calls.append(practice_job(tag, case, cap, words))
    checkpoint("PANEL_RUNTIME_INPUTS", inputs={call[0]: pin(call[1][1]) for call in calls})
    # Pair like-length plants, then null with one letter control.
    for start in range(0, len(calls), 2):
        launch(calls[start:start+2], continue_on_failure=True)
    checkpoint("PANEL_SEAL", outputs={tag: seal(tag) for tag, *_ in rule["panel"]})
    grades = {tag: grade(tag, case, case, cap, rule) for tag, case, cap, _ in rule["panel"]}
    passing = {selector: sum(bool(grades[case]["selections"][selector] and
                                 grades[case]["selections"][selector]["reaches_98"]) for case in CASES)
               for selector in ("C1", "R2", "guarded_R0")}
    go = passing["C1"] >= 3 and grades[NULL]["null_clean"] is True
    checkpoint("STAGE3", status="PROPOSE_FRESH_GATE" if go else "PRACTICE_BENCHMARK_MISSED",
               grades=grades, passing=passing, null_clean=grades[NULL]["null_clean"],
               fresh_gate_handoff=go, owner_gate_credit=0)
    if go:
        handoff(rule)


def handoff(rule):
    checkpoint("HANDOFF", proposed_only=True, no_packets_made=True, seal_lane=3,
               recommendation="Freeze a fresh 3/8 L1249 synthetic gate before drawing four "
                              "unseen practice cases with matched shuffle controls, keep "
                              "answers separate, and use the same engine, C1 and 1800 s "
                              "budget with the owner 98% plus exact equivalence gate.",
               freeze=pin(FROZEN), practice=pin(OUT / "STAGE3.json"))
    if watchdog.elapsed() + rule["optional_seconds"] + 350 > watchdog.HARD:
        checkpoint("OPTIONAL", status="WITHHELD_AWAKE_TIME")
        return
    # Step 1410's quarter mask used per-message floors and totals 253. Apply
    # that exact mask to the two requested revealed practice plants.
    from wf1431_inputs import prefix_packet
    before("OPTIONAL_START", rule["optional_seconds"]+20)
    cap = rule["optional_seconds"]
    calls = []
    for case in ("EN_a", "fi0"):
        packet = load(packet_path(case))
        counts = [len(row)//4 for row in packet["ciphertext"]]
        assert sum(counts) == rule["optional_known"]
        tag = f"quarter_{case}"
        write(packet_path(tag), prefix_packet(packet, load(answer_path(case))["plaintext"], counts))
        calls.append(practice_job(tag, tag, cap, True))
    launch(calls, continue_on_failure=True)
    checkpoint("OPTIONAL_SEAL", outputs={tag: seal(tag) for tag, *_ in calls})
    checkpoint("OPTIONAL", status="DEVELOPMENT_ONLY",
               grades={f"quarter_{case}": grade(f"quarter_{case}", f"quarter_{case}", case, cap, rule)
                       for case in ("EN_a", "fi0")})


if __name__ == "__main__":
    watchdog.initialize()
    step = sys.argv[1]
    try:
        {"stage0": stage0, "freeze": freeze, "pilot": pilot, "ranks": ranks, "panel": panel}[step]()
    except Exception as error:
        checkpoint("BLOCKED_" + step.upper(), reason=f"{type(error).__name__}: {error}")
        raise
