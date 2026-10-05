import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

started = {
    "status": "STARTED",
    "hypothesis": "For each body and token direction, test the exact lag-2 plaintext-memory recurrence q_i=c_i+beta*q_(i-2)+delta mod83 for i>=2; include both free q0,q1 in support.",
    "frozen_design": {
        "input": "scratch/luna_first_eight_input_v1.json",
        "expected_input_sha256": "f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa",
        "body_policy": "all 8 rows, exactly as stored; directions forward and full token reversal independently; no crossing bodies",
        "quotient": "beta!=1: delta eliminated by common state translation; enumerate q0,q1 in 0..82. beta=1: set q0=0 by translation; enumerate delta,q1 in 0..82.",
        "per_case_representatives": 83*83*(82+1),
        "total_cases": 16,
        "total_representatives": 9148592,
        "histograms": "all 83 beta histograms per case plus pooled histogram and global/per-beta minima",
        "criterion": "screen for any per-case, per-beta minimum support <=30; this is descriptive/necessary-support evidence only, never a plaintext candidate criterion",
        "runtime_cap_seconds": 60,
        "actual_data_authorization": "root explicitly authorized only the named attempt_02 output and pinned first-eight input for independent replay"
    },
    "frozen_sources": {"kernel.py": sha(HERE.parent / "kernel.py"), "audit.py": sha(HERE / "audit.py")},
    "producer_artifacts_authorized": [
        "scratch/plaintext_memory_lag2_actual_v1/attempt_02/STARTED.json",
        "scratch/plaintext_memory_lag2_actual_v1/attempt_02/audit.py",
        "scratch/plaintext_memory_lag2_actual_v1/attempt_02/controls.json",
        "scratch/plaintext_memory_lag2_actual_v1/attempt_02/result.json",
        "scratch/plaintext_memory_lag2_actual_v1/attempt_02/COMPLETION.json"
    ]
}
path = HERE / "STARTED.json"
if path.exists():
    raise SystemExit("refusing to overwrite STARTED")
path.write_text(json.dumps(started, indent=2) + "\n", encoding="utf-8", newline="\n")
print(path)
