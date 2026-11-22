"""Serial resource limits and receipts for the frozen Noita card-touch comparison."""

import ctypes
from datetime import UTC, datetime
from hashlib import sha256
from itertools import islice
import json
import os
from pathlib import Path
import resource
import shutil
import subprocess
import sys
import time

from ct1616_experiment import (
    COMPUTE_SECONDS, FRAMING, MANIFEST_ROW_BYTES, OLD, OLD_PINS, OUT, PROOF_BYTES, PUBLIC,
    SEEDS, VERIFY_SECONDS, WORK, build, measure_eye, now, panel, panel_summary, replay_public,
    rows, timed,
)
from ct1616_proof import canonical, require
from tb1614_bound import MAX_PROOF_NODES
from tr1611_packets import read

PYTHON = Path.home() / "eyeloop/venv/bin/python"
CAPS = dict(BUILD=360, PILOT=390, CONFIRM=1980, EYE=25)
SYNTHETIC = ("BUILD", "PILOT", "CONFIRM")
EXPECTED = dict(BUILD=14, PILOT=24, CONFIRM=128, EYE=1)
HARD_SECONDS, CLOSEOUT_SECONDS = 7200, 90
MIN_DISK, MAX_RSS = 6 * 2**30, 2 * 2**30
MAX_SCRATCH_PROOFS = 42 * 2**20
MAX_TRACKED = 2**20
PROTOCOL = OUT / "PROTOCOL.json"


def stamp():
    return dict(utc=datetime.now(UTC).isoformat(),
                awake_seconds=round(now() - read(WORK / "start.json")["awake_ns"] / 1e9, 6),
                disk_free_bytes=shutil.disk_usage(WORK).free)


def write(name, value, *, compact=False):
    scratch, target = WORK / f"{name}.writing", OUT / f"{name}.json"
    body = canonical(value) if compact else json.dumps(value, indent=2, sort_keys=True).encode()
    body += b"\n"
    require(len(body) < MAX_TRACKED, f"{name} exceeds the tracked blob ceiling")
    scratch.write_bytes(body)
    scratch.replace(target)


def pin(path):
    path = Path(path)
    body = path.read_bytes()
    return dict(path=str(path), bytes=len(body), sha256=sha256(body).hexdigest())


def pins():
    old_pins = []
    for filename, expected in OLD_PINS.items():
        got = pin(OLD / filename)
        assert got["sha256"] == expected, got["path"]
        old_pins.append(got)
    old_plan = read(OLD / "PROTOCOL.json")
    assert all(old_plan["framing"][key] == value for key, value in FRAMING.items())
    for entry in (*old_plan["pins"], old_plan["toy_receipt_pin"]):
        assert pin(entry["path"]) == entry, entry["path"]
        old_pins.append(entry)
    assert old_plan["runtime"]["packet_awake_seconds"] == COMPUTE_SECONDS
    assert old_plan["runtime"]["packet_search_nodes"] == MAX_PROOF_NODES
    return old_pins


def own_pins():
    return [pin(f"scripts/ct1616_{part}.py") for part in ("proof", "experiment", "run")]


def passed(stage):
    return (read(OUT / f"{stage}_RUN.json")["status"] == "PASS"
            and read(OUT / f"{stage}.json")["status"] == "PASS")


def freeze():
    assert passed("BUILD") and not PROTOCOL.exists()
    assert read(OUT / "BUILD_RUN.json")["code_pins"] == own_pins()
    old = read(OLD / "PROTOCOL.json")
    write("PROTOCOL", dict(
        **stamp(), predecessor_inputs=pins(), code=own_pins(), framing=FRAMING, seeds=SEEDS,
        seed_rule="stage base + 1000*language index (EN 0, FI 1) + pair index; existing arm offsets",
        panels=dict(PILOT=old["pilot"], CONFIRM=old["confirm"]), controls=old["controls"],
        statistic=old["statistic"], public=old["public"],
        build_manifest=pin(OUT / "BUILD_PACKETS.jsonl"), build_toys=pin(OUT / "TOYS.json"),
        proof_format=dict(
            json="sorted-key compact JSON; certificate payload hashes omit terminating newline",
            inputs="Raw distinct edge sets per glyph reconstructed from the framed glyphs",
            path_indices="Reduced paths ordered by length then by numeric edge mask; IDs zero-based",
            witnesses="Ascending positive trie edge IDs; the count is the proposed minimum",
            glyph_record="[glyph, witness_edges, nodes]; root last; leaves [0, path, ...]; branches [1, path, child, ...]",
            refutation_state="At root all reduced paths and budget len(witness)-1. Each sorted edge branch "
                             "removes its hit paths and subtracts one. Each reused ID must match both state fields.",
        ),
        runtime=dict(hard_awake_seconds=HARD_SECONDS, child_caps_seconds=CAPS, closeout_reserve=CLOSEOUT_SECONDS,
                     compute_seconds=COMPUTE_SECONDS, verifier_seconds=VERIFY_SECONDS,
                     search_nodes=MAX_PROOF_NODES, children_at_once=1, threads_per_child=1,
                     child_rss_ceiling_bytes=MAX_RSS, minimum_launch_disk_bytes=MIN_DISK),
        artifact=dict(
            compact_proof_payload_bytes=PROOF_BYTES, manifest_row_bytes=MANIFEST_ROW_BYTES,
            maximum_packet_counts=EXPECTED, synthetic_proof_scratch_bytes=MAX_SCRATCH_PROOFS,
            tracked_blob_bytes=MAX_TRACKED, total_tracked_budget_bytes=5 * MAX_TRACKED,
            synthetic_replay="replay-synthetic STAGE reconstructs the published seeds and independently verifies "
                             "the proofs against the tracked hashes. No public input is reopened.",
            public_replay="replay-public checks the self-contained proof and its saved framed glyphs.",
        ),
    ))


