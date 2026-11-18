"""Timed synthetic Noita puzzle replays for step 1393."""
import concurrent.futures
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import threading
import time

import nc1392_run as prior

ROOT = prior.ROOT
WORK = ROOT / "generated/nc1393"
RECEIPTS = ROOT / "results/nodecost2_1393_20261117"
if replay := os.environ.get("NC1393_REPLAY_ROOT"):
    replay_dir = Path(replay).resolve()
    if not replay_dir.is_relative_to(WORK / "replays") or replay_dir == WORK / "replays":
        raise ValueError("Replay directories must be under generated/nc1393/replays")
    WORK = replay_dir / "bulk"
    RECEIPTS = replay_dir / "receipts"
FRESH = prior.FRESH
FREEZE = prior.FREEZE
read = prior.read
write = prior.write
awake = prior.awake
utc = prior.utc
pin = prior.frozen.pin
assert_pin = prior.assert_pin
LOCK = threading.Lock()
HARD = 12600
START = RECEIPTS / "START.json"

os.environ.update(TMPDIR=str(WORK / "tmp"), TEMP=str(WORK / "tmp"),
                  TMP=str(WORK / "tmp"), XDG_CACHE_HOME=str(WORK / "cache"),
                  CLANG_MODULE_CACHE_PATH=str(WORK / "cache/clang"))


def elapsed():
    return awake() - read(START)["start_awake"]


def log(name, **fields):
    with LOCK, (RECEIPTS / f"{name}.jsonl").open("a") as stream:
        stream.write(json.dumps(dict(utc=utc(), awake_seconds=elapsed(), **fields)) + "\n")


def checkpoint(stage, **fields):
    write(RECEIPTS / f"{stage}.json", dict(utc=utc(), awake_seconds=elapsed(), **fields))


def out(tag, suffix=""):
    return WORK / "outputs" / f"{tag}.json{suffix}"


def timed(tag, argv, watchdog, deadline=HARD):
    free = shutil.disk_usage(WORK).free
    log("CLOCK", stage=f"before_{tag}", free_bytes=free)
    if free < 6 * 2**30:
        raise RuntimeError(f"Disk below 6 GiB before {tag}: {free}")
    if elapsed() + watchdog > deadline:
        raise RuntimeError(f"Insufficient awake time for {tag}")
    started = awake()
    expired = False
    argv = list(map(str, argv))
    with (WORK / "tmp" / f"{tag}.log").open("w") as stream:
        child = subprocess.Popen(argv, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT, start_new_session=True)
        log("CHILDREN", event="launch", tag=tag, pid=child.pid, watchdog=watchdog, args=argv)
        try:
            while child.poll() is None:
                remaining = watchdog - (awake() - started)
                if remaining <= 0:
                    expired = True
                    os.killpg(child.pid, signal.SIGKILL)
                    break
                try:
                    child.wait(timeout=min(1, remaining))
                except subprocess.TimeoutExpired:
                    continue
        finally:
            if child.poll() is None:
                os.killpg(child.pid, signal.SIGKILL)
            child.wait()
    result = dict(tag=tag, returncode=child.returncode, seconds=awake() - started,
                  watchdog=expired, pid=child.pid)
    log("CHILDREN", event="reap", **result)
    if child.returncode:
        raise RuntimeError(f"{result}: {(WORK / 'tmp' / f'{tag}.log').read_text()[-3000:]}")
    return result


def packet(tag, source, seconds, limit=None, tracker=None, first=False):
    header, *body = source.read_text().splitlines()
    fields = header.split()
    fields[3] = str(seconds)
    if first:
        fields[4] = "1"
    if limit is not None or tracker is not None:
        # Last line: truth-tracking path, expansion cap, branch order.
        options = body[-1].split()
        assert len(options) == 3, options
        if limit is not None:
            options[1] = str(limit)
        if tracker is not None:
            options[0] = str(tracker)
        body[-1] = " ".join(options)
    path = WORK / "inputs" / f"{tag}.txt"
    path.write_text("\n".join([" ".join(fields), *body]) + "\n")
    return path


