#!/usr/bin/env python3
"""Bounded cipher-map refinement with consecutive-ABA recency components.

Consumes the same numeric-only input and train-only n-gram model as
context_rerank_v1.py. It has no source-text, target-map, or truth-scoring input.
"""
from __future__ import annotations

import argparse
import itertools
import json
import sys
from pathlib import Path
from typing import Any, Iterable

import context_rerank_v1 as base

MAX_PASSES = base.MAX_PASSES
TOP_LIMIT = base.TOP_LIMIT


def recency_components(bodies: list[list[int]]) -> list[tuple[int, ...]]:
    """Return non-singleton label classes forced equal by adjacent A,B,A."""
    parent = list(range(base.N_LABELS))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[max(ra, rb)] = min(ra, rb)

    for body in bodies:
        for i in range(len(body) - 2):
            a, middle, end = body[i : i + 3]
            if a == end and a != middle:
                union(a, middle)

    groups: dict[int, list[int]] = {}
    for label in range(base.N_LABELS):
        groups.setdefault(find(label), []).append(label)
    return sorted(tuple(group) for group in groups.values() if len(group) > 1)


def affected_component_positions(
    bodies: list[list[int]], component: tuple[int, ...], max_context: int,
) -> list[list[int]]:
    members = set(component)
    per_body: list[list[int]] = []
    for body in bodies:
        affected: set[int] = set()
        for i, label in enumerate(body):
            if label in members:
                affected.update(range(i, min(len(body), i + max_context + 1)))
        per_body.append(sorted(affected))
    return per_body


def changed_window_score_component(
    bodies: list[list[int]], mapping: tuple[int, ...], component: tuple[int, ...],
    replacement: int, impacted: list[list[int]], model: base.WittenBellModel,
) -> float:
    members = set(component)
    score = 0.0
    for labels, positions in zip(bodies, impacted):
        for i in positions:
            start = max(0, i - model.max_context)
            window = labels[start : i + 1]
            decoded = tuple(replacement if label in members else mapping[label] for label in window)
            score += model.log_probability(decoded[:-1], decoded[-1])
    return score


def current_window_score(
    bodies: list[list[int]], mapping: tuple[int, ...], impacted: list[list[int]],
    model: base.WittenBellModel,
) -> float:
    score = 0.0
    for labels, positions in zip(bodies, impacted):
        for i in positions:
            start = max(0, i - model.max_context)
            decoded = tuple(mapping[label] for label in labels[start : i + 1])
            score += model.log_probability(decoded[:-1], decoded[-1])
    return score


def _move_groups(
    components: list[tuple[int, ...]], *, include_single_labels: bool,
) -> list[tuple[int, ...]]:
    groups = list(components)
    if include_single_labels:
        groups.extend((label,) for label in range(base.N_LABELS))
    return sorted(set(groups))


def refine(
    bodies: list[list[int]], seed_map: tuple[int, ...], model: base.WittenBellModel,
    components: list[tuple[int, ...]], *, legal_only: bool, include_single_labels: bool,
) -> tuple[tuple[int, ...], float, int]:
    """Steepest bounded refinement over atomic groups, using exact local deltas."""
    groups = _move_groups(components, include_single_labels=include_single_labels)
    current = seed_map
    current_score = base.map_score(bodies, current, model)
    passes = 0
    for _ in range(MAX_PASSES):
        best_map, best_score = current, current_score
        for group in groups:
            impacted = affected_component_positions(bodies, group, model.max_context)
            old_local = current_window_score(bodies, current, impacted, model)
            for replacement in range(model.vocab):
                if all(current[label] == replacement for label in group):
                    continue
                proposal = list(current)
                for label in group:
                    proposal[label] = replacement
                proposal_tuple = tuple(proposal)
                if legal_only and not base.physical_legal(bodies, proposal_tuple):
                    continue
                new_local = changed_window_score_component(
                    bodies, current, group, replacement, impacted, model,
                )
                proposal_score = current_score - old_local + new_local
                if proposal_score > best_score or (
                    proposal_score == best_score and proposal_tuple < best_map
                ):
                    best_map, best_score = proposal_tuple, proposal_score
        if best_map == current:
            break
        current, current_score = best_map, best_score
        passes += 1
    return current, base.map_score(bodies, current, model), passes


def _candidate(seed_id: str, channel: str, track: str, mapping: tuple[int, ...],
               score: float, passes: int, legal: bool) -> dict[str, Any]:
    return {"seed_id": seed_id, "channel": channel, "track": track,
            "map": list(mapping), "score": score, "legal": legal, "passes": passes}


