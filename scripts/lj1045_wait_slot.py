"""Blocking, low-power terminal-slot wait; only the authorized status operation.

Check every ten minutes. A short heartbeat lets the executor retain control
without long blocking tool calls. No job-copy data is opened here.
"""
import sys
sys.dont_write_bytecode = True
import datetime
import time
from lj1045_prepare import status, utc, write, OUT


def main():
    begin = time.monotonic()
    beginutc = utc()
    nextcheck = begin
    cutoff = datetime.datetime.fromisoformat('2026-11-05T05:10:40+00:00')
    checks = 0
    while datetime.datetime.now(datetime.timezone.utc) < cutoff:
        now = time.monotonic()
        if now >= nextcheck:
            text = status('stage2_wait_checkpoint')
            checks += 1
            # One scheduler slot: a changed current job also proves964 is no
            # longer running. Exact old-job status is resolved only afterwards.
            if ('joint_long_964_20261103' not in text or
                any(' '+v in text for v in ('finished', 'expired', 'failed', 'stopped'))):
                write(OUT/'WAIT1045.json', dict(started_utc=beginutc, ended_utc=utc(), status='TERMINAL_OBSERVED',
                      elapsed_blocking_wait_seconds=time.monotonic()-begin,
                      numerical_workers=0, status_checks=checks, scheduler_observation=text))
                return
            nextcheck = now+600
        time.sleep(min(50, max(1, nextcheck-time.monotonic())))
        print(utc()+' waiting for terminal964 slot; no numerical worker', flush=True)
    write(OUT/'WAIT1045.json', dict(started_utc=beginutc, ended_utc=utc(), status='TIME_RESERVE_CUTOFF',
          elapsed_blocking_wait_seconds=time.monotonic()-begin,
          numerical_workers=0, status_checks=checks))


if __name__ == '__main__':
    main()
