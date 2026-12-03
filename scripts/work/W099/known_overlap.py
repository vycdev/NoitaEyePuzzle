"""Exact crib error rates after selecting an already matching overlap."""

import itertools
import json
import time
from collections import Counter, defaultdict
from functools import lru_cache

from model import RESULTS, W012, WINDOWS, Index, pattern, tagged, verse_menu, write_receipt
from audit import direct_types, induced_bijection
from corpus_census import pair_bits
from exact_nulls import rate
from exact_sources import MatchedCounts, build_requests
from exact_tags import describe
from registration import strict_sources
from strict_nulls import is_clean

OVERLAP = slice(6, 28)
WIDTHS = (26, 24)


def shape(values):
    return tuple(sorted(Counter(values).values(), reverse=True))


def labels_in_order(labels):
    ids = {x: i for i, x in enumerate(dict.fromkeys(labels))}
    return tuple(ids[x] for x in labels)


@lru_cache(maxsize=256)
def extensions(shared, target, clean, side):
    """Build only exterior cells, outward from the common overlap edge."""
    overlap = labels_in_order(shared)
    counts = list(Counter(overlap).values())
    extra = WIDTHS[side] - len(overlap)
    seen = set()

    def visit(outside, last, no_double):
        if len(outside) == extra:
            if tuple(sorted(counts, reverse=True)) != target or no_double != clean:
                return
            expanded = outside[::-1] + overlap if side == 0 else overlap + outside
            key = pattern(expanded)
            assert key not in seen
            seen.add(key)
            return
        n = len(counts)
        for label in range(min(n + 1, len(target))):
            proper = no_double and label != last
            if clean and not proper:
                continue
            fresh = label == n
            if fresh:
                counts.append(1)
            else:
                counts[label] += 1
            descending = sorted(counts, reverse=True)
            if all(a <= b for a, b in zip(descending, target)):
                visit((*outside, label), label, proper)
            if fresh:
                counts.pop()
            else:
                counts[label] -= 1

    last = overlap[0] if side == 0 else overlap[-1]
    visit((), last, is_clean(overlap))
    return seen


def brute_extensions(shared, target, clean, side):
    """Enumerate outside assignments in the opposite order and filter after assembly."""
    overlap = labels_in_order(shared)
    classes = len(set(overlap))
    extra = WIDTHS[side] - len(overlap)
    keys = set()
    ceiling = min(classes + extra, len(target))
    for outside in itertools.product(range(ceiling), repeat=extra):
        anonymous = tuple(dict.fromkeys(x for x in outside if x >= classes))
        if anonymous != tuple(range(classes, classes + len(anonymous))):
            continue
        if classes + len(anonymous) != len(target):
            continue
        # Reverse the enumeration for the right side to audit its opposite boundary order.
        full = outside + overlap if side == 0 else overlap + outside[::-1]
        if shape(full) == target and is_clean(full) == clean:
            packed = pair_bits(full)
            assert packed not in keys
            keys.add(packed)
    return keys


def setup(index):
    features = {}
    by_overlap = defaultdict(dict)
    independent = defaultdict(lambda: defaultdict(list))
    for text in index.strings:
        types = tagged(text)
        left, right = tuple(pattern(types[span]) for span in WINDOWS)
        common = pattern(types[OVERLAP])
        assert pattern(left[4:]) == common == pattern(right[:22])
        shapes = tuple((describe(key).shape, is_clean(key)) for key in (left, right))
        conditioned = tuple((*role, common) for role in shapes)
        features[text] = ((left, right), (shapes, conditioned))
        by_overlap[common][left, right] = index.joint[left, right]

        alternate = direct_types(text)
        honest = tuple(pair_bits(alternate[span]) for span in WINDOWS)
        independent[pair_bits(alternate[OVERLAP])][honest].append(text)
    return features, by_overlap, independent


def synthetic_null(truth, common, fitted_keys, properties, same_overlap):
    applicable = tuple(extensions(common, *role, side) for side, role in enumerate(properties))
    assert all(key in pool for key, pool in zip(fitted_keys, applicable))
    result = Counter({
        "denominator": len(applicable[0]) * len(applicable[1]),
        "nonempty": 0, "singleton": 0, "source_truth": 0,
        "nonempty_without_truth": 0, "singleton_without_truth": 0,
    })
    for (left, right), hits in same_overlap.items():
        if left in applicable[0] and right in applicable[1]:
            held_out = len(hits) - (truth in hits)
            result["nonempty"] += 1
            result["singleton"] += len(hits) == 1
            result["source_truth"] += truth in hits
            result["nonempty_without_truth"] += held_out > 0
            result["singleton_without_truth"] += held_out == 1
    assert result["source_truth"] == 1 and result["nonempty"] <= result["denominator"]
    return result, applicable


