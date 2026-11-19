"""Run the frozen guided W4 search on opened synthetic puzzle packets."""
from collections import Counter
from dataclasses import replace
import json
from pathlib import Path
from random import Random
import subprocess
import sys

from cl1466_engine import load_case
from lr1434_score import FLOOR, Model
from nm1399_run import encrypt
from sc1409_replay_io import native_input, pin, read, verify, write
from w4c1471_grade import replay, w4_physical
from w4c1471_inputs import encode_case
from w4g1486_engine import CONFLICTS, SEED
from w4g1486_replay import REPAIR, THRESHOLD, decision, pinned_file
from w4g1486_watch import GIB, Job, OUT, PYTHON, WORK, checkpoint, remaining, setup, supervise
from w4l1473_moves import RUNGS, move_type
from w4r1482_run import CASES, ENGLISH, LADDER, inputs, matching

BUDGET = 1200
LIMIT = 400
PILOT = {"A_en": ("A", 960), "new_en_C1": ("C", 944)}
NULL_SEEDS = (14860031, 14860032)
NULL_SOURCE = "A_en"
PANEL_ORDER = ("A_en", "new_en_C1", "C_en", "new_en_C2", "null_1", "new_en_A", "C_fi", "null_2")
ROOT_EXE = Path("generated/w4l1473/root_w4")


def enter(number, minimum=180):
    if remaining() < minimum:
        raise TimeoutError(f"Stage {number} needs {minimum} awake seconds, has {remaining():.1f}")
    checkpoint(f"STAGE{number}_START", status="STARTED")


def output(name):
    return WORK / "outputs" / f"{name}.json"


def stream_path(name):
    return output(name).with_suffix(".certificates.jsonl")


def run_jobs(jobs, slots=2):
    queue = iter(jobs)
    captures = {}

    def lane():
        for job in queue:
            receipt = yield job
            captures[job.name] = receipt
            file = output(job.name)
            checkpoint(f"CAPTURE_{job.name}", status="REAPED", child=receipt,
                       output=pin(file) if file.exists() else None,
                       stream=pin(stream_path(job.name)) if stream_path(job.name).exists() else None)

    supervise(**{f"worker{i}": lane() for i in range(slots)})
    return captures


def freeze():
    lineage = pinned_file(OUT / "LINEAGE_FREEZE.json", "origin/main")
    archive = read(OUT / "STAGE0.json")
    assert archive["status"] == "PASS"
    native = read(LADDER / "FREEZE.json")["native"]["root_w4"]
    assert Path(native["path"]) == ROOT_EXE
    verify(native)
    sources = [pin(Path("scripts") / f"w4g1486_{name}.py")
               for name in ("checks", "engine", "replay", "run", "watch")]
    checkpoint(
        "FREEZE", status="FROZEN_BEFORE_DEV", foundations=archive["tracked"], sources=sources,
        lineage=lineage, assets=archive["assets"], input_pins=archive["input_pins"], null_exporter=native,
        model="Frozen C1 S5 hidden-endpoint mean, complete registered alphabet, decimal double tables",
        sweep="Start from the highest-S5 legal certificate seen so far, earliest on ties. In each message "
              "do exactly one left-to-right then right-to-left sweep, immediately applying each coordinate "
              "change. Maximize total affected hidden-endpoint S5 terms. Keep the current letter on ties, "
              "otherwise use lowest letter among maximizers. Known letters are fixed.",
        phases="First hidden occurrence of each shared ciphertext-path emission, skipping already known "
               "edges. Use incumbent letter if target unavailable. Phase each existing one-hot emission and "
               "the implied glyph-at-reader bits or permutation literals. First position preference wins "
               "aliases; emission preference wins conflicts. Restore stale variables to original phase or "
               "clear override. Map new emissions after lazy expansion. Use only CaDiCaL phase hints.",
        restart="Add exactly one proved-key blocking clause per certificate, then continue incremental "
                "CaDiCaL solves under the frozen 240-conflict cap and 1482 decision cap "
                "max(12000, 2 * current variables). Keep learned clauses and the 1482 lazy exact replay.",
        seeds=dict(cadical=SEED, toy=14820007, null=list(NULL_SEEDS)), conflict_budget=CONFLICTS,
        budget_seconds=BUDGET, text_limit=LIMIT, workers=2, watchdog_gib=4, disk_floor_gib=6,
        pool="Keep all legal key certificates, score the distinct legal texts in encounter order with C1.",
        pilot_rungs_and_PR_bests=PILOT, pilot_rule=">=1007 on either or +30 on both",
        panel_rung="C", panel_cases=PANEL_ORDER, panel_rule=">=3/5 English C1 >=1007, C_fi exactly "
                    "1027, every available null C1 abstains with zero certificates above old4 floor",
        drop_order=["gate handoff", "null_2", "C_fi", "new_en_A"],
        null_definition="From A_en, independently shuffle each whole ciphertext message with original "
                        "glyph counts, accepting first permutation with no adjacent equal glyphs. "
                        "Keep crib, readers and other framing. Full rung C.",
    )


