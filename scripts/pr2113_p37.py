"""Verify and dispatch the frozen P37 puzzle packets without decoding answers."""

from argparse import ArgumentParser
import fcntl
from hashlib import sha256
from itertools import pairwise
import os
from pathlib import Path
from random import Random
import shutil
import signal
import subprocess
import sys
from time import sleep
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write


FROZEN = ROOT / "results/w4proof_2110_20261130"
LANE1 = ROOT.parent / "NoitaEyePuzzle"
OUT = ROOT / "results/p37run_2113_20261130"
WORK = OUT / "generated"
START = OUT / "START.json"
RESUME_WINDOWS = OUT / "RESUME_WINDOWS.json"
PROGRESS = OUT / "P37_RUN_PROGRESS.json"
OUTPUTS = OUT / "P37_OUTPUTS.json"
SIZES = list(range(8, 17))
CLOSEOUT = 300


def checkpoint(path, **fields):
    row = dict(utc=utc(), awake_s=round(awake() - read(START)["awake_start"], 3), **fields)
    write(path, row)
    print(path.stem, row["status"], row["awake_s"], flush=True)
    return row


def hard_deadline():
    windows = read(RESUME_WINDOWS) or []
    start = windows[-1] if windows else read(START)
    return start["awake_start"] + start["awake_cap_s"]


def new_window(seconds):
    previous = read(PROGRESS)
    assert previous["status"] == "INCOMPLETE" and not previous["evaluator_opened"]
    assert CLOSEOUT + 240 < seconds <= 14400 and not OUTPUTS.exists()
    windows = read(RESUME_WINDOWS) or []
    windows.append(dict(utc=utc(), awake_start=awake(), awake_cap_s=seconds,
                        prior_progress=pin(PROGRESS)))
    write(RESUME_WINDOWS, windows)


def freeze():
    return read(FROZEN / "P37_FREEZE.json"), read(FROZEN / "P37_PACKETS.json")


def check_time(deadline):
    if awake() >= deadline:
        raise TimeoutError("The measured awake deadline was reached")
    return free_disk()


def file_pins(value):
    if isinstance(value, dict):
        if {"path", "sha256", "bytes"} <= value.keys():
            yield value
        else:
            for child in value.values():
                yield from file_pins(child)
    elif isinstance(value, list):
        for child in value:
            yield from file_pins(child)


def check_pin(spec):
    path = ROOT / spec["path"]
    if not path.is_file() and not Path(spec["path"]).is_absolute():
        if spec["path"].startswith(("results/cribgate_2100_20261129/",
                                    "results/cribdrag_2089_20261129/",
                                    "results/sizefreecrib_2097_20261129/")):
            path = LANE1 / spec["path"]
    return verify(spec, path)


def bank_rows(order, verified):
    from cd2089_banks import digest

    bank = read(ROOT / verified[order["file"]["path"]]["path"])
    manifest = read(ROOT / verified[order["manifest"]["path"]]["path"])
    sequence = [(row["bank"], row["id"], row["sha256"]) for row in bank]
    assert len(sequence) == len({row["sha256"] for row in bank}) == order["patterns"] == 8240
    assert sequence == [(group["bank"], *row) for group in manifest["banks"] for row in group["rows"]]
    assert digest(sequence) == order["order_sha256"]
    assert all(digest(row["pattern"]) == row["sha256"] for row in bank)
    return bank


def reader_build(plan):
    builds = [check_pin(spec) for spec in plan["portable_reader_builds"]]
    directories = {Path(item["path"]).parent for item in builds}
    assert len(directories) == 1
    return ROOT / directories.pop()


def fresh_roundtrip(deadline):
    from cp2106_engine import inverse_encrypt, verify_key
    from dr2012_model import LENGTHS
    from wp2110_engine import solve

    rng = Random(2113)
    n, readers, width = 83, 27, 16
    sites = rng.sample(range(2, n - 1, 2), readers - 1) + [0]
    source = n - 1
    destination = rng.choice(sorted(set(range(source)) - set(sites)))
    support = [source, destination] + rng.sample(sorted(set(range(n)) - {source, destination}), width - 2)
    pull = list(range(n))
    for p, q in zip(support, support[1:] + support[:1], strict=True):
        pull[q] = p
    reset = rng.sample(range(n), n)
    rows = [[rng.randrange(readers) for _ in range(length)] for length in LENGTHS]
    glyphs = inverse_encrypt(rows, reset, pull, sites)
    doubles = sum(a == b for body in glyphs for a, b in pairwise(body))
    assert len(glyphs) == 9 and doubles == 0
    case = dict(ciphertext=glyphs, pattern=[row[:30] for row in rows],
                n=n, reader_count=readers, width=width)
    key = dict(q=reset, sites=sites, separator_row=pull, plaintext=rows)
    assert verify_key(case, key)
    with patch("wp2110_engine.remaining", lambda: deadline - awake() + 180):
        result = solve(case, WORK / "stage0/known", 300, deadline, keep=False, known_key=key)
    assert result["status"] == "WITNESS"
    return dict(seed=2113, size=width, bodies=len(glyphs), cells=sum(map(len, glyphs)),
                adjacent_doubles=doubles, checked_cnf_extension=True, cpu_s=result["cpu_s"],
                witness=result["witness"])


