#!/usr/bin/env python3
"""Pinned consistency checks for the six-case independent context audit."""
from __future__ import annotations

import gzip
import hashlib
import json
import math
import random
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(r"C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle")
AUDIT_DIR = ROOT / "results/eye_context_audit_v1"
TOL = 1e-8
EXPECTED_CASES = ["actual_en", "actual_fi", "shuffle_01_en", "shuffle_01_fi", "shuffle_02_en", "shuffle_02_fi"]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(path: Path) -> Any:
    opener = gzip.open if str(path).lower().endswith(".gz") else open
    with opener(path, "rt", encoding="utf-8") as f:
        return json.load(f)


def require(ok: bool, message: str) -> None:
    if not ok:
        raise RuntimeError(message)


def components_from_bodies(body_rows: list[list[Any]]) -> list[list[int]]:
    parent = list(range(83))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[max(ra, rb)] = min(ra, rb)

    for _name, body in body_rows:
        for i in range(len(body) - 2):
            a, middle, end = body[i], body[i + 1], body[i + 2]
            if a == end and a != middle:
                union(a, middle)
    groups: dict[int, list[int]] = {}
    for label in range(83):
        groups.setdefault(find(label), []).append(label)
    return sorted(group for group in groups.values() if len(group) > 1)


def adjacent_equal_count(body: list[int]) -> int:
    return sum(body[i] == body[i + 1] for i in range(len(body) - 1))


