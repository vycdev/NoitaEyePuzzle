"""Check and run frozen search orders on the revealed synthetic 7/16 cohort."""
import hashlib
from itertools import islice
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

from st1402_check import PAST, brute_force, flat, stream_records
from st1402_run import BUILD, FRESH, ROOT, input_pair, pin, puzzle, read, verify_pin, write
from sw1407_build import BINARY, FLAGS, SOURCE, WORK

RESULTS = ROOT / "results/sweep716_1407_20261118"
SUBTREE = ROOT / "results/subtree716_1402_20261118"
GUARD = ROOT / "results/guard38_1404_20261118"
SCRIPTS = ROOT / "scripts"
START = read(RESULTS / "START.json")["start_awake"]
HARD = START + 14400
MODES = ("round-robin", "discrepancy")
PREFIX = 8192
PILOT = (("1398", "en0", 24), ("1398", "fi0", 11))
PAIRS = (("1398", "en0"), ("1398", "fi0"), ("1398", "fi1"), ("1393", "en0"))
CONTROL = (("1398", "en1"), ("1393", "fi1"))
NULL = ("1398", "null_en0")


def set_local_paths():
    os.environ.update(TMPDIR=str(WORK / "tmp"), TMP=str(WORK / "tmp"),
                      TEMP=str(WORK / "tmp"), XDG_CACHE_HOME=str(WORK / "cache"),
                      CLANG_MODULE_CACHE_PATH=str(WORK / "cache/clang"))


set_local_paths()


def checkpoint(tag, **data):
    path = RESULTS / (tag + ".json")
    temp = WORK / "tmp" / (tag + ".json.tmp")
    write(temp, dict(utc=puzzle.utc(), awake_seconds=puzzle.awake() - START, **data))
    temp.replace(path)
    return path


def begin(number, seconds, reserve=0):
    now = puzzle.awake()
    end = min(HARD - reserve, now + seconds)
    if end <= now:
        raise TimeoutError(f"Stage {number} has no awake time left")
    checkpoint(f"STAGE{number}_START", stage_budget_seconds=seconds,
               stage_deadline_awake=end, free_bytes=shutil.disk_usage(ROOT).free)
    return end


def prefix_match(actual, expected):
    digest = hashlib.sha256()
    count = 0
    with actual.open("rb") as got, expected.open("rb") as archived:
        for count, (left, right) in enumerate(
                zip(islice(got, PREFIX), islice(archived, PREFIX), strict=True), 1):
            assert left.endswith(b"\n") and left == right, count
            digest.update(left)
    assert count == PREFIX
    return dict(records=count, sha256=digest.hexdigest())


def output(tag):
    return WORK / "outputs" / f"{tag}.json"


def suffix(tag, kind):
    return Path(f"{output(tag)}.{kind}")


def packet(tag, source, seconds, *, key=None, tracker=None):
    lines = source.read_text().splitlines()
    header = lines[0].split()
    header[3] = str(seconds)
    lines[0] = " ".join(header)
    if key is not None:
        lines[1:2 + len(key["T"])] = [
            " ".join(map(str, row)) for row in [key["q"], *key["T"]]]
        lines[-2] = "0"
    if tracker is not None:
        path = WORK / "inputs" / f"{tag}.key"
        path.write_text(" ".join(map(str, tracker["q"] + sum(tracker["T"], []))) + "\n")
        fields = lines[-1].split()
        assert fields[0] == "-"
        fields[0] = str(path)
        lines[-1] = " ".join(fields)
    path = WORK / "inputs" / f"{tag}.txt"
    path.write_text("\n".join(lines) + "\n")
    return path


def launch(tag, source, cap, *, flags=(), tracker=None, key=None):
    path = packet(tag, source, cap, key=key, tracker=tracker)
    assert not output(tag).exists(), tag
    began = puzzle.awake()
    with (WORK / "tmp" / f"{tag}.log").open("w") as log:
        child = subprocess.Popen([BINARY, path, output(tag), *flags], cwd=ROOT,
                                 stdout=log, stderr=subprocess.STDOUT)
    return dict(tag=tag, cap=cap, path=path, child=child, start=began)


def reap(job):
    child = job["child"]
    if child.poll() is None:
        child.kill()
    child.wait()


