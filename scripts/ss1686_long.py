"""Prepare a time-bounded follow-up request and capture the named Finnish job."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
from time import sleep

from ft1578_runtime import Child, awake, pin, read, verify, write
from ss1686_run import (CASE_CAP, OUT, PARENT, ROOT, SOURCE, STOCK, TIMER, WORK,
                        begin, call_arm, case_run, checkpoint, configure, input_paths,
                        verify_pipeline)

RUN = PARENT / "long"
DRAFT = OUT / "LONGJOB_REQUEST_DRAFT.json"
ORDERED_CAP = 4*3600
PYTHON = Path("/Users/vycdev/eyeloop/venv/bin/python")
LOG = Path("/Users/vycdev/eyeloop/longjob/job.log")
OLD = ROOT.with_name("NoitaEyePuzzle-longjob-fulltextlong_1578_20261122") / (
    "results/fulltextlong_1578_20261122")
OLD_RUN = OLD / "generated"


def stage4():
    end = begin(4)
    stage2 = read(OUT / "STAGE2.json")
    stage3 = read(OUT / "STAGE3.json")
    pilot = stage2.get("cases", {}).get("pilot-en-960", {})
    ranking = (pilot.get("opened_checks") or {}).get("mean_true_rank_wrong_used")
    if stage3["status"] == "PASS":
        target = "43-card L1249 hidden-letter English and Finnish archived plants"
        kind = "43"
    elif stage2["status"] == "DID_NOT_PASS" and ranking is not None and ranking <= 3:
        target = "pilot-en stock piece [0,1] with ranked L1249 move choices"
        kind = "ordered"
    else:
        checkpoint("STAGE4", status="NO_DRAFT", mean_rank_wrong_used=ranking,
                   stage2=stage2["status"], stage3=stage3["status"],
                   reason="The 43-card branch requires a sealed pass. The ordered-pilot branch "
                          "requires an opened gate failure and a mean true rank of at most three.")
        return
    verify_pipeline()
    RUN.mkdir(exist_ok=True)
    pilot_end = min(awake() + 600, end-5)
    work = RUN / "pilot"
    work.mkdir(exist_ok=True)
    if kind == "ordered":
        path, root = input_paths("pilot-en-960")
        proposal = ROOT / verify(pilot["proposal"])["path"]
        old = ROOT / "results/suffixnogood37_1674_20261123/STAGE2B_DECISIONS.json"
        reference = read(old)["decisions"]["pilot-en-960"]["search_seal"]
        archived = SOURCE / reference["path"]
        verify(reference, archived)
        frontier = read(archived)["open_frontier"]
        assert len(frontier) == 1 and frontier[0]["path"] == [0, 1]
        pilot_receipt = call_arm(path, root, proposal, "ordered", 0, "pilot", pilot_end-awake(), work)
        planned = pilot_receipt.get("ordered")
        assert planned and planned["piece_literals"] == frontier[0]["literals"]
        inputs = dict(packet=pin(path), root=pin(root), proposal=pin(proposal),
                      archived_piece=frontier[0]["literals"])
        request_cap = ORDERED_CAP
        stop = "Stop on one independently verified all-nine replay, both lane lists exhausted, " \
               "or four hours per lane. Record caps as unresolved."
    else:
        archive = ROOT / "results/nextjob33_1606_20261122/inputs"
        en_packet = archive / "l1249-43-en-960.json"
        en_root = archive / "l1249-43-en-960.root.json"
        fi = read(STOCK)["inputs"]["43-fi-960"]
        for name, source, spec in (("43-en-960", (en_packet, en_root), (None, None)),
                                   ("43-fi-960", tuple(SOURCE / fi[k]["path"] for k in ("packet", "root")),
                                    (fi["packet"], fi["root"]))):
            from ss1686_run import copied
            for src, dst, expected in zip(source, input_paths(name), spec, strict=True):
                copied(src, dst, expected)
        inputs = {label: [pin(p) for p in input_paths(label)] for label in ("43-en-960", "43-fi-960")}
        pilot_receipt = case_run("43-en-960", *input_paths("43-en-960"), work, 600, pilot_end)
        request_cap = CASE_CAP
        stop = "Stop each case at its first legal all-nine replay after both arm checks, " \
               "restricted exhaustion, or 2400 awake seconds. Record caps as unresolved."
    valid = pilot_receipt["status"] in {"REPLAY", "TIME_CAP", "RESTRICTED_EXHAUSTED"}
    assert valid, pilot_receipt
    draft = dict(step=1686, name="smoothseed37_1686_followup", kind=kind, target=target,
                 command=[str(PYTHON), "-B", "scripts/ss1686_long.py", "long"], cwd=str(ROOT),
                 workers=2, threads_per_worker=1, expected_hours=round(request_cap/3600, 2),
                 max_hours=round((request_cap+120)/3600, 2), submitted=False, inputs=inputs,
                 slot_available_after_utc="2026-11-24T00:22:00Z",
                 pipeline=pin(OUT / "FREEZE.json"), pilot_limit_seconds=600,
                 pilot_receipt=pilot_receipt, stop_rule=stop)
    write(DRAFT, draft)
    checkpoint("STAGE4", status="DRAFT_ONLY", target=target, draft=pin(DRAFT),
               mean_rank_wrong_used=ranking)


def finish_long_case(label):
    spec = read(DRAFT)
    verify(spec["pipeline"])
    checks = spec["inputs"][label]
    packet, root = input_paths(label)
    for audit, path in zip(checks, (packet, root), strict=True):
        verify(audit, path)
    case_run(label, packet, root, RUN / label, CASE_CAP, awake()+CASE_CAP)


def long():
    """Two disjoint cubelists, or two independent prepared 43-card packets."""
    decision = read(DRAFT)
    assert decision and decision["workers"] == 2
    verify_pipeline()
    RUN.mkdir(exist_ok=True)
    workers = {}
    timeout = decision["max_hours"] * 3600
    try:
        if decision["kind"] == "ordered":
            inp = decision["inputs"]
            args = [ROOT / verify(inp[name])["path"] for name in ("packet", "root", "proposal")]
            for lane in range(2):
                name = f"ordered-{lane}"
                output = RUN / f"{name}.json"
                workers[name] = Child("ss1686_worker.py",
                    lambda started: ("finish", *args, TIMER, STOCK, output, "ordered", lane, started,
                                     ORDERED_CAP, os.getpid()),
                    RUN / f"{name}.log", ORDERED_CAP), output
        else:
            for tag in ("43-en-960", "43-fi-960"):
                workers[tag] = Child("ss1686_long.py", ("case", tag), RUN / f"{tag}.log",
                                     timeout), RUN / tag / "decision.json"
        results = {}
        stop = None
        while len(results) < len(workers):
            for name, (worker, output) in workers.items():
                if name in results:
                    continue
                timing = worker.poll(stop or ("threads" if worker.peak_threads > 1 else None))
                if timing is None:
                    continue
                receipt = read(output)
                results[name] = dict(timing=timing, snapshot=pin(output) if receipt else None,
                                     status=receipt["status"] if receipt else "ERROR")
                if decision["kind"] == "ordered" and receipt and receipt["status"] == "REPLAY":
                    assert receipt["ordered"]["piece_literals"] == decision["inputs"]["archived_piece"]
                    stop = "other_lane_replayed"
            if len(results) < len(workers):
                sleep(.5)
        write(RUN / "LONG_DECISIONS.json", results)
    finally:
        for worker, _ in workers.values():
            if worker.result is None:
                worker.poll("interrupted")


def stage5():
    events = [line for line in LOG.read_text().splitlines() if " 83-fi-full:" in line] if LOG.exists() else []
    if not events:
        return None
    event = events[-1]
    checkpoint("STAGE5_START", status="OBSERVED", event_utc=event.split()[0])
    ledger = read(OLD_RUN / "LEDGER.json")
    terminal = ledger["finished"].get("83-fi-full")
    attempt = ledger["attempts"]["83-fi-full"][-1]
    path = OLD_RUN / "units/83-fi-full" / f"attempt-{attempt['number']:03}" / "SNAPSHOT.json"
    try:
        raw = path.read_bytes()
    except FileNotFoundError:
        raw = None
    snapshot = json.loads(raw) if raw else None
    snapshot_pin = dict(path=str(path), bytes=len(raw), sha256=sha256(raw).hexdigest()) if raw else None
    certificates = [*snapshot.get("certificates", [])] if snapshot else []
    verified = []
    if certificates:
        from fm1577_common import decrypt, encrypt, legal

        inputs = read(OLD / "INPUTS.json")["units"]["83-fi-full"]
        packet_pin = inputs["packet"]
        clone = OLD.parent.parent
        packet = read(clone / packet_pin["path"])
        verify(packet_pin, clone / packet_pin["path"])
        sites = packet["sites"]
        for certificate in certificates:
            key = certificate.get("witness", certificate)
            names, moves, bodies = (key[k] for k in ("q", "T", "plaintext"))
            ok = (sorted(names) == list(range(packet["n"])) and
                  all(legal(row, j, sites, "L1249", packet["n"]) for j, row in enumerate(moves))
                  and len(bodies) == 9 and encrypt(bodies, names, moves, sites) == packet["ciphertext"]
                  and decrypt(packet["ciphertext"], names, moves, sites) == bodies)
            verified.append(ok)
    completion = re.search(r": ([A-Z_]+) after ([0-9.]+)s$", event)
    status = completion[1] if completion else "RUNNING"
    compact = None if snapshot is None else snapshot | {
        "certificates": [{k: v for k, v in cert.items() if k != "witness"} for cert in certificates]
    }
    row = dict(event=event, status=status, seconds=float(completion[2]) if completion else (
                   snapshot.get("elapsed") if snapshot else None),
               finished_receipt=terminal, compact_snapshot=compact,
               snapshot=snapshot_pin,
               all_nine_replay=any(verified), certificate_count=len(certificates),
               verified_keys=sum(verified))
    write(OUT / "LONGJOB_1578_83FI.json", row)
    checkpoint("STAGE5", status=status, receipt=pin(OUT / "LONGJOB_1578_83FI.json"))
    return row


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("draft", "check83", "long", "case"))
    parser.add_argument("label", nargs="?")
    cli = parser.parse_args()
    configure()
    if cli.mode == "draft":
        stage4()
    elif cli.mode == "check83":
        stage5()
    elif cli.mode == "long":
        long()
    else:
        finish_long_case(cli.label)