def compare(log_a, log_b):
    digest = hashlib.sha256()
    rows = 0
    with log_a.open("rb") as actual, log_b.open("rb") as expected:
        for line in actual:
            if not line.endswith(b"\n"):
                break
            rows += 1
            if line != expected.readline():
                raise ValueError(f"Branch record mismatch at index {rows} in {log_a.name}")
            digest.update(line)
    if not rows:
        raise ValueError(f"Insufficient complete records in {log_a.name}: {rows}")
    return dict(records=rows, sha256=digest.hexdigest())


def stage0():
    log("CLOCK", stage="before_stage0")
    freeze = read(FREEZE)
    replay = read(prior.FAIR / "REPRODUCE.json")
    frozen_receipt = read(prior.FRESH_RECEIPTS / "PIN_CHECK.json")
    checked = [assert_pin(frozen_receipt["freeze"])]
    checked += [assert_pin(p) for p in (
        freeze["binary"], freeze["source"], freeze["adapter"], freeze["rule"],
        freeze["runner"], freeze["source_scope"], *freeze["tables"], *replay["sources"],
    )]
    first = read(prior.FAIR / "SEAL_OFF_REPLAY_en0.json")["files"]
    reference = ROOT / first[0]["path"]
    history = next(p for p in first if p["path"].endswith(".expansions.jsonl"))
    checked += [assert_pin(first[0]), assert_pin(history)]
    inp = packet("reference", reference, 300)
    child = timed("reference", [prior.BASE, inp, out("reference")], 308, deadline=480)
    replay_check = compare(out("reference", ".expansions.jsonl"), ROOT / history["path"])
    checkpoint("STAGE0", status="PASS", verified_pins=checked, history=history,
               child=child, result=read(out("reference"))["status"], prefix=replay_check)


def solve(tag, binary, source, seconds, *, limit=None, tracker=None, first=False,
          args=(), deadline=HARD):
    path = packet(tag, source, seconds, limit=limit, tracker=tracker, first=first)
    child = timed(tag, [binary, path, out(tag), *args], seconds + 12, deadline)
    result = read(out(tag))
    fields = ("status", "nodes", "expanded", "branch_nodes", "elapsed_seconds",
              "distinct_texts", "first_certificate_seconds", "maximum_depth", "beam_pruned",
              "scored_enqueues", "trace_queries", "peak_rss_bytes")
    summary = {key: result[key] for key in fields}
    summary.update(input=pin(path), child=child, nodes_per_second=result["nodes"] / result["elapsed_seconds"])
    checkpoint("RUN_" + tag, **summary)
    return summary


def parallel(jobs):
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        futures = {key: pool.submit(job) for key, job in jobs.items()}
        return {key: future.result() for key, future in futures.items()}


def build(kind):
    source = WORK / f"{kind}.cpp"
    replacement = source.with_suffix(".cpp.tmp")
    patch = ROOT / "scripts" / f"nc1393_{kind}.patch"
    frozen_source = ROOT / assert_pin(read(FREEZE)["source"])["path"]
    timed(f"patch_{kind}", ["patch", "-s", "-o", replacement, frozen_source, "-i", patch], 10)
    replacement.replace(source)
    binary = WORK / kind
    timed(f"build_{kind}", ["clang++", "-O3", "-std=c++17", "-Wno-deprecated-declarations",
                             "-I", ROOT / "scripts", source, "-o", binary], 60)
    checkpoint("BUILD_" + kind, binary=pin(binary), patch=pin(patch), source=pin(source),
               headers=[pin(ROOT / "scripts" / f"nc1393_{kind}.h")])
    return binary


def build_trace():
    log("CLOCK", stage="before_build_trace")
    return build("trace")


def fresh_inputs():
    receipt = prior.FRESH_RECEIPTS
    scope = read(receipt / "SEALED_INPUTS.json")["rows"]
    checked = [assert_pin(p) for row in scope for p in (row["input"], row.get("answer")) if p]
    return checked


def tracker_for(case):
    truth = read(FRESH / "answers" / f"{case}.json")
    prior.frozen.verify(truth, prior.frozen.parse(FRESH / "inputs" / f"{case}.txt"))
    path = WORK / "inputs" / f"truth_{case}.txt"
    path.write_text(" ".join(map(str, truth["q"] + sum(truth["T"], []))) + "\n")
    return path


