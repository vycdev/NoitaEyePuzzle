"""Clock, frozen build intake and child supervision for synthetic step 2097."""

from argparse import ArgumentParser
from pathlib import Path
import shutil
from unittest.mock import patch

import cs2093_run as archive
from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write

OUT = ROOT / "results/sizefreecrib_2097_20261129"
WORK = OUT / "generated"
BUILD = WORK / "build"
START = OUT / "START.json"
SIZES = range(8, 17)
JOB = Path.home() / "eyeloop/longjob/current.json"
BASE_CAP = 1800
SCREEN_CAP = 30
PORTFOLIO_CAP = 2400
RESERVE = 240


def start():
    began = awake()
    began_utc = utc()
    free = free_disk()
    job = read(JOB) or {}
    BUILD.mkdir(parents=True)
    write(START, dict(utc=began_utc, start_awake=began, hard_awake_seconds=14400, free_bytes=free,
                      worker_limit=1, longjob=job.get("name"), workload="Synthetic only"))


def time_left():
    start = read(START)
    return start["hard_awake_seconds"] + start["start_awake"] - awake()


def checkpoint(name, **fields):
    left = time_left()
    row = dict(utc=utc(), awake_s=round(read(START)["hard_awake_seconds"] - left, 3),
               remaining_awake_s=round(left, 3), free_bytes=shutil.disk_usage(ROOT).free, **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status"), row["awake_s"], flush=True)
    return row


def begin(name):
    if time_left() <= RESERVE:
        raise TimeoutError("Awake deadline reached with closeout reserve")
    return checkpoint(f"{name}_START", status="RUNNING", free_before=free_disk())


def baseline_specs():
    prior = read(archive.OUT / "STAGE2.json")["true"]
    return {row["sheet"]: row for row in prior[:2]}


def replay():
    begin("STAGE0")
    cutoff = read(START)["start_awake"] + 1800
    retained = {p["path"]: p for p in read(archive.OUT / "RETAINED.json")["generated"]}
    for name in ("js2005-v1", "mf1956_vm.dylib"):
        source = archive.BUILD / name
        expected = retained[str(source.relative_to(ROOT))]
        assert verify(expected)
        free_disk()
        shutil.copy2(source, BUILD / name)
        verify(expected, BUILD / name)
    import pysolvers
    backend = verify(read(archive.OUT / "STAGE0_CORRECTNESS.json")["backend"], pysolvers.__file__)
    solver = read(archive.previous.BASE)
    for entry in solver["source"]:
        verify(entry)
    en1 = baseline_specs()["EN1"]
    assert en1["input"] == retained[en1["input"]["path"]] and en1["status"] == "KEYLESS"
    with patch.multiple(archive, WORK=WORK, BUILD=BUILD, worker_limit=lambda: 1):
        [row] = archive.screen("replay", {"EN1": en1["input"]}, BASE_CAP, cutoff).values()
    old_dir = (ROOT / en1["input"]["path"]).parent
    new_dir = WORK / "replay/EN1"
    fields = ("status", "key", "reencrypted_bodies")
    assert tuple(row[k] for k in fields) == tuple(en1[k] for k in fields)
    new_status, old_status = (read(d / "status.json") for d in (new_dir, old_dir))
    assert new_status["status"] == old_status["status"] == "KEYLESS"
    log_matches = pin(new_dir / "worker.log")["sha256"] == pin(old_dir / "worker.log")["sha256"]
    return checkpoint("STAGE0_REPLAY", status="PASS", row=row, backend=backend,
                      builds=[pin(BUILD / name) for name in ("js2005-v1", "mf1956_vm.dylib")],
                      source_pins=len(solver["source"]), identical_normalized_decision=True,
                      historical_cpu_s=en1["cpu_s"], log_matches=log_matches,
                      comparison="Terminal decision, key presence and replay count. Warm-stage timings vary.")


def main():
    parser = ArgumentParser()
    parser.add_argument("stage", choices=["start", "replay", "correctness", "baseline", "profile", "portfolio", "freeze", "p31"])
    stage = parser.parse_args().stage
    if stage == "start":
        start()
        return
    environment(WORK / "tmp")
    interruptible()
    if stage == "replay":
        replay()
    else:
        import sf2097_stages

        getattr(sf2097_stages, stage)()


if __name__ == "__main__":
    main()
