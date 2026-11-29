"""Run, seal and independently grade the step-2054 synthetic hole ladder."""

import argparse
from datetime import datetime
import os
from pathlib import Path
from random import Random
import subprocess
import time

from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write
import dh2050_run as prior
from dr2012_model import CELLS, MIN_CORRECT, N, SPACE, corpus, draw, legal, replay, support, trace
from sz1996_practice import digest

OUT = ROOT / "results/holecost_2054_20261129"
WORK = OUT / "generated"
REPAIRED = os.environ.get("DH2054_REPAIRED") == "1"
BUILD = WORK / ("build_repaired" if REPAIRED else "build")
OLD = prior.OUT
TAGS = prior.TAGS
RUNGS = (16, 24, 32)
SEED_ROOT = "2026-11-29/noita-practice/step-2054/holecost/ea71cf55"
MODELS = [OLD / f"generated/{lang}.lm" for lang in ("en", "fi")]
environment(WORK / "tmp")


def elapsed():
    clock = read(OUT / "START.json")
    initial = (datetime.fromisoformat(clock["anchor_utc"]) -
               datetime.fromisoformat(clock["start_utc"])).total_seconds()
    anchor = clock["anchor_awake"]
    if awake() >= anchor:
        return initial + awake() - anchor
    return (datetime.fromisoformat(utc()) -
            datetime.fromisoformat(clock["start_utc"])).total_seconds()


def deadline(stage):
    clock = read(OUT / "START.json")
    overall = 12600 - elapsed() - 120
    if "restart_deadline_awake" in clock:
        overall = min(overall if elapsed() < 12600 else float("inf"),
                      clock["restart_deadline_awake"] - awake() - 120)
    if stage == 0:
        overall = min(overall, 1500 - elapsed())
    if stage == 1:
        checkpoint = read(OUT / "STAGE1_START.json")
        if checkpoint:
            overall = min(overall, 2700 - (elapsed() - checkpoint["awake_s"]))
    return awake() + overall


def check(stage):
    if awake() >= deadline(stage):
        raise TimeoutError(f"Stage {stage} reached its awake budget")


def checkpoint(name, **data):
    row = {"utc": utc(), "awake_s": round(elapsed(), 3), **data}
    write(OUT / f"{name}.json", row)
    print(name, row.get("status", ""), row["awake_s"], flush=True)
    return row


def commands(reader):
    return [str(BUILD / reader), *map(str, MODELS)]


def old_case(tag, h):
    name = f"{tag}-h{h}"
    grade = read(OLD / "STAGE1.json")["rows"][name]
    seal = read(OLD / "STAGE1_PLANTS_SEAL.json")["cases"][name]
    for pinning in (grade["answer"], seal["input"], seal["output"]):
        verify(pinning)
    case = read(ROOT / grade["answer"]["path"])
    assert digest(case) == seal["answer_sha256"]
    return case, seal


def decoded(reader, glyphs, key):
    packet = prior.wire(glyphs, key["physical"], key["advance"], 0, 0, 0, -1, key)
    return subprocess.check_output(commands(reader), input=packet.encode(), timeout=15)


def archive_run(tag):
    check(0)
    _, seal = old_case(tag, 8)
    lines = (ROOT / seal["input"]["path"]).read_text().splitlines(keepends=True)
    fields = lines[0].split()
    fields[-1] = str(deadline(0))
    lines[0] = " ".join(fields) + "\n"
    stem = WORK / ("archive" if tag == "en1" else f"archive-{tag}")
    incoming = stem.with_suffix(".in")
    incoming.write_text("".join(lines))
    with incoming.open() as source, stem.with_suffix(".out").open("w") as out, stem.with_suffix(".log").open("w") as log:
        subprocess.run(commands("dh2050-v1"), stdin=source, stdout=out, stderr=log,
                       check=True, timeout=max(1, deadline(0) - awake()))