def collect(jobs, deadline):
    pending = list(jobs)
    try:
        while pending:
            for job in pending[:]:
                child = job["child"]
                if child.poll() is None:
                    continue
                pending.remove(job)
                if child.returncode:
                    log = (WORK / "tmp" / f"{job['tag']}.log").read_text()
                    raise RuntimeError((job["tag"], child.returncode, log[-3000:]))
                job["reaped_awake"] = puzzle.awake()
            if not pending:
                break
            remaining = min(deadline, *(job["start"] + job["cap"] + 30 for job in pending)) - puzzle.awake()
            if remaining <= 0:
                raise TimeoutError([job["tag"] for job in pending])
            time.sleep(min(2, remaining))
    finally:
        for job in pending:
            reap(job)


def job_receipt(job):
    return dict(pid=job["child"].pid, returncode=job["child"].returncode,
                reaped_awake_seconds=job["reaped_awake"] - job["start"],
                native_cap_seconds=job["cap"], input=pin(job["path"]))


def run(tag, source, cap, deadline, **kwargs):
    job = launch(tag, source, cap, **kwargs)
    collect([job], deadline)
    return job_receipt(job)


def case_input(step, case):
    source, answer = input_pair(FRESH if step == "1398" else PAST, case)
    return source, read(answer) if answer else None


def stage0():
    end = begin(0, 1200)
    build = read(BUILD)
    freeze = read(FRESH / "FREEZE.json")
    previous = read(SUBTREE / "STAGE2.json")["build"]
    assert build["binary"] == freeze["binary"]
    pins = [verify_pin(spec) for spec in (build["source"], build["patch"], *build["headers"],
                                         build["binary"], *previous, *freeze["tables"], freeze["rule"])]
    for row in read(FRESH / "SEALED_INPUTS.json")["rows"]:
        pins.extend(verify_pin(row[key]) for key in ("input", "answer") if row.get(key))
    archive, = (spec for spec in read(FRESH / "SEAL_en1.json")["files"]
                if spec["path"].endswith(".expansions.jsonl"))
    verify_pin(archive)
    source, truth = case_input("1398", "fi1")
    model = puzzle.parse(source)
    puzzle.verify(truth, model)
    tag = "roundtrip_1398_fi1"
    roundtrip = run(tag, source, 15, end, key=truth)
    witness, = stream_records(suffix(tag, "texts.jsonl"))
    puzzle.verify(witness["witness"], model)
    assert witness["witness"]["plaintext"] == truth["plaintext"]
    messages = len(truth["plaintext"])
    characters = len(flat(truth["plaintext"]))
    assert (messages, characters) == (9, 1027)
    source, _ = case_input("1398", "en1")
    tag = "option_off_1398_en1"
    replay = run(tag, source, 300, end)
    prefix = prefix_match(suffix(tag, "expansions.jsonl"), ROOT / archive["path"])
    status = read(output(tag))["status"]
    assert status in ("CAPPED", "ALL", "BEAM_EXHAUSTED"), status
    checkpoint("STAGE0", status="PASS", pins=pins, archive=archive, replay=replay,
               option_off_status=status, prefix=prefix, candidate=[pin(SOURCE), pin(BINARY)],
               roundtrip=dict(messages=messages, characters=characters, child=roundtrip))


def toy_path():
    receipt = read(SUBTREE / "TOY.json")
    for key in ("source", "packet"):
        spec = receipt[key]
        if (ROOT / spec["path"]).is_file():
            return ROOT / verify_pin(spec)["path"]
    raise FileNotFoundError("The two exact synthetic toy packet paths are unavailable")


