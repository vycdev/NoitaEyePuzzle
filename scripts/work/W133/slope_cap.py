"""Post-grade diagnosis of the sole capped two-hidden-slope packet."""

from collections import Counter
from itertools import product
import signal
from time import perf_counter, process_time

from exact import Problem
from packets import GENERATED, RESULTS, dump, load
from phase import independent
from run import CAP_SECONDS, PacketTimeout, timer_expired, verify_seal


def main():
    public = GENERATED / "slopes.public.json"
    forecast = GENERATED / "slopes.forecasts.json"
    commitment = verify_seal("slopes", public, forecast)
    packet = next(row for row in load(public) if (row["case"], row["arm"]) == ("FI4", "plant"))
    assert load(RESULTS / "slopes.json")["rows"]["FI4/plant"]["status"] == "CAP"
    started = perf_counter()
    line = independent("slope_census", [packet])[0]
    independent_wall = perf_counter() - started

    classes = Counter()
    started = process_time()
    signal.signal(signal.SIGPROF, timer_expired)
    signal.setitimer(signal.ITIMER_PROF, CAP_SECONDS)
    try:
        for a, b in product(range(1, packet["q"]), repeat=2):
            trial = Problem({**packet, "slopes": [*packet["slopes"][:2], a, b]}, (0, 1))
            if trial.parameters is None:
                status = "linear inconsistency"
            elif trial.space.impossible:
                status = "forced forbidden equality"
            else:
                status = f"candidate dimension {trial.dimension}"
            classes[status] += 1
        outcome = "COMPLETE"
    except PacketTimeout:
        outcome = "CAP"
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    dump(RESULTS / "slope_cap.json", {
        "commitment": commitment, "packet": "FI4/plant", "scored_run_status": "CAP",
        "independent_census_output": line, "independent_wall_seconds": independent_wall,
        "algebraic_profile_status": outcome, "algebraic_profile_cpu_seconds": process_time() - started,
        "algebraic_status_counts": classes,
    })


if __name__ == "__main__":
    main()
