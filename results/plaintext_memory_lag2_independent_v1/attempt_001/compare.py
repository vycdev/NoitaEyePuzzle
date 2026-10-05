"""Compare the independent replay against the explicitly authorized attempt_02."""
import hashlib, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[3]
PEER = ROOT / "scratch/plaintext_memory_lag2_actual_v1/attempt_02"

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def require(v, msg):
    if not v: raise RuntimeError(msg)

own = json.loads((HERE / "result.json").read_text(encoding="utf-8"))
peer = json.loads((PEER / "result.json").read_text(encoding="utf-8"))
peer_started = json.loads((PEER / "STARTED.json").read_text(encoding="utf-8"))
peer_done = json.loads((PEER / "COMPLETION.json").read_text(encoding="utf-8"))
require(peer_started["sources"]["scratch/plaintext_memory_lag2_actual_v1/attempt_02/audit.py"] == sha(PEER / "audit.py"), "producer audit source identity mismatch")
model_source = ROOT / "scratch/feedback_model_gap_v1/lagged_memory.py"
require(peer_started["sources"]["scratch/feedback_model_gap_v1/lagged_memory.py"] == sha(model_source), "producer model source identity mismatch")
require(peer_done["result_sha256"] == sha(PEER / "result.json"), "producer result receipt mismatch")
require(peer_done["started_sha256"] == sha(PEER / "STARTED.json"), "producer STARTED receipt mismatch")
require(own["input_sha256"] == peer_done["input_sha256"] == peer_started["input_sha256_from_brief"], "input digest authorities differ")
require(own["total_representatives"] == peer["reps_total_all_bodies_directions"] == 9148592, "total representative mismatch")
require(len(own["cases"]) == len(peer["rows"]) == 16, "case count mismatch")

peer_by_key = {(r["name"], "reverse" if "reverse" in r["direction"] else "forward"): r for r in peer["rows"]}
require(len(peer_by_key) == 16, "duplicate or missing producer case")
input_rows = json.loads((ROOT / "scratch/luna_first_eight_input_v1.json").read_text(encoding="utf-8"))["body_rows"]
input_by_name = {name: values for name, values in input_rows}
case_checks = []
combined_hist = [0] * 84
for case in own["cases"]:
    key = (case["name"], case["direction"])
    p = peer_by_key[key]
    require(case["representatives"] == p["reps_total"] == 571787, f"representative mismatch {key}")
    require(len(case["beta_rows"]) == len(p["minimum_by_beta"]) == 83, f"beta row mismatch {key}")
    for ownrow, prow in zip(case["beta_rows"], p["minimum_by_beta"]):
        require(ownrow["beta"] == prow["beta"], f"beta index mismatch {key}")
        require(ownrow["minimum"] == prow["minimum_support"], f"minimum mismatch {key}, beta {ownrow['beta']}")
        # Validate the producer's own minimizer against that body and direction,
        # allowing a different tied representative than the independent witness.
        wire = input_by_name[case["name"]]
        if case["direction"] == "reverse": wire = list(reversed(wire))
        w = prow["minimizer"]
        q = [w["q0"], w["q1_or_relative"]]
        for i in range(2, len(wire)):
            q.append((wire[i] + ownrow["beta"] * q[i-2] + w["delta"]) % 83)
        support = sorted(set(q))
        require(len(support) == prow["minimum_support"], f"producer witness invalid {key}, beta {ownrow['beta']}")
        require(support == w["support_values"], f"producer witness support list invalid {key}, beta {ownrow['beta']}")
        require(sum(ownrow["histogram"].values()) == 6889, f"independent histogram count mismatch {key}")
    for n, count in enumerate(p["global_support_histogram"]):
        combined_hist[n] += count
    require(p["survivor_count"] == len(p["survivors"]) == 0, f"unexpected support<=30 survivor {key}")
    require(p["survivors_truncated"] is False, f"survivor truncation {key}")
    case_checks.append({"name": key[0], "direction": key[1], "all_83_minima_match": True,
                        "all_83_producer_witnesses_valid": True,
                        "independent_support_le_30_betas": case["betas_with_minimum_le_30"]})

for idx, (name, raw) in enumerate(input_rows):
    for direction in ("forward", "reverse"):
        c = next(x for x in own["cases"] if x["name"] == name and x["direction"] == direction)
        generated = [0] * 84
        for row in c["beta_rows"]:
            for support, count in row["histogram"].items(): generated[int(support)] += count
        p = peer_by_key[(name, direction)]
        require(generated == p["global_support_histogram"], f"full per-case aggregate histogram mismatch {(name, direction)}")

# The independently accumulated pooled support histogram is already in result.json.
own_hist = [0] * 84
for c in own["cases"]:
    for r in c["beta_rows"]:
        for support, count in r["histogram"].items(): own_hist[int(support)] += count
require(combined_hist == own_hist, "global pooled histogram mismatch")
receipt = {"status": "PASS", "producer_result_sha256": sha(PEER / "result.json"),
           "producer_source_sha256": peer_started["sources"],
           "verified_producer_model_source_sha256": sha(model_source),
           "independent_kernel_sha256": sha(HERE.parent / "kernel.py"),
           "independent_audit_sha256": sha(HERE / "audit.py"),
           "comparison_source_sha256": sha(__file__),
           "case_checks": case_checks,
           "all_16_full_histograms_match": True,
           "all_1328_per_beta_minima_match": True,
           "all_1328_producer_minimizers_recomputed": True,
           "producer_survivor_sets": "empty in all 16 cases; no truncation",
           "overall_minimum_support": own["overall_minimum_support"],
           "any_support_le_30": False,
           "scope": "independent replication of specified first-eight lag-2 support screen only"}
(HERE / "INDEPENDENT_AUDIT.json").write_text(json.dumps(receipt, indent=2)+"\n", encoding="utf-8", newline="\n")
print(json.dumps({"status": "PASS", "result": str(HERE / "INDEPENDENT_AUDIT.json"),
                  "cases": 16, "global_minimum": own["overall_minimum_support"],
                  "support_le_30": False}, indent=2))
