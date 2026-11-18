"""Freeze, decode, and grade the step 1414 W4 practice packets."""
import ast
import collections
import hashlib
import itertools
import json
import math
import random
import re
import subprocess
import sys
import unicodedata

from lb1394_common import FLOOR, select_r2
from w4x1414_common import (
    BINARY, HARD, HW, LENGTHS, OUT, ROOT, TABLES, WORK, before, checkpoint, elapsed,
    load, physical, pin, planted, practice, run_children, verify_pin, write, write_packet,
)
from w4x1414_setup import GUARD, MOVES, R2, TAGS, native_job

PILOT = ("en0", "fi0")
PLANTS = TAGS[:-1]
MIN_CORRECT = 1007
CLOSEOUT = 180
SELECTION = {"R2": "Frozen top-20 consensus and 2% agreement with four-gram floor",
             "R0_guard": "Frozen top-S margin and floor, with the 1404 worst-message guard"}


def definitions(filename, names, namespace):
    """Reuse selected frozen functions without invoking their task controllers."""
    path = ROOT / "scripts" / filename
    nodes = [node for node in ast.parse(path.read_text()).body
             if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in names]
    assert {node.name for node in nodes} == set(names)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), "exec"), namespace)


def input_file(case, pct, cap):
    return WORK / "inputs" / f"{case}_{pct}_{cap}.txt"


def truth_file(case):
    return WORK / "inputs" / f"{case}.key"


def preserved_inputs():
    assert load(OUT / "STAGE1.json")["status"] == "PASS"
    frozen = load(OUT / "STAGE1.json")
    for field in ("binary", "materialized_source", "patch", "move_header"):
        verify_pin(frozen[field])
    for item in load(OUT / "STAGE0.json")["pins"]:
        if item["path"].startswith("generated/w4x1414/") or item["path"].startswith("scripts/"):
            verify_pin(item)


def regenerate(case, expected):
    import numpy as np

    body = next(book for book in load(ROOT / "results/heavymove_1321_20261111/RESERVATIONS.json")["books"]
                if book["id"] == expected["book"])["body"]
    source = HW / "books" / body["path"].split("/")[-1]
    source_pin = verify_pin(body, source)
    names = dict(ROOT=ROOT, G=HW, ABC="abcdefghijklmnopqrstuvwxyz ", L=LENGTHS,
                 NODES=[(2, [(0, 1, 2), (3, 4, 5, 6, 7, 8)]),
                        (5, [(3,), (4, 6, 7, 8), (5,)]),
                        (9, [(4,), (6, 7, 8)]), (20, [(6,), (7,), (8,)]),
                        (24, [(0,), (1,), (2,)])],
                 np=np, random=random, collections=collections, re=re, unicodedata=unicodedata,
                 read=load)
    definitions("tq1283_common.py", ("normalize", "readers", "defect", "encrypt"), names)
    definitions("tq1283_model.py", ("Union", "source"), names)
    definitions("hw1321_run.py", ("support", "legal", "fullrow", "wkey"), names)
    seed = expected["seed"]
    plaintext, offsets = names["source"](source.read_text(), seed)
    key, rejections = names["wkey"](seed + 10**13)
    assert (plaintext, offsets, key, rejections) == (
        expected["plaintext"], expected["draw_offsets"], expected["key"], expected["rejection_attempts"])
    return names["encrypt"](plaintext, key, 29), dict(
        seed=seed, source_id=expected["book"], source=source_pin,
        exact_generator_replay=True, move_list=pin(MOVES))