def ensure_frozen():
    pinned_file(OUT / "FREEZE.json", "origin/main")
    rule = read(OUT / "FREEZE.json")
    for item in (*rule["sources"], *rule["foundations"], *rule["assets"],
                 rule["lineage"], rule["null_exporter"]):
        verify(item)
    return rule


def stage1():
    rule = ensure_frozen()
    enter(1)
    # Only the supplied-key correctness child receives an opened answer.
    spec = inputs(include_answers=True)["C_en"]
    for item in rule["input_pins"]["C_en"].values():
        verify(item)
    tests = [
        Job("toys", 300, lambda start: [PYTHON, "-B", "scripts/w4g1486_checks.py", "toys",
                                      output("toys"), start + 298]),
        Job("roundtrip", 180, lambda start: [PYTHON, "-B", "scripts/w4g1486_checks.py", "roundtrip",
                                           output("roundtrip"), start + 178, spec["packet"], spec["C"],
                                           spec["answer"]]),
    ]
    try:
        children = run_jobs(tests)
        assert all(child["returncode"] == 0 and child["watchdog"] is None
                   for child in children.values()), children
        results = {job.name: read(output(job.name)) for job in tests}
        assert all(result["status"] == "PASS" for result in results.values())
    except (AssertionError, FileNotFoundError, RuntimeError) as error:
        checkpoint("STAGE1", status="CHECK_FAILED", error=str(error))
        raise
    checkpoint("STAGE1", status="PASS", **results)


def puzzle_job(name, packet, root, rung):
    return Job(name, BUDGET, lambda start: [
        PYTHON, "-B", "scripts/w4g1486_engine.py", packet, root, rung, output(name),
        start, start + BUDGET - .8, LIMIT, SEED,
    ])


