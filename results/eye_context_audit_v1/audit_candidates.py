#!/usr/bin/env python3
"""Independent full-score and physical-recency audit for pinned candidate maps.

Input dataset JSON uses {"datasets":{"actual":{"body_rows":[...]}, ...}}.
Candidate JSON uses per-language cases with candidate maps scoped to exactly
one model, so a 29-symbol Finnish map is never interpreted as a 26-symbol
English map. The output contains every complete decoded body and independently
recomputed Witten-Bell scores, literal base-five expansions, and recency counts.
This tool does not search or select candidates.
"""
from __future__ import annotations

import argparse
import gzip
import json
import math
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

LABEL_COUNT = 83
ALPHA = 0.5
MAX_CONTEXT = 5


def read_json(path: str) -> Any:
    opener = gzip.open if path.lower().endswith(".gz") else open
    with opener(path, "rt", encoding="utf-8") as f:
        return json.load(f)


class IndependentWB:
    """Direct recursive Witten-Bell oracle, with full-score body resets."""

    def __init__(self, obj: dict[str, Any]):
        if obj.get("format") != "context-rerank-ngram-v1" or obj.get("max_context") != MAX_CONTEXT:
            raise ValueError("unsupported context model")
        alphabet = obj.get("alphabet")
        if not isinstance(alphabet, str) or not alphabet or len(set(alphabet)) != len(alphabet):
            raise ValueError("invalid model alphabet")
        self.alphabet = alphabet
        self.vocab = len(alphabet)
        self.counts: dict[tuple[int, ...], int] = {}
        for row in obj.get("counts", []):
            gram = row.get("tokens")
            count = row.get("count")
            if (not isinstance(gram, list) or not 1 <= len(gram) <= MAX_CONTEXT + 1
                    or any(type(t) is not int or not 0 <= t < self.vocab for t in gram)
                    or type(count) is not int or count < 0):
                raise ValueError("invalid ngram row")
            key = tuple(gram)
            if key in self.counts:
                raise ValueError("duplicate ngram row")
            self.counts[key] = count
        self.unigrams = [self.counts.get((i,), 0) for i in range(self.vocab)]
        self.unigram_total = sum(self.unigrams)
        self.followers: dict[tuple[int, ...], dict[int, int]] = defaultdict(dict)
        for gram, count in self.counts.items():
            if len(gram) >= 2 and count:
                self.followers[gram[:-1]][gram[-1]] = count
        self.cache: dict[tuple[tuple[int, ...], int], float] = {}

    def probability(self, context: tuple[int, ...], target: int) -> float:
        context = context[-MAX_CONTEXT:]
        key = (context, target)
        if key in self.cache:
            return self.cache[key]
        if not context:
            p = (self.unigrams[target] + ALPHA) / (self.unigram_total + ALPHA * self.vocab)
        else:
            followers = self.followers.get(context, {})
            total, types = sum(followers.values()), len(followers)
            if not total:
                p = self.probability(context[1:], target)
            else:
                p = (followers.get(target, 0) + types * self.probability(context[1:], target)) / (total + types)
        self.cache[key] = p
        return p

    def score(self, symbols: list[int]) -> float:
        score = 0.0
        for i, target in enumerate(symbols):
            score += math.log(self.probability(tuple(symbols[max(0, i - MAX_CONTEXT):i]), target))
        return score


def read_bodies(obj: dict[str, Any]) -> list[tuple[str, list[int]]]:
    rows = obj.get("body_rows")
    if not isinstance(rows, list) or len(rows) != 8:
        raise ValueError("expected exactly eight body_rows")
    result: list[tuple[str, list[int]]] = []
    seen: set[str] = set()
    for row in rows:
        if not isinstance(row, list) or len(row) != 2:
            raise ValueError("body_rows entries must be [name, values]")
        name, values = row
        if not isinstance(name, str) or not name or name in seen:
            raise ValueError("body names must be nonempty and unique")
        if not isinstance(values, list) or any(type(x) is not int or not 0 <= x < LABEL_COUNT for x in values):
            raise ValueError(f"invalid labels in body {name}")
        seen.add(name)
        result.append((name, values))
    return result