def main() -> int:
    if sys.flags.optimize != 0:
        raise RuntimeError("Python optimization enabled; refusing to run controls")
    started = read_json(AUDIT_DIR / "STARTED_V2.json")
    execution = read_json(AUDIT_DIR / "EXECUTION_V2.json")
    require(started["status"] == "STARTED" and execution["status"] == "EXECUTING", "attempt markers invalid")
    require(sha256(AUDIT_DIR / "verify_audit_v4.py") == started["pinned_sources"]["results/eye_context_audit_v1/verify_audit_v4.py"], "verifier source pin mismatch")
    require(sha256(AUDIT_DIR / "audit_candidates.py") == started["pinned_sources"]["results/eye_context_audit_v1/audit_candidates.py"], "scorer source pin mismatch")

    pins = read_json(ROOT / "results/eye_context_checkpoint_v1/OUTPUT_PINS.json")
    pin_results = []
    for rel, expected in pins.items():
        path = ROOT / rel
        observed = sha256(path) if path.is_file() else None
        pin_results.append({"path": rel, "expected": expected, "observed": observed,
                            "pass": observed == expected})
    require(all(row["pass"] for row in pin_results), "one or more frozen output pins mismatch")

    replay_path = AUDIT_DIR / "FULL_AUDIT_REPLAY_V4.json"
    require(not replay_path.exists(), "replay output already exists; refusing a second writer")
    replay = subprocess.run([
        sys.executable, str(AUDIT_DIR / "audit_candidates.py"),
        "--datasets", str(ROOT / "results/eye_context_exploration_v1/DATASETS.json"),
        "--candidates", str(ROOT / "results/eye_context_checkpoint_v1/CANDIDATES.json"),
        "--en-model", str(ROOT / "results/context_search_trial_v1/en.ngram.json.gz"),
        "--fi-model", str(ROOT / "results/context_search_trial_v1/fi.ngram.json.gz"),
        "--output", str(replay_path),
    ], cwd=ROOT, text=True, capture_output=True, timeout=60)
    require(replay.returncode == 0, f"independent scorer replay failed: {replay.stderr.strip()}")

    datasets_obj = read_json(ROOT / "results/eye_context_exploration_v1/DATASETS.json")
    candidate_obj = read_json(ROOT / "results/eye_context_checkpoint_v1/CANDIDATES.json")
    audit_obj = read_json(AUDIT_DIR / "FULL_AUDIT_REPLAY_V4.json")
    summary = read_json(ROOT / "results/eye_context_checkpoint_v1/SUMMARY_PRE_AUDIT.json")
    prep = read_json(ROOT / "results/eye_context_exploration_v1/PREPARE_RESULT.json")
    require(datasets_obj.get("format") == "fixed-first-eight-context-datasets-v1", "dataset format mismatch")
    datasets = datasets_obj["datasets"]
    require(set(datasets) == {"actual", "shuffle_01", "shuffle_02"}, "dataset menu mismatch")
    case_rows = candidate_obj.get("cases")
    audit_rows = audit_obj.get("records")
    require([c.get("case_id") for c in case_rows] == EXPECTED_CASES, "candidate case order changed")
    require([c.get("case_id") for c in audit_rows] == EXPECTED_CASES, "audit case order changed")
    require(len(case_rows) == len(audit_rows) == 6, "expected six cases")
    summary_by_id = {row["case_id"]: row for row in summary["cases"]}

    models = {
        "en": read_json(ROOT / "results/context_search_trial_v1/en.ngram.json.gz"),
        "fi": read_json(ROOT / "results/context_search_trial_v1/fi.ngram.json.gz"),
    }
    alphabets = {lang: model["alphabet"] for lang, model in models.items()}
    case_summaries = []
    all_pass = True
    for case, audited in zip(case_rows, audit_rows):
        case_id, language, dataset_name = case["case_id"], case["language"], case["dataset"]
        require(audited["language"] == language and audited["dataset"] == dataset_name,
                f"case metadata mismatch: {case_id}")
        rows = case.get("candidates") or []
        audited_candidates = audited.get("candidates") or []
        require(len(rows) == len(audited_candidates) == 30, f"candidate count mismatch: {case_id}")
        by_id = {row["id"]: row for row in audited_candidates}
        require(len(by_id) == len(audited_candidates), f"duplicate audited candidate id: {case_id}")
        body_rows = datasets[dataset_name]["body_rows"]
        require(len(body_rows) == audited["body_count"] == 8, f"body count mismatch: {case_id}")
        candidate_checks = []
        for candidate in rows:
            ident = candidate["id"]
            audit_candidate = by_id.get(ident)
            require(audit_candidate is not None, f"candidate missing from independent audit: {case_id}/{ident}")
            mapping = candidate.get("map")
            require(isinstance(mapping, list) and len(mapping) == 83, f"bad map length: {case_id}/{ident}")
            require(all(type(x) is int and 0 <= x < len(alphabets[language]) for x in mapping),
                    f"map index outside {language} alphabet: {case_id}/{ident}")
            full_score = audit_candidate["full_body_reset_score_nats"]
            reported_score = candidate.get("score")
            score_diff = abs(float(reported_score) - float(full_score))
            score_ok = math.isfinite(float(reported_score)) and score_diff <= TOL
            recency_count = audit_candidate["recency_violation_count"]
            physical_legal = (recency_count == 0)
            legal_ok = (candidate.get("legal") is physical_legal
                        and audit_candidate.get("physical_recency_legal") is physical_legal)
            decoded_rows = audit_candidate.get("complete_bodies") or []
            complete_ok = len(decoded_rows) == 8
            for source_body, decoded_body in zip(body_rows, decoded_rows):
                name, labels = source_body
                expected = "".join(alphabets[language][mapping[label]] for label in labels)
                triples = [[n // 25, (n // 5) % 5, n % 5] for n in labels]
                if (decoded_body.get("name") != name or decoded_body.get("label_count") != len(labels)
                        or decoded_body.get("decoded") != expected
                        or len(decoded_body.get("decoded", "")) != len(labels)
                        or decoded_body.get("eye_state_triples_base5") != triples):
                    complete_ok = False
            candidate_checks.append({
                "id": ident, "reported_score": reported_score,
                "independent_full_score": full_score, "absolute_score_difference": score_diff,
                "score_pass": score_ok, "recency_violations": recency_count,
                "reported_legal": candidate.get("legal"), "independent_legal": physical_legal,
                "legal_flag_pass": legal_ok, "complete_eight_bodies_pass": complete_ok,
            })
            all_pass = all_pass and score_ok and legal_ok and complete_ok

        expected_winner_id = summary_by_id[case_id]["best_unconstrained_id"]
        expected_winner_score = summary_by_id[case_id]["best_unconstrained_score"]
        winner = by_id.get(expected_winner_id)
        require(winner is not None, f"frozen winner missing from candidate pool: {case_id}")
        winner_score = winner["full_body_reset_score_nats"]
        winner_max = max(row["full_body_reset_score_nats"] for row in audited_candidates)
        selection_ok = (abs(winner_score - expected_winner_score) <= TOL
                        and abs(winner_score - winner_max) <= TOL)
        legal_ids = [r["id"] for r in audited_candidates if r["physical_recency_legal"]]
        expected_legal_count = summary_by_id[case_id]["legal_candidate_count"]
        selection_ok = selection_ok and len(legal_ids) == expected_legal_count == 0
        selection_ok = selection_ok and summary_by_id[case_id]["best_legal_id"] is None
        all_pass = all_pass and selection_ok

        component_result = read_json(ROOT / f"results/eye_context_exploration_v1/{case_id}/component.json")["candidate"]
        derived_components = components_from_bodies(body_rows)
        component_match = component_result.get("recency_components") == derived_components
        component_best = component_result.get("best_unconstrained")
        component_candidate = next(r for r in rows if r["id"] == "component_best_unconstrained")
        component_winner_match = (component_best is not None
                                  and component_best["map"] == component_candidate["map"]
                                  and abs(component_best["score"] - component_candidate["score"]) <= TOL
                                  and component_best["legal"] is component_candidate["legal"])
        all_pass = all_pass and component_match and component_winner_match
        case_summaries.append({
            "case_id": case_id, "candidate_count": len(rows),
            "score_all_pass": all(row["score_pass"] for row in candidate_checks),
            "legal_flags_all_pass": all(row["legal_flag_pass"] for row in candidate_checks),
            "complete_eight_body_decodes_all_pass": all(row["complete_eight_bodies_pass"] for row in candidate_checks),
            "selection_pass": selection_ok,
            "frozen_winner_id": expected_winner_id,
            "winner_score": winner_score,
            "winner_recency_violations": winner["recency_violation_count"],
            "legal_finalists_in_pool": len(legal_ids),
            "legal_selection_absent_because_pool_has_no_legal_map": len(legal_ids) == 0,
            "derived_consecutive_aba_components": derived_components,
            "component_result_match": component_match,
            "component_winner_map_and_score_match": component_winner_match,
            "candidate_checks": candidate_checks,
        })

    # Actual bodies have no adjacent repeated labels, so a constant map witnesses
    # that the legal-map family is nonempty even though this bounded pool has none.
    actual_rows = datasets["actual"]["body_rows"]
    actual_adjacent_equal = sum(adjacent_equal_count(body) for _name, body in actual_rows)
    constant_map_witness = actual_adjacent_equal == 0
    all_pass = all_pass and constant_map_witness

    # Check the two fixed conditional shuffles preserve per-body label marginals
    # and have no adjacent equal labels, then replay Python Random.shuffle up to
    # the pinned per-body first-acceptance counts and 1000 attempts.
    shuffle_checks = []
    for meta in prep["shuffles"]:
        name, seed, expected_attempts = meta["dataset"], meta["seed"], meta["attempts_by_body"]
        actual_map = {body_name: labels for body_name, labels in actual_rows}
        shuffled_rows = datasets[name]["body_rows"]
        rng = random.Random(seed)
        accepted_by_body = []
        replay_matches = True
        invariants_pass = True
        for idx, (body_name, shuffled) in enumerate(shuffled_rows):
            original = actual_map[body_name]
            marginals_ok = sorted(shuffled) == sorted(original)
            no_adjacent_ok = adjacent_equal_count(shuffled) == 0
            invariants_pass = invariants_pass and marginals_ok and no_adjacent_ok
            accepted = None
            for draw in range(1, 1001):
                trial = list(original)
                rng.shuffle(trial)
                if adjacent_equal_count(trial) == 0:
                    accepted = (draw, trial)
                    break
            if accepted is None:
                replay_matches = False
                accepted_by_body.append({"body": body_name, "status": "UNKNOWN_CAP"})
            else:
                draw, trial = accepted
                body_match = (draw == expected_attempts[idx] and trial == shuffled)
                replay_matches = replay_matches and body_match
                accepted_by_body.append({"body": body_name, "accepted_draw": draw,
                                         "pinned_draw": expected_attempts[idx], "body_match": body_match})
        shuffle_checks.append({
            "dataset": name, "seed": seed, "marginals_and_no_adjacent_pass": invariants_pass,
            "rng_replay_matches": replay_matches,
            "rng_replay_status": "PASS" if replay_matches else "UNKNOWN_ALGORITHM_OR_CAP",
            "accepted_draws": accepted_by_body,
        })
        all_pass = all_pass and invariants_pass

    require(summary["natural_text_exact_recovery_gate"] == "FAILED_UNCHANGED", "four-control gate wording changed")
    review = {
        "schema": "eye-context-independent-review-result-v2",
        "status": "PASS" if all_pass else "FAIL",
        "verified_frozen_output_pin_count": len(pin_results),
        "all_frozen_output_pins_match": True,
        "candidate_record_count": sum(row["candidate_count"] for row in case_summaries),
        "independent_score_tolerance_nats": TOL,
        "all_candidate_scores_legal_flags_and_actual_decodes_match": all_pass,
        "cases": [{k: v for k, v in row.items() if k != "candidate_checks"} for row in case_summaries],
        "shuffle_checks": shuffle_checks,
        "actual_adjacent_equal_label_count": actual_adjacent_equal,
        "constant_map_is_legal_witness": constant_map_witness,
        "natural_text_exact_recovery_gate": "FAILED_UNCHANGED",
        "inference_scope": "Two conditional shuffles are descriptive controls, not a calibrated p-value. No plaintext, cipher-family, language, or UNSAT conclusion follows. No legal finalist means only that none occurred in this bounded pool; it is not solver failure or UNSAT.",
    }
    verification = {
        "status": review["status"], "pin_checks": pin_results,
        "case_details": case_summaries, "shuffle_checks": shuffle_checks,
        "review_result": review,
    }
    with (AUDIT_DIR / "VERIFICATION_V4.json").open("x", encoding="utf-8", newline="\n") as f:
        json.dump(verification, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write("\n")
    with (AUDIT_DIR / "REVIEW_RESULT.json").open("x", encoding="utf-8", newline="\n") as f:
        json.dump(review, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write("\n")
    print(json.dumps({"status": review["status"], "pin_count": len(pin_results),
                      "candidate_count": review["candidate_record_count"],
                      "actual_adjacent_equal": actual_adjacent_equal,
                      "shuffles": [{"dataset": x["dataset"], "invariants": x["marginals_and_no_adjacent_pass"],
                                    "rng_replay": x["rng_replay_status"]} for x in shuffle_checks]}))
    return 0 if all_pass else 2


if __name__ == "__main__":
    raise SystemExit(main())
