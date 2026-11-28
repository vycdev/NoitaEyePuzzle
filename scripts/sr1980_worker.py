"""Run one exact practice-puzzle search and checkpoint the CPU split."""
from collections import Counter
from pathlib import Path
import sys
from time import process_time

from ft1578_runtime import read, write
from jl1966_cases import at_zero
from sr1980_model import build, next_key


def run(path):
    started = process_time()
    case = read(path)
    if "pattern" in case:
        case = at_zero(case)
    profile = Counter()
    model = build(case)
    profile["parse_and_build"] = process_time() - started
    last = -3.0

    def save(status):
        write(path.with_name("status.json"), dict(
            status=status, shape=model.shape(), profile=dict(profile),
            worker_cpu_seconds=round(process_time() - started, 6),
            solver=model.solver.accum_stats()))

    def progress():
        nonlocal last
        elapsed = process_time() - started
        if elapsed - last >= 3:
            save("SEARCHING")
            last = elapsed

    try:
        witness = next_key(model, profile, progress)
        if witness:
            write(path.with_name("witness.json"), witness)
        save("KEY" if witness else "KEYLESS")
    finally:
        model.solver.delete()


if __name__ == "__main__":
    run(Path(sys.argv[1]))