def read_cases(obj: dict[str, Any], models: dict[str, IndependentWB],
               datasets: dict[str, list[tuple[str, list[int]]]]) -> list[dict[str, Any]]:
    rows = obj.get("cases")
    if not isinstance(rows, list) or not rows:
        raise ValueError("cases must be a nonempty list")
    out, case_ids = [], set()
    for case in rows:
        if not isinstance(case, dict):
            raise ValueError("each case must be an object")
        case_id, language, dataset = case.get("case_id"), case.get("language"), case.get("dataset")
        if not isinstance(case_id, str) or case_id in case_ids:
            raise ValueError("case_id values must be unique strings")
        if language not in models or dataset not in datasets:
            raise ValueError(f"unknown language or dataset in case {case_id}")
        candidates = case.get("candidates")
        if candidates is None:
            candidates = []
        if not isinstance(candidates, list):
            raise ValueError(f"candidates must be a list or null in case {case_id}")
        seen_ids = set()
        for row in candidates:
            if not isinstance(row, dict) or not isinstance(row.get("id"), str):
                raise ValueError(f"each candidate in {case_id} needs a string id")
            ident, mapping = row["id"], row.get("map")
            if ident in seen_ids:
                raise ValueError(f"duplicate candidate id in case {case_id}")
            if mapping is not None:
                if not isinstance(mapping, list) or len(mapping) != LABEL_COUNT:
                    raise ValueError(f"candidate {case_id}/{ident} map must have 83 values")
                model = models[language]
                if any(type(x) is not int or not 0 <= x < model.vocab for x in mapping):
                    raise ValueError(f"candidate {case_id}/{ident} has an out-of-range {language} index")
            seen_ids.add(ident)
        case_ids.add(case_id)
        out.append({"case_id": case_id, "language": language, "dataset": dataset,
                    "bodies": datasets[dataset], "candidates": candidates})
    return out