def grade(name, packet, answer, rung, child):
    assert child["reaped"]
    case = load_case(packet)
    model = Model(case)
    planted = read(answer) if answer is not None else None
    truth = planted["plaintext"] if planted is not None else None
    if answer is not None:
        w4_physical(case.packet(), planted, truth, case.names, case.moves)
    path = output(name)
    capture = read(path) if path.exists() else {"status": "BEFORE_SNAPSHOT"}
    if truth is not None:
        assert capture["status"] not in {"UNSAT", "EXHAUSTED"} or capture.get("keys", 0)
    records, event_log, keys = {}, [], set()
    stream = stream_path(name)
    if stream.exists():
        with stream.open() as file:
            for line in file:
                try:
                    row = json.loads(line)
                except json.JSONDecodeError:
                    assert child["watchdog"] is not None and not line.endswith("\n"), name
                    break
                if row["seconds"] > child["budget_seconds"]:
                    continue
                replay(case, row, w4_physical)
                key = row["witness"]
                assert all(move_type(r) in RUNGS[rung] for r in key["T"])
                assert encrypt(case.packet(), key["q"], key["T"], key["plaintext"]) == case.ciphertext
                signature = tuple(key["q"]), tuple(map(tuple, key["T"]))
                assert signature not in keys
                keys.add(signature)
                digest = row["text_sha256"]
                records.setdefault(digest, row)
                score = model.score(key["plaintext"])
                assert score == row["S5"]
                correct = matching(truth, key["plaintext"]) if truth is not None else None
                event_log.append(dict(index=len(event_log)+1, seconds=row["seconds"], S5=score,
                                      best_S5=row["best_S5"], target_S5=row["target_S5"],
                                      target_edits=row["target_edits"], correct=correct, text_sha256=digest))
    if child["watchdog"] is None:
        assert len(keys) == capture["keys"] and len(records) == capture["texts"]
    selector, scores = decision(model, list(records.values()), truth)
    if selector["selected_sha256"] is not None:
        picked = records[selector["selected_sha256"]]["witness"]["plaintext"]
        selector["reencrypted_messages"] = len(case.ciphertext)
        selector["equivalent"] = truth is not None
        if truth is not None:
            selector["residual_positions"] = [[j, i] for j, (a, b) in enumerate(zip(truth, picked, strict=True), 1)
                                               for i, (x, y) in enumerate(zip(a, b, strict=True), 1) if x != y]
    trace = output(name).with_suffix(".scores.jsonl")
    with trace.open("x") as file:
        for row in event_log:
            file.write(json.dumps(row, separators=(",", ":")) + "\n")
    ranked = [row for row in event_log if row["correct"] is not None]
    best = max(ranked, key=lambda row: row["correct"], default=None)
    first, highest = (event_log[0], max(event_log, key=lambda row: row["S5"])) if event_log else (None, None)
    floor_count = sum(row["old4"] >= FLOOR for row in scores)
    null_silent = (selector["selected_sha256"] is None and not floor_count) if truth is None else None
    return dict(status=capture["status"], rung=rung, certificates=len(keys), distinct_texts=len(records),
                first_certificate_seconds=None if first is None else first["seconds"],
                first_raw_seconds=capture.get("first_raw_from_launch"),
                first=first, highest_S5=highest, best=best,
                best_correct=None if best is None else best["correct"], C1=selector,
                pass_98=(selector["correct"] or 0) >= THRESHOLD, null_silent=null_silent,
                old4_at_or_above_floor=floor_count, messages_reencrypted=len(keys)*len(case.ciphertext),
                phase_updates=capture.get("phase_updates", 0), solver_stats=capture.get("sat"),
                peak_rss_bytes=child["peak_rss_bytes"], watchdog=child["watchdog"],
                awake_seconds=child["awake_seconds"], trace=pin(trace),
                output=pin(path) if path.exists() else None)


def stage2():
    ensure_frozen()
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    enter(2, BUDGET + 180)
    specs = inputs()
    timings = run_jobs([puzzle_job("pilot_"+name, specs[name]["packet"], specs[name][rung], rung)
                        for name, (rung, _) in PILOT.items()])
    specs = inputs(include_answers=True)
    results = {name: grade("pilot_"+name, specs[name]["packet"], specs[name]["answer"], rung,
                           timings["pilot_"+name]) for name, (rung, _) in PILOT.items()}
    best = {name: results[name]["best_correct"] for name in PILOT}
    by_30 = all(best[name] is not None and best[name] >= reference+30
                for name, (_, reference) in PILOT.items())
    at_least_98 = any((value or 0) >= THRESHOLD for value in best.values())
    checkpoint("STAGE2", status="PASS" if by_30 or at_least_98 else "STOP_LOW_POWER", cases=results,
               at_least_1007=at_least_98, both_gain_30=by_30,
               differences={n: None if best[n] is None else best[n]-PILOT[n][1] for n in PILOT})


