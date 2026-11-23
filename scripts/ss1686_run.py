"""Freeze, supervise, and grade the step 1686 synthetic practice pipeline."""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys

from ft1578_runtime import (ROOT, Child, awake, environment, free_disk, interruptible,
                            pin, read, utc, verify, write)
from nj1606_common import grade
from ss1686_moves import (ITERATIONS, RANDOM_SEED, SMOOTH_CAP, SMOOTH_SEED, adapter, frequency,
                          load_native, load_ranks, prefix_hits, random_key, used_rows, write_native)

WORK = ROOT / "generated/smoothseed37_1686"
OUT = ROOT / "results/smoothseed37_1686_20261123"
SOURCE = ROOT.with_name("NoitaEyePuzzle")
ORIGIN = ROOT / "results/sealed37_1668_20261123/PACKETS.json"
ARCHIVE = ROOT / "results/anneal37_1680_20261123/STAGE0.json"
STOCK = ROOT / "results/split43_1665_20261123/FREEZE.json"
TIMER = WORK / "assets/deadline.dylib"
BINARY = WORK / "assets/native_round"
OPENED = ("en29", "fi0-960", "pilot-en-960", "pilot-en-random")
SEALED = ("en0-960", "en1-960", "en0-960-shuffle", "en1-960-shuffle")
RADIUS = 6
PINS = (8, 6, 4)
PIN_CAP = 120
CASE_CAP = 2400
RADIUS_CAP = 1920
STOCK_CAP = 1800
# Four full sequential 2400-second calls cannot fit the 75-minute stage.
OPENED_CAPS = dict(zip(OPENED, (360, 840, CASE_CAP, 540), strict=True))
FILES = ("ss1686_checks.py", "ss1686_moves.py", "ss1686_round.cpp", "ss1686_run.py",
         "ss1686_worker.py")
PARENT = ROOT / "generated/smoothseed37_1686/runs"


def git(*args):
    return subprocess.check_output(["git", *map(str, args)], cwd=ROOT, text=True, timeout=60).strip()


def committed(path):
    relative = path.relative_to(ROOT)
    revision = git("log", "-1", "--format=%H", "--", relative)
    assert revision and git("hash-object", relative) == git("rev-parse", f"{revision}:{relative}")
    return revision


def seal(paths, message):
    assert not git("diff", "--cached", "--name-only")
    git("add", "--", *paths)
    subprocess.run([sys.executable, "-B", "scripts/check_artifact_budget.py"], check=True, cwd=ROOT)
    git("diff", "--cached", "--check")
    git("commit", "-m", message)
    return committed(paths[-1])


def configure():
    for leaf in ("assets", "evaluator", "inputs", "runs", "tmp"):
        (WORK / leaf).mkdir(parents=True, exist_ok=True)
    (WORK / ".gitignore").write_text("*\n")
    (WORK / "evaluator").chmod(0o700)
    OUT.mkdir(parents=True, exist_ok=True)
    environment(WORK / "tmp")
    interruptible()