def eye_states(label: int) -> list[int]:
    return [label // 25, (label // 5) % 5, label % 5]


def recency_violations(bodies: list[tuple[str, list[int]]], mapping: list[int]) -> int:
    """Count equal cipher labels adjacent in each body/state occurrence sequence."""
    violations = 0
    for _name, labels in bodies:
        prior_by_state: dict[int, int] = {}
        for label in labels:
            state = mapping[label]
            if prior_by_state.get(state) == label:
                violations += 1
            prior_by_state[state] = label
    return violations


def audit(cases: list[dict[str, Any]], models: dict[str, IndependentWB]) -> dict[str, Any]:
    records = []
    for case in cases:
        model = models[case["language"]]
        candidates_out = []
        for candidate in case["candidates"]:
            mapping = candidate.get("map")
            common = {k: v for k, v in candidate.items() if k != "map"}
            if mapping is None:
                candidates_out.append({**common, "status": "no_map"})
                continue
            bodies_out = []
            for name, labels in case["bodies"]:
                decoded_indices = [mapping[label] for label in labels]
                bodies_out.append({
                    "name": name,
                    "label_count": len(labels),
                    "eye_state_triples_base5": [eye_states(label) for label in labels],
                    "decoded": "".join(model.alphabet[x] for x in decoded_indices),
                    "score_nats": model.score(decoded_indices),
                })
            violations = recency_violations(case["bodies"], mapping)
            candidates_out.append({
                **common,
                "map": mapping,
                "recency_violation_count": violations,
                "physical_recency_legal": violations == 0,
                "complete_bodies": bodies_out,
                "full_body_reset_score_nats": sum(body["score_nats"] for body in bodies_out),
                "status": "audited",
            })
        records.append({
            "case_id": case["case_id"], "language": case["language"],
            "dataset": case["dataset"], "body_count": len(case["bodies"]),
            "candidate_count": len(case["candidates"]), "candidates": candidates_out,
        })
    return {
        "format": "eye-context-independent-audit-v1",
        "case_count": len(cases),
        "scoring": "independent recursive Witten-Bell; max context 5; unigram alpha 0.5; each body reset",
        "recency_rule": "within each body and mapped output state, adjacent equal cipher labels in occurrence order count as violations",
        "records": records,
    }


def self_control() -> None:
    obj = {"format": "context-rerank-ngram-v1", "alphabet": "ab", "max_context": 5,
           "counts": [{"tokens": [0], "count": 2}, {"tokens": [1], "count": 1},
                      {"tokens": [0, 0], "count": 1}, {"tokens": [0, 1], "count": 1}]}
    model = IndependentWB(obj)
    if abs(sum(model.probability((), t) for t in range(2)) - 1.0) > 1e-12:
        raise RuntimeError("unigram normalization control failed")
    if abs(sum(model.probability((0,), t) for t in range(2)) - 1.0) > 1e-12:
        raise RuntimeError("context normalization control failed")
    if model.score([0, 1]) == model.score([0]) + model.score([1]):
        raise RuntimeError("sequence score control failed")
    # Separately reset bodies permit a duplicate across body boundaries.
    bodies = [("x", [0]), ("y", [0])]
    mapping = [0] * LABEL_COUNT
    if recency_violations(bodies, mapping) != 0:
        raise RuntimeError("body-reset recency control failed")
    split_states = [0, 1] + [0] * (LABEL_COUNT - 2)
    if recency_violations([("x", [0, 1, 0])], split_states) != 1:
        raise RuntimeError("within-state duplicate control failed")
    if recency_violations([("x", [0, 1, 0])], mapping) != 0:
        raise RuntimeError("distinct-state interruption control failed")
    en = IndependentWB(obj)
    fi_obj = {"format": "context-rerank-ngram-v1", "alphabet": "abc", "max_context": 5,
              "counts": [{"tokens": [0], "count": 1}, {"tokens": [1], "count": 1},
                         {"tokens": [2], "count": 1}]}
    fi = IndependentWB(fi_obj)
    bodies = [(f"b{i}", [0]) for i in range(8)]
    candidates = {"cases": [
        {"case_id": "en_actual", "language": "en", "dataset": "actual",
         "candidates": [{"id": "en-map", "map": [0] * LABEL_COUNT}]},
        {"case_id": "fi_actual", "language": "fi", "dataset": "actual",
         "candidates": [{"id": "fi-map", "map": [2] * LABEL_COUNT}]},
        {"case_id": "fi_empty", "language": "fi", "dataset": "shuffle_01", "candidates": None},
    ]}
    cases = read_cases(candidates, {"en": en, "fi": fi}, {"actual": bodies, "shuffle_01": bodies})
    if cases[1]["candidates"][0]["map"][0] != 2 or cases[1]["language"] != "fi":
        raise RuntimeError("per-language map isolation control failed")
    output = audit(cases, {"en": en, "fi": fi})
    fi_body = output["records"][1]["candidates"][0]["complete_bodies"][0]
    if fi_body["decoded"] != "c" or output["records"][2]["candidate_count"] != 0:
        raise RuntimeError("language-specific decoding/null-row control failed")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--datasets")
    parser.add_argument("--candidates")
    parser.add_argument("--en-model")
    parser.add_argument("--fi-model")
    parser.add_argument("--output")
    parser.add_argument("--self-control", action="store_true")
    args = parser.parse_args()
    if args.self_control:
        if sys.flags.optimize != 0:
            raise RuntimeError("optimized Python disables intended audit controls")
        self_control()
        print("self-control passed")
        return 0
    if not all((args.datasets, args.candidates, args.en_model, args.fi_model, args.output)):
        parser.error("--datasets, --candidates, --en-model, --fi-model, and --output are required")
    try:
        dataset_obj = read_json(args.datasets)
        if not isinstance(dataset_obj.get("datasets"), dict) or "actual" not in dataset_obj["datasets"]:
            raise ValueError("datasets file must contain a datasets object including actual")
        datasets = {name: read_bodies(payload) for name, payload in dataset_obj["datasets"].items()}
        model_objs = {"en": read_json(args.en_model), "fi": read_json(args.fi_model)}
        models = {name: IndependentWB(obj) for name, obj in model_objs.items()}
        cases = read_cases(read_json(args.candidates), models, datasets)
        result = audit(cases, models)
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        with open(args.output, "w", encoding="utf-8", newline="\n") as f:
            json.dump(result, f, ensure_ascii=False, indent=2, allow_nan=False)
            f.write("\n")
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
        print(f"audit error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
