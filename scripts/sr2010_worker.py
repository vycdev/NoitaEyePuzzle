"""Record decision CPU time while using the frozen Separator search unchanged."""
from pathlib import Path
import sys
from time import process_time

from ft1578_runtime import write
import mf1956_worker as guard
import ws1993_worker as worker


def main():
    target, build = map(Path, sys.argv[1:])
    guard.WORK = build
    guard.check_limit()

    def timed_write(path, data):
        if path.name == "witnesses.json":
            write(target.with_name("decision.json"), dict(status="KEY", cpu=process_time()))
        if path.name == "status.json" and data["status"] == "KEYLESS":
            write(target.with_name("decision.json"), dict(status="KEYLESS", cpu=process_time()))
        write(path, data)

    worker.write = timed_write
    worker.solve(target)


if __name__ == "__main__":
    main()
