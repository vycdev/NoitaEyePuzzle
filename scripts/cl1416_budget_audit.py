"""Grade saved CLAUSE38 checkpoints that precede a memory watchdog stop."""
import sys

from cl1416_run import OUT, WORK, checked, checkpoint, configure, need, pin, read
from cl1416_stages import frozen_inputs, load_numpy, parse, pool_grade


def audit(receipt_names):
    frozen, cases = frozen_inputs()
    load_numpy()
    outcomes = {}
    for name in receipt_names:
        path = OUT / f"{name}.json"
        receipt = read(path)
        if receipt["status"] != "WATCHDOG_MEMORY" or not receipt["grading"]["all_verified"]:
            continue
        tag = receipt["timings"]["tag"].split("_", 1)[1]
        raw_path = checked(receipt["raw_output"])
        raw = read(raw_path)
        cap_bytes = frozen["engine"]["watchdog_rss_bytes"]
        if raw["peak_rss_bytes"] >= cap_bytes:
            previous = WORK / "outputs" / f"{raw_path.stem}_in_budget_snapshot.json"
            if not previous.exists():
                outcomes[tag] = dict(status="NO_IN_BUDGET_CHECKPOINT", receipt=pin(path))
                continue
            raw_path, raw = previous, read(previous)
        need(0 < raw["peak_rss_bytes"] < cap_bytes, "checkpoint exceeded memory budget")
        spec = cases[tag]
        grading = pool_grade(parse(checked(spec["solver_input"])), tag, spec, raw,
                             receipt["timings"]["cap_seconds"], frozen["scoring"], True)
        outcomes[tag] = dict(status="PRE_WATCHDOG_CHECKPOINT", receipt=pin(path),
                             checkpoint=pin(raw_path), snapshot_peak_rss_bytes=raw["peak_rss_bytes"],
                             watchdog_peak_rss_bytes=receipt["timings"]["peak_rss_bytes"],
                             grading=grading)
    return outcomes


if __name__ == "__main__":
    configure()
    records = audit(sys.argv[1:])
    checkpoint("WATCHDOG_CHECKPOINTS", status="GRADED", cases=records,
               rule="Use the frozen selectors on complete witnesses in a saved snapshot "
                    "whose cumulative RSS peak was strictly below the watchdog limit.",
               frozen_full_run_grades_preserved=True, new_solver_calls=0)
