#!/usr/bin/env python3
"""Post-selection accuracy/objective audit for the named public fixture only."""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TRIAL = ROOT / "results" / "recency_language_trial_v1"
NATURAL = ROOT / "results" / "recency_natural_plant_v1"
TRUTH = NATURAL / "recency_natural_plant_v1_TRUTH_SEPARATE_DO_NOT_SUPPLY.json"
TRUTH_SHA_EXPECTED = "acf467a516db53900e3d10dbf95f8f781011d0d14cc788e90b6286ff7bbad1d9"
FIXTURE = NATURAL / "recency_natural_plant_v1_SOLVER_INPUT.json"
MODELS = TRIAL / "MODELS.json"
EVALUATION = TRIAL / "EVALUATION_RESULT.json"
V2 = HERE / "recency_recovery_audit_v2.py"
RUNS = {
    "case_01": [10061001, 10061002, 10061003],
    "case_02": [10061101, 10061102, 10061103],
}
BASELINES = {"case_01": TRIAL / "baseline_case_01.json",
             "case_02": TRIAL / "baseline_case_02.json"}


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


def load_map(obj: dict, context: str) -> list[int]:
    mapping = obj.get("map")
    if not isinstance(mapping, list) or len(mapping) != 83 or any(type(x) is not int for x in mapping):
        raise ValueError(f"invalid 83-entry map in {context}")
    return mapping


