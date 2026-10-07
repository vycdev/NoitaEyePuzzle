#!/usr/bin/env python3
"""Independent replay of the frozen 40-record synthetic channel diagnostic."""
from __future__ import annotations

from collections import Counter, defaultdict
import gzip
import hashlib
import json
import math
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
TRIAL = ROOT / "results/context_search_trial_v1"
DIAGNOSTIC = ROOT / "results/recency_channel_diagnostic_v1"
AUDIT = ROOT / "results/recency_channel_diagnostic_audit_v1"
INPUT_NAMES = ["SOLVER_INPUT.json", "CONSTRUCTED_TRUTH.json", "SELECTION.json",
               "en.ngram.json.gz", "fi.ngram.json.gz"]
EXPECTED_INPUTS = {
    "SOLVER_INPUT.json": "d514f3e9e3d58d7dba8871dc5af5141b6e42518f07a44f71c65bea57c1e7b81f",
    "CONSTRUCTED_TRUTH.json": "c18b9252312d0965acb0afa3977a522f645610a280b212a4965bc6cf3a87a81b",
    "SELECTION.json": "f2c02df7226169900bfba4a514b7e7dc9aaadff5f9e1d8eebfd980af32bb5f50",
    "en.ngram.json.gz": "7c54910b78e64f5b106636cea54a89e21500fbf5584729b375d72d7845b5f38d",
    "fi.ngram.json.gz": "c4ea6435a55cf09b3cb9c6e78bebcdebed2eef81a094ebe3623f5e1576da532d",
}
EXPECTED_SOURCE_PINS = {
    "results/recency_channel_diagnostic_v1/diagnose.py": "39d6be526f241d75cbf20925b7679fadd4e63b90ef94bf08111f955b1dfd449f",
    "results/context_search_trial_v1/evaluate.py": "1508bc6ad3c3c1cde443e68bb749cd323ccf2c53f60a0385fe807a2f275ed295",
    "results/recency_natural_plant_v1/recency_natural_plant_v1.py": "6a48a03e05030f39a38f489e63305acb4c0e53ebedcade4aecfaaca46a280aef",
}
ALPHA = 0.5


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def save(path: Path, value: Any) -> None:
    with path.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(value, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write("\n")


class IndependentWB:
    """Independent recursive Witten-Bell implementation for the frozen models."""
    def __init__(self, compressed_path: Path):
        with gzip.open(compressed_path, "rt", encoding="utf-8") as f:
            obj = json.load(f)
        if obj.get("format") != "context-rerank-ngram-v1" or obj.get("max_context") != 5:
            raise ValueError("unexpected frozen context model")
        self.alphabet = obj["alphabet"]
        self.vocab = len(self.alphabet)
        self.counts: dict[tuple[int, ...], int] = {}
        for row in obj["counts"]:
            key = tuple(row["tokens"])
            if key in self.counts:
                raise ValueError("duplicate n-gram")
            self.counts[key] = row["count"]
        self.unigrams = [self.counts.get((i,), 0) for i in range(self.vocab)]
        self.unigram_total = sum(self.unigrams)
        self.followers: dict[tuple[int, ...], dict[int, int]] = defaultdict(dict)
        for gram, count in self.counts.items():
            if len(gram) > 1 and count:
                self.followers[gram[:-1]][gram[-1]] = count
        self.cache: dict[tuple[tuple[int, ...], int], float] = {}

    def prob(self, context: tuple[int, ...], target: int) -> float:
        context = context[-5:]
        key = (context, target)
        if key in self.cache:
            return self.cache[key]
        if not context:
            p = (self.unigrams[target] + ALPHA) / (self.unigram_total + ALPHA * self.vocab)
        else:
            followers = self.followers.get(context, {})
            total, types = sum(followers.values()), len(followers)
            if total == 0:
                p = self.prob(context[1:], target)
            else:
                lower = self.prob(context[1:], target)
                p = (followers.get(target, 0) + types * lower) / (total + types)
        self.cache[key] = p
        return p

    def score(self, bodies: list[list[int]], mapping: list[int]) -> float:
        score = 0.0
        for body in bodies:
            decoded = [mapping[label] for label in body]
            for i, target in enumerate(decoded):
                score += math.log(self.prob(tuple(decoded[max(0, i - 5):i]), target))
        return score


def physical_projection_legal(bodies: list[list[int]], mapping: list[int]) -> tuple[bool, dict | None, int]:
    violations = 0
    first = None
    for bi, body in enumerate(bodies):
        last: dict[int, int] = {}
        for i, label in enumerate(body):
            state = mapping[label]
            if last.get(state) == label:
                violations += 1
                if first is None:
                    first = {"body": bi, "position": i, "label": label, "state": state}
            last[state] = label
    return violations == 0, first, violations


def uniform_closed_form(bodies: list[list[int]], mapping: list[int]) -> float | None:
    """Closed counts: first emission has 1/K choices, later have K-1."""
    sizes = Counter(mapping)
    score = 0.0
    for body in bodies:
        for state, n in Counter(mapping[label] for label in body).items():
            size = sizes[state]
            if n > 1 and size == 1:
                return None
            score -= math.log(size)
            if n > 1:
                score -= (n - 1) * math.log(size - 1)
    return score


def uniform_projection_score(bodies: list[list[int]], mapping: list[int]) -> dict:
    legal, first, violations = physical_projection_legal(bodies, mapping)
    if not legal:
        return {"log_probability": None, "zero_probability": True,
                "first_rejection": first, "violations": violations,
                "closed_form": None}
    closed = uniform_closed_form(bodies, mapping)
    if closed is None:
        raise AssertionError("legal singleton pool with a repeated class occurrence")
    # Independently apply each body-local projected denominator and verify it
    # equals the sufficient-statistic closed form.
    sizes = Counter(mapping)
    direct = 0.0
    for body in bodies:
        last: dict[int, int] = {}
        for label in body:
            state = mapping[label]
            choices = sizes[state] - (1 if state in last else 0)
            direct -= math.log(choices)
            last[state] = label
    if abs(direct - closed) > 1e-10:
        raise AssertionError("uniform projected score differs from closed form")
    return {"log_probability": closed, "zero_probability": False,
            "first_rejection": None, "violations": 0,
            "closed_form": closed, "literal_projection_score": direct}


def coverage_first_score(bodies: list[list[int]], mapping: list[int]) -> dict:
    """Literal global unused-label phase, with body-local last-memory reset."""
    pools: dict[int, set[int]] = defaultdict(set)
    for label, state in enumerate(mapping):
        pools[state].add(label)
    seen: dict[int, set[int]] = defaultdict(set)  # persists across all bodies
    score = 0.0
    for bi, body in enumerate(bodies):
        last: dict[int, int] = {}  # resets at each body
        for i, label in enumerate(body):
            state = mapping[label]
            unused = pools[state] - seen[state]
            allowed = unused if unused else pools[state] - ({last[state]} if state in last else set())
            if label not in allowed:
                return {"log_probability": None, "zero_probability": True,
                        "first_rejection": {"body": bi, "position": i, "label": label,
                                            "state": state, "coverage_phase": bool(unused)}}
            score -= math.log(len(allowed))
            seen[state].add(label)
            last[state] = label
    return {"log_probability": score, "zero_probability": False,
            "first_rejection": None}


def candidate_menu(fixtures: list[dict], truths: list[dict], selections: list[dict]) -> list[dict]:
    rows = []
    subsets = [[], [13], [29], [78], [13, 29], [13, 78], [29, 78], [13, 29, 78]]
    for case, truth, selected in zip(fixtures, truths, selections):
        case_id = case["case_id"]
        key = truth["key"]
        methods = selected["methods"]
        rows.append({"case_id": case_id, "candidate": "known_true_key", "map": key})
        for method in methods:
            candidate = method["candidate"]
            rows.append({"case_id": case_id, "candidate": method["method"],
                         "map": None if candidate is None else candidate["map"]})
        if case_id == "case_03":
            baseline = next(m["candidate"]["map"] for m in methods
                            if m["method"] == "combined_legal" and m["candidate"] is not None)
            for subset in subsets:
                key_copy = list(baseline)
                for label in subset:
                    key_copy[label] = key[label]
                suffix = ",".join(map(str, subset))
                rows.append({"case_id": case_id,
                             "candidate": "known_answer_subset_" + suffix,
                             "map": key_copy})
    return rows


def run_controls() -> None:
    assert abs(uniform_closed_form([[0, 1, 0]], [0, 0]) + math.log(2)) < 1e-12
    assert uniform_projection_score([[0, 0]], [0])["zero_probability"]
    assert uniform_projection_score([[0], [0]], [0])["log_probability"] == 0.0
    assert not uniform_projection_score([[0, 1, 0]], [0, 0, 0])["zero_probability"]
    assert coverage_first_score([[0, 1, 0]], [0, 0, 0])["zero_probability"]
    assert coverage_first_score([[0, 1], [0]], [0, 0, 0])["zero_probability"]
    assert not coverage_first_score([[0, 1], [2, 0]], [0, 0, 0])["zero_probability"]


def close(a: float | None, b: float | None, tol: float = 1e-8) -> bool:
    return a is None and b is None or a is not None and b is not None and abs(a - b) <= tol


def main() -> None:
    started_path = AUDIT / "STARTED.json"
    execution_path = AUDIT / "EXECUTION.json"
    started = json.loads(started_path.read_text(encoding="utf-8"))
    if started["audit_source_sha256"] != sha(Path(__file__)):
        raise ValueError("audit source pin mismatch")
    for rel, expected in EXPECTED_SOURCE_PINS.items():
        if sha(ROOT / rel) != expected:
            raise ValueError("source pin mismatch: " + rel)
    original_started_path = DIAGNOSTIC / "STARTED.json"
    if sha(original_started_path) != started["diagnostic_started_sha256"]:
        raise ValueError("diagnostic STARTED pin mismatch")
    run_controls()
    save(execution_path, {"status": "PRE_INPUT_EXECUTION_STARTED",
                          "audit_source_sha256": sha(Path(__file__)),
                          "menu": started["menu"]})

    # Verify every allowed synthetic input's frozen digest before parsing it.
    for name in INPUT_NAMES:
        if sha(TRIAL / name) != EXPECTED_INPUTS[name]:
            raise ValueError("synthetic input pin mismatch: " + name)
    diagnostic_result_path = DIAGNOSTIC / "RESULT.json"
    diagnostic_result_sha = sha(diagnostic_result_path)

    fixture_obj = json.loads((TRIAL / "SOLVER_INPUT.json").read_bytes())
    truth_obj = json.loads((TRIAL / "CONSTRUCTED_TRUTH.json").read_bytes())
    selection_obj = json.loads((TRIAL / "SELECTION.json").read_bytes())
    fixtures = fixture_obj["cases"]
    truths = truth_obj["cases"]
    selections = selection_obj["cases"]
    if not (len(fixtures) == len(truths) == len(selections) == 4):
        raise ValueError("expected four published constructed controls")
    models = {"en": IndependentWB(TRIAL / "en.ngram.json.gz"),
              "fi": IndependentWB(TRIAL / "fi.ngram.json.gz")}
    diagnostic = json.loads(diagnostic_result_path.read_bytes())
    published_rows = {(r["case_id"], r["candidate"]): r for r in diagnostic["rows"]}
    candidates = candidate_menu(fixtures, truths, selections)
    if len(candidates) != 40:
        raise ValueError("frozen diagnostic menu did not reconstruct to 40 records")
    if sum(row["map"] is None for row in candidates) != 2:
        raise ValueError("expected exactly two null-map method records")
    if sum(row["candidate"].startswith("known_answer_subset_") for row in candidates) != 8:
        raise ValueError("expected exactly eight disclosed case03 answer subsets")

    rows = []
    max_context_error = max_uniform_error = max_coverage_error = 0.0
    comparison_count = 0
    for candidate in candidates:
        case_id, name, mapping = candidate["case_id"], candidate["candidate"], candidate["map"]
        report_row = published_rows[(case_id, name)]
        if report_row.get("map") != mapping:
            raise AssertionError("candidate map differs from published diagnostic menu")
        if mapping is None:
            if report_row.get("status") != "NO_MAP":
                raise AssertionError("null map has a scored diagnostic status")
            rows.append({"case_id": case_id, "candidate": name, "map": None, "status": "NO_MAP"})
            continue
        case = next(x for x in fixtures if x["case_id"] == case_id)
        truth = next(x for x in truths if x["case_id"] == case_id)
        bodies = case["ciphertext_bodies"]
        model = models["en" if truth["language"].lower().startswith("en") else "fi"]
        context = model.score(bodies, mapping)
        uniform = uniform_projection_score(bodies, mapping)
        coverage = coverage_first_score(bodies, mapping)
        violations = uniform["violations"]
        if violations != report_row["violations"]:
            raise AssertionError("independent physical violation count mismatch")
        if not close(context, report_row["context_score"]):
            raise AssertionError("independent Witten-Bell score mismatch")
        expected_uniform = report_row["uniform_channel"]["log_probability"]
        expected_coverage = report_row["coverage_first_channel"]["log_probability"]
        if not close(uniform["log_probability"], expected_uniform):
            raise AssertionError("uniform emission-channel score mismatch")
        if not close(coverage["log_probability"], expected_coverage):
            raise AssertionError("coverage emission-channel score mismatch")
        joint_uniform = None if uniform["zero_probability"] else context + uniform["log_probability"]
        joint_coverage = None if coverage["zero_probability"] else context + coverage["log_probability"]
        if not close(joint_uniform, report_row["uniform_joint"]):
            raise AssertionError("uniform joint score mismatch")
        if not close(joint_coverage, report_row["coverage_first_joint"]):
            raise AssertionError("coverage joint score mismatch")
        if report_row["context_score"] is not None:
            max_context_error = max(max_context_error, abs(context - report_row["context_score"]))
            comparison_count += 1
        if expected_uniform is not None:
            max_uniform_error = max(max_uniform_error, abs(uniform["log_probability"] - expected_uniform))
        if expected_coverage is not None:
            max_coverage_error = max(max_coverage_error, abs(coverage["log_probability"] - expected_coverage))
        rows.append({"case_id": case_id, "candidate": name, "map": mapping,
                     "status": "DIAGNOSTIC", "exact_key": mapping == truth["key"],
                     "violations": violations, "context_score": context,
                     "uniform_channel": uniform, "coverage_first_channel": coverage,
                     "uniform_joint": joint_uniform, "coverage_first_joint": joint_coverage})

    def margin(case_id: str, name: str, field: str) -> float | None:
        wrong = next(r for r in rows if r["case_id"] == case_id and r["candidate"] == name)
        true = next(r for r in rows if r["case_id"] == case_id and r["candidate"] == "known_true_key")
        a, b = wrong[field], true[field]
        return None if a is None or b is None else a - b

    requested_margins = {
        "case_01_combined_legal_wrong_minus_true": {
            "context": margin("case_01", "combined_legal", "context_score"),
            "uniform_joint": margin("case_01", "combined_legal", "uniform_joint"),
            "coverage_first_joint": margin("case_01", "combined_legal", "coverage_first_joint"),
        },
        "case_03_known_subset_29_78_wrong_minus_true": {
            "context": margin("case_03", "known_answer_subset_29,78", "context_score"),
            "uniform_joint": margin("case_03", "known_answer_subset_29,78", "uniform_joint"),
            "coverage_first_joint": margin("case_03", "known_answer_subset_29,78", "coverage_first_joint"),
        },
    }
    # Ranking is restricted to this exact frozen pool, without modifying it.
    ranking = {}
    for case_id in ("case_01", "case_02", "case_03", "case_04"):
        case_rows = [r for r in rows if r["case_id"] == case_id and r.get("status") == "DIAGNOSTIC"]
        for score_field in ("uniform_joint", "coverage_first_joint"):
            eligible = [r for r in case_rows if r[score_field] is not None]
            if eligible:
                best = max(eligible, key=lambda r: r[score_field])
                ranking.setdefault(case_id, {})[score_field] = {
                    "best_candidate_within_frozen_pool": best["candidate"],
                    "score": best[score_field],
                    "is_true_key": best["exact_key"],
                }
    expected_english = "case_01"
    if ranking[expected_english]["uniform_joint"]["best_candidate_within_frozen_pool"] != "combined_legal":
        raise AssertionError("case01 uniform best differs from stated diagnostic")
    if ranking[expected_english]["coverage_first_joint"]["best_candidate_within_frozen_pool"] != "combined_legal":
        raise AssertionError("case01 coverage-first best differs from stated diagnostic")

    result = {
        "format": "recency-channel-diagnostic-independent-audit-v1",
        "status": "PASS_POST_ANSWER_AUDIT",
        "source_and_input_pins": {
            "audit_source_sha256": sha(Path(__file__)),
            "diagnostic_result_sha256": diagnostic_result_sha,
            "synthetic_inputs": {name: sha(TRIAL / name) for name in INPUT_NAMES},
            "frozen_source_pins": EXPECTED_SOURCE_PINS,
            "max_score_comparison_error_nats": {
                "context": max_context_error,
                "uniform_channel": max_uniform_error,
                "coverage_first_channel": max_coverage_error,
            },
        },
        "record_counts": {"total": len(rows), "null_maps": sum(r["status"] == "NO_MAP" for r in rows),
                          "scored_records": sum(r["status"] == "DIAGNOSTIC" for r in rows),
                          "known_answer_subsets": sum(r["candidate"].startswith("known_answer_subset_") for r in rows)},
        "independent_recomputation": {
            "uniform_model": "Physical per-class projection plus the closed count formula: first occurrence contributes -log(pool size), later occurrences -log(pool size-1); invalid projections have zero probability.",
            "coverage_first_model": "Literal eventwise available-set simulation; unused-label state persists across all bodies, while last-label memory resets per body.",
            "context_model": "Independent recursive Witten-Bell implementation, alpha 0.5 and context cap 5, full body resets.",
            "comparisons_with_published_diagnostic": comparison_count,
            "all_40_rows_match": True,
        },
        "requested_wrong_minus_true_margins_nats": requested_margins,
        "best_within_frozen_pool": ranking,
        "limits": "Post-answer scoring of the frozen published synthetic pool only. No new candidates, optimization, actual Eye input, raw/ninth data, or recovery-gate change.",
        "rows": rows,
        "natural_text_recovery_gate": "FAILED_UNCHANGED",
        "eye_input_access": False,
        "eye_solution": False,
    }
    save(AUDIT / "RESULT.json", result)
    with execution_path.open("w", encoding="utf-8", newline="\n") as f:
        json.dump({"status": "COMPLETE", "record_count": len(rows),
                   "result_sha256": sha(AUDIT / "RESULT.json"),
                   "natural_text_recovery_gate": "FAILED_UNCHANGED"},
                  f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write("\n")
    print(json.dumps({"status": result["status"], "record_counts": result["record_counts"],
                      "margins": requested_margins, "ranking": ranking}, sort_keys=True))


if __name__ == "__main__":
    main()