def stage0(tag="en1"):
    check(0)
    old_freeze = read(OLD / "FREEZE.json")
    pinned = next(row for row in old_freeze["builds"] if row["path"].endswith("/dh2050-v1"))
    rebuilt = verify(pinned, BUILD / "dh2050-v1")
    for model, spec in zip(MODELS, old_freeze["inputs"][-2:], strict=True):
        verify(spec, model)
    case, seal = old_case(tag, 8)
    stem = WORK / ("archive" if tag == "en1" else f"archive-{tag}")
    fresh = stem.with_suffix(".out")
    archived = ROOT / seal["output"]["path"]
    rec_stat, rec_keys = prior.unpack(archived.read_text(), 1)
    new_stat, new_keys = prior.unpack(fresh.read_text(), 1)
    assert rec_keys and new_keys, "The archived and repeated searches must both find legal keys"
    decodes = []
    for candidates in (rec_keys, new_keys):
        key = candidates[-1]["key"]
        text = trace(key, case["glyphs"])
        replay(key, text, case["glyphs"])
        assert text == case["plain"]
        decodes.append(decoded("dh2050-v1", case["glyphs"], key))
    assert decodes[0] == decodes[1]
    (WORK / "archive.decode").write_bytes(decodes[1])
    archived_records = [{k: v for k, v in entry.items() if k != "time"} for entry in rec_keys]
    new_records = [{k: v for k, v in entry.items() if k != "time"} for entry in new_keys]
    cpu_only = [archived.read_text(), fresh.read_text()]
    for text in cpu_only:
        assert text.endswith("\n")
    cpu_only = [prior.timeless(text).splitlines() for text in cpu_only]
    for lines in cpu_only:
        fields = lines[-1].split()
        assert fields[0] == "holes"
        lines[-1] = " ".join(fields[:-2])
    checkpoint("STAGE0", status="READ_REPRODUCED",
               sheet=tag, archived=seal["output"], rebuilt=rebuilt, input=pin(stem.with_suffix(".in")),
               output=pin(fresh), decoded=pin(WORK / "archive.decode"), read=CELLS,
               decoded_bytes_equal=True, selected_key_equal=new_keys[-1]["key"] == rec_keys[-1]["key"],
               transcript_equal_except_cpu=cpu_only[0] == cpu_only[1],
               witness_stream_equal_except_cpu=archived_records == new_records,
               archive_stats=rec_stat, repeated_stats=new_stat,
               duplicate_check=read(OUT / "LEDGER.json")["duplicate_check"])


def task(name, case, deck, seed, role, budget, stage, known=False):
    directory = WORK / f"stage{stage}"
    directory.mkdir(exist_ok=True)
    check(stage)
    text = prior.wire(case["glyphs"], deck, 1, budget, seed, deadline(stage), 2 if known else 1)
    if known:
        text += " ".join(map(str, [case["key"]["sites"][SPACE], *case["key"]["row"]])) + "\n"
    incoming = directory / f"{name}.in"
    incoming.write_text(text)
    return dict(name=name, role=role, case=case, deck=deck, known=known, budget=budget,
                input=incoming, output=incoming.with_suffix(".out"), log=incoming.with_suffix(".log"))


def run(stage, tasks, reader):
    pending = iter(tasks)
    active = {}
    def launch():
        job = next(pending, None)
        if job is None or awake() >= deadline(stage):
            return
        with job["input"].open() as source, job["output"].open("w") as out, job["log"].open("w") as log:
            active[subprocess.Popen(commands(reader), stdin=source, stdout=out, stderr=log,
                                    cwd=WORK)] = job

    try:
        for _ in range(2):
            launch()
        while active:
            if awake() >= deadline(stage) + 3:
                break
            for worker, job in list(active.items()):
                rc = worker.poll()
                if rc is None:
                    continue
                del active[worker]
                if rc:
                    raise RuntimeError(f'{job["name"]} exited {rc}: {job["log"].read_text()[-500:]}')
                stats, _ = prior.unpack(job["output"].read_text(), 1)
                job["stats"] = stats
                print(job["name"], stats["cpu_s"], stats["witnesses"],
                      stats["exact_replay_depth"], flush=True)
                launch()
            if active:
                time.sleep(0.5)
    finally:
        for worker in active:
            worker.terminate()
            try:
                worker.wait(timeout=3)
            except subprocess.TimeoutExpired:
                worker.kill()
                worker.wait()


def seal(name, tasks):
    rows = {}
    for job in tasks:
        row = dict(input=pin(job["input"]), answer_sha256=digest(job["case"]),
                   holes=[i for i, g in enumerate(job["deck"]) if g == -1])
        if "stats" in job:
            row.update(output=pin(job["output"]), log=pin(job["log"]))
        rows[job["name"]] = row
    checkpoint(name, status="SEALED_BEFORE_GRADING", cases=rows)
    return rows