def trace_prefix():
    assert read(RECEIPTS / "STAGE0.json")["status"] == "PASS"
    log("CLOCK", stage="before_trace_prefix")
    stage0_receipt = read(RECEIPTS / "STAGE0.json")
    binary = assert_pin(read(RECEIPTS / "BUILD_trace.json")["binary"])
    run = solve("trace_reference", ROOT / binary["path"], WORK / "inputs/reference.txt", 300)
    check = compare(out("trace_reference", ".expansions.jsonl"), ROOT / stage0_receipt["history"]["path"])
    checkpoint("TRACE_PREFIX", status="PASS", prefix=check, run=run)


def trace_against_fresh_history(tag, case):
    trial = out(tag, ".expansions.jsonl")
    seal = read(prior.FRESH_RECEIPTS / f"SEAL_{case}.json")
    history = next(p for p in seal["files"] if p["path"].endswith(".expansions.jsonl"))
    expected = ROOT / assert_pin(history)["path"]
    rows = 0
    with trial.open("rb") as left, expected.open("rb") as right:
        for a in left:
            if not a.endswith(b"\n"):
                break
            b = right.readline()
            if not b:
                break
            # The tracing flag only changes the truth bit in legacy branch logs.
            if a.replace(b'"truth":1', b'"truth":0') != b:
                raise ValueError(f"{case}: branch record {rows + 1} differs")
            rows += 1
    assert rows
    return dict(records=rows, historical=history)


def traces():
    from nc1393_trace_report import summarize

    log("CLOCK", stage="before_traces")
    assert read(RECEIPTS / "TRACE_PREFIX.json")["status"] == "PASS"
    checked = fresh_inputs()
    binary = WORK / "trace"
    trackers = {case: tracker_for(case) for case in ("en0", "en1", "fi0", "fi1")}

    def trace_call(case, seconds):
        return solve(f"trace_{case}", binary, FRESH / "inputs" / f"{case}.txt", seconds,
                     tracker=trackers[case])

    runs = {}
    for pair in (("en0", "en1"), ("fi1", "fi0")):
        runs.update(parallel({case: lambda case=case: trace_call(case, 300 if case == "fi0" else 600)
                              for case in pair}))
    for case, run in runs.items():
        tag = f"trace_{case}"
        trace = summarize(out(tag, ".nc.tsv"))
        assert trace["last"]["node"] == run["nodes"]
        assert trace["prunes"] == run["beam_pruned"]
        trace["alive_at_cap"] = run["status"] == "CAPPED" and bool(
            trace["full_frontier"]["count"] or (
                trace["last"]["interrupted"] and trace["last"]["full_consistent"]))
        trace["alive_at_cap_basis"] = ("frontier" if trace["full_frontier"]["count"]
                                      else "interrupted_node" if trace["alive_at_cap"] else None)
        trace["normalized_prefix"] = trace_against_fresh_history(tag, case)
        checkpoint("TRACE_" + case, **trace, run=run)
    control = grade("trace_fi0", "fi0", runs["fi0"])
    checkpoint("TRACES", status="PASS", cases=list(runs), verified_inputs=checked,
               control_correct=control["correct"], control_readable=control["selected"] is not None)


def first_certificate(tag):
    return next(prior.records(out(tag, ".certificates.jsonl")), None)