def stage1():
    end = begin(1, 2400)
    precheck = read(RESULTS / "STAGE0.json")
    assert precheck["status"] == "PASS"
    for spec in precheck["candidate"]:
        verify_pin(spec)
    source = toy_path()
    puzzle.G = WORK
    model = puzzle.parse(source)
    path = puzzle.serialize(model, "toy_input", cap=30, width=0, experiment="unchanged")
    assert model["n"] == 7
    count, expected = brute_force(model)
    assert expected
    rows = {}
    truth = None
    for mode in ("off", *MODES):
        tag = "toy_" + mode
        args = () if mode == "off" else ("--" + mode, "--toy-schedule")
        child = run(tag, path, 30, end, flags=(*args, "--audit-witnesses"))
        native = read(output(tag))
        assert native["status"] == "ALL" and native["beam_pruned"] == 0
        actual = set()
        for item in stream_records(suffix(tag, "alltexts.jsonl")):
            witness = item["witness"]
            puzzle.verify(witness, model)
            actual.add(flat(witness["plaintext"]))
            truth = truth or witness
        assert actual == expected and native["distinct_texts"] == len(expected)
        observation = read(suffix(tag, "observation.json"))
        rows[mode] = dict(expanded=native["expanded"], certificates=len(actual),
                          child=child, observation=observation,
                          text_sha256=sorted(hashlib.sha256(text).hexdigest() for text in actual))
        if mode == "off":
            continue
        tracker_tag = tag + "_tracked"
        run(tracker_tag, path, 30, end, flags=args, tracker=truth)
        tracked = read(suffix(tracker_tag, "observation.json"))
        assert (tracked["expanded"], tracked["sequence_sha256"]) == (
            observation["expanded"], observation["sequence_sha256"])
        schedule = read(suffix(tag, "sweep.json"))
        assert schedule["active"] and schedule["side_pops"] == native["expanded"]
        rows[mode].update(schedule=schedule, tracked=tracked)
    checkpoint("TOY", source=pin(source), packet=pin(path), enumerated_keys=count,
               brute_force_certificates=len(expected), modes=rows,
               diagnostic_tracking_preserved_order=True)
    settings = dict(
        depth_limit=32, initial_quantum=128, growth="double after each full cycle",
        round_robin=dict(warmup_expansions=24576, shallow_slots="unlimited",
                         cycle="Snapshot all queued shallow roots, then older deep tails."),
        discrepancy=dict(warmup_expansions=4096, arm="reject first-choice value",
                         cycle="Visit discrepancy counts 0 through 32, retaining pending nodes."),
        pilot=dict(seconds=600, references={"1398_en0": 24, "1398_fi0": 11},
                   eligibility="Certify at least one case, or strictly exceed the reference depth on both.",
                   selection="Highest summed planted depth among eligible variants; round-robin wins ties."))
    checkpoint("STAGE1", status="PASS", settings=settings, compile_flags=FLAGS,
               build=[pin(p) for p in (SOURCE, BINARY, SCRIPTS / "sw1407_build.py",
                                       SCRIPTS / "sw1407_order.h", Path(__file__))],
               toy=pin(RESULTS / "TOY.json"))


def guard_assets():
    """Verify the 1404 scoring bytes at their already pinned 1398 paths."""
    threshold_path = GUARD / "GUARD_THRESHOLDS.json"
    freeze = read(threshold_path)
    verify_pin(freeze["design"])
    design = read(ROOT / freeze["design"]["path"])
    code, = (p for p in design["implementation"] if p["path"].endswith("/gd1404_guard.py"))
    verify_pin(code)
    tables = read(FRESH / "FREEZE.json")["tables"]
    aliases = []
    for spec in design["model_pins"]:
        filename = Path(spec["path"]).name
        matching, = (p for p in tables if Path(p["path"]).name == filename)
        assert all(matching[k] == spec[k] for k in ("sha256", "bytes"))
        verify_pin(matching)
        aliases.append(matching)
    return dict(thresholds=pin(threshold_path), code=code, tables=aliases,
                r0_code=pin(SCRIPTS / "fg1386_run.py"),
                cutoffs=freeze["cutoffs"]["worst_message"])


def selection(model, top, planted, cutoffs, tag):
    import gd1404_guard as guard
    from gd1404_guard import np

    set_local_paths()
    guard.table = puzzle.table
    if not top:
        return dict(r0=False, returned=False, reason="empty pool", correct=None)
    texts = np.stack([np.frombuffer(row[1], dtype=np.uint8) for row in top])
    five = np.array([row[0]["S"] for row in top])
    four = puzzle.batchscore(texts, model, 4)
    assert np.allclose(five, puzzle.batchscore(texts, model, 5), rtol=0, atol=1e-10)
    assert np.allclose(four, [row[0]["old4"] for row in top], rtol=0, atol=1e-10)
    chosen = puzzle.applyrule("R0", texts, five, four)
    result = dict(r0=chosen is not None, returned=False, correct=None, top_fifth=float(five[0]),
                  score_gap=float(five[0] - five[1]) if len(five) > 1 else None,
                  top_fourth=float(four[0]))
    if chosen is None:
        result["reason"] = "R0 abstained"
        return result
    known = [[x >= 0 for x in row] for row in model["crib"]]
    language = model["language"]
    scores = guard.features(texts[chosen], known, language, ("worst_message",))
    assert math.isclose(scores["four_gram"], four[chosen], rel_tol=0, abs_tol=1e-12)
    accepted = guard.allows("worst_message", cutoffs, scores, language, known)
    result.update(quality=scores["worst_message"], cutoff=cutoffs[language], returned=accepted)
    if accepted:
        metadata, text, witness = top[chosen]
        path = WORK / "outputs" / (tag + ".guard.json")
        write(path, dict(witness=witness))
        result.update(correct=agreement(text, planted), text_sha256=metadata["text_sha256"],
                      witness=pin(path), equivalent=planted is not None)
    else:
        result["reason"] = "worst-message guard abstained"
    return result