def precheck():
    deadline = read(START)["awake_start"] + 1200
    stage = OUT / "STAGE0.json"
    checkpoint(OUT / "STAGE0_START.json", status="RUNNING", deadline_awake=deadline,
               free_bytes=check_time(deadline))
    try:
        import pysolvers
        import wp2110_recheck as rechecker

        plan, seal = freeze()
        audit_path = FROZEN / "P37_AUDIT.json"
        audit = read(audit_path)
        assert plan["entry"] == "wp2110_pipeline.solve_packet"
        assert plan["status"] == "FROZEN_BEFORE_DRAW" and seal["status"] == "SEALED_UNRUN"
        assert audit["status"] == "PASS" and audit["solver_calls"] == seal["solver_calls"] == 0
        assert audit["packet_hashes"] == len(seal["opaque_order"]) == len(seal["packets"]) == 7
        assert set(seal["opaque_order"]) == set(seal["packets"])
        assert audit["evaluator_hash"] == 1 and audit["frozen_source_hashes"] == len(plan["sources"]) == 110
        assert plan["reader"]["cap_cpu_s"] == 2400 and plan["proof"]["cap_cpu_s"] == 4735
        assert plan["combined_cap_cpu_s"] == 7135 and plan["proof"]["sizes"] == SIZES
        assert ROOT / seal["protocol"]["path"] == FROZEN / "P37_FREEZE.json"
        checked = {}
        for spec in (*file_pins(plan), *file_pins(seal), *file_pins(audit)):
            check_time(deadline)
            actual = check_pin(spec)
            assert checked.setdefault(spec["path"], actual) == actual
        prereg = read(ROOT / plan["prereg"]["path"])
        assert prereg["workers"] == 1
        extra = []
        for spec in prereg["builds"]:
            check_time(deadline)
            extra.append(check_pin(spec))
        verify(plan["rule"]["portfolio_backend"], Path(pysolvers.__file__))
        for label, book in plan["books"].items():
            if "download_sha256" in book:
                body = (ROOT / book["file"]["path"]).read_bytes()
                original = body if book["download_encoding"] == "utf-8-sig" else (
                    body.decode("utf-8").encode(book["download_encoding"]))
                if (len(original), sha256(original).hexdigest()) != (book["download_bytes"], book["download_sha256"]):
                    raise ValueError(f"Download byte pin mismatch for {label}")
        bank_rows(plan["job_price"]["bank_order"], checked)
        eye_price = FROZEN / "EYE_PRICE.json"
        assert read(eye_price) == plan["job_price"]
        for spec in seal["packets"].values():
            packet = read(ROOT / spec["path"])
            glyphs = packet["ciphertext"]
            assert len(packet["pattern"]) == len(glyphs) == 9
            assert packet["width"] == 0 and all(len(row) == 30 for row in packet["pattern"])
            assert sum(map(len, glyphs)) == 1027 and all(a != b for row in glyphs for a, b in pairwise(row))
        check_time(deadline)
        # Use the 2110 rechecker unchanged and keep its reconstructed files in this step.
        with patch.object(rechecker, "WORK", WORK / "stage0"):
            replay = rechecker.recheck("tree-shuffle", 16, awake_cap=deadline - awake())
        assert replay["status"] == "PASS"
        check_time(deadline)
        known = fresh_roundtrip(deadline)
        check_time(deadline)
        return checkpoint(stage, status="PASS", freeze=seal["protocol"], packet_seal=pin(FROZEN / "P37_PACKETS.json"),
                          audit=pin(audit_path), eye_price=pin(eye_price), checked_pins=list(checked.values()),
                          referenced_proof_build_pins=extra, book_download_hashes_checked=3,
                          bank_order_hash_checked=True, evaluator_byte_hash_only=True,
                          replay=replay, fresh_known_key=known, free_bytes=free_disk())
    except Exception as error:
        checkpoint(stage, status="STOPPED", error=f"{type(error).__name__}: {error}")
        raise


def solve_sheet(tag, directory, deadline):
    from wp2110_pipeline import solve_packet

    plan, seal = freeze()
    check_time(deadline)
    result = solve_packet(directory, seal["packets"][tag], plan, deadline, reader_build(plan))
    reader = result["reader"]
    proofs = result["proofs"].values()
    assert len(result["proofs"]) == 9 - bool(reader["key"])
    awake_limited = reader["status"] == "AWAKE_LIMIT" or any(
        reason.endswith("_AWAKE_CAP") or (reason == "SHEET_BUDGET" and awake() >= deadline)
        for reason in (proof.get("reason", "") for proof in proofs))
    output = pin(directory / "result.json")
    write(directory / "sealed.json",
          dict(status="INTERRUPTED" if awake_limited else "FINISHED", tag=tag,
               output=output, reader_cpu_s=reader["cpu_s"], proof_cpu_s=result["total_proof_cpu_s"],
               utc=utc()))