def checkpoint(name, **fields):
    start = read(OUT / "START.json")
    row = dict(utc=utc(), awake_seconds=round(awake() - start["start_awake"], 3), **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status"), row["awake_seconds"], flush=True)
    return row


def begin(stage):
    start = read(OUT / "START.json")
    current = awake()
    clock = start["start_awake"] if stage == 0 else current
    deadline = min(clock + start["stage_caps"][stage],
                   start["start_awake"] + start["hard_awake_seconds"] - 120)
    prior = read(OUT / f"STAGE{stage}_START.json") if stage == 2 else None
    if prior:
        deadline = min(deadline, prior["deadline_awake"])
    else:
        checkpoint(f"STAGE{stage}_START", status="RUNNING", deadline_awake=deadline,
                   free_bytes=free_disk())
    if current >= deadline:
        raise TimeoutError(f"Stage {stage} awake limit reached")
    return deadline


def require_before(end):
    if awake() >= end:
        raise TimeoutError("Stage deadline reached")


def exec_child(args):
    executable = shutil.which(str(args[0]))
    assert executable, args[0]
    os.execv(executable, [executable, *map(str, args[1:])])


def child(entry, args, label, cap, directory):
    if cap < 2:
        raise TimeoutError(f"Insufficient awake budget for {label}")
    log = directory / f"{label}.log"
    if log.exists():
        log = directory / f"{label}-{int(awake()*1000)}.log"
    worker = Child(entry, args, log, cap)
    try:
        while worker.result is None:
            worker.poll("threads" if worker.peak_threads > 1 else None)
            if worker.result is None:
                import time
                time.sleep(.25)
    finally:
        if worker.result is None:
            worker.poll("interrupted")
    timing = worker.result | dict(log=pin(log))
    print(label, timing["returncode"], timing["awake_seconds"], timing["watchdog"], flush=True)
    return timing


def external(command, label, cap, directory):
    return child("ss1686_run.py", ("exec", *command), label, cap, directory)


def check_child(timing):
    if timing["returncode"] or timing["watchdog"]:
        raise RuntimeError(f"Child unsuccessful: {timing}")


def copied(source, target, spec=None):
    if spec:
        verify(spec, source)
    shutil.copy2(source, target)
    return verify(spec, target) if spec else pin(target)


def input_paths(tag):
    return WORK / "inputs" / f"{tag}.packet.json", WORK / "inputs" / f"{tag}.root.json"


def answer_path(label):
    return WORK / "evaluator" / f"{label}.answer.json"


def staging(tag, origin):
    entry = origin["inputs"][tag]
    packet, root = input_paths(tag)
    return {name: copied(SOURCE / entry[name]["path"], target, entry[name])
            for name, target in (("packet", packet), ("root", root))} | {
                "language": entry["language"], "supplied": entry["supplied"]}


def answers(label, origin):
    spec = origin["answers"][label]
    return copied(SOURCE / spec["path"], answer_path(label), spec)


def root_export(packet_path, root_path, cap, directory):
    from cl1466_engine import load_case
    from cs1464_engine import prefix_packet
    from h43_1607_packets import DOMAIN_FIELDS

    packet = load_case(packet_path)
    packet.lm = str(WORK / "assets/lm_en.bin")
    packet.source_model = str(WORK / "assets/S_en.bin")
    prefix = directory / f"{packet_path.stem}.prefix.txt"
    export = directory / f"{packet_path.stem}.export.json"
    prefix_packet(packet, prefix, 90)
    check = child("nj1606_prepare.py", ("--export", WORK / "assets/root_export", prefix, export),
                  "export-" + packet_path.stem, cap, directory)
    check_child(check)
    raw = read(export)
    write(root_path, {k: raw[k] for k in DOMAIN_FIELDS})
    return check


def stage0():
    end = begin(0)
    original = read(ORIGIN)
    opened = {tag: staging(tag, original) for tag in ("pilot-en-960", "fi0-960")}
    checked = {label: answers(label, original) for label in ("pilot-en", "fi0")}
    frozen = read(STOCK)
    import pysolvers
    baseline = [verify(s) for s in frozen["scripts"]]
    baseline.extend([verify(frozen["historical_decoder"]),
                     verify(frozen["native_sat"], pysolvers.__file__)])
    bridge = original["dependencies"]["bridge"]
    copied(SOURCE / bridge["path"], TIMER, frozen["native_timer"])
    exporter = original["dependencies"]["exporter"]
    copied(SOURCE / exporter["path"], WORK / "assets/root_export", exporter)
    selector = [copied(SOURCE / s["path"], WORK / "assets" / Path(s["path"]).name, s)
                if s["path"].startswith("generated/") else verify(s)
                for s in original["dependencies"]["selector"]]

    archive = read(ARCHIVE)["origin"]
    packet_spec = archive["files"][2]
    verify(packet_spec, SOURCE / packet_spec["path"])
    legacy = read(SOURCE / packet_spec["path"])
    packet, root = input_paths("en29")
    write(packet, {k: legacy[k] for k in ("n", "a", "ciphertext", "crib")} | {
        "sites": legacy["readers"], "names": [], "moves": [[0, list(range(legacy["n"]))]],
        "lm": "-", "source_model": "-"})
    archive_base = SOURCE / "generated/tq1283/v2"
    old_truth = archive_base / "answers/p29_en_known75.json"
    old_warm = archive["files"][0]
    archived_warm = copied(SOURCE / old_warm["path"], WORK / "inputs/en29.archived.warm", old_warm)
    old_answer = read(old_truth)
    write(answer_path("en29"), old_answer["key"] | {"plaintext": old_answer["plaintext"]})
    checked["en29"] = pin(answer_path("en29"))
    root_timing = root_export(packet, root, min(120, end-awake()), WORK / "tmp")
    opened["en29"] = dict(packet=pin(packet), root=pin(root), language="en", supplied=766)
    timings = {"en29-root": root_timing}
    for tag, label in (("pilot-en-960", "pilot-en"), ("fi0-960", "fi0"), ("en29", "en29")):
        from nj1606_common import replay

        data = read(input_paths(tag)[0])
        raw = read(answer_path(label))
        truth = {field: raw[field] for field in ("q", "T", "plaintext")}
        assert prefix_hits(data, truth) == opened[tag]["supplied"]
        witness = replay(data, truth, "L1249")
        checked[tag + "-roundtrip"] = dict(supplied=opened[tag]["supplied"], **witness)
    require_before(end)
    timings["compile"] = external(
        ("clang++", "-O3", "-std=c++17", ROOT / "scripts/ss1686_round.cpp", "-o", BINARY),
        "compile", min(90, end-awake()), WORK / "tmp")
    check_child(timings["compile"])

    hashes = [pin(ROOT / "scripts" / name) for name in (*FILES, "rx1254_soft.py",
              "nh1266_soft.py", "tq1283_search.cpp", "sn1674_replay.py", "sn1674_worker.py",
              "sp1665_search.py", "cw1656_worker.py", "hp1668_run.py", "nj1606_common.py")]
    require_before(end)
    checkpoint("STAGE0", status="PASS", replay=checked, opened=opened, timings=timings,
               historical_warm=archived_warm, archive_packet=packet_spec,
               archive_answer=pin(old_truth), selector=selector)
    protocol = OUT / "FREEZE.json"
    write(protocol, dict(status="FROZEN_BEFORE_SEARCH", utc=utc(), scripts=hashes,
                         sources=dict(freeze=pin(STOCK), bridge=pin(TIMER), native=pin(BINARY),
                                      native_sat=baseline[-1], origin=pin(ORIGIN)),
                         smoother=dict(seed=SMOOTH_SEED, restart_seeds=list(range(SMOOTH_SEED, SMOOTH_SEED+3)),
                                       max_iterations=ITERATIONS, seconds=SMOOTH_CAP, rank_top=8,
                                       method="Unchanged 1266 forward/backward sweep and 1283 native menu"),
                         arms=dict(R=dict(radius=RADIUS, cap=RADIUS_CAP),
                                   P=dict(order=PINS, per_try_cap=PIN_CAP, fixed_rows_excluded=True)),
                         case_cap=CASE_CAP, opened_case_caps=OPENED_CAPS, random_seed=RANDOM_SEED,
                         stock_cap=STOCK_CAP,
                         order="P in 8/6/4 order until first replay, then independently R; accept the first arm replay",
                         acceptance="Check entire supplied prefix then step 1606 forward, decode, and reverse replay. "
                                    "Opened plants must score at least 1007/1027 with legal equivalence. "
                                    "Sealed English plants require 1027/1027; score first replay on each shuffle "
                                    "with frozen 1668 C1. Stock caps leave shuffles unresolved.",
                         stage2_gate="pilot-en and FI0 qualify; random pilot has no replay with both arms finished",
                         fit_scope="Synthetic packets only"))
    seal([*(ROOT / "scripts" / name for name in FILES), OUT / "START.json",
          OUT / "STAGE0_START.json", OUT / "STAGE0.json", protocol],
         "Freeze native 37-card smoother and legal prefix finishers")


def verify_pipeline():
    protocol = OUT / "FREEZE.json"
    committed(protocol)
    frozen = read(protocol)
    for spec in [*frozen["scripts"], *frozen["sources"].values()]:
        verify(spec)
    assert frozen["case_cap"] == CASE_CAP and frozen["opened_case_caps"] == OPENED_CAPS
    return frozen


def stage1():
    verify_pipeline()
    end = begin(1)
    destination = WORK / "runs/tiny.json"
    timing = child("ss1686_checks.py", (destination,), "tiny", end-awake(), WORK / "runs")
    result = read(destination)
    passed = timing["returncode"] == 0 and timing["watchdog"] is None and result and result["status"] == "PASS"
    checkpoint("STAGE1", status="PASS" if passed else "STOP", timing=timing, checks=result)
    return passed


def prepare_proposal(tag, path, end, directory, timings, random=False):
    packet = read(path)
    n, a = packet["n"], packet["a"]
    target = directory / "proposal.json"
    if random:
        key = random_key(packet)
        stats, ranks = None, []
    else:
        soft, warm, rank_file = (directory / name for name in ("soft.txt", "warm.txt", "rank.txt"))
        timings["smoother"] = child("ss1686_worker.py", ("smooth", path, soft, SMOOTH_CAP),
                                    "smoother", min(SMOOTH_CAP + 8, end-awake()), directory)
        check_child(timings["smoother"])
        for mode, output in (("round", warm), ("rank", rank_file)):
            timings[mode] = external((BINARY, "--" + mode, soft, output), mode,
                                     min(25, end-awake()), directory)
            check_child(timings[mode])
        stats = read(soft.with_suffix(".json"))
        key, ranks = load_native(warm, n, a), load_ranks(rank_file)
        assert [row["top"][0]["row"] for row in ranks] == key["T"]
    from fm1577_common import legal
    assert sorted(key["q"]) == list(range(n))
    assert all(legal(row, j, packet["sites"], "L1249", n) for j, row in enumerate(key["T"]))
    key.update(frequent=frequency(packet)[0], ranks=ranks, stats=stats,
               prefix_hits=prefix_hits(packet, key), random=random)
    write(target, key)
    return target


def opened_grade(tag, path, proposal_path, chosen, directory, end, timings):
    if tag == "pilot-en-random":
        return None
    label = tag.removesuffix("-960")
    guess, truth, packet = map(read, (proposal_path, answer_path(label), path))
    n, a = packet["n"], packet["a"]
    truth_path = directory / "evaluator-key.txt"
    true_ranks = directory / "evaluator-rank.txt"
    write_native(truth, truth_path)
    try:
        timings["grade_ranks"] = external((BINARY, "--rank", directory / "soft.txt", true_ranks,
                                           truth_path), "grade-ranks", min(25, end-awake()), directory)
        check_child(timings["grade_ranks"])
    finally:
        truth_path.unlink()
    ranks = load_ranks(true_ranks)
    used = used_rows(packet)
    wrong = [j for j in sorted(used) if guess["T"][j] != truth["T"][j]]
    all_wrong = [j for j in range(a) if guess["T"][j] != truth["T"][j]]
    assert all((rank["true_rank"] > 1) == (j in all_wrong) for j, rank in enumerate(ranks))
    wrong_ranks = {str(j): ranks[j]["true_rank"] for j in wrong}
    result = dict(used_rows=len(used), wrong_used_rows=wrong, wrong_all_rows=all_wrong,
                  true_ranks_wrong_used=wrong_ranks, true_ranks_wrong_all={
                      str(j): ranks[j]["true_rank"] for j in all_wrong},
                  mean_true_rank_wrong_used=(sum(wrong_ranks.values()) / len(wrong_ranks)
                                             if wrong_ranks else 1.0),
                  frequent_true_ranks={str(j): ranks[j]["true_rank"] for j in guess["frequent"][:8]},
                  proposed_reset_names_correct=sum(x == y for x, y in zip(guess["q"], truth["q"], strict=True)))
    if tag == "en29":
        warm = load_native(WORK / "inputs/en29.archived.warm", n, a)
        result.update(archived_proposal_exact=all(guess[k] == warm[k] for k in ("q", "T")),
                      historical_prefix_hits=prefix_hits(packet, warm))
    if chosen:
        witness = read(directory / f"{chosen}.json")["certificate"]["witness"]
        result["selected"] = compact_grade(packet, truth, witness)
    return result


def compact_grade(packet, truth, witness):
    result = grade(packet, truth, witness, "L1249")
    for k in ("reset_edits", "move_edits"):
        result.pop(k)
    return result


def call_arm(path, root, proposal, arm, width, name, cap, directory):
    output = directory / f"{name}.json"
    timing = child("ss1686_worker.py",
                   lambda started: ("finish", path, root, proposal, TIMER, STOCK, output,
                                    arm, width, started, cap, os.getpid()),
                   name, cap, directory)
    raw = read(output) or {}
    status = raw.get("status", "ERROR")
    if timing["watchdog"] == "time" and status in ("RUNNING", "TIME_CAP", "ERROR"):
        status = "TIME_CAP"
    elif timing["returncode"] or timing["watchdog"]:
        status = "ERROR"
    fields = ("elapsed", "build_seconds", "prefix_models", "suffix_clauses", "pins",
              "sat", "ordered")
    return dict(status=status, timing=timing, snapshot=pin(output) if raw else None,
                witness_seconds=(raw.get("certificate") or {}).get("seconds"),
                **{k: raw[k] for k in fields if k in raw})


def case_run(tag, path, root, directory, case_cap, stage_end, opened=False, random=False):
    began = awake()
    end = min(began + case_cap, stage_end)
    directory.mkdir(parents=True, exist_ok=True)
    timings, attempts = {}, {}
    checkpoint_path = directory / "decision.json"
    proposal = None
    selected = None
    error = None
    try:
        proposal = prepare_proposal(tag, path, end, directory, timings, random)
        for arm, width, limit in [*(("P", m, PIN_CAP) for m in PINS), ("R", RADIUS, RADIUS_CAP)]:
            name = f"{arm}{width}"
            cap = min(limit, end-awake())
            if cap < 2:
                attempts[name] = dict(status="NOT_RUN_STAGE_OR_CASE_TIME")
            elif arm == "P" and selected:
                attempts[name] = dict(status="SKIPPED_AFTER_PIN_REPLAY")
            else:
                attempts[name] = call_arm(path, root, proposal, arm, width, name, cap, directory)
                if attempts[name]["status"] == "REPLAY" and not selected:
                    selected = name
            write(checkpoint_path, dict(status="RUNNING", attempts=attempts,
                                        proposal=pin(proposal), selected=selected))
    except (TimeoutError, RuntimeError) as exc:
        error = str(exc)
    search_elapsed = awake() - began
    opened_checks = None
    if opened and proposal:
        opened_checks = opened_grade(tag, path, proposal, selected, directory, stage_end, timings)
    stats = read(proposal) if proposal else {}
    if selected:
        status = "REPLAY"
    elif error or any(row["status"] == "ERROR" for row in attempts.values()):
        status = "ERROR"
    elif any(row["status"] in ("TIME_CAP", "NOT_RUN_STAGE_OR_CASE_TIME") for row in attempts.values()):
        status = "TIME_CAP"
    else:
        status = "RESTRICTED_EXHAUSTED"
    result = dict(status=status, tag=tag, elapsed=search_elapsed, allowed_case_seconds=case_cap,
                  timings=timings, attempts=attempts, proposal=pin(proposal) if proposal else None,
                  selected=selected, prefix_hits=stats.get("prefix_hits"), smoother=stats.get("stats"),
                  opened_checks=opened_checks, error=error)
    write(checkpoint_path, result)
    print(tag, status, "elapsed", round(search_elapsed, 3), flush=True)
    return result


def stage2():
    verify_pipeline()
    end = begin(2)
    rows = {}
    for tag in OPENED:
        path, root = input_paths(tag.replace("pilot-en-random", "pilot-en-960"))
        rows[tag] = case_run(tag, path, root, PARENT / tag, OPENED_CAPS[tag], end,
                             opened=True, random=tag.endswith("random"))
        write(OUT / "STAGE2_PROGRESS.json", rows)
    def reads(tag):
        found = (rows[tag]["opened_checks"] or {}).get("selected") or {}
        return found.get("correct", 0) >= 1007 and found.get("ciphertext_equivalent")
    random = rows["pilot-en-random"]
    completed = bool(random["attempts"]) and all(row["status"] in ("RESTRICTED_EXHAUSTED",
                      "BASE_ROOT_UNSAT", "TIME_CAP") for row in random["attempts"].values())
    passed = bool(reads("pilot-en-960") and reads("fi0-960") and completed and random["selected"] is None)
    checkpoint("STAGE2", status="PASS" if passed else "DID_NOT_PASS", cases=rows)
    (OUT / "STAGE2_PROGRESS.json").unlink()
    return passed


def c1(path, snapshot, output, directory, end):
    timing = child("ss1686_run.py", ("c1", path, snapshot, output), output.stem,
                   min(30, end-awake()), directory)
    scored = read(output)
    return dict(status=scored["status"] if scored and not timing["returncode"] and
                not timing["watchdog"] else "C1_ERROR", timing=timing,
                receipt=pin(output) if scored else None, scores=scored)


def stock_shuffle(tag, directory, end):
    path, root = input_paths(tag)
    output = directory / "stock.json"
    clauses = directory / "stock-clauses.jsonl"
    cap = min(STOCK_CAP, end-awake()-32)
    if cap < 2:
        return dict(status="NOT_RUN_STAGE_TIME")
    timing = child("sn1674_worker.py",
                   lambda started: (path, root, STOCK, TIMER, output, clauses, started,
                                    cap, os.getpid(), 960), "stock", cap, directory)
    raw = read(output) or {}
    status = raw.get("status", "ERROR")
    if timing["watchdog"] == "time" and status in ("RUNNING", "TIME_CAP", "ERROR"):
        status = "TIME_CAP"
    elif timing["returncode"] or timing["watchdog"]:
        status = "ERROR"
    row = dict(status=status, timing=timing, snapshot=pin(output) if raw else None,
               clause_log=pin(clauses) if clauses.exists() else None,
               counters={k: raw[k] for k in ("root_total", "root_open", "prefix_models", "elapsed") if k in raw})
    if status == "REPLAY" and end-awake() > 2:
        row["selector"] = c1(path, output, directory / "stock-c1.json", directory, end)
    return row


def stage3(pass_stage2):
    if not pass_stage2:
        start = read(OUT / "START.json")
        checkpoint("STAGE3_START", status="SKIPPED", free_bytes=free_disk(),
                   remaining_awake_seconds=start["start_awake"]+12600-awake())
        return checkpoint("STAGE3", status="SKIPPED", reason="Opened Stage 2 gate did not pass")
    frozen = verify_pipeline()
    end = begin(3)
    original = read(ORIGIN)
    sealed = {tag: staging(tag, original) for tag in SEALED}
    policy = OUT / "SEALED_INPUTS.json"
    write(policy, dict(utc=utc(), decision="FROZEN_BEFORE_SEALED_SEARCH", inputs=sealed,
                       pipeline=pin(OUT / "FREEZE.json"), pilot=pin(OUT / "STAGE2.json"),
                       original_answer_commitments={x: original["answers"][x] for x in ("en0", "en1")},
                       case_cap=frozen["case_cap"], stock_cap=frozen["stock_cap"],
                       cap_policy="Individual ceilings clipped by the 4200-second stage clock; "
                                  "250s minimum reserve per later pipeline or stock call."))
    seal([OUT / "STAGE1_START.json", OUT / "STAGE1.json", OUT / "STAGE2_START.json",
          OUT / "STAGE2.json", OUT / "STAGE3_START.json", policy],
         "Commit the four blind 37-card English input hashes")
    rows = {}
    for index, tag in enumerate(SEALED):
        directory = PARENT / tag
        path, root = input_paths(tag)
        budget = max(0, min(CASE_CAP, end-awake() - 250*(len(SEALED)-1-index+2) - 90))
        rows[tag] = case_run(tag, path, root, directory, budget, end)
        chosen = rows[tag]["selected"]
        if tag.endswith("-shuffle") and chosen:
            rows[tag]["selector"] = c1(path, directory / f"{chosen}.json",
                                       directory / "pipeline-c1.json", directory, end)
        write(directory / "decision.json", rows[tag])
    for index, tag in enumerate(SEALED[-2:]):
        directory = PARENT / tag
        rows[tag]["stock"] = stock_shuffle(tag, directory, end-250*(1-index)-90)
        write(directory / "decision.json", rows[tag])
    decision = OUT / "SEALED_DECISIONS.json"
    write(decision, dict(utc=utc(), status="BLIND_DECISIONS", input_commit=committed(policy), cases=rows))
    decision_commit = seal([decision], "Seal English 37-card puzzle decisions before grading")
    loaded = read(decision)
    grades = {}
    for tag, row in loaded["cases"].items():
        path, _ = input_paths(tag)
        verify(sealed[tag]["packet"], path)
        if tag.endswith("-shuffle"):
            stock = row["stock"]
            stock_c1 = stock.get("selector", {}).get("status")
            pipeline_c1 = row.get("selector", {}).get("status")
            silent = (stock["status"] == "PREFIX_EXHAUSTED" or stock_c1 == "C1_ABSTAIN")
            grades[tag] = dict(silent=silent and pipeline_c1 not in ("C1_PICK", "C1_ERROR"),
                               stock=stock["status"], stock_c1=stock_c1, pipeline=row["status"],
                               pipeline_c1=pipeline_c1)
        elif row["selected"]:
            label = tag.removesuffix("-960")
            answers(label, original)
            witness = read(ROOT / verify(row["attempts"][row["selected"]]["snapshot"])["path"])
            grades[tag] = compact_grade(read(path), read(answer_path(label)),
                                        witness["certificate"]["witness"])
        else:
            grades[tag] = dict(status=row["status"])
    require_before(end)
    passed = all(grades[x].get("correct") == 1027 for x in SEALED[:2]) and all(
        grades[x]["silent"] for x in SEALED[2:])
    return checkpoint("STAGE3", status="PASS" if passed else "DID_NOT_PASS", grades=grades,
                      decision_commit=decision_commit)


def run():
    stage0()
    if not stage1():
        checkpoint("STAGE2", status="SKIPPED", reason="Tiny exact comparison did not pass")
        stage3(False)
        return
    stage3(stage2())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("run", "exec", "c1", "resume"))
    parser.add_argument("args", nargs=argparse.REMAINDER)
    cli = parser.parse_args()
    if cli.mode == "exec":
        exec_child(cli.args)
    elif cli.mode == "c1":
        from hp1668_run import select_case
        import hp1668_run
        hp1668_run.ASSETS = WORK / "assets"
        packet, snapshot, output = map(Path, cli.args)
        select_case(packet, snapshot, "en", output)
    else:
        configure()
        if cli.mode == "resume":
            earlier = read(OUT / "STAGE1.json")
            if (earlier is None and stage1()) or (earlier and earlier["status"] == "PASS"):
                stage3(stage2())
        else:
            run()
