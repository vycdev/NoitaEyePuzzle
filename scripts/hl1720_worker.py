"""Run one unchanged 83-card proposal with optional pilot progress samples."""

import ctypes
from pathlib import Path
import signal
import sys
import time


def proposal(packet, root, schedule, output, index, cap, monitor):
    signal.setitimer(signal.ITIMER_PROF, max(.001, cap - time.process_time()))
    from wt1713_worker import proposal as frozen_proposal

    if monitor:
        import numpy as np
        import wt1694_solver as ranked
        from ft1578_runtime import read
        from ms1705_moves import prefix_assignment
        from ss1686_moves import prefix_hits

        data = read(packet)
        n, a = data["n"], data["a"]
        readers = np.asarray(data["sites"], dtype=np.intc)
        ranking = None
        observations = {0, 39, 79, 119, 159}

        def progress(frame, event, result):
            nonlocal ranking
            if event != "return" or frame.f_code.co_name != "joint_step" or result is None:
                return
            parent = frame.f_back
            if parent.f_code.co_name != "smooth_start":
                return
            state = parent.f_locals
            iteration = state["iteration"]
            if iteration not in observations:
                return
            from he1699_engine import ASSETS

            before = time.process_time()
            if ranking is None:
                ranked.BINARY = ASSETS / "rank.dylib"
                ranking = ranked.NativeRanking().rank
            loss, moves, names, best_iteration = state["best"] or (
                result[2], state["pmat"], state["qmat"], iteration)
            if result[2] < loss:
                loss, moves, names, best_iteration = result[2], state["pmat"], state["qmat"], iteration
            moves = moves[:, :, (np.arange(n) + 1) % n]
            q = np.argsort(state["scope"]["hard"](names)).tolist()
            rows = []
            buffer = np.empty((1, n), dtype=np.intc)
            for x, weights in enumerate(moves):
                size = ranking(n, x, readers, a, np.ascontiguousarray(weights), 1, 0, 0,
                               np.empty(0, dtype=np.intc), buffer, ctypes.byref(ctypes.c_int()))
                assert size == 1
                rows.append(buffer[0].tolist())
            raw = prefix_hits(data, dict(q=q, T=rows))
            _, reassigned = prefix_assignment(state["p"], readers, rows, state["qmask"])
            print(f"PROGRESS {iteration + 1} {best_iteration + 1} {before:.6f} "
                  f"{time.process_time() - before:.6f} {max(raw, reassigned)}", flush=True)

        sys.setprofile(progress)
    try:
        frozen_proposal(packet, root, schedule, output, index)
    finally:
        if monitor:
            sys.setprofile(None)
        signal.setitimer(signal.ITIMER_PROF, 0)


if __name__ == "__main__":
    packet, root, schedule, output, index, cap, monitor = sys.argv[1:]
    proposal(*map(Path, (packet, root, schedule, output)), int(index), float(cap), monitor == "pilot")
