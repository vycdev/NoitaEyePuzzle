"""Continue the control pilot with extra headroom for CPU sampling."""

from unittest.mock import patch

from pysat.solvers import Solver

import cp2106_engine as engine
import cp2106_run as run
from cp2106_intake import OUT, WORK, begin, remaining
from cp2106_proof import compact
from ft1578_runtime import environment, pin, read, write


def bounded_solve(case, directory, cap):
    stop = engine.cpu() + cap

    def factory(*args, **kwargs):
        solver = Solver(*args, **kwargs)
        limit = solver.conf_budget

        def safe_budget(conflicts):
            if stop - engine.cpu() <= 30:
                conflicts = min(conflicts, 128)
            return limit(conflicts)

        solver.conf_budget = safe_budget
        return solver

    with patch.object(engine, "Solver", factory):
        return engine.solve(case, directory, cap)


def continue_sheet(name, case, budget, *, known_size=None):
    assert known_size is None
    directory = WORK / "sheets" / name
    directory.mkdir(parents=True, exist_ok=True)
    checkpoint = directory / "progress.json"
    rows = (read(checkpoint) or {}).get("sizes", [])
    adjustment = read(OUT / "CONTROL_CAP_ADJUSTMENT.json") if name == "W4" else None
    previous_charge = adjustment["interruption_charge_cpu_s"] if adjustment else 0
    assert [row["width"] for row in rows] == list(run.SIZES[:len(rows)])
    if adjustment:
        assert len(rows) == 8
    charged = sum(row["cpu_s"] for row in rows) + previous_charge
    start = engine.cpu()
    packaging = 0
    for width in run.SIZES[len(rows):]:
        spent = charged + engine.cpu() - start - packaging
        cap = (budget - spent - 20) / (run.SIZES[-1] - width + 1)
        advance = directory / str(width)
        if cap <= 0 or remaining() < 125:
            row = dict(status="UNKNOWN", width=width, cap=max(0, cap), cpu_s=0,
                       reason="AWAKE_OR_SHEET_CAP")
        else:
            row = bounded_solve(dict(case, width=width), advance, cap)
            if row["status"] == "KEYLESS":
                before = engine.cpu()
                compact(advance, row["certificate"])
                row["certificate"]["packed_drat"] = pin(advance / "refutation.drat.gz")
                packaging += engine.cpu() - before
        if previous_charge:
            row["restart_charge_cpu_s"] = previous_charge
            row["search_and_check_cpu_s"] = row["cpu_s"]
            row["cpu_s"] = round(row["cpu_s"] + previous_charge, 6)
            previous_charge = 0
        write(advance / "receipt.json", row)
        rows.append(row)
        write(checkpoint, dict(sheet=name, sizes=rows, known_size=None))
        print(name, width, row["status"], round(row["cpu_s"], 3), flush=True)
    return dict(name=name, known_size=None, budget=budget, rows=rows,
                cpu_s=round(sum(row["cpu_s"] for row in rows), 6), packaging_cpu_s=round(packaging, 6),
                status="KEYLESS" if all(row["status"] == "KEYLESS" for row in rows) else
                       "KEY" if any(row["status"] == "KEY" for row in rows) else "UNKNOWN")


if __name__ == "__main__":
    environment(WORK / "tmp")
    with patch.object(run, "one_sheet", continue_sheet), patch.object(
        run, "begin", lambda stage: begin(stage + "_CONTINUED")
    ):
        run.run_stage("control")