def agreement(text, planted):
    return None if planted is None else sum(a == b for a, b in zip(text, planted, strict=True))


def audit(job, cutoffs):
    tag = job["tag"]
    source, truth = job["source"], job["truth"]
    model = puzzle.parse(source)
    planted = flat(truth["plaintext"]) if truth else None
    if truth:
        puzzle.verify(truth, model)
    stats = read(output(tag))
    tracker = read(suffix(tag, "sweep.json"))
    best = first = None
    top = []
    count = 0
    unique = set()
    metadata = stream_records(suffix(tag, "certificates.jsonl"))
    witnesses = stream_records(suffix(tag, "alltexts.jsonl"))
    for count, (record, meta) in enumerate(zip(witnesses, metadata, strict=True), 1):
        witness = record["witness"]
        puzzle.verify(witness, model)
        text = flat(witness["plaintext"])
        assert len(text) == 1027 and len(witness["plaintext"]) == 9
        assert meta["rank"] == count and meta["S"] == witness["S_unknown_mean"]
        assert meta["text_sha256"] == hashlib.sha256(text).hexdigest() and text not in unique
        unique.add(text)
        correct = agreement(text, planted)
        if correct is not None:
            first = correct if first is None else first
            best = correct if best is None else max(best, correct)
        top.append((meta, text, witness))
        top.sort(key=lambda row: (-row[0]["S"], row[0]["rank"]))
        del top[2:]
    assert count == stats["distinct_texts"]
    files = sorted(p for p in WORK.joinpath("outputs").glob(tag + ".json*") if p.is_file())
    row = dict(**job_receipt(job), step=job["step"], case=job["case"], mode=job["mode"],
               files=[pin(p) for p in files], status=stats["status"], certificates=count,
               best_correct=best, first_correct=first, search_seconds=stats["elapsed_seconds"],
               first_certificate_seconds=stats["first_certificate_seconds"] if count else None,
               nodes=stats["nodes"], expanded=stats["expanded"],
               nodes_per_second=stats["nodes"] / stats["elapsed_seconds"],
               beam_pruned=stats["beam_pruned"], frontier_cap=stats["frontier_cap"],
               planted_depth=tracker["deepest_planted"] if planted is not None else None,
               planted_queue_rank=tracker["queued_planted_rank"] if tracker["queued_planted_rank"] >= 0 else None,
               tracker=tracker, r0_guard=selection(model, top, planted, cutoffs, tag))
    checkpoint("RUN_" + tag, **row)
    return row


def launch_case(prefix, step, case, mode, cap):
    tag = f"{prefix}_{step}_{case}_{mode}"
    source, truth = case_input(step, case)
    job = launch(tag, source, cap, flags=("--" + mode, "--audit-witnesses"), tracker=truth)
    job.update(source=source, truth=truth, step=step, case=case, mode=mode)
    checkpoint("LAUNCH_" + tag, case=case, step=step, mode=mode, cap=cap,
               pid=job["child"].pid)
    return job


def frozen_settings():
    freeze_path = RESULTS / "STAGE1.json"
    assert frozen_in_head(freeze_path)
    freeze = read(freeze_path)
    assert freeze["status"] == "PASS"
    for spec in freeze["build"]:
        verify_pin(spec)
    return freeze


def frozen_in_head(path):
    raw = subprocess.check_output(["git", "show", f"HEAD:{path.relative_to(ROOT)}"], cwd=ROOT)
    return raw == path.read_bytes()