def historical_cap():
    """Extend a queued-key observation to the archived cap when all later pops are deeper."""
    proofs = {}
    for case in ("en0", "en1", "fi1"):
        trace = read(RECEIPTS / f"TRACE_{case}.json")
        seal = read(prior.FRESH_RECEIPTS / f"SEAL_{case}.json")
        history = ROOT / trace["normalized_prefix"]["historical"]["path"]
        raw_pin = next(p for p in seal["files"] if p["path"].endswith(f"/{case}.json"))
        counters = read(ROOT / assert_pin(raw_pin)["path"])
        branches = list(prior.records(history))
        assert counters["nodes"] in (len(branches), len(branches) + 1)
        assert all(branch["node"] == i for i, branch in enumerate(branches, 1))
        if counters["beam_pruned"] or counters["scored_enqueues"]:
            proofs[case] = dict(queued_through_last_complete_archived_node=None)
            continue
        for sample in reversed(trace["samples"]):
            queued = sample["full_frontier"]
            if not queued["count"] or sample["node"] > trace["normalized_prefix"]["records"]:
                continue
            minimum = min(branch["depth"] for branch in branches[sample["node"] - 1:])
            if minimum > queued["depth"]:
                proofs[case] = dict(queued_through_last_complete_archived_node=True,
                                    start_sample=sample, min_later_expansion_depth=minimum,
                                    last_complete_archived_node=len(branches),
                                    archived_node_at_cap=counters["nodes"],
                                    no_prunes=True, all_priorities_equal=True)
                break
        else:
            proofs[case] = dict(queued_through_last_complete_archived_node=None)
    checkpoint("HISTORICAL_CAP", cases=proofs)

def oracles():
    log("CLOCK", stage="before_oracles")
    assert read(RECEIPTS / "TRACES.json")["status"] == "PASS"
    historical_cap()
    binary = WORK / "trace"
    runs = {}
    skipped = []
    for k in (2, 8, 1, 4):
        if k in (1, 4) and elapsed() + (624 if k == 1 else 312) > 3300:
            skipped.append(k)
            continue

        def rung(case):
            tag = f"oracle_{case}_k{k}"
            run = solve(tag, binary, FRESH / "inputs" / f"{case}.txt", 300,
                        tracker=WORK / "inputs" / f"truth_{case}.txt", first=True,
                        args=("--nc-oracle", k))
            first = first_certificate(tag)
            if first:
                packet_data = prior.frozen.parse(FRESH / "inputs" / f"{case}.txt")
                truth = read(FRESH / "answers" / f"{case}.json")
                witness = next(prior.records(out(tag, ".texts.jsonl")))["witness"]
                prior.frozen.verify(witness, packet_data)
                a, b = (prior.frozen.flat(w["plaintext"]) for w in (truth, witness))
                run["first_certificate_correct"] = sum(x == y for x, y in zip(a, b, strict=True))
                run["first_certificate"] = first
            return run

        for case, run in parallel({case: lambda case=case: rung(case) for case in ("en1", "en0")}).items():
            runs.setdefault(case, {})[k] = run
        checkpoint("ORACLES", status="IN_PROGRESS", runs=runs, skipped=skipped)

    # "First few" uses the smaller mandatory intervention, two binary decisions.
    early = all(
        (row := read(RECEIPTS / f"TRACE_{case}.json"))["last"]["row_departure"]
        and row["last"]["row_departure"]["depth"] <= 2
        and runs[case][8]["distinct_texts"] > 0
        and all(runs[case][k]["distinct_texts"] == 0 for k in (1, 2, 4))
        for case in ("en0", "en1")
    ) if not skipped else False
    checkpoint("ORACLES", status="PASS", runs=runs, skipped=skipped, early_close=early,
               oracle="Follow planted side of first k binary decisions; stop at first certificate")
    return runs


def gate_branches(tag, baseline, expansions):
    result = read(out(tag))
    assert result["status"] == "NODE_LIMIT" and result["expanded"] == expansions
    expected = []
    actual = []
    for path, destination in ((baseline, expected), (out(tag, ".expansions.jsonl"), actual)):
        with path.open("rb") as stream:
            for line in stream:
                if not line.endswith(b"\n"):
                    break
                if json.loads(line)["node"] > expansions:
                    break
                destination.append(line)
    assert actual and len(actual) == len(expected), (tag, len(actual), len(expected))
    for index, (a, b) in enumerate(zip(actual, expected, strict=True), 1):
        assert a == b, (tag, index)
    return dict(expansions=expansions, branch_records=len(actual),
                sha256=hashlib.sha256(b"".join(actual)).hexdigest())


