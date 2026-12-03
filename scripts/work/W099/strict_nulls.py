"""Exactly match multiplicity and no-double controls on the strict cohort."""

import itertools
import time
from collections import Counter, defaultdict
from functools import lru_cache

from model import W012, WINDOWS, Index, fingerprints, pattern, tagged, verse_menu, write_receipt
from audit import direct_types
from corpus_census import pair_bits
from exact_nulls import rate
from exact_sources import MatchedCounts, audit_matched, build_requests
from exact_tags import describe, direct_weight, weight
from neighbors import independent_weight
from registration import strict_sources

AUDIT_SEEDS = {"EN": 995501, "FI": 995502}


@lru_cache(maxsize=None)
def local_shapes(count, edges):
    shapes = Counter()
    for tags in itertools.product(range(3), repeat=count):
        if all(tags[i] != tags[i + 1] for i in edges):
            shapes[tuple(sorted(Counter(tags).values(), reverse=True))] += 1
    return shapes


def proper_shape_weight(source, shape):
    sites = defaultdict(list)
    for i, letter in enumerate(source):
        sites[letter].append(i)
    excess = len(source) - len(shape)
    if any(len(occurrences) > 3 + excess for occurrences in sites.values()):
        return 0
    full = Counter(shape)
    states = Counter({(): 1})
    for occurrences in sites.values():
        edges = tuple(i for i, (a, b) in enumerate(zip(occurrences, occurrences[1:])) if b == a + 1)
        next_states = Counter()
        for part, weight in local_shapes(len(occurrences), edges).items():
            if Counter(part) - full:
                continue
            for prior, count in states.items():
                merged = tuple(sorted(prior + part, reverse=True))
                if not Counter(merged) - full:
                    next_states[merged] += count * weight
        states = next_states
    return states[shape]


def shapes_at_dose(width, excess):
    if excess == 0:
        return ((1,) * width,)
    if excess == 1:
        return ((2,) + (1,) * (width - 2),)
    assert excess == 2
    return ((3,) + (1,) * (width - 3), (2, 2) + (1,) * (width - 4))


def is_clean(key):
    return all(a != b for a, b in zip(key, key[1:]))


def test_tiny():
    cases = 0
    for width in range(1, 7):
        for tail in itertools.product("AB", repeat=width - 1):
            text = "A" + "".join(tail)
            histogram = Counter()
            for tags in itertools.product(range(3), repeat=width):
                types = tuple(zip(text, tags))
                if is_clean(types):
                    histogram[describe(pattern(types)).shape] += 1
            for excess in range(min(2, width - 1) + 1):
                possible = [s for s in shapes_at_dose(width, excess) if sum(s) == width]
                computed = [proper_shape_weight(text, shape) for shape in possible]
                assert computed == [histogram[shape] for shape in possible]
                assert sum(computed) == independent_weight(text, excess)
                cases += len(possible)
    return cases


def descriptions_by_condition(index):
    output = defaultdict(dict), defaultdict(dict)
    for side, groups in enumerate(index.by_side):
        for key in groups:
            p = describe(key)
            output[side][p.shape, is_clean(key)][key] = p
    return output


def condition_features(index):
    features = {}
    for text in index.strings:
        keys = fingerprints(tagged(text))
        clean = tuple(is_clean(key) for key in keys)
        shapes = tuple(describe(key).shape for key in keys)
        features[text] = keys, (
            tuple((len(shape), quality) for shape, quality in zip(shapes, clean)),
            tuple(zip(shapes, clean)),
        )
    return features


def side_weights(text, keys, descriptions):
    totals = []
    weights = []
    for span, target, grouped in zip(WINDOWS, keys, descriptions):
        segment = text[span]
        base = Counter(segment)
        shape = describe(target).shape
        excess = len(segment) - len(shape)
        histogram = {candidate: proper_shape_weight(segment, candidate)
                     for candidate in shapes_at_dose(len(segment), excess)}
        assert sum(histogram.values()) == independent_weight(segment, excess)
        denominator = histogram[shape]
        assert denominator > 0
        numerators = {}
        for key, partition in grouped[shape, True].items():
            numerator = weight(segment, base, partition)
            if numerator:
                assert numerator == direct_weight(segment, key)
                numerators[key] = numerator
        assert target in numerators and sum(numerators.values()) <= denominator
        weights.append(numerators)
        totals.append(denominator)
    return weights, totals[0] * totals[1]