def audit_extensions(truth, common, properties, outcomes, applicable, independent):
    alternate = tuple(brute_extensions(common, *role, side)
                      for side, role in enumerate(properties))
    assert all(set(map(pair_bits, a)) == b for a, b in zip(applicable, alternate))
    reply = Counter()
    for (left, right), texts in independent[pair_bits(common)].items():
        if left in alternate[0] and right in alternate[1]:
            reply["nonempty"] += 1
            reply["singleton"] += len(texts) == 1
            reply["source_truth"] += truth in texts
            reply["singleton_without_truth"] += len(texts) - (truth in texts) == 1
            reply["nonempty_without_truth"] += len(texts) - (truth in texts) > 0
            for candidate in texts:
                visible = tuple(direct_types(candidate)[span] for span in WINDOWS)
                assert pair_bits(visible[0]) == left and pair_bits(visible[1]) == right
                assert induced_bijection(visible[0][4:], visible[1][:22]) is not None
                assert tuple((shape(w), is_clean(w)) for w in visible) == properties
    assert all(reply[name] == value for name, value in outcomes.items() if name != "denominator")


def audit_sources(request, placements, features, independent, outcome):
    pools = [
        [p for p in placements if p.text != request.withheld
         and features[p.text][1][1][side] == spec]
        for side, spec in enumerate((request.left, request.right))
    ]
    common = request.left[-1]
    values = independent[pair_bits(common)]
    left = {p.text: pair_bits(direct_types(p.text)[WINDOWS[0]]) for p in pools[0]}
    right = {p.text: pair_bits(direct_types(p.text)[WINDOWS[1]]) for p in pools[1]}
    tally = Counter()
    for a in pools[0]:
        for b in pools[1]:
            if a.text == b.text:
                tally["excluded_same_source"] += 1
            elif a.overlaps(b):
                tally["excluded_physical_overlap"] += 1
            else:
                tally["denominator"] += 1
                answer = values.get((left[a.text], right[b.text]), ())
                tally["nonempty"] += bool(answer)
                tally["singleton"] += len(answer) == 1
    assert all(tally[key] == count for key, count in outcome.items())
    return len(pools[0]) * len(pools[1])


def cohort_counts(rows):
    outcomes = defaultdict(dict)
    for arm, metrics in (
        ("exterior_shuffles", ("singleton", "nonempty", "source_truth", "singleton_without_truth")),
        ("different_passages", ("singleton", "nonempty")),
    ):
        for name in metrics:
            outcomes[arm][name] = rate([row[arm] for row in rows], name)
    return {
        "n": len(rows),
        "overlap_alone_singletons": sum(row["overlap_distinct_strings"] == 1 for row in rows),
        "exterior_only_one_pair": sum(row["exterior_shuffles"]["denominator"] == 1 for row in rows),
        **outcomes,
    }


def edition(language, original, inputs):
    placements, _ = verse_menu(language, W012.CORPORA[language], inputs)
    index = Index(placements)
    assert len(placements) == original["verse_placements"]
    assert len(index.strings) == original["candidate_strings"]
    later = [p for p in placements if p.rune >= 26 and p.word == 0]
    strict = strict_sources(later)
    assert len(strict) == (155 if language == "EN" else 31)
    cohorts = {
        "primary": [(case["source"]["text"], case["source"]["line"]) for case in original["cases"]],
        "strict": [(row.text, row.line) for row in strict],
    }
    features, by_overlap, alternative = setup(index)
    truths = tuple(dict.fromkeys(text for rows in cohorts.values() for text, _ in rows))
    requests = build_requests(truths, features)[1::2]
    matched = MatchedCounts(placements, index, features, requests)
    by_truth = {r.withheld: r for r in requests}
    audited = Counter()
    cache = {}
    detail = {}
    for cohort, rows in cohorts.items():
        details = []
        for i, (truth, line) in enumerate(rows):
            keys, modalities = features[truth]
            conditions = modalities[1]
            properties = modalities[0]
            common = conditions[0][-1]
            request = by_truth[truth]
            if truth not in cache:
                matched_attempt = matched.count(request)
                ext, pools = synthetic_null(truth, common, keys, properties, by_overlap[common])
                cache[truth] = (ext, pools, matched_attempt)
            ext, pools, matched_attempt = cache[truth]
            audited_case = i in (0, len(rows) // 2, len(rows) - 1)
            if audited_case:
                audit_extensions(truth, common, properties, ext, pools, alternative)
                audited["role_extension_sets"] += 2
                audited["physical_pairs"] += audit_sources(
                    request, placements, features, alternative, matched_attempt,
                )
            details.append({
                "truth": truth, "line": line, "local_extension_counts": list(map(len, pools)),
                "overlap_distinct_strings": sum(map(len, by_overlap[common].values())),
                "exterior_shuffles": ext, "different_passages": matched_attempt,
                "independently_replayed": audited_case,
            })
        detail[cohort] = details
    extensions.cache_clear()
    return {"summary": {name: cohort_counts(rows) for name, rows in detail.items()},
            "independent_checks": audited, "cases": detail}


def main():
    utc = W012.utc()
    start = time.perf_counter()
    original = json.loads((RESULTS / "primary.json").read_text(encoding="utf-8"))
    inputs = {}
    editions = {language: edition(language, report, inputs)
                for language, report in original["editions"].items()}
    assert inputs == original["inputs"]
    write_receipt("known_overlap.json", {
        "start": utc, "finish": W012.utc(), "seconds": time.perf_counter() - start,
        "inputs": inputs, "editions": editions,
    })
    for language, data in editions.items():
        print(language, data["summary"], flush=True)


if __name__ == "__main__":
    main()
