"""Deterministic synthetic checks for the observable-key calibration gate.
No Eye input, corpus text, private fixture, or source-window search is used.
"""
from __future__ import annotations
import hashlib, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
BODY_LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119)
ALPHABET = tuple(f"P{i:02d}" for i in range(25))
FIXED_COVERAGE = {"English": 22, "Finnish": 19}
PRIOR_SOURCES = (
    "scripts/aki_substitution_calibration_v3.py",
    "scripts/aki_native_language_trial.py",
    "scripts/bijective25_anneal.cpp",
    "scripts/aki_restricted_encoder_v2.py",
    "results/register_reset_design_v1/attempt_05/STARTED.json",
    "results/register_reset_design_v1/attempt_05/run.py",
    "results/register_reset_design_v1/attempt_05/result.json",
    "results/register_reset_design_v1/attempt_05/REPORTING_ADDENDUM.json",
    "results/decision_tree_checkpoint_v1/REVIEW_RESULT.json",
)

def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def key_for_coverage(n: int) -> tuple[str, ...]:
    # Fixed labels 0..n-1 appear; remaining 25-n labels are truly unused.
    return ALPHABET

def fixture(n: int):
    # Fixed, disjoint event allocation; cycling labels introduces no sampling.
    labels = tuple(range(n))
    bodies = tuple(tuple(labels[i % n] for i in range(length)) for length in BODY_LENGTHS)
    target = tuple(tuple(ALPHABET[x] for x in row) for row in bodies)
    return bodies, target

def decode(key: tuple[str, ...], tape: tuple[int, ...]) -> tuple[str, ...]:
    return tuple(key[x] for x in tape)

def evaluate_bodywise(keys, tapes, targets):
    decoded = tuple(decode(key, tape) for key, tape in zip(keys, tapes))
    body_exact = tuple(got == want for got, want in zip(decoded, targets))
    assignments = {}
    conflict = False
    for key, tape in zip(keys, tapes):
        for label in set(tape):
            char = key[label]
            if label in assignments and assignments[label] != char:
                conflict = True
            assignments[label] = char
    # A common bijection exists iff observed assignments agree and remain injective.
    injective = len(set(assignments.values())) == len(assignments)
    common_key_observed_exact = all(body_exact) and not conflict and injective
    return {"all_body_plaintexts_exact": all(body_exact),
            "common_key_observed_exact": common_key_observed_exact,
            "shared_assignment_conflict": conflict,
            "observed_injective": injective,
            "observed_labels": len(assignments)}

def require(cond, message):
    if not cond:
        raise RuntimeError(message)

def main():
    if __debug__ is not True:
        raise RuntimeError("run Python without -O; checks must be active")
    cases = {}
    for language, n in FIXED_COVERAGE.items():
        tapes, targets = fixture(n)
        full = ALPHABET
        full_eval = evaluate_bodywise((full,) * 8, tapes, targets)
        require(full_eval["all_body_plaintexts_exact"], language + " full-key positive failed")
        # Rotate only never-observed labels. Candidate remains a bijection, and
        # every target event and every observed identity retains its exact output.
        partial = list(full)
        unused = list(range(n, 25))
        if len(unused) > 1:
            rotated = unused[1:] + unused[:1]
            for label, char in zip(unused, (full[i] for i in rotated)):
                partial[label] = char
        partial = tuple(partial)
        require(len(set(partial)) == 25, language + " partial candidate lost bijection")
        partial_eval = evaluate_bodywise((partial,) * 8, tapes, targets)
        require(partial_eval["all_body_plaintexts_exact"], language + " partial-key positive failed")
        require(partial_eval["common_key_observed_exact"], language + " partial observed key failed")
        require(partial != full, language + " unused permutation control did not differ")
        wrong = list(partial)
        wrong[0], wrong[n] = wrong[n], wrong[0]
        wrong_eval = evaluate_bodywise((tuple(wrong),) * 8, tapes, targets)
        require(not wrong_eval["all_body_plaintexts_exact"], language + " wrong-observed-key negative passed")
        require(not wrong_eval["common_key_observed_exact"], language + " wrong observed assignment passed")
        require(len(set(x for row in tapes for x in row)) == n, language + " fixed coverage mismatch")
        cases[language] = {"events": sum(BODY_LENGTHS), "body_count": 8,
            "fixed_observed_identity_count": n, "unused_identities": 25-n,
            "full_key_positive": full_eval,
            "unused_only_permutation_positive": partial_eval,
            "wrong_observed_assignment_negative": wrong_eval,
            "target_resampling": False}

    # Per-body success is weaker than a shared-key claim: disjoint labels can
    # coexist under one bijection, while contradictory assignments cannot.
    disjoint_tapes = ((0, 1), (2, 3))
    disjoint_targets = (("P00", "P01"), ("P02", "P03"))
    disjoint = evaluate_bodywise((ALPHABET, ALPHABET), disjoint_tapes, disjoint_targets)
    require(disjoint["all_body_plaintexts_exact"] and disjoint["common_key_observed_exact"],
            "disjoint supports should admit a shared observed mapping")
    drift_keys = (ALPHABET, (ALPHABET[1], ALPHABET[0]) + ALPHABET[2:])
    drift_targets = (("P00", "P01"), ("P01", "P00"))
    drift = evaluate_bodywise(drift_keys, ((0, 1), (0, 1)), drift_targets)
    require(drift["all_body_plaintexts_exact"], "per-body exact-key control failed")
    require(not drift["common_key_observed_exact"] and drift["shared_assignment_conflict"],
            "body-specific keys were incorrectly accepted as shared")
    cases["key_scope_controls"] = {"disjoint_supports_common_key": disjoint,
                                    "different_body_keys": drift}
    source_hashes = {p: sha(ROOT / p) for p in PRIOR_SOURCES}
    result = {"schema": "observable-reset-gate-synthetic-v1", "status": "PASS",
        "actual_data_used": False, "corpora_read": False, "source_window_resampling": False,
        "criterion": "A candidate succeeds for this target iff every target character decodes exactly under its body key and, when a shared-key model is claimed, observed label assignments agree across bodies and are injective. Equality on all 25 key entries is not required; unused entries are an equivalence class.",
        "identifiability": "For fixed tapes T and key maps K,K', observational equivalence is K[x]=K'[x] for every x in U=union(T). Thus the target identifies only K restricted to U; permutations among unused output characters/labels that preserve a bijection are not errors.",
        "fixed_body_lengths": list(BODY_LENGTHS), "sources_inspected_sha256": source_hashes,
        "controls": cases}
    result_path = OUT / "result.json"
    result_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    receipt = {"status": "COMPLETED", "run_path": str((OUT / "run.py").relative_to(ROOT)).replace("\\", "/"),
               "run_sha256": sha(Path(__file__)), "result_path": str(result_path.relative_to(ROOT)).replace("\\", "/"),
               "result_sha256": sha(result_path), "source_hashes_computed_from_bytes": True}
    (OUT / "COMPLETION.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "PASS", "result_sha256": receipt["result_sha256"],
                      "coverage": FIXED_COVERAGE, "controls": 6}))

if __name__ == "__main__":
    main()