def recover_seal(tag, attempt):
    path = WORK / "solver" / tag / f"attempt-{attempt}" / "sealed.json"
    record = read(path)
    if record:
        assert record["tag"] == tag
        verify(record["output"])
    return record


def run():
    stage0 = read(OUT / "STAGE0.json")
    assert stage0["status"] == "PASS"
    verify(stage0["packet_seal"])
    verify(stage0["freeze"])
    plan, seal = freeze()
    order = seal["opaque_order"]
    deadline = hard_deadline() - CLOSEOUT
    if OUTPUTS.exists():
        raise FileExistsError("The seven outputs are already sealed")
    initial = read(PROGRESS) or {}
    assert initial.get("opaque_order", order) == order
    finished = initial.get("finished", {})
    attempts = initial.get("attempts", {})
    interrupted = initial.get("interrupted", [])
    state = dict(opaque_order=order, finished=finished, attempts=attempts, interrupted=interrupted,
                 evaluator_opened=False)
    queue = []
    live = {}
    errors = []
    for tag in order:
        if tag not in finished and attempts.get(tag):
            record = recover_seal(tag, attempts[tag])
            if record and record["status"] == "FINISHED":
                finished[tag] = record
        if tag in finished:
            verify(finished[tag]["output"])
        else:
            queue.append(tag)

    def save(status, **fields):
        checkpoint(PROGRESS, status=status, active=list(live), **state, **fields)

    check_time(deadline)
    checkpoint(OUT / "STAGE1_START.json", status="RUNNING", deadline_awake=deadline,
               reader_cap_cpu_s=plan["reader"]["cap_cpu_s"], proof_cap_cpu_s=plan["proof"]["cap_cpu_s"],
               workforce=dict(max_concurrent_sheets=2, workers_per_sheet=1))
    save("RUNNING")
    try:
        while queue or live:
            while queue and len(live) < 2 and not errors and awake() < deadline - 240:
                try:
                    free_disk()
                except OSError as error:
                    errors.append(str(error))
                    break
                tag = queue.pop(0)
                attempt = attempts[tag] = attempts.get(tag, 0) + 1
                folder = WORK / "solver" / tag
                folder.mkdir(parents=True, exist_ok=True)
                with (folder / f"attempt-{attempt}.log").open("x") as log:
                    process = subprocess.Popen([sys.executable, "-B", __file__, "sheet", tag,
                                                str(folder / f"attempt-{attempt}"), str(deadline)],
                                               stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
                live[tag] = process
                save("RUNNING", launched=tag)
            for tag, process in list(live.items()):
                if process.poll() is None:
                    continue
                del live[tag]
                record = recover_seal(tag, attempts[tag])
                if process.returncode != 0:
                    errors.append(f"{tag} attempt {attempts[tag]} exited {process.returncode}")
                elif record and record["status"] == "FINISHED":
                    finished[tag] = record
                elif record and record["status"] == "INTERRUPTED":
                    interrupted.append(record)
                else:
                    errors.append(f"{tag} has no sealed attempt receipt")
                save("RUNNING", checkpointed=tag)
            if not live and (errors or awake() >= deadline - 240):
                break
            if awake() >= deadline + 10:
                break
            if queue or live:
                sleep(1)
    finally:
        for process in live.values():
            if process.poll() is None:
                os.killpg(process.pid, signal.SIGTERM)
        for tag, process in list(live.items()):
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait()
            del live[tag]
            record = recover_seal(tag, attempts[tag])
            if record and record["status"] == "FINISHED":
                finished[tag] = record
            elif record:
                interrupted.append(record)
            else:
                interrupted.append(dict(tag=tag, attempt=attempts[tag], status="STOPPED"))
        save("SEALED" if len(finished) == 7 else "INCOMPLETE", errors=errors,
             next_packets=[tag for tag in order if tag not in finished])
    if len(finished) == 7:
        checkpoint(OUTPUTS, status="SEALED", packets=stage0["packet_seal"], freeze=stage0["freeze"],
                   opaque_order=order, outputs={tag: finished[tag] for tag in order},
                   evaluator_opened=False)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("precheck", "run", "sheet"))
    parser.add_argument("args", nargs="*")
    parser.add_argument("--resume-awake-seconds", type=int)
    args = parser.parse_args()
    environment(WORK / "tmp")
    interruptible()
    if args.action == "sheet":
        assert args.resume_awake_seconds is None
        tag, directory, deadline = args.args
        solve_sheet(tag, Path(directory), float(deadline))
    elif args.action == "precheck":
        assert not args.args and args.resume_awake_seconds is None
        precheck()
    elif args.action == "run":
        assert not args.args
        with (WORK / "controller.lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            if args.resume_awake_seconds is not None:
                new_window(args.resume_awake_seconds)
            run()


if __name__ == "__main__":
    main()
