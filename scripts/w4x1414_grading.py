"""Use the frozen 1404 guard defaults in the step 1414 adapter."""
import ast
import sys

import w4x1414_run as runner
from w4x1414_common import OUT, ROOT, before, checkpoint, load, pin, verify_pin

extract = runner.definitions


def with_defaults(filename, names, namespace):
    if filename == "gd1404_guard.py":
        source = ROOT / "scripts" / filename
        spec = next(item for item in load(OUT / "STAGE0.json")["pins"]
                    if item["path"] == str(source.relative_to(ROOT)))
        verify_pin(spec)
        declarations = ast.parse(source.read_text()).body
        default = next(node.value for node in declarations if isinstance(node, ast.Assign)
                       and any(isinstance(t, ast.Name) and t.id == "CANDIDATES" for t in node.targets))
        namespace["CANDIDATES"] = ast.literal_eval(default)
    extract(filename, names, namespace)


runner.definitions = with_defaults


def finish_pilot():
    before("PILOT_GRADING_START")
    freeze = runner.committed_freeze()
    for case in runner.PILOT:
        child = load(OUT / f"CHILD_{case}_75_600.json")
        assert child["returncode"] == 0 and not child["watchdog"]
    grades = [runner.grade(case, 75, 600) for case in runner.PILOT]
    cert = any(row["selections"]["R2"] and
               row["selections"]["R2"]["correct"] >= runner.MIN_CORRECT for row in grades)
    deeper = {row["case"]: row["path"]["planted_expanded_emissions"] >
              freeze["comparison"][row["case"]]["emissions"] and
              row["path"]["evicted_depth"] < 0 for row in grades}
    decision = cert or all(deeper.values())
    checkpoint("STAGE2", status="GO" if decision else "STOP", R2_pilot_pass=cert,
               depth_and_no_eviction=deeper, rows=grades, both_native_outputs_reused=True)
    if not decision:
        checkpoint("STAGE3", status="SKIPPED_PILOT_RULE",
                   reason="No R2 pass and the depth condition failed.", rows=[])


if __name__ == "__main__":
    {"pilot-grade": finish_pilot, "main": runner.main}[sys.argv[1]]()