def check_freeze():
    plan = read(PROTOCOL)
    assert plan["code"] == own_pins() and plan["predecessor_inputs"] == pins()
    assert plan["build_manifest"] == pin(OUT / "BUILD_PACKETS.jsonl")
    assert plan["build_toys"] == pin(OUT / "TOYS.json")
    assert plan["seeds"] == SEEDS and plan["framing"] == FRAMING


def stream(stage, check, report):
    if stage == "BUILD":
        yield from build(report, check)
    else:
        yield from panel(stage, check)


def verified_packets(stage, check):
    manifest = OUT / f"{stage}_PACKETS.jsonl"
    bulk = WORK / f"{stage}_PROOFS.jsonl"
    records = []
    previous = sum((WORK / f"{prior}_PROOFS.jsonl").stat().st_size for prior in SYNTHETIC
                   if (WORK / f"{prior}_PROOFS.jsonl").exists())
    with manifest.open("xb") as index, bulk.open("xb") as storage:
        for record, proof in stream(stage, check, write):
            row = canonical(record) + b"\n"
            evidence = canonical(proof) + b"\n"
            require(len(row) <= MANIFEST_ROW_BYTES, "Packet manifest row exceeds byte limit")
            require(previous + storage.tell() + len(evidence) <= MAX_SCRATCH_PROOFS,
                    "Panel exceeds bulk proof byte limit")
            assert len(records) < EXPECTED[stage]
            storage.write(evidence)
            storage.flush()
            index.write(row)
            index.flush()
            records.append(record)
    assert len(records) == EXPECTED[stage]
    if stage == "BUILD":
        summary = dict(status="PASS", saved_minima_matched=len(records) - 1, stress=records[-1])
    else:
        summary = panel_summary(stage, records)
    summary.update(verified_packets=len(records), bulk_proofs=pin(bulk), manifest=pin(manifest))
    return summary


def grade_eye(check):
    assert passed("PILOT") and passed("CONFIRM")
    check()
    # The exclusive marker precedes the sole access to the public input file.
    with (OUT / "EYE_ATTEMPT.json").open("xb") as marker:
        marker.write(canonical(dict(**stamp(), input=str(PUBLIC), access="one frozen key-free evaluation")) + b"\n")
    summary, evidence, handoff = measure_eye(read(OUT / "CONFIRM.json"), check)
    write("EYE_PROOF", evidence, compact=True)
    summary["proof_file"] = pin(OUT / "EYE_PROOF.json")
    if handoff is not None:
        write("HANDOFF", handoff, compact=True)
        summary["handoff_file"] = pin(OUT / "HANDOFF.json")
    return summary


def worker(stage, deadline):
    start, cpu = stamp(), time.process_time()

    def check():
        if now() >= deadline:
            raise TimeoutError(f"{stage} stage awake cap")
        if resource.getrusage(resource.RUSAGE_SELF).ru_maxrss >= MAX_RSS:
            raise MemoryError("Child peak reached 2 GiB RSS")

    try:
        check()
        if stage == "BUILD":
            pins()
        else:
            check_freeze()
        if stage == "CONFIRM":
            assert passed("PILOT")
        result = grade_eye(check) if stage == "EYE" else verified_packets(stage, check)
        check()
    except Exception as exc:
        manifest = OUT / f"{stage}_PACKETS.jsonl"
        write(stage, dict(**stamp(), started=start, status="ERROR",
                          verified_packets=len(rows(manifest)) if manifest.exists() else 0,
                          error=f"{type(exc).__name__}: {exc}"))
        raise
    write(stage, dict(**result, **stamp(), started=start, stage_cpu_seconds=round(time.process_time() - cpu, 6)))


