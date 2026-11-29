"""Run the synthetic two-mover practice reader and retain auditable packets."""

import argparse
from functools import cache
from pathlib import Path
import os
import signal
import subprocess
import time
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, throw_interrupt, utc, verify, write
from tm2084_ceiling import build_source

OUT = ROOT / "results/twomoversite_2084_20261129"
BULK = OUT / "generated"
PRIOR = ROOT / "results/twomoverport_2077_20261129"
ARCHIVED_SOURCE = ROOT / "scripts/tm2077_v1.cpp"
ARCHIVED_BINARY = BULK / "tm2077-v1"
CEILING = BULK / "tm2077-supplied-sites"
MODELS = tuple(ROOT / spec["path"] for spec in read(PRIOR / "ARCHIVE_REBUILD.json")["models"])
TAGS = ("EN1-1", "EN1-2", "EN2-1", "EN2-2", "FI1-1", "FI1-2", "FI2-1", "FI2-2")
LETTERS = "abcdefghijklmnopqrstuvwxyz "

environment(BULK / "tmp")
with patch("ft1578_runtime.environment", lambda _: None):
    from tm2077_run import grade, pair_output
    from tm2073_run import details
from tm2073_sheets import BOOK_NAMES, draw, physical_replay, verify_replay
from dr2012_model import SPACE, split


@cache
def clock():
    return read(OUT / "START.json")


def finish_by():
    row = clock()
    return row["start_awake"] + row["hard_awake_s"] - row["closeout_reserve_s"]


def checkpoint(name, **data):
    row = dict(utc=utc(), awake_s=round(awake() - clock()["start_awake"], 3), **data)
    write(OUT / f"{name}.json", row)
    print(name, row["awake_s"], data.get("status"), flush=True)
    return row


def check(deadline):
    if awake() >= deadline:
        raise TimeoutError("Measured awake deadline reached")


def begin(stage, cap=None):
    existing = read(OUT / f"{stage}_START.json")
    if existing:
        check(existing["deadline_awake_s"])
        return existing["deadline_awake_s"]
    began = awake()
    end = min(finish_by(), began + cap) if cap is not None else finish_by()
    check(end)
    checkpoint(stage + "_START", status="RUNNING", stage_awake_limit_s=cap,
               deadline_awake_s=end, free_bytes=free_disk())
    return end


def pack(case, mode, seed, cpu, deadline, *extra):
    key = case["key"]
    rows = [(mode, key["advance"], seed, cpu, deadline), key["physical"]]
    rows.extend((len(body), *body) for body in case["glyphs"])
    rows.extend(extra)
    return "".join(" ".join(map(str, row)) + "\n" for row in rows)


def compile_source(source, target, flags, deadline):
    check(deadline)
    free_disk()
    args = [*flags, "-I", str(ROOT / "scripts"), str(source), "-o", str(target)]
    subprocess.run(args, check=True, timeout=min(90, deadline - awake()))
    return pin(target)


def intake():
    deadline = begin("STAGE0", 1200)
    design = read(PRIOR / "DESIGN.json")
    source = verify(design["source"], ARCHIVED_SOURCE)
    models = [verify(spec) for spec in read(PRIOR / "ARCHIVE_REBUILD.json")["models"]]
    compile_source(ARCHIVED_SOURCE, ARCHIVED_BINARY, design["flags"], deadline)
    archived = verify(design["program"], ARCHIVED_BINARY)
    generated = BULK / "tm2077-supplied-sites.cpp"
    build_source(ARCHIVED_SOURCE, generated)
    patched = compile_source(generated, CEILING, design["flags"], deadline)

    root = "step2084/intake/v1"
    packet_dir = BULK / "STAGE0"
    packet_dir.mkdir()
    audits = {}
    for tag, book in [("EN", BOOK_NAMES[0]), ("FI", BOOK_NAMES[2])]:
        case = draw(root, tag, book, lambda: check(deadline))
        key = case["key"]
        mover = case["movers"][1]
        incoming = pack(case, 3, 0, 30, deadline, key["sites"], [mover],
                        key["moves"][SPACE], key["moves"][mover])
        answer = packet_dir / f"{tag}.json"
        packet = packet_dir / f"{tag}.in"
        output = packet_dir / f"{tag}.out"
        write(answer, case)
        packet.write_text(incoming)
        run = subprocess.run([str(ARCHIVED_BINARY), *map(str, MODELS)], input=incoming,
                             capture_output=True, text=True, check=True,
                             timeout=min(30, deadline - awake()))
        output.write_text(run.stdout)
        verdict, tokens = run.stdout.splitlines()[-2:]
        recovered = split(list(map(int, tokens.split())), case["glyphs"])
        assert verdict == "audit 1" and recovered == case["plain"]
        bodies = verify_replay(key, recovered, case["glyphs"])
        audits[tag] = dict(details(case), correct=sum(bodies), exact_bodies=len(bodies),
                           answer=pin(answer), packet=pin(packet), output=pin(output))
    check(deadline)
    checkpoint("STAGE0", status="PASS", archived_source=source, archived_binary=archived,
               models=models, ceiling_source=pin(generated), ceiling_binary=patched,
               seed_root=root, audits=audits)