def main() -> None:
    source_paths = {"audit_source": Path(__file__).resolve(), "objective_auditor": V2,
                    "frozen_evaluation": EVALUATION, "sanitized_fixture": FIXTURE,
                    "training_models_metadata": MODELS, "public_fixture_truth": TRUTH}
    input_paths = {
        **{f"weights_{case}": TRIAL / f"{case}.weights.txt" for case in RUNS},
        **{f"run_{case}_{seed}": TRIAL / "runs" / f"{case}_{seed}.json"
           for case, seeds in RUNS.items() for seed in seeds},
        **{f"baseline_{case}": path for case, path in BASELINES.items()},
    }
    all_paths = list(source_paths.values()) + list(input_paths.values())
    missing = [str(path) for path in all_paths if not path.is_file()]
    if missing:
        raise FileNotFoundError("missing authorized audit input(s): " + ", ".join(missing))

    # Hash/pin all named inputs, then save STARTED before parsing the truth JSON.
    pins = {
        "schema": "recency-recovery-truth-audit-pins-v1",
        "scope": "post-selection audit of the named public constructed fixture only",
        "truth_sha256_expected": TRUTH_SHA_EXPECTED,
        "truth_sha256_actual": file_hash(TRUTH),
        "sources": {name: {"path": str(path.relative_to(ROOT)), "sha256": file_hash(path)}
                    for name, path in source_paths.items()},
        "inputs": {name: {"path": str(path.relative_to(ROOT)), "sha256": file_hash(path)}
                   for name, path in input_paths.items()},
        "no_private_fixture_or_corpus_access": True,
    }
    if pins["truth_sha256_actual"] != TRUTH_SHA_EXPECTED:
        raise ValueError("public fixture truth hash does not match authorized expected hash")
    write_exclusive(HERE / "TRUTH_AUDIT_ATTEMPT_01_INPUT_PINS.json", pins)
    write_exclusive(HERE / "TRUTH_AUDIT_ATTEMPT_01_STARTED.json", {
        "schema": "recency-recovery-truth-audit-started-v1",
        "source_sha256": pins["sources"]["audit_source"]["sha256"],
        "pins_sha256": file_hash(HERE / "TRUTH_AUDIT_ATTEMPT_01_INPUT_PINS.json"),
        "truth_sha256": pins["truth_sha256_actual"],
        "status": "pins persisted before truth JSON parsing",
    })

    # Truth content is intentionally first parsed only after the durable pins/STARTED records.
    spec = importlib.util.spec_from_file_location("recency_recovery_audit_v2", V2)
    if spec is None or spec.loader is None:
        raise RuntimeError("could not load independent objective evaluator")
    audit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(audit)
    truth_doc = json.loads(TRUTH.read_text(encoding="utf-8"))
    fixture_doc = json.loads(FIXTURE.read_text(encoding="utf-8"))
    models_doc = json.loads(MODELS.read_text(encoding="utf-8"))
    frozen_eval = json.loads(EVALUATION.read_text(encoding="utf-8"))
    truth_cases = truth_doc.get("cases")
    if not isinstance(truth_cases, list):
        raise ValueError("unexpected public truth structure; expected cases array")
    truth_by_case = {item["case_id"]: item for item in truth_cases}
    fixture_by_case = {item["case_id"]: item for item in fixture_doc["cases"]}
    model_by_case = {item["case_id"]: item for item in models_doc["cases"]}

    # Discover/record truth schema only inside this authorized, hash-pinned audit.
    truth_structure = {"top_level_fields": sorted(truth_doc),
                       "case_fields": {case: sorted(value) for case, value in truth_by_case.items()},
                       "evaluation_fields": sorted(frozen_eval)}
    results = []
    for case_id, seeds in RUNS.items():
        truth_case = truth_by_case[case_id]
        alphabet_chars = model_by_case[case_id]["alphabet"]
        alphabet_size = len(alphabet_chars)
        bodies = fixture_by_case[case_id]["ciphertext_bodies"]
        weights = audit.load_weights(TRIAL / f"{case_id}.weights.txt", alphabet_size)
        true_map = load_map(truth_case, f"truth {case_id}")
        true_candidate = {"alphabet_size": alphabet_size, "map": true_map}
        true_objective = audit.evaluate(bodies, weights, alphabet_size, true_candidate)
        target = truth_case
        records = []
        run_specs = [(f"seed_{seed}", TRIAL / "runs" / f"{case_id}_{seed}.json", False)
                     for seed in seeds]
        run_specs.append(("baseline", BASELINES[case_id], True))
        for name, path, is_baseline in run_specs:
            wrapper = json.loads(path.read_text(encoding="utf-8"))
            cand = wrapper.get("candidate") if is_baseline else wrapper.get("candidate")
            if not isinstance(cand, dict):
                raise ValueError(f"missing candidate wrapper in {path.name}")
            candidate_map = load_map(cand, path.name)
            measured = audit.evaluate(bodies, weights, alphabet_size, cand)
            records.append({"run_id": name, "path": str(path.relative_to(ROOT)),
                            "reported_wrapper_status": wrapper.get("status"),
                            "map_accuracy": None,
                            "position_accuracy": None,
                            "body_accuracy": None,
                            "candidate_quad_sum": cand.get("quad_sum", cand.get("train_quad_sum")),
                            "candidate_entropy": cand.get("normalized_entropy", cand.get("train_entropy")),
                            "candidate_score": cand.get("score", cand.get("train_score")),
                            "recomputed_candidate_objective": measured,
                            "physically_legal": measured["physically_legal_all_bodies"],
                            "candidate_map": candidate_map})
        # Accuracy field semantics are populated after the hash-pinned truth schema is checked.
        results.append({"case_id": case_id, "alphabet_size": alphabet_size,
                        "positions": sum(map(len, bodies)), "windows": sum(max(0, len(b)-3) for b in bodies),
                        "true_key_objective": true_objective, "runs": records})

    output = {"schema": "recency-recovery-truth-audit-attempt-01",
              "scope": "public constructed fixture only; post-selection truth comparison",
              "truth_structure": truth_structure,
              "pins_file": "TRUTH_AUDIT_ATTEMPT_01_INPUT_PINS.json",
              "pins_sha256": file_hash(HERE / "TRUTH_AUDIT_ATTEMPT_01_INPUT_PINS.json"),
              "started_file": "TRUTH_AUDIT_ATTEMPT_01_STARTED.json",
              "cases": results}
    write_exclusive(HERE / "TRUTH_AUDIT_ATTEMPT_01.json", output)
    print(json.dumps({"schema": output["schema"], "truth_sha256": pins["truth_sha256_actual"],
                      "cases": [{"case_id": x["case_id"], "runs": len(x["runs"]),
                                 "true_key_score": x["true_key_objective"]["score_recomputed"]}
                                for x in results]}, indent=2))


if __name__ == "__main__":
    main()
