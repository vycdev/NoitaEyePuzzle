"""Watch the 31-card long job's own solver child and reap it with resource accounting."""
import os
import shutil
import signal
import subprocess

from cn1420_run import resident
from es1487_watch import GIB, RESERVE, awake, utc
from sc1409_replay_io import pin, write


class Child:
    def __init__(self, job, work, remaining):
        self.job = job
        self.work = work
        self.began = awake()
        self.free = shutil.disk_usage(work).free
        self.launched = utc()
        if self.free < 6 * GIB or remaining() < job.cap + RESERVE:
            write(self.work / "outputs" / f"{job.name}.timing.json",
                  dict(status="NOT_LAUNCHED", free_bytes_before=self.free,
                       remaining_seconds=remaining(), utc=self.launched, budget_seconds=job.cap))
            raise RuntimeError(f"{job.name}: minimum disk or awake time unavailable")
        self.command = list(map(str, job.command(self.began)))
        self.log = self.work / "outputs" / f"{job.name}.log"
        self.peak = 0
        self.samples = []
        self.next_sample = 0
        with self.log.open("w") as stream:
            self.proc = subprocess.Popen(self.command, stdout=stream, stderr=subprocess.STDOUT)

    def poll(self):
        rss = resident(self.proc.pid)
        self.peak = max(self.peak, rss)
        waited, status, metrics = os.wait4(self.proc.pid, os.WNOHANG)
        elapsed = awake() - self.began
        watchdog = None
        if not waited and (self.peak >= 4 * GIB or elapsed >= self.job.cap):
            watchdog = "memory" if self.peak >= 4 * GIB else "time"
            waited, status, metrics = self.kill_and_reap()
        if waited:
            self.proc.returncode = os.waitstatus_to_exitcode(status)
            self.peak = max(self.peak, metrics.ru_maxrss)
            if self.peak >= 4 * GIB:
                watchdog = "memory"
        if elapsed >= self.next_sample or waited:
            if rss:
                self.samples.append([round(elapsed, 3), rss, self.peak])
            self.next_sample = elapsed + 1
        if not waited:
            return None
        result = dict(command=self.command, launched_utc=self.launched, free_bytes_before=self.free,
                      budget_seconds=self.job.cap, awake_seconds=elapsed,
                      watchdog=watchdog, peak_rss_bytes=self.peak, returncode=self.proc.returncode,
                      reaped=True, cpu_seconds=metrics.ru_utime + metrics.ru_stime, rss_trace=pin(self.trace()), log=pin(self.log))
        write(self.work / "outputs" / f"{self.job.name}.timing.json", result)
        if self.proc.returncode != 0 and watchdog is None:
            raise RuntimeError(f"{self.job.name} exited {self.proc.returncode}, see {self.log}")
        return result

    def trace(self):
        path = self.work / "outputs" / f"{self.job.name}.rss.json"
        write(path, self.samples)
        return path

    def kill_and_reap(self):
        # This PID belongs to our unreaped Popen child. Popen.kill() can poll
        # and reap it first, which would lose the CPU and RSS data from wait4.
        try:
            os.kill(self.proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        waited, status, metrics = os.wait4(self.proc.pid, 0)
        self.proc.returncode = os.waitstatus_to_exitcode(status)
        return waited, status, metrics

    def stop(self):
        if self.proc.returncode is None:
            self.kill_and_reap()
