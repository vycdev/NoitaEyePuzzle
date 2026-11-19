"""Wait for the published CLAUSELEAN report inside the measured Stage 0 window."""
from subprocess import CalledProcessError, TimeoutExpired
import time

from sg1470_common import (
    ENGINE_WAIT, LIMIT, OUT, ROOT, awake, checkpoint, git, remaining, setup, utc, write,
)

REPORT = "notes/CLAUSELEAN_20261119.md"


def main():
    setup()
    polls = []
    next_poll = awake()
    deadline = next_poll + remaining() - (LIMIT - ENGINE_WAIT)
    while awake() < deadline:
        if next_poll > awake():
            time.sleep(min(30, next_poll-awake(), max(0, deadline-awake())))
            continue
        row = dict(utc=utc(), elapsed_seconds=LIMIT-remaining())
        try:
            git("fetch", "origin", "main")
            row["origin"] = git("rev-parse", "origin/main").decode().strip()
            commit = git("log", "-1", "--format=%H", "origin/main", "--", REPORT).decode().strip()
            subject = git("show", "-s", "--format=%s", commit).decode().strip() if commit else ""
            row.update(report_commit=commit or None, subject=subject or None)
        except (CalledProcessError, TimeoutExpired) as exc:
            row["error"] = str(exc)
            commit, subject = "", ""
        polls.append(row)
        write(OUT / "ORIGIN_POLLS.json", polls)
        print("Origin poll", row, flush=True)
        if commit and "CLAUSELEAN" in subject.upper():
            git("merge", "--ff-only", "origin/main")
            checkpoint("ENGINE_LANDED", status="READY", revision=commit, subject=subject)
            return
        next_poll += 600
    checkpoint("STAGE0", status="ENGINE_PUBLICATION_TIMEOUT", waited_seconds=ENGINE_WAIT,
               last_poll=polls[-1] if polls else None)


if __name__ == "__main__":
    main()