def run(model_obj: dict[str, Any], input_obj: dict[str, Any]) -> dict[str, Any]:
    model = base.WittenBellModel(model_obj)
    bodies, seeds = base.validate_input(input_obj, model)
    components = recency_components(bodies)
    channels = {
        "component_only": False,
        "single_plus_component": True,
    }
    initial_status: list[dict[str, Any]] = []
    records: list[dict[str, Any]] = []
    legal_seed_count = 0
    for seed in seeds:
        seed_id = seed["id"]
        mapping = tuple(seed["map"])
        is_legal = base.physical_legal(bodies, mapping)
        initial_status.append({"seed_id": seed_id, "legal": is_legal})
        for channel, include_single_labels in channels.items():
            u_map, u_score, u_passes = refine(
                bodies, mapping, model, components, legal_only=False,
                include_single_labels=include_single_labels,
            )
            records.append(_candidate(
                seed_id, channel, "unrestricted", u_map, u_score, u_passes,
                base.physical_legal(bodies, u_map),
            ))
            if is_legal:
                legal_seed_count += 1
                l_map, l_score, l_passes = refine(
                    bodies, mapping, model, components, legal_only=True,
                    include_single_labels=include_single_labels,
                )
                records.append(_candidate(seed_id, channel, "legal_seed_only", l_map,
                                          l_score, l_passes, True))

    key = lambda c: (-c["score"], tuple(c["map"]), c["seed_id"], c["channel"], c["track"])
    unrestricted = [r for r in records if r["track"] == "unrestricted"]
    legal = [r for r in records if r["legal"]]
    ordered = sorted(records, key=key)
    dedup: list[dict[str, Any]] = []
    seen: set[tuple[str, str, tuple[int, ...]]] = set()
    for record in ordered:
        tag = (record["channel"], record["track"], tuple(record["map"]))
        if tag not in seen:
            seen.add(tag)
            dedup.append(record)
        if len(dedup) == TOP_LIMIT:
            break
    return {
        "format": "context-component-rerank-output-v1",
        "case_id": input_obj.get("case_id"),
        "max_passes_per_seed_channel": MAX_PASSES,
        "max_context": model.max_context,
        "unigram_additive_alpha": base.ALPHA,
        "component_rule": "Union labels only for consecutive A,B,A windows; longer gaps add no equality.",
        "recency_components": [list(group) for group in components],
        "seed_initial_legality": initial_status,
        "legal_seed_count": sum(row["legal"] for row in initial_status),
        "seed_count": len(seeds),
        "legal_seed_channel_runs": legal_seed_count,
        "best_unconstrained": min(unrestricted, key=key) if unrestricted else None,
        "best_legal": min(legal, key=key) if legal else None,
        "top_candidates": dedup,
        "candidate_limit": TOP_LIMIT,
        "method_scope": "Bounded local-neighborhood candidates; no global-optimum, natural-text recovery, or family-exclusion claim.",
    }


def _small_model() -> dict[str, Any]:
    return {
        "format": "context-rerank-ngram-v1", "alphabet": "abc", "max_context": 5,
        "counts": [
            {"tokens": [0], "count": 4}, {"tokens": [1], "count": 3},
            {"tokens": [2], "count": 2}, {"tokens": [0, 0], "count": 2},
            {"tokens": [0, 1], "count": 1}, {"tokens": [1, 2], "count": 2},
            {"tokens": [2, 0], "count": 1}, {"tokens": [0, 1, 2], "count": 1},
        ],
    }


def _small_map(values: tuple[int, ...]) -> tuple[int, ...]:
    return tuple(values) + tuple([0] * (base.N_LABELS - len(values)))


def _all_words(alphabet_size: int, max_length: int) -> Iterable[tuple[int, ...]]:
    for length in range(max_length + 1):
        yield from itertools.product(range(alphabet_size), repeat=length)


def self_test() -> None:
    # Exhaustive necessity control: every legal map on 3 labels satisfies every
    # consecutive ABA equality, for every word of length at most 5.
    maps = list(itertools.product(range(3), repeat=3))
    words = list(_all_words(3, 5))
    for word in words:
        for values in maps:
            mapping = _small_map(values)
            if base.physical_legal([list(word)], mapping):
                for i in range(len(word) - 2):
                    a, middle, end = word[i : i + 3]
                    if a == end and a != middle:
                        assert values[a] == values[middle]
    # A longer gap does not force the endpoints equal: the middle label can
    # already share the plaintext of the first endpoint.
    gap = [0, 1, 2, 0]
    gap_map = _small_map((0, 0, 1))
    assert base.physical_legal([gap], gap_map)
    assert gap_map[0] != gap_map[2]

    # Simultaneous component delta equals a full score recomputation for all
    # generated words/maps below and every replacement symbol.
    model = base.WittenBellModel(_small_model())
    checks = 0
    for word in _all_words(3, 4):
        bodies = [list(word)]
        for values in maps:
            mapping = _small_map(values)
            groups = recency_components(bodies)
            for group in groups:
                impacted = affected_component_positions(bodies, group, model.max_context)
                old_local = current_window_score(bodies, mapping, impacted, model)
                for replacement in range(model.vocab):
                    proposal = list(mapping)
                    for label in group:
                        proposal[label] = replacement
                    new_local = changed_window_score_component(
                        bodies, mapping, group, replacement, impacted, model,
                    )
                    delta = base.map_score(bodies, mapping, model) - old_local + new_local
                    full = base.map_score(bodies, tuple(proposal), model)
                    assert abs(delta - full) < 1e-10
                    checks += 1
    assert checks > 0

    # Tiny fixed toy objective: at x=y=0 each one-label move scores -1,
    # while the atomic two-label component move to x=y=1 scores +1.
    def toy_score(x: int, y: int) -> int:
        return 3 * x * y - x - y
    assert toy_score(0, 0) == 0
    assert toy_score(1, 0) < toy_score(0, 0)
    assert toy_score(0, 1) < toy_score(0, 0)
    assert toy_score(1, 1) > toy_score(0, 0)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", help="train-only n-gram JSON or .json.gz")
    parser.add_argument("--input", help="numeric candidate JSON")
    parser.add_argument("--output", help="output JSON path")
    parser.add_argument("--self-test", action="store_true", help="run embedded generated controls")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        print("self-test passed")
        return 0
    if not args.model or not args.input or not args.output:
        parser.error("--model, --input, and --output are required unless --self-test is used")
    try:
        result = run(base.read_json(args.model), base.read_json(args.input))
        base.write_json(args.output, result)
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
