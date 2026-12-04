"""Exhaust anchored different-source alternatives across every legal 40-letter start."""

import argparse
import hashlib
import random
import time
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from itertools import product

from model248 import (
    FLANK, LEFT, RIGHT, W012, Carriers, Index, bind_replay, corpus, direct_types,
    encode_copies, equal_pairs, induced_bijection, inventory, load, observe,
    overlaps, write,
)

CORE = slice(6, 28)


def audit_overlap_count(first, second):
    """Count disjoint physical occurrences by rune interval subtraction."""
    starts = defaultdict(list)
    for row in second:
        starts[row.rune].append(row.offset)
    starts = {rune: sorted(offsets) for rune, offsets in starts.items()}
    conflicting = 0
    for row in first:
        candidates = starts.get(row.rune, ())
        conflicting += bisect_left(candidates, row.offset + 40) - bisect_right(candidates, row.offset - 40)
    expected = len(first) * len(second) - conflicting
    actual = 0
    example = None
    for a, b in product(first, second):
        if not overlaps(a, b):
            actual += 1
            if example is None:
                example = a, b
    assert actual == expected
    return actual, example


def counts_by_place(index, text):
    spots = index.occurrences[text]
    later = [row for row in spots if row.rune >= 26]
    return {"all": len(spots), "later": len(later), "later_first_word": sum(row.word == 0 for row in later)}


def prove_pair(plain, host_group, observed, spans, slots):
    encoded = tuple(bind_replay(text, host, cells, span, slots)
                    for text, host, cells, span in zip(plain, host_group, observed, spans))
    assert all(encoded)
    return encoded


def free_third(truth, a, b, by_flank, index, hosts, observed, slots, checks):
    examples = []
    counts = Counter()
    for donor in sorted(by_flank):
        if donor in (a, b) or donor[:32] == truth[:32]:
            continue
        sides = index.occurrences[a], index.occurrences[b], index.occurrences[donor]
        triples = [(x, y, z) for x, y, z in product(*sides)
                   if not overlaps(x, y) and not overlaps(x, z) and not overlaps(y, z)]
        by_donor = sum(
            audit_overlap_count(tuple(x for x in sides[0] if not overlaps(x, z)),
                                tuple(y for y in sides[1] if not overlaps(y, z)))[0]
            for z in sides[2]
        )
        assert len(triples) == by_donor
        checks["free_third_physical_triples"] += len(sides[0]) * len(sides[1]) * len(sides[2])
        if not triples:
            continue
        texts = (a, b, donor)
        replay = prove_pair(texts, hosts.assign(texts), observed, (LEFT, RIGHT, FLANK), slots)
        different = all(donor[12:30] != source[12:30] for source in (a, b))
        counts["normalized_triples"] += 1
        counts["physical_triples"] += len(triples)
        counts["normalized_literal_different"] += different
        counts["physical_literal_different"] += len(triples) * different
        examples.append({"truth": truth, "alternative_locations": [p.__dict__ for p in triples[0]],
                         "cipher_replays": replay})
    return counts, examples


