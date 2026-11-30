"""Run at most two guarded range workers and persist only status data."""

from collections import deque
from contextlib import contextmanager
import json
import os
import select
import signal
import subprocess
import sys

from eb2125_protocol import (
    ARCHIVE_PROTOCOL, CAP, CAPPED, CONSISTENT, LANE1, MEMORY, OUTCOMES, REFUTED,
    ROOT, SIZES, WIDTH, WORK, WORKERS, awake, free_disk, read, write,
)

LIFETIME_CPU = 14400


def packet(glyphs, pattern):
    return dict(n=83, reader_count=27, width=WIDTH, ciphertext=glyphs, pattern=pattern)


def size_status(row):
    if row["status"] == CAPPED:
        return {str(size): "UNRESOLVED_CPU_CAP" for size in SIZES}
    if row["status"] == CONSISTENT:
        selected = row.get("consistent_size")
        return {str(size): "CONSISTENT" if size == selected else "UNRESOLVED" for size in SIZES}
    raise ValueError(row["status"])


def wait4(child, options):
    pid, status, usage = os.wait4(child.pid, options)
    if pid:
        child.returncode = os.waitstatus_to_exitcode(status)
        return usage


class RangeProcess:
    def __init__(self, archive, stage, serial):
        from ft1578_runtime import task_info

        self.task_info = task_info
        self.free_bytes = free_disk()
        self.buffer = b""
        self.pending = None
        self.cpu_total = 0.0
        self.max_rss = self.max_threads = 0
        self.private_vm = None
        self.log_path = WORK / f"{stage}-{serial:05}.log"
        launcher, guard = (LANE1 / spec["path"] for spec in archive["builds"])
        command = [str(launcher), str(MEMORY), str(LIFETIME_CPU), sys.executable, "-B",
                   str(ROOT / "scripts/eb2125_worker.py"), str(guard.parent), str(ARCHIVE_PROTOCOL)]
        with self.log_path.open("wb") as log:
            self.child = subprocess.Popen(command, cwd=WORK, stdin=subprocess.PIPE,
                                          stdout=subprocess.PIPE, stderr=log)
        self.fd = self.child.stdout.fileno()

    def send(self, job):
        self.pending = job
        self.began = awake()
        self.child.stdin.write((json.dumps(job[1], separators=(",", ":")) + "\n").encode())
        self.child.stdin.flush()

    def sample(self):
        rss, _, threads = self.task_info(self.child.pid)
        self.max_rss = max(self.max_rss, rss)
        self.max_threads = max(self.max_threads, threads)
        if self.max_rss >= MEMORY or self.max_threads > 1:
            raise RuntimeError(f"Range worker exceeded resource bounds: {self.log_path}")

    def receive(self):
        data = os.read(self.fd, 65536)
        if not data:
            usage = wait4(self.child, 0)
            self.max_rss = max(self.max_rss, usage.ru_maxrss)
            if (self.pending is None or self.private_vm is None or self.max_rss >= MEMORY
                    or self.child.returncode not in (-signal.SIGPROF, -signal.SIGXCPU)):
                raise RuntimeError(f"Unexpected worker exit {self.child.returncode}: {self.log_path}")
            used = usage.ru_utime + usage.ru_stime - self.cpu_total
            return self.finish(dict(status=CAPPED, cpu_s=used))
        self.buffer += data
        if b"\n" not in self.buffer:
            return None
        line, self.buffer = self.buffer.split(b"\n", 1)
        result = json.loads(line)
        self.cpu_total = result.pop("cpu_total")
        if result.get("ready"):
            assert self.pending is None
            self.private_vm = result["private_vm"]
            assert 0 < self.private_vm <= MEMORY
            assert result["cpu_limit"] == [LIFETIME_CPU, LIFETIME_CPU]
            return None
        if result["cpu_s"] >= CAP:
            result = dict(status=CAPPED, cpu_s=result["cpu_s"])
        return self.finish(result)

    def finish(self, result):
        assert self.pending is not None and result["status"] in OUTCOMES
        job, self.pending = self.pending, None
        return dict(job[0], **result, awake_s=round(awake() - self.began, 6))

    def close(self):
        if self.child.returncode is None:
            self.child.kill()
            wait4(self.child, 0)
        self.child.stdin.close()
        self.child.stdout.close()