def supervise(stage):
    launch = OUT / f"{stage}_LAUNCH.json"
    assert not launch.exists() and not (OUT / f"{stage}.json").exists()
    start, cpu, initial = now(), time.process_time(), stamp()
    assert initial["disk_free_bytes"] >= MIN_DISK, "Launch blocked below 6 GiB free disk"
    assert initial["awake_seconds"] + CAPS[stage] + CLOSEOUT_SECONDS <= HARD_SECONDS, "Stage exceeds remaining awake budget"
    deadline = start + CAPS[stage]
    write(f"{stage}_LAUNCH", dict(**initial, awake_cap_seconds=CAPS[stage]))
    libproc = ctypes.CDLL("/usr/lib/libproc.dylib")
    buffer = ctypes.create_string_buffer(256)
    peak, stopped, status = 0, None, None
    log_path = WORK / f"{stage.lower()}.log"
    with log_path.open("xb") as log:
        child = subprocess.Popen([str(PYTHON), "-B", __file__, "worker", stage, str(deadline)],
                                 stdout=log, stderr=subprocess.STDOUT)
        try:
            while True:
                pid, code, usage = os.wait4(child.pid, os.WNOHANG)
                if pid:
                    status = code
                    break
                size = libproc.proc_pidinfo(child.pid, 4, 0, buffer, len(buffer))
                if size >= 16:
                    peak = max(peak, int.from_bytes(buffer.raw[8:16], "little"))
                if peak >= MAX_RSS or now() >= deadline:
                    stopped = "rss" if peak >= MAX_RSS else "awake"
                    child.kill()
                    _, status, usage = os.wait4(child.pid, 0)
                    break
                time.sleep(0.05)
        finally:
            if status is None:
                child.kill()
                child.wait()
            else:
                child.returncode = os.waitstatus_to_exitcode(status)

    peak = max(peak, usage.ru_maxrss)
    ok = child.returncode == 0 and stopped is None and peak < MAX_RSS
    write(f"{stage}_RUN", dict(
        **stamp(), status="PASS" if ok else "ERROR", code_pins=own_pins(), reaped=True,
        returncode=child.returncode, watchdog=stopped, peak_rss_bytes=peak,
        child_awake_seconds=round(now() - start, 6), child_cpu_seconds=round(usage.ru_utime + usage.ru_stime, 6),
        parent_cpu_seconds=round(time.process_time() - cpu, 6),
    ))
    if not ok:
        print(log_path.read_text(), end="")
    return ok and passed(stage)


def replay_synthetic(stage):
    """Regenerate deterministic packet evidence and compare all stable fields under the same caps."""
    assert stage in SYNTHETIC
    expected = rows(OUT / f"{stage}_PACKETS.jsonl")
    if stage == "BUILD":
        pins()
    else:
        check_freeze()
    bulk_path = WORK / f"{stage}_PROOFS.jsonl"
    saved = rows(bulk_path) if bulk_path.exists() else None
    if saved is not None:
        assert len(saved) == len(expected)
    regenerated = islice(stream(stage, lambda: None, lambda *_: None), len(expected))
    count = 0
    for index, ((actual, proof), prior) in enumerate(zip(regenerated, expected, strict=True)):
        assert {k: v for k, v in actual.items() if k not in ("compute", "verify", "minima")} == {
            k: v for k, v in prior.items() if k not in ("compute", "verify", "minima")}
        assert [list(pair) for pair in actual["minima"]] == prior["minima"]
        if saved is not None:
            assert saved[index] == proof
        count += 1
    return count


def run_stage(stage):
    success = supervise(stage)
    if not success:
        receipt = OUT / f"{stage}.json"
        failure = read(receipt) if receipt.exists() else {}
        write("STOP", dict(**stamp(), stage=stage, reason=failure.get("error", failure.get("status", "watchdog")),
                           public_attempted=(OUT / "EYE_ATTEMPT.json").exists()))
    print(f"{stage}: {'PASS' if success else 'STOP'}", flush=True)
    return success


def configure():
    temp = str(WORK.resolve())
    os.environ.update(TMPDIR=temp, TMP=temp, TEMP=temp, PYTHONDONTWRITEBYTECODE="1", XDG_CACHE_HOME=temp)
    for name in ("OMP", "OPENBLAS", "MKL", "NUMEXPR", "BLIS", "RAYON"):
        os.environ[f"{name}_NUM_THREADS"] = "1"
    os.environ["VECLIB_MAXIMUM_THREADS"] = "1"
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)


def main(args):
    configure()
    if args == ["build"]:
        return 0 if run_stage("BUILD") else 1
    if args == ["freeze"]:
        freeze()
    elif args == ["run"]:
        check_freeze()
        assert passed("BUILD")
        for stage in ("PILOT", "CONFIRM", "EYE"):
            if not run_stage(stage):
                return 1
    elif len(args) == 3 and args[0] == "worker":
        worker(args[1], float(args[2]))
    elif len(args) == 2 and args[0] == "replay-synthetic":
        print(replay_synthetic(args[1]), "verified synthetic certificates")
    elif args == ["replay-public"]:
        evidence = OUT / "EYE_PROOF.json"
        assert pin(evidence) == read(OUT / "EYE.json")["proof_file"]
        result, duration = timed("Saved public verifier", VERIFY_SECONDS, lambda: replay_public(evidence, lambda: None))
        print(json.dumps(dict(**result, verify=duration), sort_keys=True))
    else:
        raise SystemExit("Use build, freeze, run, replay-synthetic STAGE, or replay-public")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