def stage2():
    log("CLOCK", stage="before_stage2")
    assert read(RECEIPTS / "ORACLES.json")["status"] == "PASS"
    if read(RECEIPTS / "ORACLES.json")["early_close"]:
        checkpoint("STAGE2", status="SKIPPED_EARLY_CLOSE")
        return
    first = read(prior.FAIR / "SEAL_OFF_REPLAY_en0.json")["files"]
    reference = ROOT / first[0]["path"]
    history = next(ROOT / p["path"] for p in first if p["path"].endswith(".expansions.jsonl"))
    en1 = FRESH / "inputs/en1.txt"
    fi0 = FRESH / "inputs/fi0.txt"
    profile = read(RECEIPTS / "TRACE_en1.json")["seconds_by_routine"]
    checkpoint("FAST_METHOD", profile_en1=profile,
               summary="The candidate compresses the legal move rows, avoids repeated matching work, and uses inverse domains to find the same composition supports.",
               row_union="Test required moved cells plus explicit changed targets. Restore each baseline cell if any surviving row leaves it fixed.",
               matching="Explore each destination once per augmenting path and preserve row-size order. Alternating cycles give the same feasible arc union for any perfect matching.",
               composition="An F choice intersects C through B exactly when it belongs to the inverse B union over C. Reductions keep the original order.")
    audit_source = ROOT / "scripts/nc1393_fast_audit.cpp"
    audit_binary = WORK / "fast_audit"
    timed("build_fast_audit", ["clang++", "-O3", "-std=c++17", audit_source, "-o", audit_binary], 60)
    audit = timed("fast_audit", [audit_binary], 30)
    checkpoint("FAST_AUDIT", source=pin(audit_source), child=audit,
               cases=read(WORK / "tmp/fast_audit.log"))
    fast = build("fast")
    expansions = 20000
    gate_en1_seconds = min(3000, int(HARD - elapsed() - 6280))
    assert gate_en1_seconds > 0

    def trial_chain():
        runs = {}
        for case, source, seconds in (("en1", en1, gate_en1_seconds), ("dev_en0", reference, 1300)):
            runs[case] = solve("fast_" + case, fast, source, seconds, limit=expansions)
        runs["fi0"] = solve("fast_fi0", fast, fi0, 300, first=True)
        return runs

    runs = parallel(dict(
        baseline=lambda: solve("frozen_en1", prior.BASE, en1, gate_en1_seconds, limit=expansions),
        fast=trial_chain,
    ))
    speedup = runs["fast"]["en1"]["nodes_per_second"] / runs["baseline"]["nodes_per_second"]
    checks = {}
    try:
        assert runs["baseline"]["status"] == "NODE_LIMIT"
        checks["en1"] = gate_branches("fast_en1", out("frozen_en1", ".expansions.jsonl"), expansions)
        suffix = ".observation.json"
        frozen_order, fast_order = (read(out(tag, suffix))["sequence_sha256"]
                                    for tag in ("frozen_en1", "fast_en1"))
        assert frozen_order == fast_order
        checks["en1"]["domain_depth_sha256"] = fast_order
        checks["en1"]["archived_baseline"] = trace_against_fresh_history("frozen_en1", "en1")
        checks["dev_en0"] = gate_branches("fast_dev_en0", history, expansions)
        seal = read(prior.FRESH_RECEIPTS / "SEAL_fi0.json")
        cert_pin = next(p for p in seal["files"] if p["path"].endswith(".certificates.jsonl"))
        expected = next(prior.records(ROOT / assert_pin(cert_pin)["path"]))
        first_fast = first_certificate("fast_fi0")
        assert first_fast
        assert {k: v for k, v in first_fast.items() if k != "seconds"} == {
            k: v for k, v in expected.items() if k != "seconds"}
        witness = next(prior.records(out("fast_fi0", ".texts.jsonl")))["witness"]
        prior.frozen.verify(witness, prior.frozen.parse(fi0))
        assert hashlib.sha256(prior.frozen.flat(witness["plaintext"])).hexdigest() == first_fast["text_sha256"]
        checks["fi0"] = dict(first_certificate=first_fast, expected=expected, reencrypted=True)
    except (AssertionError, ValueError) as error:
        checkpoint("STAGE2", status="REJECTED_CORRECTNESS", kept=False, checks=checks, runs=runs,
                   speedup=speedup, error=str(error) or "An exact comparison failed")
        return
    kept = speedup >= 2
    checkpoint("STAGE2", status="KEPT" if kept else "REJECTED_SPEED", kept=kept,
               checks=checks, runs=runs, speedup=speedup, executable=pin(fast if kept else prior.BASE))


