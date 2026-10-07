#!/usr/bin/env python3
"""Train-only variable-order character scorer and bounded cipher-map reranker.

Input data are numeric-label bodies and n-gram counts only; this program has no
source-text, target-map, or truth-scoring interface.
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

N_LABELS = 83
MAX_PASSES = 5
TOP_LIMIT = 32
ALPHA = 0.5


def read_json(path: str) -> Any:
    opener = gzip.open if path.lower().endswith(".gz") else open
    with opener(path, "rt", encoding="utf-8") as f:
        return json.load(f)


def write_json(path: str, value: Any) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(value, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write("\n")


class WittenBellModel:
    """Witten-Bell recursive interpolation, with a smoothed unigram base."""

    def __init__(self, obj: dict[str, Any]):
        if obj.get("format") != "context-rerank-ngram-v1":
            raise ValueError("unsupported ngram model format")
        alphabet = obj.get("alphabet")
        if not isinstance(alphabet, str) or not alphabet or len(set(alphabet)) != len(alphabet):
            raise ValueError("alphabet must be a nonempty string of unique symbols")
        self.alphabet = alphabet
        if obj.get("max_context") != 5:
            raise ValueError("max_context must be 5")
        self.vocab = len(alphabet)
        self.max_context = 5
        self.counts: dict[tuple[int, ...], int] = {}
        for row in obj.get("counts", []):
            tokens = row.get("tokens")
            count = row.get("count")
            if not isinstance(tokens, list) or not 1 <= len(tokens) <= 6:
                raise ValueError("ngram rows must contain 1..6 integer tokens")
            if any(type(t) is not int or t < 0 or t >= self.vocab for t in tokens):
                raise ValueError("ngram token outside alphabet")
            if type(count) is not int or count < 0:
                raise ValueError("ngram counts must be nonnegative integers")
            key = tuple(tokens)
            if key in self.counts:
                raise ValueError("duplicate ngram row")
            self.counts[key] = count
        self.unigrams = [self.counts.get((i,), 0) for i in range(self.vocab)]
        self.unigram_total = sum(self.unigrams)
        self.followers: dict[tuple[int, ...], dict[int, int]] = defaultdict(dict)
        for gram, count in self.counts.items():
            if len(gram) >= 2 and count:
                context, target = gram[:-1], gram[-1]
                self.followers[context][target] = count
        self._prob_cache: dict[tuple[tuple[int, ...], int], float] = {}

    def probability(self, context: tuple[int, ...], target: int) -> float:
        context = context[-self.max_context :]
        key = (context, target)
        cached = self._prob_cache.get(key)
        if cached is not None:
            return cached
        if not context:
            p = (self.unigrams[target] + ALPHA) / (self.unigram_total + ALPHA * self.vocab)
        else:
            followers = self.followers.get(context, {})
            total = sum(followers.values())
            types = len(followers)
            if total == 0:
                p = self.probability(context[1:], target)
            else:
                lower = self.probability(context[1:], target)
                p = (followers.get(target, 0) + types * lower) / (total + types)
        self._prob_cache[key] = p
        return p

    def log_probability(self, context: tuple[int, ...], target: int) -> float:
        return math.log(self.probability(context, target))


def validate_input(obj: dict[str, Any], model: WittenBellModel) -> tuple[list[list[int]], list[dict[str, Any]]]:
    if obj.get("format") != "context-rerank-input-v1":
        raise ValueError("unsupported reranker input format")
    if obj.get("alphabet") is None:
        raise ValueError("candidate input missing alphabet")
    alphabet = obj["alphabet"]
    if not isinstance(alphabet, str) or alphabet != model.alphabet:
        raise ValueError("candidate and model alphabets differ")
    bodies = obj.get("ciphertext_bodies")
    if not isinstance(bodies, list) or not bodies:
        raise ValueError("ciphertext_bodies must be a nonempty list")
    for body in bodies:
        if not isinstance(body, list) or any(type(x) is not int or x < 0 or x >= N_LABELS for x in body):
            raise ValueError("each body must be a list of labels 0..82")
    seeds = obj.get("seed_maps")
    if not isinstance(seeds, list) or not seeds:
        raise ValueError("seed_maps must be a nonempty list")
    for seed in seeds:
        m = seed.get("map")
        if not isinstance(m, list) or len(m) != N_LABELS:
            raise ValueError("each seed map must contain exactly 83 integers")
        if any(type(x) is not int or x < 0 or x >= model.vocab for x in m):
            raise ValueError("seed map value outside alphabet")
        if not isinstance(seed.get("id"), str):
            raise ValueError("each seed requires a string id")
    return bodies, seeds


def map_score(bodies: list[list[int]], mapping: tuple[int, ...], model: WittenBellModel) -> float:
    score = 0.0
    for labels in bodies:
        decoded = [mapping[label] for label in labels]
        for i, target in enumerate(decoded):
            context = tuple(decoded[max(0, i - model.max_context) : i])
            score += model.log_probability(context, target)
    return score


def physical_legal(bodies: list[list[int]], mapping: tuple[int, ...]) -> bool:
    for labels in bodies:
        last: dict[int, int] = {}
        for label in labels:
            plain = mapping[label]
            if last.get(plain) == label:
                return False
            last[plain] = label
    return True


def affected_positions(bodies: list[list[int]], label: int, max_context: int) -> list[list[int]]:
    per_body = []
    for body in bodies:
        affected: set[int] = set()
        for i, current in enumerate(body):
            if current == label:
                affected.update(range(i, min(len(body), i + max_context + 1)))
        per_body.append(sorted(affected))
    return per_body


def changed_window_score(
    bodies: list[list[int]], mapping: tuple[int, ...], label: int, replacement: int,
    impacted: list[list[int]], model: WittenBellModel,
) -> float:
    score = 0.0
    for labels, positions in zip(bodies, impacted):
        for i in positions:
            start = max(0, i - model.max_context)
            window = labels[start : i + 1]
            decoded = tuple(replacement if x == label else mapping[x] for x in window)
            score += model.log_probability(decoded[:-1], decoded[-1])
    return score


def refine(
    bodies: list[list[int]], seed_map: tuple[int, ...], model: WittenBellModel,
    *, legal_only: bool,
) -> tuple[tuple[int, ...], float, int]:
    current = seed_map
    current_score = map_score(bodies, current, model)
    passes = 0
    for _ in range(MAX_PASSES):
        best_map = current
        best_score = current_score
        for label in range(N_LABELS):
            impacted = affected_positions(bodies, label, model.max_context)
            old_local = changed_window_score(bodies, current, label, current[label], impacted, model)
            for replacement in range(model.vocab):
                if replacement == current[label]:
                    continue
                proposal = list(current)
                proposal[label] = replacement
                proposal_tuple = tuple(proposal)
                if legal_only and not physical_legal(bodies, proposal_tuple):
                    continue
                new_local = changed_window_score(bodies, current, label, replacement, impacted, model)
                proposal_score = current_score - old_local + new_local
                if proposal_score > best_score or (proposal_score == best_score and proposal_tuple < best_map):
                    best_map, best_score = proposal_tuple, proposal_score
        if best_map == current:
            break
        current, current_score = best_map, best_score
        passes += 1
    # A fresh full score avoids accumulating roundoff from delta updates.
    return current, map_score(bodies, current, model), passes


def candidate_record(seed_id: str, channel: str, mapping: tuple[int, ...], score: float,
                     passes: int, legal: bool) -> dict[str, Any]:
    return {"seed_id": seed_id, "channel": channel, "map": list(mapping),
            "score": score, "legal": legal, "passes": passes}


def run(model_obj: dict[str, Any], input_obj: dict[str, Any]) -> dict[str, Any]:
    model = WittenBellModel(model_obj)
    bodies, seeds = validate_input(input_obj, model)
    initial_status = []
    unrestricted = []
    legal_track = []
    for seed in seeds:
        seed_id = seed["id"]
        mapping = tuple(seed["map"])
        is_legal = physical_legal(bodies, mapping)
        initial_status.append({"seed_id": seed_id, "legal": is_legal})
        u_map, u_score, u_passes = refine(bodies, mapping, model, legal_only=False)
        unrestricted.append(candidate_record(seed_id, "unrestricted", u_map, u_score,
                                             u_passes, physical_legal(bodies, u_map)))
        if is_legal:
            l_map, l_score, l_passes = refine(bodies, mapping, model, legal_only=True)
            legal_track.append(candidate_record(seed_id, "legal_descent", l_map, l_score,
                                                l_passes, True))

    legal_pool = [c for c in unrestricted + legal_track if c["legal"]]
    key = lambda c: (-c["score"], tuple(c["map"]), c["seed_id"], c["channel"])
    best_u = min(unrestricted, key=key) if unrestricted else None
    best_l = min(legal_pool, key=key) if legal_pool else None
    records = sorted(unrestricted + legal_track, key=key)
    # De-duplicate by mode and mapping while preserving the best record.
    dedup = []
    seen = set()
    for record in records:
        tag = (record["channel"], tuple(record["map"]))
        if tag not in seen:
            seen.add(tag)
            dedup.append(record)
        if len(dedup) == TOP_LIMIT:
            break
    return {
        "format": "context-rerank-output-v1",
        "case_id": input_obj.get("case_id"),
        "max_passes_per_seed_channel": MAX_PASSES,
        "max_context": model.max_context,
        "unigram_additive_alpha": ALPHA,
        "seed_initial_legality": initial_status,
        "legal_seed_count": len(legal_track),
        "seed_count": len(seeds),
        "best_unconstrained": best_u,
        "best_legal": best_l,
        "top_candidates": dedup,
        "candidate_limit": TOP_LIMIT,
        "selection_note": "Best observed bounded local-refinement candidates only; no global-optimum or confidence claim.",
    }


def self_test() -> None:
    # Controlled unigram counts establish exact base distribution and sum-to-one.
    model_obj = {"format": "context-rerank-ngram-v1", "alphabet": "ab", "max_context": 5,
                 "counts": [{"tokens": [0], "count": 2}, {"tokens": [1], "count": 1},
                            {"tokens": [0, 0], "count": 1}, {"tokens": [0, 1], "count": 1},
                            {"tokens": [1, 0], "count": 1}]}
    model = WittenBellModel(model_obj)
    assert abs(sum(model.probability((), t) for t in range(2)) - 1.0) < 1e-12
    assert abs(model.probability((), 0) - (2.5 / 4.0)) < 1e-12
    assert abs(sum(model.probability((0,), t) for t in range(2)) - 1.0) < 1e-12
    assert abs(sum(model.probability((1, 0), t) for t in range(2)) - 1.0) < 1e-12
    # Unseen and terminal contexts must back off to a normalized suffix model.
    assert abs(sum(model.probability((1, 1), t) for t in range(2)) - 1.0) < 1e-12
    for gram in model.counts:
        if len(gram) > 1:
            context = gram[:-1]
            assert abs(sum(model.probability(context, t) for t in range(2)) - 1.0) < 1e-12
    # Body resets: concatenation scores differ from separately reset body scores.
    mapping = tuple([0] * N_LABELS)
    separate = map_score([[0], [1]], mapping, model)
    concatenated = map_score([[0, 1]], mapping, model)
    assert separate != concatenated
    # Literal recency controls supplied by parent.
    all_a = tuple([0] * N_LABELS)
    assert physical_legal([[0, 1, 0]], all_a)
    mixed = list(all_a)
    mixed[2] = 1
    assert not physical_legal([[0, 2, 0]], tuple(mixed))
    assert physical_legal([[0], [0]], all_a)
    # Delta score equals full score for arbitrary changed-label windows.
    bodies = [[0, 1, 0, 2, 1], [2, 0]]
    m = list(all_a)
    m[1], m[2] = 1, 1
    m = tuple(m)
    impacted = affected_positions(bodies, 0, model.max_context)
    local_old = changed_window_score(bodies, m, 0, m[0], impacted, model)
    local_new = changed_window_score(bodies, m, 0, 1, impacted, model)
    proposal = list(m)
    proposal[0] = 1
    assert abs((map_score(bodies, m, model) - local_old + local_new)
               - map_score(bodies, tuple(proposal), model)) < 1e-10
    # Tiny brute force checks the one-step result is the exhaustive steepest move.
    seed = tuple([0] * N_LABELS)
    got, got_score, passes = refine([[0, 1]], seed, model, legal_only=False)
    brute = []
    for label in range(N_LABELS):
        for symbol in range(2):
            trial = list(seed)
            trial[label] = symbol
            brute.append((map_score([[0, 1]], tuple(trial), model), tuple(trial)))
    brute_best = max(x[0] for x in brute)
    assert got_score >= brute_best - 1e-12 and passes <= MAX_PASSES


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", help="train-only n-gram JSON or .json.gz")
    parser.add_argument("--input", help="numeric candidate JSON")
    parser.add_argument("--output", help="output JSON path")
    parser.add_argument("--self-test", action="store_true", help="run embedded synthetic/brute controls")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        print("self-test passed")
        return 0
    if not args.model or not args.input or not args.output:
        parser.error("--model, --input, and --output are required unless --self-test is used")
    try:
        result = run(read_json(args.model), read_json(args.input))
        write_json(args.output, result)
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