def opened_cases():
    cases = {}
    for phase, prefix in [("STAGE1", "dev"), ("STAGE2", "pilot")]:
        prior = read(PRIOR / f"{phase}.json")["rows"]
        inputs = read(PRIOR / f"{phase}_INPUTS.json")["cases"]
        for tag in TAGS:
            row = prior[tag]
            answer = verify(row["answer"])
            envelope = read(ROOT / answer["path"])
            assert envelope["role"] == "plant"
            fixture = envelope["answer"]
            fixture["key"]["moves"] = {int(a): move for a, move in fixture["key"]["moves"].items()}
            packet = (ROOT / verify(inputs[tag])["path"]).read_text()
            search_seed = int(packet.splitlines()[0].split()[2])
            cases[f"{prefix}-{tag}"] = fixture, search_seed, row
    return cases


def batch(stage, packets, binary, deadline):
    directory = BULK / stage
    directory.mkdir()
    pending = []
    for tag, packet in packets.items():
        incoming = directory / f"{tag}.in"
        incoming.write_text(packet)
        pending.append((tag, incoming))
    checkpoint(stage + "_INPUTS", status="PINNED", cases={tag: pin(path) for tag, path in pending})

    workers, completed = {}, {}
    try:
        while workers or pending:
            while pending and len(workers) < 2 and awake() < deadline:
                free = free_disk()
                tag, incoming = pending.pop(0)
                output, log = incoming.with_suffix(".out"), incoming.with_suffix(".log")
                with incoming.open() as src, output.open("x") as dst, log.open("x") as err:
                    worker = subprocess.Popen([str(binary), *map(str, MODELS)], stdin=src,
                                              stdout=dst, stderr=err, cwd=directory)
                workers[tag] = worker, output, log, awake(), free
            for tag, (worker, output, log, launched, free) in list(workers.items()):
                if awake() >= deadline + .25:
                    try:
                        worker.kill()
                    except ProcessLookupError:
                        pass
                pid, status, usage = os.wait4(worker.pid, os.WNOHANG)
                if not pid:
                    continue
                worker.returncode = os.waitstatus_to_exitcode(status)
                del workers[tag]
                receipt = dict(output=pin(output), log=pin(log), exit=worker.returncode,
                               cpu_s=round(usage.ru_stime + usage.ru_utime, 6),
                               worker_awake_s=round(awake() - launched, 3), free_bytes_before=free)
                completed[tag] = receipt
                print(f"{tag}: {receipt['cpu_s']:.3f} CPU s, exit {receipt['exit']}", flush=True)
            if not workers and awake() >= deadline:
                break
            if workers:
                time.sleep(.10)
    finally:
        for worker, *_ in workers.values():
            try:
                worker.kill()
            except ProcessLookupError:
                pass
            _, status, _ = os.wait4(worker.pid, 0)
            worker.returncode = os.waitstatus_to_exitcode(status)
        checkpoint(stage + "_SEAL", status="SEALED" if len(completed) == len(packets) and
                   all(row["exit"] == 0 for row in completed.values()) else "PARTIAL",
                   cases=completed, omitted=sorted(packets.keys() - completed.keys()))
    return completed


def score_ceiling(case, out):
    result = grade(case, out, "plant")
    # The archived grader describes portfolio search. Here the pair is supplied.
    if not result["legal_keys"]:
        result["miss"] = ("full path without legal given roles" if result["coverage"] == 1027
                          else "hidden rows unresolved on the supplied sites")
    return result


def ceiling():
    deadline = begin("STAGE1", 2400)
    verify(read(OUT / "STAGE0.json")["ceiling_binary"], CEILING)
    cases = opened_cases()
    packets = {}
    # Start with the previously completed sheets, then alternate the two cohorts.
    known_reads = sorted(tag for tag, (_, _, row) in cases.items() if row["read"])
    rest = [f"{group}-{tag}" for tag in TAGS for group in ("dev", "pilot")]
    for tag in dict.fromkeys([*known_reads, *rest]):
        case, seed, prior = cases[tag]
        sites = [case["key"]["sites"][a] for a in case["movers"]]
        packets[tag] = pack(case, 5, seed, 300, deadline, sites)
    runs = batch("STAGE1", packets, CEILING, deadline)
    rows = {}
    for tag, (case, _, prior) in cases.items():
        sites = [case["key"]["sites"][a] for a in case["movers"]]
        row = dict(sites=sites, widths=case["sizes"], fires=case["fires"],
                   extra_letter=LETTERS[case["movers"][1]], prior_rank=prior["true_extra_site_rank"],
                   prior_best_pair=prior["best_pair_sites"], prior_best_widths=prior["best_pair_sizes"],
                   prior_best_coverage=prior["coverage"], prior_true_coverage=prior["true_pair_coverage"],
                   prior_wrong_extra=prior["wrong_extra_site_in_best_pair"])
        if tag in runs and runs[tag]["exit"] == 0:
            output = ROOT / verify(runs[tag]["output"])["path"]
            row.update(score_ceiling(case, output))
        row["run"] = runs.get(tag)
        rows[tag] = row
    reads = sum(row.get("read", False) for row in rows.values())
    exact = sum(row.get("exact", False) for row in rows.values())
    completed = sum(row.get("native_cpu_s") is not None for row in rows.values())
    cpu = sum(run["cpu_s"] for run in runs.values())
    checkpoint("STAGE1", status="PASS" if reads >= 10 else "FAIL" if completed == 16 else "TIME_LIMIT",
               reads=reads, exact=exact, completed=completed, required=10, total_cpu_s=round(cpu, 6),
               cap_cpu_s=300, rows=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("intake", "ceiling"))
    args = parser.parse_args()
    for sig in (signal.SIGTERM, signal.SIGINT):
        signal.signal(sig, throw_interrupt)
    if args.stage == "intake":
        intake()
    else:
        ceiling()


if __name__ == "__main__":
    main()