def prepare_nulls(packet, tags):
    original = load_case(packet)
    prep, specs, descriptors = [], {}, {}
    for tag in tags:
        seed = NULL_SEEDS[int(tag[-1])-1]
        rng = Random(seed)
        outputs, attempts = [], []
        for source in original.ciphertext:
            draw = list(source)
            for turn in range(1, 10001):
                rng.shuffle(draw)
                if draw != source and all(a != b for a, b in zip(draw, draw[1:])):
                    break
            else:
                raise ValueError(f"{tag}: 10,000 shuffles failed")
            assert Counter(draw) == Counter(source)
            outputs.append(draw)
            attempts.append(turn)
        case = replace(original, ciphertext=outputs)
        packet_path = WORK / "inputs" / f"{tag}.json"
        raw = packet_path.with_suffix(".root.txt")
        layout = packet_path.with_suffix(".readers.txt")
        root = packet_path.with_suffix(".root.json")
        write(packet_path, encode_case(case))
        lengths = [row.index(None) for row in case.crib]
        prefix = replace(case, crib=[row[:n] for row, n in zip(case.crib, lengths, strict=True)],
                         ciphertext=[row[:n] for row, n in zip(case.ciphertext, lengths, strict=True)])
        native_input(prefix, raw, 88)
        layout.write_text(" ".join(map(str, case.readers)) + "\n")
        prep.append(Job("root_"+tag, 90, lambda _, raw=raw, root=root, layout=layout:
                        [ROOT_EXE, raw, root, "root", layout]))
        specs[tag] = dict(packet=packet_path, C=root)
        descriptors[tag] = dict(seed=seed, attempts=attempts, packet=pin(packet_path), raw=pin(raw),
                                layout=pin(layout))
    timers = run_jobs(prep)
    for tag in tags:
        assert timers["root_"+tag]["returncode"] == 0
        root = specs[tag]["C"]
        descriptors[tag].update(root=pin(root), root_status=read(root)["status"])
        assert read(root)["status"] in ("UNSAT", "ROOT_COMPLETE")
    checkpoint("NULL_INPUTS", status="READY", source=pin(packet), nulls=descriptors, timing=timers)
    return specs


def archive_panel():
    archived = read(REPAIR / "STAGE3.json")["cases"]
    archived.update(read(REPAIR / "STAGE3_SUPPLEMENT.json")["cases"])
    return {name: {arm: {
        "certificates": archived[f"panel_{arm}_{name}"]["certificates"],
        "first_certificate_seconds": archived[f"panel_{arm}_{name}"]["first_certificate_from_launch"],
        "best": archived[f"panel_{arm}_{name}"]["best_correct"],
        "C1": (archived[f"panel_{arm}_{name}"]["C1"] or {}).get("correct"),
    } for arm in ("P", "PR", "control")} for name in CASES}


def stage3():
    ensure_frozen()
    enter(3)
    baseline = archive_panel()
    if read(OUT / "STAGE2.json")["status"] != "PASS":
        checkpoint("STAGE3", status="SKIPPED_PILOT_STOP", cases={}, archived=baseline, English_passes=None)
        return
    selected, omitted = list(PANEL_ORDER), []
    for drop in ("null_2", "C_fi", "new_en_A"):
        if remaining() < ((len(selected)+1)//2)*BUDGET + 360:
            selected.remove(drop)
            omitted.append(drop)
    if remaining() < ((len(selected)+1)//2)*BUDGET + 360:
        checkpoint("STAGE3", status="BLOCKED_AWAKE_LIMIT", cases={}, archived=baseline,
                   English_passes=None, omitted=omitted)
        return
    specs = inputs()
    nulls = [name for name in selected if name.startswith("null_")]
    specs.update(prepare_nulls(specs[NULL_SOURCE]["packet"], nulls))
    timers = run_jobs([puzzle_job("panel_"+name, specs[name]["packet"], specs[name]["C"], "C")
                       for name in selected])
    answers = inputs(include_answers=True)
    cases = {name: grade("panel_"+name, specs[name]["packet"], answers.get(name, {}).get("answer"),
                         "C", timers["panel_"+name]) for name in selected}
    english = sum(cases[name]["pass_98"] for name in ENGLISH if name in cases)
    finnish = cases.get("C_fi", {}).get("C1", {}).get("correct") == 1027
    silent = all(cases[tag]["null_silent"] for tag in nulls)
    checkpoint("STAGE3", status="PASS" if english >= 3 and finnish and silent else "FAIL",
               cases=cases, archived=baseline, English_passes=english, Finnish_exact=finnish,
               null_silent=silent, omitted=omitted)


if __name__ == "__main__":
    setup()
    {"freeze": freeze, "stage1": stage1, "stage2": stage2, "stage3": stage3}[sys.argv[1]]()
