"""Evaluate the frozen independent-tag and unrelated-source null menus exactly."""

import json
import time
from fractions import Fraction

from model import RESULTS, W012, Index, pattern, verse_menu, write_receipt
from exact_tags import describe, tag_null, validate_tiny
from exact_sources import (
    MatchedCounts, audit_finite_matched, audit_matched, build_requests, describe_sources,
)

TYPES = ("iid_tags", "shape_matched_iid_tags", "richness_matched_sources", "shape_matched_sources")
AUDIT_SEEDS = {"EN": 992201, "FI": 992202}


def rate(rows, metric):
    observed = [Fraction(row[metric], row["denominator"]) for row in rows if row["denominator"]]
    return {
        "observed": len(observed),
        "mean": float(sum(observed) / len(observed)) if observed else None,
        "minimum": float(min(observed)) if observed else None,
        "maximum": float(max(observed)) if observed else None,
        "mean_exceeds_two_of_24": 12 * sum(observed) > len(observed) if observed else None,
    }


def edition(language, original, inputs):
    placements, _ = verse_menu(language, W012.CORPORA[language], inputs)
    index = Index(placements)
    assert len(placements) == original["verse_placements"]
    assert len(index.strings) == original["candidate_strings"]
    descriptions = tuple({key: describe(key) for key in side} for side in index.by_side)
    features = describe_sources(index, descriptions)
    truths = [case["source"]["text"] for case in original["cases"]]
    requests = build_requests(truths, features)
    matched = MatchedCounts(placements, index, features, requests)
    audits = audit_matched(placements, index, features, requests, AUDIT_SEEDS[language])
    results = []
    checked_tag_weights = 0
    for i, case in enumerate(original["cases"]):
        truth = truths[i]
        keys = tuple(pattern(window) for window in case["arms"]["copy"]["glyphs"])
        assert keys == features[truth][0]
        tags, checked = tag_null(truth, index, keys, descriptions)
        checked_tag_weights += checked
        unrelated = tuple(matched.count(request) for request in requests[2 * i:2 * i + 2])
        assert unrelated[0]["denominator"] > 0
        results.append({
            "case": case["case"],
            "source": case["source"],
            "plant_shapes": [table[key].shape for table, key in zip(descriptions, keys)],
            "counts": dict(zip(TYPES, (*tags, *unrelated))),
        })
    stats = {
        arm: {metric: rate([row["counts"][arm] for row in results], metric)
              for metric in ("nonempty", "singleton")}
        for arm in TYPES
    }
    return {
        "audited_tag_weight_queries": checked_tag_weights,
        "direct_placement_pair_checks": audits,
        "audit_seed": AUDIT_SEEDS[language],
        "summary": stats,
        "cases": results,
    }


def main():
    utc = W012.utc()
    start = time.perf_counter()
    original = json.loads((RESULTS / "primary.json").read_text(encoding="utf-8"))
    inputs = {}
    tiny_tags = validate_tiny()
    tiny_sources = audit_finite_matched()
    editions = {language: edition(language, case, inputs)
                for language, case in original["editions"].items()}
    assert inputs == original["inputs"]
    receipt = {"start": utc, "finish": W012.utc(), "seconds": time.perf_counter() - start,
               "inputs": inputs, "tiny_tags": tiny_tags, "tiny_sources": tiny_sources,
               "editions": editions}
    write_receipt("exact_nulls.json", receipt)
    for language, data in editions.items():
        print(language, {key: value["singleton"] for key, value in data["summary"].items()}, flush=True)


if __name__ == "__main__":
    main()
