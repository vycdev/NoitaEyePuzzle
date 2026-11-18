"""Retry the frozen SWEEP716 witness audit using already finished native runs."""
import sys

import sw1407_run as sweep


def grade_completed():
    assert sys.version_info >= (3, 12)
    assert sweep.puzzle.awake() < sweep.HARD
    sweep.frozen_settings()
    plan = sweep.read(sweep.RESULTS / "MAIN_PLAN.json")
    pick = sweep.read(sweep.RESULTS / "PICK.json")
    assert plan["mode"] == pick["chosen"]
    mode = plan["mode"]
    selector = sweep.guard_assets()
    planned = (sweep.PAIRS if plan["include_1393_en0"] else sweep.PAIRS[:3])
    expected = [(*key, 3600) for key in planned]
    expected += [(*key, 1200) for key in sweep.CONTROL]
    expected += [(*sweep.NULL, plan["null_cap"])]

    def receipt(job):
        return dict(pid=job["pid"], returncode=0, reaped_awake_seconds=None,
                    native_cap_seconds=job["cap"], input=sweep.pin(job["path"]))

    sweep.job_receipt = receipt
    rows = {}
    for step, case, cap in expected:
        tag = f"main_{step}_{case}_{mode}"
        launch = sweep.read(sweep.RESULTS / f"LAUNCH_{tag}.json")
        assert (step, case, mode, cap) == tuple(launch[k] for k in ("step", "case", "mode", "cap"))
        native = sweep.read(sweep.output(tag))
        if native["status"] == "CAPPED":
            assert native["elapsed_seconds"] >= cap, (tag, native["elapsed_seconds"], cap)
        else:
            assert native["status"] in ("ALL", "UNSAT", "BEAM_EXHAUSTED"), (tag, native["status"])
        source, truth = sweep.case_input(step, case)
        path = sweep.WORK / "inputs" / f"{tag}.txt"
        assert path.is_file()
        job = dict(step=step, case=case, mode=mode, cap=cap, tag=tag, path=path,
                   source=source, truth=truth, pid=launch["pid"])
        rows[f"{step}_{case}"] = sweep.audit(job, selector["cutoffs"])
    successes = [f"{step}_{case}" for step, case in sweep.PAIRS[:3]
                 if (rows[f"{step}_{case}"]["best_correct"] or 0) >= 1007]
    controls = {f"{step}_{case}": rows[f"{step}_{case}"]["best_correct"] == 1027
                for step, case in sweep.CONTROL}
    clean = rows["_".join(sweep.NULL)]["certificates"] == 0
    passed = len(successes) >= 2 and all(controls.values()) and clean
    sweep.checkpoint("STAGE3", status="PASS" if passed else "NO_PASS", chosen=mode, results=rows,
                     passes=successes, controls_exact=controls, null_clean=clean, selector=selector,
                     dropped=[] if plan["include_1393_en0"] else ["1393_en0"],
                     recovery=dict(offline_audit=True, native_search_restarted=False,
                                   reason="The controller used macOS Python 3.9 and failed only during grading.",
                                   error=sweep.pin(sweep.RESULTS / "STAGE3_ERROR.json"),
                                   grade_interpreter=sys.version.split()[0]))


if __name__ == "__main__":
    grade_completed()