def freeze_plants():
    before("STAGE2_START")
    preserved_inputs()
    receipts = {}
    for case in TAGS:
        truth, provenance = planted(case)
        if case in ("en1", "fi1"):
            tag = f"w4_{case}"
            rebuilt, source = regenerate(case, load(HW / "answers" / f"{tag}.json"))
        else:
            rebuilt, source = None, None
        write(WORK / "inputs" / f"{case}.truth.json", truth)
        truth_file(case).write_text(" ".join(map(str, truth["q"] + sum(truth["T"], []))) + "\n")
        rungs = {}
        for pct in (75, 50):
            packet, old = practice(case, pct)
            if rebuilt is not None:
                assert rebuilt == packet["ciphertext"]
            assert len(physical(truth, packet)) == 1027
            path = WORK / "inputs" / f"{case}_{pct}.json"
            write(path, packet)
            configs = {("en0", 75): (600, 1200), ("fi0", 75): (600, 1200)}
            caps = configs.get((case, pct), (1200 if pct == 75 else 3600,))
            if case == "null":
                caps = (1800,) if pct == 50 else ()
            runtime = [pin(write_packet(input_file(case, pct, cap), packet, cap,
                                        tracker=truth_file(case) if case != "null" else "-"))
                       for cap in caps]
            rungs[pct] = dict(open_1377_input=old, packet=pin(path), runtime=runtime,
                              known=sum(x is not None for row in packet["crib"] for x in row))
        receipts[case] = dict(original_answer=provenance, answer=pin(WORK / "inputs" / f"{case}.truth.json"),
                              tracker=pin(truth_file(case)), rungs=rungs, generator_replay=source,
                              known_key_messages=9, known_key_characters=1027)
    comparisons = {}
    for case in PILOT:
        path = ROOT / f"results/emitbranch_1379_20261117/VERIFIED_s1_w4_{case}_p75.json"
        comparisons[case] = dict(previous=pin(path), emissions=load(path)["deepest_emissions"])
    checkpoint("PLANT_FREEZE", status="FROZEN_BEFORE_BLANK_START_DECODE", cases=receipts,
               binary=pin(BINARY), comparison=comparisons, selection=SELECTION,
               implementation=[pin(ROOT / f"scripts/{name}") for name in
                               ("w4x1414_run.py", "w4x1414_common.py", "tq1283_common.py",
                                "tq1283_model.py", "hw1321_run.py", "mc1383_run.py")],
               pilot=dict(cases=PILOT, budget=600, minimum_correct=MIN_CORRECT,
                          continue_if="1 R2 pass or both expanded planted paths deeper in emissions than 1379 and neither evicted"),
               main=dict(known75=1200, known50=3600, null50=1800, workers=2,
                         drop_order=[["fi1", 75], ["en1", 75], ["fi1", 50]],
                         success="3 of 4 per rule at 1007/1027 with legal all-nine replay plus unreadable 50% null"),
               native_options=["--w4"], beam_width=20000, experiment="frequent",
               truth_observation="Truth only informs logging on development plants. The null receives no truth path.",
               owner_gate_eligibility=False)


def committed_freeze():
    freeze = OUT / "PLANT_FREEZE.json"
    data = subprocess.check_output(["git", "show", f"HEAD:{freeze.relative_to(ROOT)}"],
                                   cwd=ROOT, timeout=20)
    assert data == freeze.read_bytes(), "Commit the practice freeze before decoding"
    frozen = load(freeze)
    for item in frozen["implementation"]:
        verify_pin(item)
    verify_pin(frozen["binary"])
    return frozen


