"""Snapshot and invoke the hash-checked eb2125 warm worker on synthetic data."""

import importlib.util
import json
import os
from pathlib import Path
import select
import shutil
import signal
import subprocess
import sys

from ct2127_common import LANE1, LANE3, OUT, PREVIOUS, WORK, awake, check, pin, pinned, read, write

RANGE = WORK / "range"
ENGINE = RANGE / "engine"
ARCHIVE = LANE1 / "results/twotiergate_2103_20261130"
BANK = LANE3 / "results/eyebank_2125_20261130"
PARENT = LANE3 / "results/rangecheck_2124_20261130"
REFUTED = "REFUTED"
CAPPED = "SURVIVES_CAPPED"
BUILD = WORK / "build"


def copy_pin(spec, destination, base):
    source = pinned(spec, base)
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)
    actual = pin(destination)
    assert all(actual[k] == spec[k] for k in ("bytes", "sha256"))
    return actual


def audit_cs_sources():
    path = PREVIOUS / "PILOT_PROTOCOL.json"
    protocol = read(path)
    assert protocol["solver"] == read(PREVIOUS / "CS2122_V1.json")
    assert all(item["path"].startswith("scripts/") for item in protocol["sources"])
    pins = [pin(pinned(item)) for item in protocol["sources"]]
    write(OUT / "CS2122_SOURCE_AUDIT.json", dict(status="PASS", protocol=pin(path), sources=pins))


def snapshot():
    audit_cs_sources()
    freeze_path = pinned(read(BANK / "FROZEN.json")["freeze"], LANE3)
    freeze = read(freeze_path)
    parent_path = pinned(freeze["parent_freeze"], LANE3)
    parent = read(parent_path)
    protocol_pin = read(pinned(read(ARCHIVE / "FREEZE.json")["hash_receipt"], LANE1))["protocol"]
    protocol_path = pinned(protocol_pin, LANE1)
    protocol = read(protocol_path)
    assert protocol["id"] == "tg2103-v1" and protocol["tier1"]["cap"] == freeze["cpu_cap_per_crib_s"] == 30
    assert Path(importlib.util.find_spec("pysolvers").origin) == pinned(protocol["backend"])
    worker_specs = [
        next(row for row in rows if row["path"] == f"scripts/{name}")
        for rows, name in ((freeze["harness"], "eb2125_worker.py"),
                           (freeze["harness"], "eb2125_protocol.py"),
                           (parent["harness"], "rc2124_protocol.py"))
    ]
    workers = [copy_pin(row, RANGE / Path(row["path"]).name, LANE3) for row in worker_specs]
    sources = [copy_pin(row, ENGINE / row["path"], LANE1) for row in protocol["source"]]
    cs_path = PREVIOUS / "CS2122_V1.json"
    cs = read(cs_path)
    config = dict(cs)
    builds = {}
    for spec in cs["builds"]:
        filename = Path(spec["path"]).name
        builds[filename] = copy_pin(spec, BUILD / filename, PREVIOUS.parents[1])
        assert builds[filename]["sha256"] == spec["sha256"]
    assert [builds[Path(row["path"]).name]["sha256"] for row in protocol["builds"]] == [
        row["sha256"] for row in protocol["builds"]]
    config.update(proof_solver=builds["cadical"], proof_checker=builds["lrat-trim"],
                  reader_build=str(BUILD.relative_to(PREVIOUS.parents[1])))
    shutil.copy2(protocol_path, RANGE / "TG2103_V1.json")
    record = dict(cs2122=pin(cs_path), range_freeze=pin(freeze_path), parent_freeze=pin(parent_path),
                  range_model=pin(protocol_path), local_range_model=pin(RANGE / "TG2103_V1.json"),
                  range_workers=workers, model_sources=sources, builds=builds,
                  backend=protocol["backend"], proof_config=config)
    write(OUT / "BUILDS.json", record)
    return config


def worker():
    from ctypes import CDLL
    sys.path.insert(0, str(RANGE))
    import eb2125_protocol
    import rc2124_protocol
    import eb2125_worker

    CDLL(None).pthread_set_qos_class_self_np(9, 0)
    rc2124_protocol.LANE1 = eb2125_protocol.LANE1 = eb2125_worker.LANE1 = ENGINE
    sys.argv = [str(RANGE / "eb2125_worker.py"), str(BUILD), str(RANGE / "TG2103_V1.json")]
    eb2125_worker.main()


class WarmWorker:
    """One single-threaded worker with its original per-call native CPU timer."""

    def __init__(self, deadline):
        self.deadline = deadline
        self.child = None
        self.last_cpu = 0
        self.launches = 0

    def __enter__(self):
        return self

    def receive(self):
        while True:
            check(self.deadline)
            ready, _, _ = select.select([self.child.stdout], [], [], max(0, min(.25, self.deadline - awake())))
            if ready:
                return self.child.stdout.readline()

    def launch(self):
        check(self.deadline)
        command = [BUILD / "js2005-v1", str(5 << 30), "14400", sys.executable, "-B", __file__, "worker"]
        self.launches += 1
        with (RANGE / f"warm-{os.getpid()}-{self.launches}.log").open("wb") as log:
            self.child = subprocess.Popen(command, cwd=RANGE, stdin=subprocess.PIPE,
                                          stdout=subprocess.PIPE, stderr=log)
        if not (line := self.receive()):
            raise RuntimeError(f"Warm worker could not start: {log.name}")
        ready = json.loads(line)
        assert ready["ready"] and 0 < ready["private_vm"] <= 5 << 30
        assert ready["cpu_limit"] == [14400, 14400]
        self.last_cpu = ready["cpu_total"]

    def call(self, case, width=(8, 16)):
        if self.child is None:
            self.launch()
        self.send(case, width)
        return self.finish(self.receive())

    def send(self, case, width=(8, 16)):
        self.started = awake()
        self.child.stdin.write((json.dumps(dict(case, width=width), separators=(",", ":")) + "\n").encode())
        self.child.stdin.flush()
    def finish(self, line):
        if line:
            row = json.loads(line)
            self.last_cpu = row.pop("cpu_total")
            if row["cpu_s"] >= 30:
                row = dict(status=CAPPED, cpu_s=row["cpu_s"])
        else:
            _, status, usage = os.wait4(self.child.pid, 0)
            self.child.returncode = os.waitstatus_to_exitcode(status)
            used = usage.ru_utime + usage.ru_stime - self.last_cpu
            if self.child.returncode != -signal.SIGPROF:
                raise RuntimeError(f"Warm worker exited {self.child.returncode}")
            row = dict(status=CAPPED, cpu_s=used)
            self.close()
        return dict(row, awake_s=round(awake() - self.started, 6))

    def close(self):
        if self.child is not None:
            if self.child.returncode is None:
                self.child.kill()
                self.child.wait()
            self.child.stdin.close()
            self.child.stdout.close()
            self.child = None

    def __exit__(self, *_):
        self.close()


if __name__ == "__main__":
    assert sys.argv[1:] == ["worker"]
    worker()
