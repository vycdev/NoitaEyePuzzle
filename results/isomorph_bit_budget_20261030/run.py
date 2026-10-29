"""Step362 serial theory-control run; all file writes are task-local."""
import datetime as dt
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import time

ROOT = Path(__file__).resolve().parent
START = dt.datetime.fromisoformat("2026-10-29T23:18:29+00:00")
ANCHOR = time.monotonic()
INITIAL = (dt.datetime.now(dt.timezone.utc) - START).total_seconds()


def dump(name, value):
    (ROOT / name).write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def pin(path):
    data = path.read_bytes()
    return {"path": str(path.relative_to(ROOT)), "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest()}


def checkpoint(stage):
    now = dt.datetime.now(dt.timezone.utc)
    charged = max((now - START).total_seconds(),
                  INITIAL + time.monotonic() - ANCHOR)
    row = {"utc": now.isoformat(), "stage": stage, "charged_seconds": charged}
    with (ROOT / "CLOCK.jsonl").open("a") as f:
        f.write(json.dumps(row, sort_keys=True) + "\n")
    if charged >= 12600:
        raise RuntimeError("hard time limit")
    return row


def main():
    checkpoint("before_stage1_exact_control")
    env = os.environ.copy()
    for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                 "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
        env[name] = "1"
    env["TMPDIR"] = str(ROOT / "generated/tmp")
    env["XDG_CACHE_HOME"] = str(ROOT / "generated/cache")
    dump("PRE_ENUMERATION_SEAL.json", {"utc": dt.datetime.now(dt.timezone.utc).isoformat(),
         "files": [pin(ROOT / p) for p in ("count.cpp", "run.py", "DESIGN.md", "PROTOCOL.json", "SCOPE.json")]})
    executable = ROOT / "generated/count"
    subprocess.run(["clang++", "-std=c++17", "-O3", str(ROOT / "count.cpp"),
                    "-o", str(executable)], check=True, env=env, timeout=90)
    before = time.monotonic()
    result = subprocess.run([str(executable)], check=True, env=env,
                            capture_output=True, text=True, timeout=600)
    (ROOT / "generated/oracle.json").write_text(result.stdout)
    data = json.loads(result.stdout)
    assert data["counter_mismatches"] == 0
    for f in data["families"]:
        assert f["plant_prediction"] == f["plant_brute"]
        assert f["null_prediction_E_only"] == f["null_brute_E_only"]
        assert f["plant_brute"]["CE"] > 0
        assert f["null_brute_E_only"]["C0"] > 0
        assert f["plant_isomorph"] and not f["null_isomorph"]
        assert not f["wrong_sigma_accepted"]
        f["K_bits"] = math.log2(data["exhaustive_K"])
        f["plant_B_total_bits"] = math.log2(data["exhaustive_K"] / f["plant_brute"]["CE"])
        f["plant_B_added_equalities_bits"] = math.log2(f["plant_brute"]["C0"] / f["plant_brute"]["CE"])
        f["plant_D_raw_bits"] = math.log2(f["plant_brute"]["CE"])
        f["null_B_total_bits"] = "+infinity"
        f["null_smaller_reduction_required_by_task"] = False
    data["verdict"] = "THEORY_MISMATCH"
    data["mismatch_scope"] = "Requested non-isomorph null must have smaller B; the stated C_EI definition gives zero keys and infinite B instead. Independent exact counters agree."
    data["stop_rule"] = "Stage1: Any mismatch -> stop with THEORY_MISMATCH, receipt and traced cause."
    data["stage1_grid"] = {"requested": "at least200 cases N5-N8/A2-A4/m1-m3", "reached": "two N5/A2/m1 planted and two paired block-null ciphertexts;8 exact C0/CE comparisons", "complete": False, "reason": "mandatory task-control stop at the first N5 cell"}
    data["stage2"] = "NOT_RUN_STAGE1_MANDATORY_STOP"
    data["stage3"] = "NOT_RUN_STAGE1_MANDATORY_STOP"
    data["main_seeds_drawn"] = 0
    data["process_wall_seconds"] = time.monotonic() - before
    data["N83_coordinate_gauge_bits_lower_bound"] = math.lgamma(84) / math.log(2)
    dump("STAGE1.json", data)
    dump("GENERATED_MANIFEST.json", {"files": [pin(ROOT / "generated/oracle.json"), pin(executable)],
         "regeneration": "PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/isomorph_bit_budget_20261030/run.py",
         "note": "Reproduction repeats the same stopped experiment; it does not launch later stages."})
    checkpoint("after_stage1_THEORY_MISMATCH_research_stopped")
    print(json.dumps({"verdict": data["verdict"], "exact_count_comparisons": 8,
                      "families": [{"reader": f["reader"], "C0": f["plant_brute"]["C0"], "CE": f["plant_brute"]["CE"], "B": f["plant_B_total_bits"], "D": f["plant_D_raw_bits"]} for f in data["families"]], "seconds": data["process_wall_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
