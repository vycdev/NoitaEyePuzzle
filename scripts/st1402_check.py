"""Check that changing the puzzle search order preserves legal certificates."""
from itertools import permutations, product
import subprocess
import sys
import time

from st1402_run import (
    BUILD, FRESH, ROOT, RESULTS, WORK, checkpoint, input_pair, output, packet,
    pin, puzzle, read, run, suffix, verify_pin,
)

PAST = ROOT / "results/freshgate716_1389_20261117"
NEW = WORK / "sweep"
FLAGS = ["--subtree-sweep", "--audit-witnesses"]
PRECHECK_SECONDS = 1000


def brute_force(model):
    n, a = model["n"], model["a"]
    readers = [n * x // a for x in range(a)]
    identity = tuple(range(n))
    decks, rows = [], [[] for _ in range(a)]
    for perm in permutations(range(n)):
        if all(x < 0 or x == y for x, y in zip(model["q"], perm)):
            decks.append(perm)
        seen = set()
        cycles = 0
        for r in range(n):
            if r in seen:
                continue
            cycles += 1
            while r not in seen:
                seen.add(r)
                r = perm[r]
        if n - cycles not in (0, 2):
            continue
        for x in range(a):
            if (x == 0 and perm != identity) or any(
                    (perm[r] + 1) % n == readers[x] for r in readers):
                continue
            if all(v < 0 or v == w for v, w in zip(model["T"][x], perm)):
                rows[x].append(tuple((v + 1) % n for v in perm))
    texts = set()
    key_count = 0
    for q, *moves in product(decks, *rows):
        key_count += 1
        text = []
        for ct, crib in zip(model["ciphertext"], model["crib"], strict=True):
            deck = q
            for sym, known in zip(ct, crib, strict=True):
                pos = deck.index(sym)
                if pos not in readers:
                    break
                x = readers.index(pos)
                if known >= 0 and x != known:
                    break
                text.append(x)
                deck = tuple(deck[k] for k in moves[x])
            else:
                continue
            break
        else:
            texts.add(bytes(text))
    return key_count, texts


def flat(text):
    return bytes(x for body in text for x in body)


def stream_records(path):
    import json
    if path.exists():
        with path.open() as file:
            for line in file:
                yield json.loads(line)


def audit(tag, source, truth=None):
    model = puzzle.parse(source)
    planted = flat(truth["plaintext"]) if truth else None
    stats = read(output(tag))
    witnesses = suffix(tag, "alltexts.jsonl")
    best = first = None
    best_old4 = None
    count = 0
    exact = False
    import hashlib

    meta = stream_records(suffix(tag, "certificates.jsonl"))
    for record, metadata in zip(stream_records(witnesses), meta, strict=True):
        count += 1
        witness = record["witness"]
        puzzle.verify(witness, model)
        text = flat(witness["plaintext"])
        assert metadata["rank"] == count
        assert metadata["text_sha256"] == hashlib.sha256(text).hexdigest()
        assert len(text) == sum(map(len, model["ciphertext"]))
        best_old4 = metadata["old4"] if best_old4 is None else max(best_old4, metadata["old4"])
        if planted is not None:
            correct = sum(x == y for x, y in zip(text, planted, strict=True))
            first = correct if first is None else first
            best = correct if best is None else max(best, correct)
            exact |= text == planted
    assert stats["distinct_texts"] == count, (tag, stats["distinct_texts"], count)
    return dict(tag=tag, status=stats["status"], elapsed_seconds=stats["elapsed_seconds"],
                nodes=stats["nodes"], nodes_per_second=stats["nodes"] / stats["elapsed_seconds"],
                beam_pruned=stats["beam_pruned"], peak_rss_bytes=stats["peak_rss_bytes"],
                maximum_depth=stats["maximum_depth"], certificates=count,
                first_certificate_seconds=stats["first_certificate_seconds"] if count else None,
                first_correct=first, best_correct=best, best_old4=best_old4,
                has_exact_text=exact, frontier_cap=stats["frontier_cap"],
                sweep=read(suffix(tag, "sweep.json")))


def toy():
    source = ROOT.parent / "NoitaEyePuzzle-lane3/generated/el1378/inputs/TOY.txt"
    source_pin = pin(source)
    model = puzzle.parse(source)
    assert model["n"] == 7
    puzzle.G = WORK
    path = puzzle.serialize(model, "toy", cap=120, width=0, experiment="unchanged")
    key_count, expected = brute_force(model)
    metrics = {}
    truth = None
    for tag, binary, flags in (
        ("toy_frozen", ROOT / read(BUILD)["binary"]["path"], ["--retain-all"]),
        ("toy_sweep", NEW, ["--subtree-sweep-toy", "--audit-witnesses"]),
    ):
        child = run(tag, [binary, path, output(tag), *flags], 130)
        native = read(output(tag))
        assert native["status"] == "ALL" and native["beam_pruned"] == 0
        actual = []
        for row in stream_records(suffix(tag, "alltexts.jsonl")):
            witness = row["witness"]
            puzzle.verify(witness, model)
            actual.append(flat(witness["plaintext"]))
            truth = witness if truth is None else truth
        assert len(set(actual)) == len(actual) and set(actual) == expected
        metrics[tag] = dict(child=child, expanded=native["expanded"], certificates=len(actual),
                            observation=read(suffix(tag, "observation.json")))
    assert metrics["toy_frozen"]["observation"]["sequence_sha256"] != (
        metrics["toy_sweep"]["observation"]["sequence_sha256"])
    sweep = read(suffix("toy_sweep", "sweep.json"))
    assert sweep["active"] and sweep["side_pops"] > 0
    tag = "toy_tracked_sweep"
    tracked = packet(tag, path, 120, tracker=truth)
    run(tag, [NEW, tracked, output(tag), "--subtree-sweep-toy"], 130)
    assert read(suffix(tag, "observation.json"))["sequence_sha256"] == (
        metrics["toy_sweep"]["observation"]["sequence_sha256"])
    checkpoint("TOY", status="PASS", source=source_pin, packet=pin(path), enumerated_keys=key_count,
               brute_force_certificates=len(expected), metrics=metrics, sweep=sweep,
               diagnostic_tracking_preserved_order=True)


def launch(tag, source, cap, truth):
    path = packet(tag, source, cap, tracker=truth)
    log = (WORK / "tmp" / f"{tag}.log").open("w")
    try:
        child = subprocess.Popen([NEW, path, output(tag), *FLAGS], cwd=ROOT,
                                 stdout=log, stderr=subprocess.STDOUT)
    finally:
        log.close()
    return dict(tag=tag, source=source, truth=truth, cap=cap, path=path,
                child=child, started=puzzle.awake())


def kill_and_reap(job):
    child = job["child"]
    if child.poll() is None:
        child.kill()
    child.wait()


def collect(jobs, deadline):
    """Wait for this run's own children, without a busy loop or extra workers."""
    completed = []
    pending = list(jobs)
    try:
        while pending:
            for job in pending[:]:
                child = job["child"]
                if child.poll() is None:
                    continue
                pending.remove(job)
                assert child.returncode == 0, (job["tag"], child.returncode)
                job["child_awake_seconds"] = puzzle.awake() - job["started"]
                completed.append(job)
            if not pending:
                break
            remaining = min(deadline, *(job["started"] + job["cap"] + 15 for job in pending)) - puzzle.awake()
            if remaining <= 0:
                raise TimeoutError([job["tag"] for job in pending])
            time.sleep(min(2, remaining))
    finally:
        for job in pending:
            kill_and_reap(job)
    return completed


def stage2():
    order = read(RESULTS / "ORDER_PARAMETERS.json")
    assert read(RESULTS / "STAGE1.json")["status"] == "PASS"
    started = read(RESULTS / "STAGE2_START.json")["awake_seconds"] + read(RESULTS / "START.json")["start_awake"]
    if not (RESULTS / "TOY.json").exists():
        toy()
    controls = (("1393", PAST, "fi1"), ("1398", FRESH, "en1"))
    if "--audit-existing" in sys.argv:
        # This mode reuses completed, reaped native calls. It never starts a solver.
        completed = []
        for step, receipts, case in controls:
            source, answer = input_pair(receipts, case)
            tag = f"check_{step}_{case}"
            completed.append(dict(tag=tag, source=source, truth=read(answer),
                                  path=WORK / "inputs" / f"{tag}.txt"))
    else:
        jobs = []
        try:
            for step, receipts, case in controls:
                source, answer = input_pair(receipts, case)
                jobs.append(launch(f"check_{step}_{case}", source, PRECHECK_SECONDS, read(answer)))
            completed = collect(jobs, started + 3000 - 120)
        finally:
            for job in jobs:
                kill_and_reap(job)

    checks = {}
    for job in completed:
        tag = job["tag"]
        grade = audit(tag, job["source"], job["truth"])
        assert grade["sweep"]["active"], (tag, grade)
        assert grade["status"] in ("ALL", "BEAM_EXHAUSTED", "CAPPED"), (tag, grade)
        assert grade["certificates"] > 0 and grade["first_correct"] == 1027, (tag, grade)
        checks[tag] = dict(**grade, packet=pin(job["path"]))
        if "child" in job:
            checks[tag].update(process_id=job["child"].pid,
                               child_awake_seconds=job["child_awake_seconds"])
        checkpoint(f"CHECK_{tag}", **checks[tag])
    checkpoint("STAGE2", status="PASS", controls=checks, build=[
        pin(p) for p in (NEW, WORK / "sweep.cpp", ROOT / "scripts/st1402_order.h",
                         ROOT / "scripts/st1402_sweep.patch", ROOT / "scripts/st1402_check.py")],
        build_flags=["-O3", "-std=c++17", "-Wno-deprecated-declarations", "-I", "scripts"],
        flags=FLAGS, parameters=order, toy=pin(RESULTS / "TOY.json"))


if __name__ == "__main__":
    try:
        stage2()
    except Exception as exc:
        checkpoint("STAGE2", status="FAIL", error=repr(exc))
        raise