def select_and_grade(packet, truth, rows, top):
    from numpy import frombuffer, memmap, uint8

    r2 = select_r2([(row, text) for row, text, _ in top[:20]])
    policy = load(R2)
    guard_rule = load(GUARD)
    cutoffs = load(ROOT / guard_rule["thresholds"]["path"])["cutoffs"]["worst_message"]
    namespace = dict(np=__import__("numpy"), ALPHABET=27)
    definitions("gd1404_guard.py", ("features", "gram_indices", "allows"), namespace)
    table4 = memmap(TABLES / f"lm_{packet['language']}.bin", dtype="<f8", mode="r")
    table5 = memmap(TABLES / f"S_{packet['language']}.bin", dtype="<f8", mode="r")
    namespace["table"] = lambda language, order: table4
    known = [[x is not None for x in body] for body in packet["crib"]]
    assert len(top) == min(20, len(rows))
    r0 = None
    gap = top[0][0]["S"] - top[1][0]["S"] if len(top) >= 2 else None
    guard_quality = None
    if top and (gap is None or gap > policy["margin_R0"]) and top[0][0]["old4"] >= FLOOR:
        row, text, witness = top[0]
        quality = namespace["features"](frombuffer(text, dtype=uint8), known, packet["language"], ("worst_message",))
        assert math.isclose(quality["four_gram"], row["old4"], rel_tol=0, abs_tol=1e-10)
        guard_quality = quality["worst_message"]
        if namespace["allows"]("worst_message", cutoffs, quality, packet["language"], known):
            r0 = row

    # Independently score and replay every witness either selection rule can return.
    evaluated = {}
    for row, text, witness in top:
        assert text == physical(witness, packet)
        assert witness["S_unknown_mean"] == row["S"]
        for order, table, name in ((4, table4, "old4"), (5, table5, "S")):
            offset = 0
            score = 0
            count = 0
            for body in known:
                line = frombuffer(text[offset:offset+len(body)], dtype=uint8)
                values = table[namespace["gram_indices"](line, order)]
                score += sum(float(value) for value, known_char in zip(values, body) if not known_char)
                count += body.count(False)
                offset += len(body)
            assert math.isclose(score / max(1, count), row[name], rel_tol=0, abs_tol=1e-10)
        differences = [[message, pos] for message, (a, b) in enumerate(
            zip(witness["plaintext"], truth["plaintext"], strict=True), 1)
            for pos, (x, y) in enumerate(zip(a, b, strict=True), 1) if x != y]
        evaluated[row["rank"]] = dict(rank=row["rank"], correct=len(text)-len(differences),
                                      residual_coordinates=differences, same_ciphertext=True,
                                      replayed_messages=9, S=row["S"], old4=row["old4"],
                                      seconds=row["seconds"], text_sha256=row["text_sha256"])
    return dict(R2=evaluated[r2["rank"]] if r2 else None,
                R0_guard=evaluated[r0["rank"]] if r0 else None, R0_gap=gap,
                R0_guard_worst=guard_quality, top_witnesses_replayed=len(evaluated))


def grade(case, pct, cap):
    tag = f"{case}_{pct}_{cap}"
    path = WORK / "outputs" / f"{tag}.json"
    native = load(path)
    observation = load(path.with_suffix(".json.w4.json"))
    assert native["status"] in {"CAPPED", "ALL", "UNSAT", "BEAM_EXHAUSTED"}
    stream = path.with_suffix(".json.alltexts.jsonl")
    meta = path.with_suffix(".json.certificates.jsonl")
    files = [pin(path), pin(path.with_suffix(".json.w4.json")), pin(path.with_suffix(".json.expansions.jsonl")),
             pin(path.with_suffix(".json.observation.json")), pin(path.with_suffix(".json.texts.jsonl"))]
    files.extend(pin(p) for p in (meta, stream) if p.exists())
    checkpoint(f"SEAL_{tag}", artifacts=files, input=pin(input_file(case, pct, cap)))
    packet = load(WORK / "inputs" / f"{case}_{pct}.json")
    truth = load(WORK / "inputs" / f"{case}.truth.json")
    planted_text = physical(truth, packet)
    rows = [json.loads(line) for line in meta.open()] if meta.exists() else []
    assert len(rows) == native["distinct_texts"]
    assert [item["rank"] for item in rows] == list(range(1, len(rows)+1))
    top_ids = {r["rank"] for r in sorted(rows, key=lambda item: (-item["S"], item["rank"]))[:20]}
    best = None
    top = []
    if rows:
        with stream.open() as witnesses:
            for row, line in zip(rows, witnesses, strict=True):
                witness = json.loads(line)["witness"]
                text = bytes(itertools.chain.from_iterable(witness["plaintext"]))
                assert len(text) == len(planted_text) == 1027
                assert hashlib.sha256(text).hexdigest() == row["text_sha256"]
                if row["rank"] in top_ids:
                    top.append((row, text, witness))
                correct = sum(x == y for x, y in zip(text, planted_text, strict=True))
                if best is None or best[0] < correct:
                    best = correct, witness, row
        assert best is not None
        assert physical(best[1], packet) == bytes(itertools.chain.from_iterable(best[1]["plaintext"]))
    top.sort(key=lambda item: (-item[0]["S"], item[0]["rank"]))
    selections = select_and_grade(packet, truth, rows, top)
    floor_hits = sum(row["old4"] >= FLOOR for row in rows)
    native_elapsed = native["elapsed_seconds"]
    return checkpoint(f"GRADE_{tag}", case=case, known_percent=pct, budget=cap, status=native["status"],
                      nodes=native["nodes"], nodes_per_second=native["nodes"]/native_elapsed,
                      seconds=native_elapsed, root_seconds=native["root_seconds"],
                      rss=native["peak_rss_bytes"], beam_pruned=native["beam_pruned"],
                      frontier_peak=native["frontier_peak"], scored_enqueues=native["scored_enqueues"],
                      first_certificate_seconds=(native["first_certificate_seconds"] if rows else None),
                      certificates=len(rows), certified_keys=native["certified_completions"],
                      best_correct=best[0] if best else None, best_certificate_ordinal=best[2]["rank"] if best else None,
                      old4_floor_hits=floor_hits, selections=selections, path=observation,
                      null_unreadable=(floor_hits == 0 if case == "null" else None),
                      all_texts_native_physically_replayed=True)


