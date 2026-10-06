#!/usr/bin/env python3
"""Pinned post-selection key, position, body, and objective audit."""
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
SELECTION = TRIAL / "SELECTION.json"
V2 = HERE / "recency_recovery_audit_v2.py"
RUNS = {"case_01": [10061001, 10061002, 10061003],
        "case_02": [10061101, 10061102, 10061103]}
SELECTED_SEED = {"case_01": 10061001, "case_02": 10061102}
BASELINES = {"case_01": TRIAL / "baseline_case_01.json",
             "case_02": TRIAL / "baseline_case_02.json"}
CASE_LANGUAGE = {"case_01": "English", "case_02": "Finnish"}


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


def require_map(candidate: dict, context: str) -> list[int]:
    mapping = candidate.get("map")
    if not isinstance(mapping, list) or len(mapping) != 83 or any(type(v) is not int for v in mapping):
        raise ValueError(f"expected 83 integer map entries in {context}")
    return mapping


def as_objective_candidate(candidate: dict) -> dict:
    """Normalize the baseline's train_* names to the v2 evaluator interface."""
    return {"alphabet_size": candidate["alphabet_size"], "map": candidate["map"],
            "quad_sum": candidate.get("quad_sum", candidate.get("train_quad_sum")),
            "normalized_entropy": candidate.get("normalized_entropy", candidate.get("train_entropy")),
            "score": candidate.get("score", candidate.get("train_score"))}


def count_truth_metrics(cipher_bodies: list[list[int]], plain_bodies: list[str],
                        mapping: list[int], alphabet: str, true_key: list[str]) -> dict:
    if len(cipher_bodies) != len(plain_bodies):
        raise ValueError("cipher/plain body counts differ")
    body_matches = []
    position_matches = 0
    positions = 0
    for cipher, truth in zip(cipher_bodies, plain_bodies):
        if len(cipher) != len(truth):
            raise ValueError("cipher/plain body lengths differ")
        text = "".join(alphabet[mapping[label]] for label in cipher)
        matches = sum(a == b for a, b in zip(text, truth))
        position_matches += matches
        positions += len(cipher)
        body_matches.append({"matches": matches, "positions": len(cipher),
                             "exact_body": text == truth})
    key_matches = sum(alphabet[mapping[label]] == true_key[label] for label in range(83))
    return {"position_matches": position_matches, "position_count": positions,
            "position_accuracy": position_matches / positions if positions else 0.0,
            "key_matches": key_matches, "key_entries": 83,
            "key_accuracy": key_matches / 83,
            "exact_body_count": sum(item["exact_body"] for item in body_matches),
            "body_count": len(body_matches), "per_body": body_matches}