def stage2():
    end = begin(2, 1500)
    freeze = frozen_settings()
    selector = guard_assets()
    outcomes = {}
    for mode in MODES:
        jobs = []
        try:
            for step, case, _ in PILOT:
                jobs.append(launch_case("pilot", step, case, mode, 600))
            collect(jobs, end)
        finally:
            for job in jobs:
                reap(job)
        outcomes[mode] = [audit(job, selector["cutoffs"]) for job in jobs]

    def eligible(rows):
        return (any(row["certificates"] for row in rows) or
                all(row["planted_depth"] > reference
                    for row, (_, _, reference) in zip(rows, PILOT, strict=True)))

    qualified = [mode for mode in MODES if eligible(outcomes[mode])]
    sums = {mode: sum(r["planted_depth"] for r in rows) for mode, rows in outcomes.items()}
    chosen = max(qualified, key=sums.get) if qualified else None
    checkpoint("STAGE2", status="PASS" if chosen else "NO_PASS",
               chosen=chosen, qualified=qualified, summed_planted_depth=sums,
               selector=selector, reference_depths=freeze["settings"]["pilot"]["references"],
               results=outcomes)
    checkpoint("PICK", chosen=chosen, pilot=pin(RESULTS / "STAGE2.json"),
               freeze=pin(RESULTS / "STAGE1.json"),
               criterion=freeze["settings"]["pilot"]["eligibility"],
               selection=freeze["settings"]["pilot"]["selection"])


def run_main(mode, end, null_cap, include_old_english):
    # Native worst-case makespan is 9600 seconds. Protect the three 1398
    # capped cases and both verification controls under the drop rule.
    playlists = [
        [(PAIRS[0], 3600), (PAIRS[2], 3600), (NULL, null_cap)],
        [(PAIRS[1], 3600), *([(PAIRS[3], 3600)] if include_old_english else []),
         *[(pair, 1200) for pair in CONTROL]],
    ]
    active = {}
    complete = []
    try:
        while any(playlists) or active:
            for index, job in list(active.items()):
                child = job["child"]
                if child.poll() is None:
                    continue
                if child.returncode:
                    log = (WORK / "tmp" / f"{job['tag']}.log").read_text()
                    raise RuntimeError((job["tag"], child.returncode, log[-3000:]))
                job["reaped_awake"] = puzzle.awake()
                complete.append(job)
                del active[index]
            for index, playlist in enumerate(playlists):
                if index in active or not playlist:
                    continue
                (step, case), cap = playlist.pop(0)
                if puzzle.awake() + cap + 25 > end:
                    raise TimeoutError(f"Insufficient full native budget for {step} {case}")
                active[index] = launch_case("main", step, case, mode, cap)
            if active:
                remaining = min(end, *(job["start"] + job["cap"] + 25 for job in active.values())) - puzzle.awake()
                if remaining <= 0:
                    raise TimeoutError([job["tag"] for job in active.values()])
                time.sleep(min(2, remaining))
    finally:
        for job in active.values():
            reap(job)
    return complete


def stage3():
    end = begin(3, 9950, reserve=150)
    frozen_settings()
    pick_path = RESULTS / "PICK.json"
    assert frozen_in_head(pick_path)
    pick = read(pick_path)
    verify_pin(pick["pilot"])
    verify_pin(pick["freeze"])
    mode = pick["chosen"]
    assert mode in MODES
    selector = guard_assets()
    available = end - puzzle.awake()
    null_cap = 1800 if available >= 9750 else 1200
    include_old_english = available >= 9750
    checkpoint("MAIN_PLAN", mode=mode, available_seconds=available,
               null_cap=null_cap, include_1393_en0=include_old_english,
               case_caps=dict(plants=3600, controls=1200, null=null_cap))
    jobs = run_main(mode, end - 85, null_cap, include_old_english)
    rows = {f"{job['step']}_{job['case']}": audit(job, selector["cutoffs"]) for job in jobs}
    passes = [f"{step}_{case}" for step, case in PAIRS[:3]
              if (rows[f"{step}_{case}"]["best_correct"] or 0) >= 1007]
    controls = {f"{step}_{case}": rows[f"{step}_{case}"]["best_correct"] == 1027
                for step, case in CONTROL}
    null = rows["_".join(NULL)]
    clean = null["certificates"] == 0
    passed = len(passes) >= 2 and all(controls.values()) and clean
    checkpoint("STAGE3", status="PASS" if passed else "NO_PASS", chosen=mode, results=rows,
               passes=passes, controls_exact=controls, null_clean=clean, selector=selector,
               dropped=[] if include_old_english else ["1393_en0"])


def main():
    stage = int(sys.argv[1])
    commands = (stage0, stage1, stage2, stage3)
    try:
        commands[stage]()
    except Exception as exc:
        checkpoint(f"STAGE{stage}_ERROR", status="ERROR", error=repr(exc))
        raise


if __name__ == "__main__":
    main()
