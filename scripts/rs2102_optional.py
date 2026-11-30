"""Spend the remaining pilot time on the other arm without changing the verdict."""

from rs2102_pilot import run_cases
from rs2102_run import OUT, WORK, awake, mark, pin, read, runtime, stage_end

if __name__ == "__main__":
    runtime.interruptible()
    pilot = read(OUT / "STAGE2.json")
    seal = read(OUT / "PILOT_INPUT_SEAL.json")
    assert pilot["complete"] and read(OUT / "PILOT_OUTPUT_SEAL.json")["status"] == "SEALED"
    assert read(OUT / "OTHER_ARM.json")["status"] == "NOT_RUN"
    end = stage_end(2)
    assert end - awake() >= 1050, "Less than one complete report-only trial fits"
    missed = [name for name in seal["order"] if pilot["rows"][name]["role"] == "plant"
              and not pilot["rows"][name]["read"]]
    fixtures = {name: read(WORK / "evaluator/PILOT" / f"{name}.json") for name in missed}
    arm = "B" if pilot["arm"] == "A" else "A"
    mark("OTHER_ARM_START", status="REPORT_ONLY", deadline_awake_s=end, arm=arm,
         pilot=pin(OUT / "STAGE2.json"), attempt_order=missed,
         decision="Remaining stage time fits one full case. Continue serially into the second "
                  "with the original absolute stage deadline.")
    rows, complete = run_cases(fixtures, arm, end, "OTHER_ARM", None)
    mark("OTHER_ARM", status="REPORT_ONLY", arm=arm, complete=complete, rows=rows,
         cpu_s=round(sum(row["cpu_s"] for row in rows.values()), 6))