def grade(run_tag, case, run):
    import numpy as np

    frozen = prior.frozen
    ciphertext = frozen.parse(FRESH / "inputs" / f"{case}.txt")
    retained = list(prior.records(out(run_tag, ".texts.jsonl")))
    metadata = list(prior.records(out(run_tag, ".certificates.jsonl")))
    count = run["distinct_texts"]
    assert len(metadata) == count and len(retained) == min(1000, count)
    assert [row["rank"] for row in metadata] == list(range(1, count + 1))
    assert len({row["text_sha256"] for row in metadata}) == count
    top = sorted(metadata, key=lambda row: -row["S"])[:1000]
    assert [row["rank"] for row in top] == [row["rank"] for row in retained]
    raw = [frozen.flat(row["witness"]["plaintext"]) for row in retained]
    texts = np.array([list(body) for body in raw], dtype=np.uint8).reshape((-1, 1027))
    scores = np.array([row["witness"]["S_unknown_mean"] for row in retained])
    old = frozen.batchscore(texts, ciphertext, 4) if count else np.array([])
    if count:
        for row, body in zip(retained, raw, strict=True):
            frozen.verify(row["witness"], ciphertext)
            assert hashlib.sha256(body).hexdigest() == metadata[row["rank"] - 1]["text_sha256"]
        assert np.max(np.abs(scores - frozen.batchscore(texts, ciphertext, 5))) < 1e-10
        assert np.max(np.abs(scores - np.array([row["S"] for row in top]))) < 1e-10
        assert np.max(np.abs(old - np.array([row["old4"] for row in top]))) < 1e-10
    choice = frozen.applyrule("R2", texts, scores, old)
    result = dict(run=run, case=case, rule=read(FREEZE)["rule"],
                  retained=len(retained), readable_certificates=sum(r["old4"] >= frozen.FLOOR for r in metadata),
                  r2="return" if choice is not None else "abstain", correct=None,
                  selected=None, passes=False if not case.startswith("null") else None)
    if choice is not None:
        row = retained[choice]
        recovered = row["witness"]
        path = WORK / "outputs" / f"{run_tag}_R2_RETURNED.json"
        write(path, recovered)
        result["selected"] = dict(witness=pin(path), exact_all_nine_reencryption=True,
                                  score4=float(old[choice]), score5=float(scores[choice]),
                                  discovery_rank=row["rank"],
                                  text_sha256=hashlib.sha256(raw[choice]).hexdigest())
    if case.startswith("null"):
        result["null_clean"] = choice is None
    else:
        planted = read(FRESH / "answers" / f"{case}.json")
        frozen.verify(planted, ciphertext)
        if choice is not None:
            differences = [i for i, (x, y) in enumerate(zip(
                frozen.flat(planted["plaintext"]), raw[choice], strict=True)) if x != y]
            result.update(correct=1027 - len(differences), certified_residuals=differences,
                          passes=1027 - len(differences) >= 1007,
                          ciphertext_sha256=hashlib.sha256(frozen.flat(ciphertext["ciphertext"])).hexdigest())
    checkpoint("GRADE_" + run_tag, **result)
    return result