def run(language, uncoupled=False):
    begin, clock = W012.utc(), time.perf_counter()
    inputs = {}
    short, long, alphabet = corpus(language, inputs)
    old = load(f"results/work/W248/screen_{language}.json", inputs)
    assert old["inputs"][W012.CORPORA[language]] == inputs[W012.CORPORA[language]]
    hosts = Carriers([row for row in short if row.rune <= 25])
    index = Index(long, hosts)
    # Each legal text has five carriers with disjoint endpoints. A fixed
    # pair of other hosts cannot exclude that entire matching.
    assert hosts.counts["full_pool_audits"] == 0
    assert len(index.legal) == hosts.counts["universal_five_host_sets"]
    stable = {text: direct_types(text) for text in index.legal}
    spans = LEFT, RIGHT, FLANK
    packed = tuple(defaultdict(set) for _ in spans)
    for text, stream in stable.items():
        for span, mapping in zip(spans, packed):
            mapping[equal_pairs(stream[span])].add(text)
    rng = random.Random({"EN": 248005, "FI": 248105}[language])
    slots = inventory(alphabet)
    total = {arm: Counter(truths=0, supported_truths=0, aliases=0, repeat_retained=0, flank_retained=0)
             for arm in ("all", "later", "later_first_word")}
    checks = Counter()
    digest = hashlib.sha256()
    examples = []
    free_examples = []
    free_counts = Counter()
    audit_right = set()
    for truth, tagged_types in stable.items():
        readings = tuple(tagged_types[span] for span in spans)
        by_left, by_right, by_flank = tuple(
            mapping[equal_pairs(obs)] for mapping, obs in zip(packed, readings)
        )
        expected = index.views(readings)
        assert expected == (by_left, by_right, by_flank)
        placements = counts_by_place(index, truth)
        for arm, n in placements.items():
            total[arm]["truths"] += bool(n)
            total[arm]["truth_placements"] += n
        left = sorted(source for source in by_left if source[:32] != truth[:32])
        if not left:
            continue
        right = sorted(source for source in by_right if source[:32] != truth[:32])
        for a in left:
            assert induced_bijection(stable[a][LEFT], readings[0]) is not None
            checks["left_binding"] += 1
        right_pattern = equal_pairs(readings[1])
        if right_pattern not in audit_right:
            for b in by_right:
                assert induced_bijection(stable[b][RIGHT], readings[1]) is not None
                checks["right_binding"] += 1
            audit_right.add(right_pattern)

        possible = survived = older_count = remained_count = 0
        actual = None
        for a, b in product(left, right):
            if a[CORE] == b[CORE]:
                checks["excluded_equal_core"] += 1
                continue
            physical_count, pair = audit_overlap_count(index.occurrences[a], index.occurrences[b])
            checks["direct_physical_pairs"] += len(index.occurrences[a]) * len(index.occurrences[b])
            if not physical_count:
                checks["excluded_overlap"] += 1
                continue
            assert hosts.assign((a, b, b)) is not None
            possible += 1
            older_count += physical_count
            if actual is None:
                actual = encode_copies((truth,) * 3, hosts.assign((truth,) * 3), alphabet, rng)
            base = observe(actual[0]["body_glyphs"], LEFT), observe(actual[1]["body_glyphs"], RIGHT)
            repeat = observe(actual[2]["body_glyphs"], RIGHT)
            assert induced_bijection(stable[b][RIGHT], repeat) is not None
            if possible == 1:
                prove_pair((a, b, b), hosts.assign((a, b, b)), (*base, repeat),
                           (LEFT, RIGHT, RIGHT), slots)
                checks["repeat_witnesses"] += 1
            flank = observe(actual[2]["body_glyphs"], FLANK)
            if uncoupled:
                counters, certificates = free_third(
                    truth, a, b, by_flank, index, hosts, (*base, flank), slots, checks,
                )
                free_counts["base_pairs"] += 1
                free_counts["base_pairs_with_any_free_third"] += bool(certificates)
                free_counts.update(counters)
                free_examples.extend(certificates)
            take = []
            for source in (a, b):
                direct = induced_bijection(stable[source][FLANK], flank) is not None
                assert direct == (source in by_flank)
                checks["third_binding"] += 1
                if direct:
                    take.append(source)
            if not take:
                continue
            survived += 1
            remained_count += physical_count
            for source in take:
                packet = prove_pair((a, b, source), hosts.assign((a, b, source)),
                                    (*base, flank), (LEFT, RIGHT, FLANK), slots)
                digest.update(("\t".join((truth, a, b, source)) + "\n").encode())
                checks["flank_witnesses"] += 1
                if len(examples) < 8:
                    examples.append({"truth": index.occurrences[truth][0].__dict__,
                                     "ordered_alternative_locations": [p.__dict__ for p in pair],
                                     "actual_bodies": actual, "third_alias": source,
                                     "alternative_bodies": packet})
        for arm, n in placements.items():
            if not n:
                continue
            selected = total[arm]
            selected["supported_truths"] += bool(possible)
            selected["truths_with_flank_survivor"] += bool(survived)
            selected["supported_truth_placements"] += n * bool(possible)
            selected["aliases"] += possible
            selected["physical_alias_pairs"] += n * older_count
            selected["repeat_retained"] += possible
            selected["flank_retained"] += survived
            selected["physical_flank_retained"] += n * remained_count
    report = {
        "language": language, "inputs": inputs, "start": begin, "finish": W012.utc(),
        "seconds": time.perf_counter() - clock, "counts": total, "audit_counts": checks,
        "distinct_witness_digest": digest.hexdigest(), "examples": examples,
        "reaches_75pct_on_eight_aliases": {
            arm: values["aliases"] >= 8 and 4 * values["flank_retained"] <= values["aliases"]
            for arm, values in total.items()
        },
    }
    if uncoupled:
        prior = load(f"results/work/W248/different_{language}.json", inputs)
        for field in ("counts", "distinct_witness_digest", "reaches_75pct_on_eight_aliases"):
            assert prior[field] == report[field]
        report["free_third"] = free_counts
        report["free_third_witnesses"] = free_examples
    filename = "free" if uncoupled else "different"
    write(f"{filename}_{language}.json", report)
    if uncoupled:
        print(language, "free third", free_counts, flush=True)
    print(language, total, checks, report["seconds"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=("EN", "FI"))
    parser.add_argument("--free-third", action="store_true")
    args = parser.parse_args()
    run(args.language, uncoupled=args.free_third)
