"""Run session 2 with the frozen launcher, three-hour clock and footprint receipts."""

import ctypes
from datetime import datetime
import os
import signal
import subprocess
import sys

from ft1578_runtime import GIB, LIBPROC, ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from nj1606_common import replay
from sc1409_replay_io import text_hash
import sh1723_guarded as guarded
import sh1723_run as frozen

OUT = frozen.OUT
START = OUT / "S2_START.json"
START_UTC = "2026-11-24T10:36:07+00:00"
PUSHED = {
    "FREEZE": "c60012192",
    "SEALED_INPUTS": "f3c69bb78",
    "SELECTIONS": "b0ccfbee7",
    "HARD_MEMORY_CORRECTION": "6ceee4c52",
    "DECISION_fi-shuffle": "a4f6f02c0",
    "DECISION_en0": "2ff7ed949",
    "DECISION_fi0": "9a4d56139",
}
READING = ("en-shuffle", "en1", "fi1")


def start_clock():
    if not START.exists():
        began = datetime.fromisoformat(START_UTC)
        current = datetime.fromisoformat(utc())
        write(START, dict(start_utc=START_UTC, start_awake=awake() - (current - began).total_seconds(),
                          hard_awake_seconds=10800, closeout_reserve_awake_seconds=1800,
                          clock="CLOCK_UPTIME_RAW; initial UTC observations on the awake Mac anchored the start"))


def install_clock():
    old_clock = frozen.current_clock
    frozen.current_clock = lambda session: read(START) if session == 2 else old_clock(session)
    frozen.SESSION_SECONDS = 10800
    labels = {
        "STAGE2_START_S2": "STAGE1_SELECTION_CHECK",
        "STAGE3_START_S2": "STAGE1_START",
        "STAGE3_S2": "STAGE1",
        "STAGE4_START_S2": "STAGE2_START",
    }
    checkpoint = frozen.checkpoint

    def session_checkpoint(label, session, **fields):
        # DECISION is the shared six-case receipt namespace consumed by the frozen grader.
        name = label if label.startswith("DECISION_") else "S2_" + labels.get(label, label)
        return checkpoint(name, session, **fields)

    frozen.checkpoint = session_checkpoint


def footprint(pid, usage):
    if LIBPROC.proc_pid_rusage(pid, 4, usage) == 0:
        return usage[30]  # rusage_info_v4.ri_lifetime_max_phys_footprint on macOS arm64
    return 0


def install_telemetry():
    base = frozen.Worker

    class FootprintWorker(base):
        def __init__(self, *args, **kwargs):
            self.usage = (ctypes.c_uint64 * 64)()
            self.peak_footprint = self.samples = 0
            super().__init__(*args, **kwargs)

        def poll(self, stop=False):
            peak = footprint(self.child.pid, self.usage)
            self.peak_footprint = max(self.peak_footprint, peak)
            self.samples += bool(peak)
            result = super().poll(stop)
            if result is not None:
                result.update(peak_sampled_lifetime_footprint_bytes=self.peak_footprint,
                              footprint_samples=self.samples)
            return result

    frozen.Worker = FootprintWorker


def probe(mib, action, stage_deadline):
    cap = mib << 20
    command = [str(frozen.ASSETS / "sh1723_footprint"), str(cap), "20", sys.executable, "-B",
               str(ROOT / "scripts/sh1723_guarded_worker.py"), str(cap), action]
    result = subprocess.run(command, capture_output=True, text=True,
                            timeout=min(25, stage_deadline - awake()))
    lines = (result.stderr + result.stdout).splitlines()
    assert f"FOOTPRINT_ACTIVE {cap}" in lines, (mib, lines)
    expected = -signal.SIGKILL if mib == 64 else 0
    assert result.returncode == expected, (mib, result.returncode, lines)
    if mib == 256:
        assert "128 MiB committed" in lines, lines
    return dict(limit_bytes=cap, returncode=result.returncode, log=lines)


def precheck():
    stage_deadline = min(read(START)["start_awake"] + 900, frozen.deadline(2))
    free = free_disk()
    frozen.checkpoint("STAGE0_START", 2, status="RUNNING", stage_deadline_awake=stage_deadline,
                      free_disk_bytes=free)
    commits = {name: frozen.published(OUT / f"{name}.json") for name in PUSHED}
    assert all(commits[name].startswith(prefix) for name, prefix in PUSHED.items()), commits
    settings, intake, selections = [read(OUT / f"{name}.json") for name in
                                     ("FREEZE", "SEALED_INPUTS", "SELECTIONS")]
    assert selections["inputs_commit"] == commits["SEALED_INPUTS"]
    assert tuple(settings["reading_order"]) == frozen.ORDER
    assert settings["reading_cpu_seconds"] == frozen.READ_CPU == 1500
    assert settings["closeout_reserve_awake_seconds"] == frozen.CLOSEOUT == 1800
    assert settings["phase_cpu_limits"] == [list(phase) for phase in frozen.PHASE_CAPS]
    for spec in (*settings["code"].values(), *settings["assets"].values(), *settings["launcher"],
                 settings["schedule"], selections["start_checkpoints"]):
        verify(spec)
    assert tuple(sorted(intake["evaluator_commitments"])) == tuple(sorted(frozen.PLANTS))
    frozen.lock_check(intake["evaluator_commitments"])
    for row in intake["inputs"].values():
        verify(row["packet"])
        verify(row["root"])
    for row in selections["cases"].values():
        assert row["finished"] == row["resolved"] == 16 and not row["pending"]
        verify(row["proposal"])
        verify(row["soft"])
    for tag, expected in zip(READING, ((13, 318), (13, 945), (10, 959)), strict=True):
        selection = selections["cases"][tag]
        assert (selection["index"], selection["supplied_hits"]) == expected
    correction = read(OUT / "HARD_MEMORY_CORRECTION.json")
    assert correction["other_limit_bytes"] == 5 * GIB
    assert correction["ranked_limit_bytes"] == 9 * GIB // 2
    controls = {str(mib): probe(mib, action, stage_deadline) for mib, action in
                ((64, "footprint-probe"), (256, "footprint-probe"),
                 (4608, "footprint-check"), (5120, "footprint-check"))}
    decision = read(OUT / "DECISION_fi0.json")
    assert decision["status"] == "CERTIFIED" and decision["packet"] == intake["inputs"]["fi0"]["packet"]
    packet, key = [read(frozen.checked(decision[field])) for field in ("packet", "witness")]
    observed = replay(packet, key, "L1249") | {"text_sha256": text_hash(key["plaintext"])}
    assert observed == decision["replay"] and observed["messages"] == 9 and observed["letters"] == 1027
    frozen.lock_check(intake["evaluator_commitments"])
    assert awake() <= stage_deadline, "The 15-minute precheck limit elapsed"
    frozen.checkpoint("STAGE0", 2, status="PASS", free_disk_bytes=free, pushed_commits=commits,
                      receipt_pins={name: pin(OUT / f"{name}.json") for name in PUSHED},
                      packet_root_pairs=6, selected_proposal_pairs=6, finished_starts=96,
                      locked_answers=4, answer_content_reads=0, footprint_controls=controls,
                      fi0_replay=observed)


def main():
    assert sys.argv[1:] == ["run", "--session", "2"]
    environment(frozen.WORK / "tmp")
    start_clock()
    install_clock()
    try:
        guarded.install()
        precheck()
    except Exception as exc:
        frozen.checkpoint("STAGE0", 2, status="FAILED", reason=repr(exc))
        raise
    install_telemetry()
    frozen.main()


if __name__ == "__main__":
    main()