def grade(jobs, seals, stage, profile=False):
    rows = {}
    for job in jobs:
        name, case, deck = job["name"], job["case"], job["deck"]
        receipt = seals[name]
        assert digest(case) == receipt["answer_sha256"]
        assert receipt["holes"] == [i for i, card in enumerate(deck) if card == -1]
        row = rows[name] = dict(role=job["role"], move_supplied=job["known"], budget=job["budget"],
                                hole_positions=receipt["holes"], legal_key=False, read=False)
        if "stats" not in job:
            row.update(outcome="UNRUN_AWAKE_LIMIT")
            continue
        verify(receipt["output"])
        stats, keys = prior.unpack(job["output"].read_text(), 1)
        row.update(stats, legal_key=bool(keys), replayed_bodies=0)
        assert stats["holes"] == len(receipt["holes"])
        if profile:
            fields = job["log"].read_text().splitlines()[-1].split()
            assert fields[0] == "profile"
            lm, overlap = map(float, fields[1:])
            binding = stats["binding_cpu_s"] - overlap
            scoring = lm + stats["projection_cpu_s"]
            row.update(binding_cpu_s_exclusive=binding, scoring_cpu_s=scoring,
                       search_cpu_s=stats["cpu_s"] - scoring - binding)
        else:
            fields = job["log"].read_text().splitlines()[-1].split()
            if fields[0] == "prefix":
                names = ("prefix_tests", "prefix_cache_hits", "prefix_refuted", "prefix_limited")
                row.update(zip(names, map(int, fields[1:-1]), strict=True))
                row["prefix_cpu_s"] = float(fields[-1])
        previous_score = -float("inf")
        for entry in keys:
            key = entry["key"]
            assert legal(key) and support(key) == entry["width"] and entry["score"] > previous_score
            assert 0 <= entry["time"] <= job["budget"]
            previous_score = entry["score"]
            assert all(g < 0 or g == k for g, k in zip(deck, key["physical"], strict=True))
            if job["known"]:
                assert key["row"] == case["key"]["row"] and key["sites"][SPACE] == case["key"]["sites"][SPACE]
            text = trace(key, case["glyphs"])
            replay(key, text, case["glyphs"])
        if job["role"] == "plant":
            replay(case["key"], case["plain"], case["glyphs"])
            row["planted_move_size"] = support(case["key"])
        if keys:
            selected = WORK / f"stage{stage}" / f"{name}.selected.json"
            write(selected, dict(key=key, plaintext=text))
            row.update(replayed_bodies=9, move_size_found=support(key), selected=pin(selected),
                       cpu_to_first_legal=keys[0]["time"])
            if job["role"] == "plant":
                differences = [[b, i, expected, got]
                               for b, (expected_body, found_body) in
                               enumerate(zip(case["plain"], text, strict=True))
                               for i, (expected, got) in enumerate(zip(expected_body, found_body, strict=True))
                               if expected != got]
                correct = CELLS - len(differences)
                row.update(read=correct >= MIN_CORRECT, correct_chars=correct,
                           replay_equivalent_differences=differences)
        capped = stats["cpu_s"] >= job["budget"] or stats["awake_cap"]
        row["outcome"] = ("READ" if row["read"] else "LEGAL_KEY" if keys else
                          "CAPPED" if capped else "KEYLESS")
    return rows


def stage1():
    assert read(OUT / "STAGE0.json")["decoded_bytes_equal"]
    check(1)
    old_freeze = read(OLD / "FREEZE.json")
    start = checkpoint("STAGE1_START", status="RUNNING", supplied_budget=300, withheld_budget=600,
                       decision_rule={"0_or_1": "binding", "2": "both_binding_first", "3_or_4": "move"},
                       paired_seed="Archived h16 search seed in each diagnostic arm",
                       nested_masks="First 12 positions of the frozen 2050 per-sheet hole draw",
                       diagnostic_build=pin(BUILD / "dh2054-diagnostic"))
    jobs = []
    for known in (True, False):
        for tag in TAGS:
            case, archived = old_case(tag, 16)
            h = 16 if known else 12
            plan = old_freeze["cohort"]["stage1"][tag]
            deck, holes, _ = prior.partial_deck(case, plan, h)
            assert set(holes) <= set(archived["holes"])
            if known:
                assert holes == archived["holes"]
            jobs.append(task(f"{tag}-h{h}", case, deck, archived["seed"], "plant",
                             300 if known else 600, 1, known))
    run(1, jobs, "dh2054-diagnostic")
    sealed = seal("STAGE1_SEAL", jobs)
    rows = grade(jobs, sealed, 1, profile=True)
    given = sum(rows[f"{tag}-h16"]["read"] for tag in TAGS)
    wall = "move" if given >= 3 else "binding" if given <= 1 else "both_binding_first"
    complete = all("stats" in job and not job["stats"]["awake_cap"] for job in jobs)
    checkpoint("STAGE1", status="COMPLETE" if complete else "AWAKE_LIMIT", rows=rows,
               supplied_reads=given, wall=wall if complete else None,
               diagnostic_awake_s=round(elapsed() - start["awake_s"], 3))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("archive_run", "stage0", "stage1"))
    parser.add_argument("--tag", choices=TAGS, default="en1")
    args = parser.parse_args()
    if args.action == "stage1":
        stage1()
    else:
        globals()[args.action](args.tag)