def wave(cases, pct, cap, deadline):
    freeze = committed_freeze()
    jobs = []
    for case in cases:
        name = f"{case}_{pct}_{cap}"
        path = input_file(case, pct, cap)
        spec = next(p for p in freeze["cases"][case]["rungs"][str(pct)]["runtime"]
                    if p["path"] == str(path.relative_to(ROOT)))
        verify_pin(spec)
        if case != "null":
            verify_pin(freeze["cases"][case]["tracker"])
        jobs.append(native_job(name, path, cap, flags=("--w4",)))
    run_children(jobs, deadline)
    return [grade(case, pct, cap) for case in cases]


def pilot():
    before("PILOT_START", 620)
    freeze = committed_freeze()
    grades = wave(PILOT, 75, 600, HARD - CLOSEOUT)
    cert = any(row["selections"]["R2"] and row["selections"]["R2"]["correct"] >= MIN_CORRECT for row in grades)
    deeper = {
        row["case"]: row["path"]["planted_expanded_emissions"] > freeze["comparison"][row["case"]]["emissions"]
        and row["path"]["evicted_depth"] < 0 for row in grades
    }
    decision = cert or all(deeper.values())
    checkpoint("STAGE2", status="GO" if decision else "STOP", R2_pilot_pass=cert,
               depth_and_no_eviction=deeper, rows=grades)
    if not decision:
        checkpoint("STAGE3", status="SKIPPED_PILOT_RULE", reason="No R2 pass and the depth condition failed.", rows=[])


def main():
    before("STAGE3_START")
    assert load(OUT / "STAGE2.json")["status"] == "GO"
    scheduled = {75: list(PLANTS), 50: list(PLANTS)}
    dropped = []
    for case, pct in (("fi1", 75), ("en1", 75), ("fi1", 50)):
        duration = 1200 * math.ceil(len(scheduled[75])/2) + 3600 * math.ceil(len(scheduled[50])/2) + 1800
        if elapsed() + duration + 72 + CLOSEOUT < HARD:
            break
        scheduled[pct].remove(case)
        dropped.append([case, pct])
    checkpoint("MAIN_SCHEDULE", scheduled=scheduled, dropped=dropped)
    results = []
    for pct, cap in ((75, 1200), (50, 3600)):
        todo = scheduled[pct]
        for i in range(0, len(todo), 2):
            results.extend(wave(todo[i:i+2], pct, cap, HARD - CLOSEOUT))
            checkpoint("STAGE3_PROGRESS", rows=results)
    [null] = wave(("null",), 50, 1800, HARD - CLOSEOUT)
    results.append(null)
    summary = {}
    for pct in (75, 50):
        summary[pct] = {}
        for rule in SELECTION:
            passing = [row["case"] for row in results if row["known_percent"] == pct and row["case"] != "null"
                       and row["selections"][rule] and row["selections"][rule]["correct"] >= MIN_CORRECT]
            summary[pct][rule] = dict(passing=passing, success=len(passing) >= 3 and null["null_unreadable"])
    checkpoint("STAGE3", status="COMPLETE", rows=results, rungs=summary, dropped=dropped,
               null50_unreadable=null["null_unreadable"])


if __name__ == "__main__":
    {"freeze": freeze_plants, "pilot": pilot, "main": main}[sys.argv[1]]()
