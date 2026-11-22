"""Measure initialization while calling the pinned synthetic ending worker."""
from pathlib import Path
import sys

from fm1577_common import awake, write
import lg1603_worker as worker


def fixed_stream(packet, case, prior, seed, stop):
    if seed is not None:
        yield seed
    return "NO_FIXED_PICK"


def main():
    output, stop, packet, prior, assets, language, mode = sys.argv[1:]
    output, packet, assets = map(Path, (output, packet, assets))
    prior = None if prior == "-" else Path(prior)
    timing = output.with_suffix(".build.json")
    worker.configure_worker()
    worker.c1.ASSETS = assets
    worker.restrict([packet, prior, output, output.with_suffix(".json.tmp"),
                     timing, timing.with_suffix(".json.tmp"), Path(worker.c1.GUARDS),
                     *map(Path, worker.c1.paths(language))])
    initialize = worker.initialize

    def time_build(solver, case):
        start = awake()
        pool = initialize(solver, case)
        write(timing, dict(build_seconds=awake() - start))
        return pool

    worker.initialize = time_build
    if mode == "fixed":
        worker.key_stream = fixed_stream
    else:
        assert mode == "fallback"
    worker.search(packet, prior, output, float(stop), language)


if __name__ == "__main__":
    main()