def stage3():
    log("CLOCK", stage="before_stage3")
    stage2_result = read(RECEIPTS / "STAGE2.json")
    if stage2_result["status"] == "SKIPPED_EARLY_CLOSE":
        checkpoint("STAGE3", status="SKIPPED_EARLY_CLOSE")
        return
    freeze = read(FREEZE)
    binary = ROOT / assert_pin(stage2_result.get("executable", freeze["binary"]))["path"]
    long_triggers = [case for case in ("en0", "en1")
                     if read(RECEIPTS / f"TRACE_{case}.json")["alive_at_cap"]]
    long_run = bool(long_triggers or stage2_result["kept"])
    grades = {}

    def batch(cases, seconds):
        log("CLOCK", stage=f"before_decodes_{seconds}", cases=cases)

        def decision_blind_call(case):
            tag = f"decode_{case}_{seconds}"
            run = solve(tag, binary, FRESH / "inputs" / f"{case}.txt", seconds)
            return tag, case, run

        args = parallel({case: lambda case=case: decision_blind_call(case) for case in cases})
        for tag, case, run in args.values():
            grades[tag] = grade(tag, case, run)
        checkpoint("STAGE3", status="IN_PROGRESS", rows=grades, long_triggers=long_triggers,
                   kept_fast=stage2_result["kept"], executable=pin(binary))

    batch(("en0", "en1"), 1200)
    batch(("fi1", "null_en0"), 1200)
    if long_run:
        batch(("en0", "en1"), 3600)
    null_clean = grades["decode_null_en0_1200"]["null_clean"]
    english = [tag for tag, row in grades.items() if row["case"].startswith("en") and row["passes"]]
    handoff = bool(english and grades["decode_fi1_1200"]["passes"] and null_clean)
    checkpoint("STAGE3", status="COMPLETE", rows=grades, long_triggers=long_triggers,
               kept_fast=stage2_result["kept"], executable=pin(binary),
               any_readable=any(row["selected"] is not None for row in grades.values()),
               handoff_eligible=handoff, qualifying_english=english, null_clean=null_clean)
    if handoff:
        (RECEIPTS / "HANDOFF.md").write_text(
            "# Fresh 7/16 gate handoff\n\n"
            "Freeze this exact binary and R2 before generating two new English and two new Finnish "
            "29-card L1249 plants with blank names, supplied readers, and 449 of 1,027 characters "
            "known. Use a 3,600-second measured awake search budget per case and the same budget "
            "for the matched null, using the frozen suffix shuffle that preserves the supplied prefixes. "
            "The demonstrated null check used 1,200 seconds. "
            "Hold the branch order, scoring tables, 256 MiB frontier, R2, and legality checks fixed. "
            "Seal outputs before revealing the answers. Apply the owner's existing three-of-four "
            "98% and proven-equivalence gate with independent all-nine re-encryption. "
            "Use the [tested binary](STAGE3.json), [build](BUILD_fast.json), "
            "and [verified scoring and R2 pins](STAGE0.json).\n"
        )


def decode_audit():
    stage = read(RECEIPTS / "STAGE3.json")
    assert stage["status"] == "COMPLETE"
    suffix = ".expansions.jsonl"
    summaries = {}
    for case in ("en0", "en1"):
        tag = f"decode_{case}_3600"
        if tag not in stage["rows"]:
            continue
        short = out(f"decode_{case}_1200", suffix)
        long = out(tag, suffix)
        first = first_certificate(tag)
        item = dict(short_prefix=compare(short, long), first_certificate=first)
        if first:
            truth = read(FRESH / "answers" / f"{case}.json")
            prior.frozen.verify(truth, prior.frozen.parse(FRESH / "inputs" / f"{case}.txt"))
            truth_digest = hashlib.sha256(prior.frozen.flat(truth["plaintext"])).hexdigest()
            item["first_certificate_matches_plant"] = first["text_sha256"] == truth_digest
        summaries[case] = item
    checkpoint("DECODE_AUDIT", status="PASS", english=summaries)


if __name__ == "__main__":
    if sys.argv[1] == "stage0" and not START.exists():
        for path in (RECEIPTS, *(WORK / name for name in ("inputs", "outputs", "tmp", "cache"))):
            path.mkdir(parents=True, exist_ok=True)
        (ROOT / "generated/nc1393/.gitignore").write_text("*\n")
        started = (dt.datetime.fromisoformat(sys.argv[2]).replace(tzinfo=dt.timezone.utc)
                   if len(sys.argv) > 2 else dt.datetime.now(dt.timezone.utc))
        offset = (dt.datetime.now(dt.timezone.utc) - started).total_seconds()
        write(START, dict(start_utc=started.isoformat(), start_awake=awake() - offset,
                          hard_awake_seconds=HARD, workers=2))
    try:
        globals()[sys.argv[1]]()
    except Exception as error:
        checkpoint(sys.argv[1].upper() + "_ERROR", error=str(error))
        raise
