"""Run one packet through the frozen CP-SAT puzzle reader."""
from pathlib import Path
import sys
from time import process_time

from ortools.sat.python import cp_model

from cp2001_data import read, verify_key, write
from cp2001_model import EXTEND_BEYOND_FAILURE, FINAL_LOOKAHEAD, Model, WARM, extended_horizons, solver


def solve(case, folder):
    rows = []
    lengths = list(map(len, case["ciphertext"]))
    k = max(map(len, case["pattern"]))
    horizons = list(map(len, case["pattern"]))
    started = process_time()

    def save(status, **details):
        write(folder / "worker.json", dict(status=status, phases=rows, **details))

    with (folder / "solver.log").open("w", buffering=1) as logfile:
        phase = 0
        while True:
            lookahead, seconds = WARM[phase] if phase < len(WARM) else (FINAL_LOOKAHEAD, None)
            horizons = [min(n, max(x, p + lookahead))
                        for n, x, p in zip(lengths, horizons, map(len, case["pattern"]), strict=True)]
            model = Model(case, horizons)
            stats = dict(attempt=len(rows) + 1, horizon=horizons, crib=k, warm_wall_seconds=seconds,
                         start_cpu=round(process_time() - started, 6), shape=model.shape())
            rows.append(stats)
            save("RUNNING")
            print(f"CP2001_ATTEMPT {stats['attempt']} {horizons}", file=logfile)
            engine = solver(log=True)
            engine.log_callback = lambda s: print(s.rstrip(), file=logfile)
            if seconds is not None and horizons != lengths:
                engine.parameters.max_time_in_seconds = seconds

            class FirstSolution(cp_model.CpSolverSolutionCallback):
                def on_solution_callback(self):
                    stats["first_candidate_cpu"] = round(process_time() - started, 6)
                    stats["first_candidate_wall"] = self.wall_time
                    save("RUNNING")

            status = engine.solve(model.model, FirstSolution())
            stats.update(status=engine.status_name(status), end_cpu=round(process_time() - started, 6),
                         conflicts=engine.num_conflicts, branches=engine.num_branches,
                         wall_seconds=engine.wall_time,
                         deterministic_seconds=engine.response_proto.deterministic_time)
            if status == cp_model.INFEASIBLE:
                save("KEYLESS")
                return
            if status == cp_model.OPTIMAL or status == cp_model.FEASIBLE:
                key = model.key(engine.value)
                new_horizons, missing = extended_horizons(case, key, horizons)
                stats["first_missing_readers"] = missing
                if not missing:
                    text = verify_key(case, key)
                    write(folder / "key.json", dict(key, plaintext=text))
                    save("KEY", reencrypted_messages=len(text), first_full_cpu=stats["first_candidate_cpu"])
                    return
                assert any(a > b for a, b in zip(new_horizons, horizons, strict=True))
                horizons = new_horizons
            elif status != cp_model.UNKNOWN:
                save("ERROR", diagnostic=engine.response_stats())
                return
            elif seconds is None or horizons == lengths:
                save("UNKNOWN")
                return
            phase += 1


if __name__ == "__main__":
    packet_path, folder = map(Path, sys.argv[1:])
    solve(read(packet_path), folder)