class RangePool:
    def __init__(self, archive, stage):
        self.archive, self.stage = archive, stage
        self.workers = []
        self.serial = 0
        self.private_vm = []
        self.highest_rss = self.highest_threads = 0
        self.minimum_free = None
        self.guard_receipts = []

    def start_workers(self, count):
        while len(self.workers) < count:
            self.serial += 1
            worker = RangeProcess(self.archive, self.stage, self.serial)
            self.workers.append(worker)
            self.minimum_free = min(self.minimum_free or worker.free_bytes, worker.free_bytes)

    def observe(self, worker):
        self.highest_rss = max(self.highest_rss, worker.max_rss)
        self.highest_threads = max(self.highest_threads, worker.max_threads)
        if worker.private_vm is not None and worker.private_vm not in self.private_vm:
            self.private_vm.append(worker.private_vm)
        if len(self.guard_receipts) < 2:
            self.guard_receipts.extend(
                line for line in worker.log_path.read_text().splitlines()
                if line.startswith("RLIMIT_AS=") and line not in self.guard_receipts)

    def run(self, jobs, deadline):
        pending = deque(jobs)
        sample_at = awake()
        while (pending or any(worker.pending for worker in self.workers)) and awake() < deadline:
            active = sum(worker.pending is not None for worker in self.workers)
            self.start_workers(min(WORKERS, active + len(pending)))
            for worker in self.workers:
                if pending and worker.private_vm is not None and worker.pending is None:
                    worker.send(pending.popleft())
            if awake() >= sample_at:
                for worker in self.workers:
                    worker.sample()
                    self.observe(worker)
                sample_at = awake() + .25
            timeout = max(0, min(.25, deadline - awake()))
            ready, _, _ = select.select([w.fd for w in self.workers], [], [], timeout)
            for worker in self.workers[:]:
                if worker.fd not in ready:
                    continue
                row = worker.receive()
                self.observe(worker)
                if worker.child.returncode is not None:
                    self.workers.remove(worker)
                    worker.close()
                if row is not None:
                    yield row

    def stats(self):
        return dict(process_launches=self.serial, memory_private_bytes=self.private_vm,
                    max_rss_bytes=self.highest_rss, max_sampled_threads=self.highest_threads,
                    minimum_free_before_launch=self.minimum_free, launcher_guard=self.guard_receipts)

    def close(self):
        for worker in self.workers:
            self.observe(worker)
            worker.close()
        self.workers.clear()


class PerCallPool:
    """Fallback to step 2124's original worker and its native per-process timer."""
    def __init__(self, archive, stage):
        self.archive, self.stage = archive, stage
        self.serial = 0

    def run(self, jobs, deadline):
        from unittest.mock import patch
        import rc2124_run as original

        jobs = list(jobs)
        lookup = {self.serial + j: info for j, (info, _) in enumerate(jobs)}
        arguments = [(self.stage, self.serial + j, case["ciphertext"], case["pattern"])
                     for j, (_, case) in enumerate(jobs)]
        self.serial += len(jobs)
        name = f"fallback-{self.stage}-{self.serial}"
        with patch.multiple(original, OUT=WORK, WORK=WORK):
            rows, _ = original.run(name, arguments, self.archive, deadline)
        for row in rows:
            if row["status"] in OUTCOMES:
                yield dict(lookup[row["crib_id"]], **{
                    k: row[k] for k in ("status", "cpu_s", "awake_s", "proof_horizon", "crib_closure")
                    if k in row})

    def stats(self):
        return dict(per_call_jobs=self.serial)

    def close(self):
        pass


@contextmanager
def pool(archive, stage, batch):
    worker_pool = (RangePool if batch else PerCallPool)(archive, stage)
    try:
        yield worker_pool
    finally:
        worker_pool.close()
