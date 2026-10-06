#!/usr/bin/env python3
"""Pin and independently audit the six frozen training-only map candidates."""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TRIAL = ROOT / "results" / "recency_language_trial_v1"
FIXTURE = ROOT / "results" / "recency_natural_plant_v1" / "recency_natural_plant_v1_SOLVER_INPUT.json"
MODELS = TRIAL / "MODELS.json"
V2 = HERE / "recency_recovery_audit_v2.py"
SEEDS = {"case_01": [10061001, 10061002, 10061003],
         "case_02": [10061101, 10061102, 10061103]}


def file_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def write_exclusive(path: Path, value: dict) -> None:
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write("\n")


def main() -> None:
    sources = {"audit_source": Path(__file__).resolve(), "audit_v2_source": V2,
               "sanitized_fixture": FIXTURE, "models_metadata": MODELS}
    candidates = {
        case: {str(seed): TRIAL / "runs" / f"{case}_{seed}.json" for seed in seeds}
        for case, seeds in SEEDS.items()
    }
    weight_paths = {case: TRIAL / f"{case}.weights.txt" for case in SEEDS}
    all_paths = list(sources.values()) + list(weight_paths.values()) + [
        path for per_case in candidates.values() for path in per_case.values()]
    if any(not path.is_file() for path in all_paths):
        missing = [str(path) for path in all_paths if not path.is_file()]
        raise FileNotFoundError("missing frozen audit input(s): " + ", ".join(missing))

    # Persist source and input pins before loading or evaluating candidate content.
    pins = {
        "schema": "recency-recovery-audit-input-pins-v1",
        "scope": "frozen candidates; sanitized ciphertext and train-only weights",
        "known_answers_or_reference_corpus_read": False,
        "sources": {name: {"path": str(path.relative_to(ROOT)),
                           "sha256": file_hash(path)} for name, path in sources.items()},
        "weights": {case: {"path": str(path.relative_to(ROOT)),
                           "sha256": file_hash(path)} for case, path in weight_paths.items()},
        "candidate_runs": {
            case: {seed: {"path": str(path.relative_to(ROOT)), "sha256": file_hash(path)}
                   for seed, path in per_case.items()}
            for case, per_case in candidates.items()},
    }
    pin_path = HERE / "AUDIT_INPUT_PINS.json"
    write_exclusive(pin_path, pins)

    spec = importlib.util.spec_from_file_location("recency_recovery_audit_v2", V2)
    if spec is None or spec.loader is None:
        raise RuntimeError("could not load v2 evaluator")
    audit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(audit)

    fixture_doc = json.loads(FIXTURE.read_text(encoding="utf-8"))
    models_doc = json.loads(MODELS.read_text(encoding="utf-8"))
    model_by_case = {case["case_id"]: case for case in models_doc["cases"]}
    fixture_by_case = {case["case_id"]: case for case in fixture_doc["cases"]}
    if set(fixture_by_case) != set(SEEDS):
        raise ValueError("sanitized fixture case ids changed")

    results = []
    for case_id, seed_list in SEEDS.items():
        model = model_by_case[case_id]
        alphabet = len(model["alphabet"])
        bodies = fixture_by_case[case_id]["ciphertext_bodies"]
        weights = audit.load_weights(weight_paths[case_id], alphabet)
        for seed in seed_list:
            run_path = candidates[case_id][str(seed)]
            wrapper = json.loads(run_path.read_text(encoding="utf-8"))
            if wrapper.get("status") != "COMPLETE_LEGAL":
                raise ValueError(f"frozen run not COMPLETE_LEGAL: {run_path.name}")
            candidate = wrapper.get("candidate")
            if not isinstance(candidate, dict):
                raise ValueError(f"candidate object missing: {run_path.name}")
            measured = audit.evaluate(bodies, weights, alphabet, candidate)
            result = {
                "case_id": case_id,
                "seed": seed,
                "wrapper_status": wrapper["status"],
                "candidate_fields": {key: candidate.get(key) for key in (
                    "schema", "alphabet_size", "seed", "quad_sum", "normalized_entropy",
                    "score", "proposals_requested", "proposals_completed", "dpll_nodes",
                    "dpll_node_cap", "dpll_sat", "dpll_unsat", "dpll_unknown",
                    "merge_attempts", "split_attempts", "class_label_swaps",
                    "illegal_rejections", "terminated_reason", "legal")},
                "independent_measurements": measured,
                "objective_discrepancy_pass": measured["objective_fields_match"],
                "physical_legality_pass": measured["physically_legal_all_bodies"],
                "input_limits_ok": (candidate.get("proposals_requested") == 50000 and
                                     candidate.get("proposals_completed") == 50000 and
                                     candidate.get("dpll_nodes", 0) <= candidate.get("dpll_node_cap", -1)),
            }
            results.append(result)

    final = {
        "schema": "recency-recovery-audit-result-v1",
        "scope": "independent objective and event-memory validation of six frozen candidates",
        "selection_or_truth_used": False,
        "input_pins_file": pin_path.name,
        "input_pins_sha256": file_hash(pin_path),
        "audit_source_sha256": file_hash(Path(__file__).resolve()),
        "audit_v2_source_sha256": file_hash(V2),
        "run_count": len(results),
        "all_objectives_match": all(r["objective_discrepancy_pass"] for r in results),
        "all_maps_physically_legal": all(r["physical_legality_pass"] for r in results),
        "all_input_limits_ok": all(r["input_limits_ok"] for r in results),
        "runs": results,
    }
    write_exclusive(HERE / "AUDIT_RESULT.json", final)
    print(json.dumps({key: final[key] for key in (
        "schema", "input_pins_file", "input_pins_sha256", "run_count",
        "all_objectives_match", "all_maps_physically_legal", "all_input_limits_ok")},
        indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
