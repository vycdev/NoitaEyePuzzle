"""Observe the archived puzzle readers at build and search boundaries."""

from pathlib import Path
import os
import sys
from time import process_time
from unittest.mock import patch

from ft1578_runtime import read, write


def observing(base, target):
    phases = []

    def finish(event, solver=None):
        event["end_cpu"] = process_time()
        if solver is not None:
            event["conflicts"] = solver.accum_stats()["conflicts"] - event.get("initial_conflicts", 0)
        write(target / "phases.json", phases)

    class Observed(base):
        def __init__(self, *args, **kwargs):
            self.role = None
            self.constructing = True
            if base.__name__ == "CribJoin":
                self.role = args[2]
            event = self.begin("initial_build", None)
            try:
                super().__init__(*args, **kwargs)
                event["horizon"] = self.active
            finally:
                self.constructing = False
                finish(event)

        def begin(self, phase, horizon):
            event = dict(phase=phase, horizon=horizon, role=self.role, start_cpu=process_time())
            phases.append(event)
            write(target / "phases.json", phases)
            return event

        def extend(self, horizon):
            if self.constructing:
                return super().extend(horizon)
            event = self.begin("extension", horizon)
            try:
                return super().extend(horizon)
            finally:
                finish(event)

        def next_key(self, tick):
            event = self.begin("search", self.active)
            event["initial_conflicts"] = self.solver.accum_stats()["conflicts"]
            try:
                return super().next_key(tick)
            finally:
                finish(event, self.solver)

    return Observed


def twin(source, target, build):
    import jl1966_model as join
    import sb2005_model as sb
    import sb2005_worker as worker

    # Frozen worker already reports conflict counts and warm-pass CPU. This adds
    # build intervals, including a checkpoint before a horizon is fully built.
    model_type = observing(sb.BoundJoin, target)
    sys.argv = [sys.argv[0], str(source), str(build), "first"]
    original_next = join.joint_key

    def observe_next(model, progress, observe):
        if not isinstance(model, model_type):
            return original_next(model, progress, observe)
        event = model.begin("search", model.active)
        before = model.solver.accum_stats()["conflicts"]
        try:
            return original_next(model, progress, observe)
        finally:
            event.update(end_cpu=process_time(), initial_conflicts=before,
                         conflicts=model.solver.accum_stats()["conflicts"]-before)
            phases = read(target / "phases.json")
            phases[-1].update(event)
            write(target / "phases.json", phases)

    with patch.object(worker, "build", lambda *a, **k: sb.build(*a, **k, model_type=model_type)):
        with patch.object(join, "joint_key", observe_next):
            worker.main()


def two(source, target, cap, build):
    sys.path.insert(0, str(build))
    import cx2108_search as search

    names = build.parent / "names.json"
    sys.argv[:] = [sys.argv[0], str(source), str(target), str(cap - 3), str(names)]
    with patch.object(search, "CribJoin", observing(search.CribJoin, target)):
        search.main()


if __name__ == "__main__":
    mode, incoming, directory, cap, build = sys.argv[1:]
    write(Path(directory) / "launch_context.json", dict(controller=os.getppid(), worker=os.getpid()))
    if mode == "twin":
        twin(Path(incoming), Path(directory), Path(build).parent)
    else:
        two(Path(incoming), Path(directory), int(cap), Path(build))