def main() -> None:
    sources = {"audit_source": Path(__file__).resolve(), "objective_evaluator_v2": V2,
               "frozen_evaluation_result": EVALUATION, "frozen_selection": SELECTION,
               "sanitized_ciphertext": FIXTURE, "model_metadata": MODELS,
               "authorized_public_truth": TRUTH}
    inputs = {f"weights_{case}": TRIAL / f"{case}.weights.txt" for case in RUNS}
    inputs.update({f"candidate_{case}_{seed}": TRIAL / "runs" / f"{case}_{seed}.json"
                   for case, seeds in RUNS.items() for seed in seeds})
    inputs.update({f"baseline_{case}": path for case, path in BASELINES.items()})
    all_paths = list(sources.values()) + list(inputs.values())
    missing = [str(path) for path in all_paths if not path.is_file()]
    if missing:
        raise FileNotFoundError("missing authorized audit inputs: " + ", ".join(missing))

    # Pin bytes, persist the start receipt, and only then parse truth content.
    pins = {"schema": "recency-recovery-truth-audit-pins-v2",
            "scope": "post-selection public constructed fixture only",
            "truth_sha256_expected": TRUTH_SHA_EXPECTED,
            "truth_sha256_actual": file_hash(TRUTH),
            "sources": {name: {"path": str(path.relative_to(ROOT)), "sha256": file_hash(path)}
                        for name, path in sources.items()},
            "inputs": {name: {"path": str(path.relative_to(ROOT)), "sha256": file_hash(path)}
                       for name, path in inputs.items()},
            "private_fixture_or_source_corpus_read": False}
    if pins["truth_sha256_actual"] != TRUTH_SHA_EXPECTED:
        raise ValueError("authorized public truth SHA256 mismatch")
    pin_path = HERE / "TRUTH_AUDIT_V2_INPUT_PINS.json"
    started_path = HERE / "TRUTH_AUDIT_V2_STARTED.json"
    write_exclusive(pin_path, pins)
    write_exclusive(started_path, {"schema": "recency-recovery-truth-audit-started-v2",
                                   "source_sha256": pins["sources"]["audit_source"]["sha256"],
                                   "pins_sha256": file_hash(pin_path),
                                   "truth_sha256": pins["truth_sha256_actual"],
                                   "status": "pins persisted before truth JSON parsing"})

    # Load and verify the objective selection before parsing the truth file.
    fixture_doc = json.loads(FIXTURE.read_text(encoding="utf-8"))
    models_doc = json.loads(MODELS.read_text(encoding="utf-8"))
    frozen_eval = json.loads(EVALUATION.read_text(encoding="utf-8"))
    selection_doc = json.loads(SELECTION.read_text(encoding="utf-8"))
    fixture_by_case = {item["case_id"]: item for item in fixture_doc["cases"]}
    model_by_case = {item["case_id"]: item for item in models_doc["cases"]}
    evaluation_by_case = {item["case_id"]: item for item in frozen_eval["cases"]}
    spec = importlib.util.spec_from_file_location("recency_recovery_audit_v2", V2)
    if spec is None or spec.loader is None:
        raise RuntimeError("could not import objective evaluator v2")
    auditor = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(auditor)

    candidates_by_case = {}
    selection_checks = {}
    for case_id, seeds in RUNS.items():
        alphabet = model_by_case[case_id]["alphabet"]
        candidate_set = []
        for seed in seeds:
            wrapper_path = TRIAL / "runs" / f"{case_id}_{seed}.json"
            wrapper = json.loads(wrapper_path.read_text(encoding="utf-8"))
            candidate = wrapper.get("candidate")
            if not isinstance(candidate, dict):
                raise ValueError(f"candidate missing from {wrapper_path.name}")
            if wrapper.get("status") != "COMPLETE_LEGAL":
                raise ValueError(f"unexpected frozen candidate status in {wrapper_path.name}")
            require_map(candidate, wrapper_path.name)
            candidate_set.append((seed, wrapper, candidate))
        objective_winner = max(candidate_set, key=lambda item: item[2]["score"])[0]
        flags = {row["seed"]: row["selected"] for row in evaluation_by_case[case_id]["constrained_runs"]}
        flagged_winner = next((seed for seed, selected in flags.items() if selected), None)
        selection_checks[case_id] = {
            "requested_selected_seed": SELECTED_SEED[case_id],
            "max_train_objective_seed": objective_winner,
            "evaluation_selected_flag_seed": flagged_winner,
            "selection_matches_objective_best": (objective_winner == SELECTED_SEED[case_id] == flagged_winner),
            "candidate_scores": {str(seed): candidate["score"] for seed, _, candidate in candidate_set},
        }
        candidates_by_case[case_id] = candidate_set

    # Parse the authorized truth only after selection checks have been computed.
    truth_doc = json.loads(TRUTH.read_text(encoding="utf-8"))
    truth_by_language = {item["language"]: item for item in truth_doc["cases"]}
    output_cases = []
    for case_id, seeds in RUNS.items():
        alphabet = model_by_case[case_id]["alphabet"]
        alphabet_size = len(alphabet)
        bodies = fixture_by_case[case_id]["ciphertext_bodies"]
        truth_case = truth_by_language[CASE_LANGUAGE[case_id]]
        true_key_chars = truth_case["key_label_to_plain_character"]
        if len(true_key_chars) != 83:
            raise ValueError("truth key must contain 83 cipher-label entries")
        true_map = [alphabet.index(character) for character in true_key_chars]
        weights = auditor.load_weights(TRIAL / f"{case_id}.weights.txt", alphabet_size)
        true_objective = auditor.evaluate(bodies, weights, alphabet_size,
                                          {"alphabet_size": alphabet_size, "map": true_map})
        plain_bodies = truth_case["plain_bodies"]
        all_runs = []
        for seed, wrapper, candidate in candidates_by_case[case_id]:
            evaluated = auditor.evaluate(bodies, weights, alphabet_size, candidate)
            accuracy = count_truth_metrics(bodies, plain_bodies, candidate["map"],
                                           alphabet, true_key_chars)
            expected_row = next(row for row in evaluation_by_case[case_id]["constrained_runs"]
                                if row["seed"] == seed)
            e_matches = (accuracy["position_matches"] == expected_row["character_matches"] and
                         accuracy["key_matches"] == expected_row["exact_key_entries"] and
                         accuracy["exact_body_count"] == expected_row["exact_bodies"] and
                         [item["matches"] for item in accuracy["per_body"]] ==
                         expected_row["per_body_character_matches"])
            all_runs.append({"run_id": f"seed_{seed}", "kind": "constrained",
                             "selected": seed == SELECTED_SEED[case_id],
                             "objective_reported": {"quad_sum": candidate["quad_sum"],
                                                    "normalized_entropy": candidate["normalized_entropy"],
                                                    "score": candidate["score"]},
                             "objective_recomputed": evaluated,
                             "truth_accuracy": accuracy,
                             "physically_legal": evaluated["physically_legal_all_bodies"],
                             "matches_frozen_evaluation_accuracy": e_matches})
        baseline_path = BASELINES[case_id]
        baseline_wrapper = json.loads(baseline_path.read_text(encoding="utf-8"))
        baseline = baseline_wrapper["candidate"]
        baseline_obj = as_objective_candidate(baseline)
        baseline_eval = auditor.evaluate(bodies, weights, alphabet_size, baseline_obj)
        baseline_accuracy = count_truth_metrics(bodies, plain_bodies, baseline["map"],
                                                alphabet, true_key_chars)
        expected_baseline = evaluation_by_case[case_id]["baseline_selected"]
        baseline_matches_eval = (
            baseline_accuracy["position_matches"] == expected_baseline["character_matches"] and
            baseline_accuracy["key_matches"] == expected_baseline["exact_key_entries"] and
            baseline_accuracy["exact_body_count"] == expected_baseline["exact_bodies"] and
            [item["matches"] for item in baseline_accuracy["per_body"]] ==
            expected_baseline["per_body_character_matches"])
        all_runs.append({"run_id": "baseline", "kind": "higher_budget_baseline",
                         "budget_comparison_caveat": "12 x 200000 proposals; not budget-matched to constrained runs",
                         "objective_reported": {"quad_sum": baseline["train_quad_sum"],
                                                "normalized_entropy": baseline["train_entropy"],
                                                "score": baseline["train_score"]},
                         "objective_recomputed": baseline_eval,
                         "truth_accuracy": baseline_accuracy,
                         "physically_legal": baseline_eval["physically_legal_all_bodies"],
                         "matches_frozen_evaluation_accuracy": baseline_matches_eval})
        output_cases.append({"case_id": case_id, "language": CASE_LANGUAGE[case_id],
                             "positions": sum(map(len, bodies)),
                             "windows": sum(max(0, len(body)-3) for body in bodies),
                             "selection_check": selection_checks[case_id],
                             "true_key_objective": true_objective,
                             "baseline_objective_gap_to_true_key": baseline_eval["score_recomputed"] -
                                 true_objective["score_recomputed"],
                             "runs": all_runs})

    result = {"schema": "recency-recovery-truth-audit-result-v2",
              "scope": "post-selection audit of named public constructed fixture only",
              "truth_sha256": pins["truth_sha256_actual"],
              "truth_read_after_selection_check": True,
              "selection_unchanged": bool(frozen_eval.get("selection_unchanged")),
              "selection_checks_all_pass": all(c["selection_check"]["selection_matches_objective_best"]
                                                for c in output_cases),
              "all_constrained_accuracies_match_frozen_evaluation": all(
                  run["matches_frozen_evaluation_accuracy"] for case in output_cases
                  for run in case["runs"]),
              "pins_file": pin_path.name,
              "pins_sha256": file_hash(pin_path),
              "started_file": started_path.name,
              "source_sha256": file_hash(Path(__file__).resolve()),
              "objective_evaluator_v2_sha256": file_hash(V2),
              "cases": output_cases}
    write_exclusive(HERE / "TRUTH_AUDIT_RESULT.json", result)
    print(json.dumps({"schema": result["schema"], "truth_sha256": result["truth_sha256"],
                      "selection_checks_all_pass": result["selection_checks_all_pass"],
                      "all_frozen_accuracy_checks_pass": result["all_constrained_accuracies_match_frozen_evaluation"],
                      "cases": [{"case_id": c["case_id"],
                                 "selected_seed": c["selection_check"]["requested_selected_seed"],
                                 "selected_position_matches": next(r["truth_accuracy"]["position_matches"] for r in c["runs"] if r.get("selected")),
                                 "selected_key_matches": next(r["truth_accuracy"]["key_matches"] for r in c["runs"] if r.get("selected")),
                                 "selected_exact_bodies": next(r["truth_accuracy"]["exact_body_count"] for r in c["runs"] if r.get("selected")),
                                 "baseline_position_matches": c["runs"][-1]["truth_accuracy"]["position_matches"],
                                 "baseline_key_matches": c["runs"][-1]["truth_accuracy"]["key_matches"],
                                 "baseline_exact_bodies": c["runs"][-1]["truth_accuracy"]["exact_body_count"],
                                 "true_key_score": c["true_key_objective"]["score_recomputed"],
                                 "baseline_score_gap": c["baseline_objective_gap_to_true_key"]}
                                for c in output_cases]}, indent=2))


if __name__ == "__main__":
    main()
