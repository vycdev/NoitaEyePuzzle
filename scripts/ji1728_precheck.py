"""Verify the opened 83-card panel and test macOS resident accounting."""

from datetime import datetime
import hashlib
import signal
import subprocess
import sys

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from nj1606_common import replay
from sc1409_replay_io import text_hash
from sd1716_packets import plant

WORK = ROOT / "generated/jointinit83_1728"
OUT = ROOT / "results/jointinit83_1728_20261124"
OLD = ROOT / "results/sealedhidden83_1723_20261124"
ARCHIVE = ROOT / "generated/sealedhidden83_1723"
PANEL_COMMIT = "48ff3ecf4"
START_UTC = "2026-11-24T11:18:23+00:00"


def checkpoint(tag, **fields):
    start = read(OUT / "START.json")["start_awake"]
    elapsed = awake() - start
    write(OUT / f"{tag}.json", dict(utc=utc(), awake_seconds=round(elapsed, 3),
                                   remaining_awake_seconds=round(14400 - elapsed, 3), **fields))
    print(tag, fields.get("status"), round(elapsed, 3), flush=True)


def checked(spec):
    return ROOT / verify(spec)["path"]


def published(name):
    path = OLD / f"{name}.json"
    frozen = subprocess.check_output(["git", "show", f"{PANEL_COMMIT}:{path.relative_to(ROOT)}"],
                                     cwd=ROOT)
    assert path.read_bytes() == frozen, path
    return pin(path)


def memory_probe():
    from sh1727_panel import probe

    binary = WORK / "memory"
    subprocess.run(["clang", "-Wall", "-Wextra", "-Werror", "-O2",
                    str(ROOT / "scripts/ji1728_memory.c"), "-o", str(binary)], check=True)
    probe_data = WORK / "memory-probe.bin"
    with probe_data.open("wb") as stream:
        chunk = bytes([7]) * (1 << 20)
        for _ in range(128):
            stream.write(chunk)
    limit = 224 << 20
    command = [str(ARCHIVE / "assets/sh1723_footprint"), str(limit), "20", str(binary), str(probe_data)]
    result = subprocess.run(command, check=True, capture_output=True, text=True, timeout=30)
    probe_data.unlink()
    names = ("resident_bytes", "footprint_bytes", "external_bytes", "internal_bytes")
    samples = {}
    for line in result.stdout.splitlines():
        stage, *sizes = line.split()
        samples[stage] = dict(zip(names, map(int, sizes), strict=True))
    baseline, mapped, dirty = (samples[x] for x in ("baseline", "file", "file_and_private"))
    assert mapped["resident_bytes"] - baseline["resident_bytes"] >= 120 << 20
    assert mapped["external_bytes"] - baseline["external_bytes"] >= 120 << 20
    assert mapped["footprint_bytes"] - baseline["footprint_bytes"] < 16 << 20
    assert dirty["footprint_bytes"] - mapped["footprint_bytes"] >= 120 << 20
    assert dirty["resident_bytes"] > limit > dirty["footprint_bytes"]
    cap_control = probe(64, "footprint-probe", awake() + 30)
    assert cap_control["returncode"] == -signal.SIGKILL
    return dict(probe=samples, probe_limit_bytes=limit, fatal_64mib_control=cap_control)


def precheck():
    free = free_disk()
    names = ("FREEZE", "SEALED_INPUTS", "SELECTIONS", "S2_EN0_STARTS", "DECISION_fi0",
             "DECISION_en-shuffle", "S2_GRADES", "HARD_MEMORY_CORRECTION", "READ_COMPATIBILITY")
    receipts = {name: published(name) for name in names}
    freeze, intake, selections, en0, fi0, null = (read(OLD / f"{name}.json") for name in names[:6])
    correction = read(OLD / "HARD_MEMORY_CORRECTION.json")
    for spec in (*freeze["code"].values(), *freeze["assets"].values(), *freeze["launcher"],
                 freeze["schedule"], *freeze["sources"].values(), *correction["code"], *correction["assets"]):
        verify(spec)
    en0_packet = intake["inputs"]["en0"]
    for spec in en0_packet.values():
        verify(spec)
    progress = read(checked(selections["start_checkpoints"]))["en0"]
    assert len(progress) == len(en0["rows"]) == 16
    for row in en0["rows"]:
        start = progress[str(row["index"])]
        assert start["status"] == "FINISHED" and start["hits"] == row["supplied_hits"]
        verify(start["proposal"])
        verify(start["soft"])
    for field in ("proposal", "soft"):
        verify(selections["cases"]["en0"][field])
    fi0_packet, fi0_key = (read(checked(fi0[field])) for field in ("packet", "witness"))
    physical = replay(fi0_packet, fi0_key, "L1249") | {"text_sha256": text_hash(fi0_key["plaintext"])}
    assert physical == fi0["replay"] and physical["messages"] == 9 and physical["letters"] == 1027
    fresh, key = plant("known-key", checked(freeze["sources"]["en"]), 17280197, 17280201, hidden=True)
    known = replay(fresh, key, "L1249")
    assert known["messages"] == 9 and known["letters"] == 1027
    memory = memory_probe()
    timing = null["trials"]["engine"]["timing"]
    assert timing["footprint_confirmed"] and timing["returncode"] == -signal.SIGPROF
    assert timing["peak_sampled_lifetime_footprint_bytes"] - timing["footprint_limit_bytes"] == 6984
    memory["historical"] = {k: v for k, v in timing.items() if k.endswith("_bytes") or k == "returncode"}
    checkpoint("STAGE0", status="PASS", disk_before_bytes=free, published=receipts,
               en0_packet=en0_packet, verified_proposal_pairs=16, fi0_replay=physical,
               fresh_replay=known, fresh_packet_sha256=hashlib.sha256(repr(fresh).encode()).hexdigest(),
               memory=memory)


if __name__ == "__main__":
    environment(WORK / "tmp")
    if not (OUT / "START.json").exists():
        elapsed = (datetime.fromisoformat(utc()) - datetime.fromisoformat(START_UTC)).total_seconds()
        write(OUT / "START.json", dict(start_utc=START_UTC, start_awake=awake() - elapsed,
                                      hard_awake_seconds=14400, clock="CLOCK_UPTIME_RAW"))
    checkpoint("STAGE0_START", status="RUNNING")
    try:
        precheck()
    except BaseException as error:
        checkpoint("STAGE0", status="FAILED", error=repr(error))
        raise
