"""Observe proposals and partial candidates without changing frozen reader decisions."""

import os
from pathlib import Path
import sys
from unittest.mock import patch

from ft1578_runtime import GIB, read, write
from sx1825_loop import supplied_hits


def observe(config, memory):
    import fm1577_worker
    import sp1710_search
    import wr1784_worker
    import wt1694_solver

    packet, root, first, inputs, output, partial = (
        Path(config[name]) for name in ("packet", "root", "first", "inputs", "output", "partial"))
    puzzle = read(packet)
    seen = set()
    best = -1
    observations = 0
    original_init = sp1710_search.RepairPuzzle.__init__
    original_prefix = sp1710_search.PrefixReplay.__init__
    search_reads = wt1694_solver.limit_search_reads
    file_reads = fm1577_worker.limit_reads
    extra = [partial, partial.with_suffix(".json.tmp")]

    def keep(key, source):
        nonlocal best, observations
        token = (bytes(key["q"]), tuple(map(bytes, key["T"])))
        if token in seen:
            return
        seen.add(token)
        observations += 1
        hits = supplied_hits(puzzle, key)
        if hits > best:
            best = hits
            write(partial, dict(key={name: key[name] for name in ("q", "T")}, observations=observations,
                                supplied_hits=hits, source=source))

    def init(self, stack, case, masks, guess, end, native=None):
        keep(guess, "reader proposal")
        original_init(self, stack, case, masks, guess, end, native)

    def prefix(self, *args, **kwargs):
        original_prefix(self, *args, **kwargs)
        original_trace = self.pool.trace

        def trace(key, pushes, values):
            keep(key, "reader SAT candidate before suffix check")
            return original_trace(key, pushes, values)

        self.pool.trace = trace

    with (patch.object(sp1710_search.RepairPuzzle, "__init__", init),
          patch.object(sp1710_search.PrefixReplay, "__init__", prefix),
          patch.object(wt1694_solver, "limit_search_reads", lambda paths: search_reads([*paths, *extra])),
          patch.object(fm1577_worker, "limit_reads", lambda paths: file_reads([*paths, *extra]))):
        return wr1784_worker.main(memory, "reader", packet, root, first, inputs, output,
                                  str(config["deadline"]), str(config["parent"]))


def main():
    action, config_path, *rest = sys.argv[1:]
    config = read(config_path)
    memory = str(5 * GIB)
    if action == "launch":
        (budget,) = rest
        guard = Path(config["assets"]) / "sh1723_footprint"
        os.execv(guard, [str(guard), memory, budget, sys.executable, "-B", __file__, "work", config_path])
    if action != "work":
        raise ValueError(action)
    assert os.getppid() == config["parent"]
    import wr1784_rule
    import wr1784_worker

    assets = Path(config["assets"])
    with patch.multiple(wr1784_rule, WORK=Path(config["work"]), ASSETS=assets,
                        SOUND_ROOT=assets / "sound-root.dylib"):
        if config["phase"] == "root":
            wr1784_worker.main(memory, "root", config["packet"], config["root"])
        else:
            observe(config, memory)


if __name__ == "__main__":
    main()