def joint_tag_weights(assignments, full, local):
    (left, right), denominator = assignments
    outcomes = [
        {"denominator": denominator, "nonempty": 0, "singleton": 0}
        for _ in range(2)
    ]
    for a, aw in left.items():
        for b, bw in right.items():
            freq = aw * bw
            for counts, index in zip(outcomes, (local, full)):
                bucket = index.joint.get((a, b), ())
                counts["nonempty"] += bool(bucket) * freq
                counts["singleton"] += (len(bucket) == 1) * freq
    assert all(0 < c["nonempty"] <= denominator for c in outcomes)
    return outcomes


def init_edition(language, inputs):
    placements, _ = verse_menu(language, W012.CORPORA[language], inputs)
    later = [row for row in placements if row.word == 0 and row.rune >= 26]
    return placements, len(later), strict_sources(later)


def edition(language, placements, original_count, strict, local, full, alt_keys, descriptions, features):
    texts = list(dict.fromkeys(source.text for source in strict))
    requests = build_requests(texts, features)
    by_text = {text: requests[2 * idx + 1] for idx, text in enumerate(texts)}
    same = MatchedCounts(placements, local, features, requests)
    pooled = MatchedCounts(placements, full, features, requests)
    physical_audits = build_requests([row.text for row in strict[:6]], features)
    check = audit_matched(placements, full, features, physical_audits, AUDIT_SEEDS[language])
    cache = {}
    for text in texts:
        keys = features[text][0]
        m = tuple(pair_bits(direct_types(text)[span]) for span in WINDOWS)
        assert alt_keys[m] == len(full.joint[keys])
        assignments = side_weights(text, keys, descriptions)
        tag_only = joint_tag_weights(assignments, full, local)
        source_only = [obj.count(by_text[text]) for obj in (same, pooled)]
        assert source_only[0]["denominator"] == source_only[1]["denominator"]
        local_candidates = local.joint[keys]
        pooled_candidates = full.joint[keys]
        assert text in local_candidates and text in pooled_candidates
        cache[text] = {
            "same_edition": {"candidates": len(local_candidates),
                             "independent_tags": tag_only[0], "other_sources": source_only[0]},
            "both_editions": {"candidates": len(pooled_candidates),
                              "independent_tags": tag_only[1], "other_sources": source_only[1]},
            "foreign_examples": sorted(set(pooled_candidates) - set(local_candidates))[:3],
        }

    details = [
        {"line": row.line, "rune": row.rune, "text": row.text, **cache[row.text]} for row in strict
    ]
    summary = {}
    for menu in ("same_edition", "both_editions"):
        singletons = sum(case[menu]["candidates"] == 1 for case in details)
        tested = [case[menu] for case in details]
        controls = {arm: {kind: rate([case[arm] for case in tested], kind)
                          for kind in ("singleton", "nonempty")}
                    for arm in ("independent_tags", "other_sources")}
        supported = [result["singleton"]["observed"] for result in controls.values()]
        summary[menu] = {
            "correct_singletons": singletons, "controls": controls,
            "fully_supported": all(n == len(strict) for n in supported),
            "qualifies_on_supported_controls": 2 * singletons >= len(strict) and all(
                result["singleton"]["mean_exceeds_two_of_24"] is False
                for result in controls.values()
            ),
        }
    return {
        "strict_placements": len(strict), "strict_distinct": len(texts),
        "all_later_placements": original_count, "source_audit_seed": AUDIT_SEEDS[language],
        "source_audits": check, "summary": summary, "cases": details,
    }


def main():
    utc = W012.utc()
    start = time.perf_counter()
    inputs = {}
    tiny = test_tiny()
    corpora = {language: init_edition(language, inputs) for language in ("EN", "FI")}
    full = Index(corpora["EN"][0] + corpora["FI"][0])
    alt_keys = Counter(tuple(pair_bits(direct_types(text)[span]) for span in WINDOWS)
                       for text in full.strings)
    desc = descriptions_by_condition(full)
    features = condition_features(full)
    editions = {}
    for language, (placements, original_count, strict) in corpora.items():
        local = Index(placements)
        assert len(strict) == (155 if language == "EN" else 31)
        editions[language] = edition(
            language, placements, original_count, strict, local, full, alt_keys, desc, features,
        )
    write_receipt("strict_nulls.json", {
        "start": utc, "finish": W012.utc(), "seconds": time.perf_counter() - start,
        "inputs": inputs, "tiny_checks": tiny, "pooled_candidate_strings": len(full.strings),
        "editions": editions,
    })
    for language, data in editions.items():
        print(language, data["summary"], flush=True)


if __name__ == "__main__":
    main()
