"""Price view complementarity and complete-source collisions across the finite corpus."""

import argparse
import hashlib
import random
import time
from collections import Counter, defaultdict
from itertools import combinations, combinations_with_replacement, product
from operator import or_
from functools import reduce

from boundary import WHOLE, verify_body, whole_prediction
from census248 import SourceAudit, UNION
from model248 import (
    FLANK, LEFT, RIGHT, W012, Carriers, Index, body, corpus, direct_types, encode_copies,
    equal_pairs, finish_chart, induced_bijection, inventory, load, observe, physical, write,
)
from warm248 import HISTORIES, WarmCarriers, choose


def minimum_links(text, rivals, audit):
    if not rivals:
        return (), 0
    source = audit.streams[text]
    other = tuple(audit.streams[item] for item in sorted(rivals))
    terms = {}
    for i, j in product(range(2, 12), range(32, 40)):
        result = source[i] == source[j]
        failure = sum(1 << k for k, types in enumerate(other) if (types[i] == types[j]) != result)
        if failure:
            terms.setdefault(failure, (i, j, result))
    goal = (1 << len(rivals)) - 1
    assert reduce(or_, terms, 0) == goal
    coverage = {0: ()}
    for coverage_mask, cells in terms.items():
        new = dict(coverage)
        for mask, path in coverage.items():
            expanded = mask | coverage_mask
            if expanded not in new or len(path) + 1 < len(new[expanded]):
                new[expanded] = (*path, cells)
        coverage = new
    winners = coverage[goal]
    direct_checks = 0
    for smaller in range(len(winners)):
        for votes in combinations(terms, smaller):
            assert reduce(or_, votes, 0) != goal
            direct_checks += 1
    assert all(any((types[i] == types[j]) != observed for i, j, observed in winners) for types in other)
    return winners, direct_checks


def exact_source_histories(text, network):
    groups = defaultdict(list)
    existing = network.members(text)
    for h in HISTORIES:
        if existing.get(h):
            groups[equal_pairs(whole_prediction(text, h))].append(h)
    return {key: tuple(histories) for key, histories in groups.items()}


def profiles(a, b, groups_a, groups_b):
    pair_checks = 0
    for p, q in product(groups_a.values(), groups_b.values()):
        for one, two in product(p, q):
            left = whole_prediction(a, one)
            right = whole_prediction(b, two)
            assert (equal_pairs(left) == equal_pairs(right)) == (induced_bijection(left, right) is not None)
            pair_checks += 1
    return pair_checks


def final_witness(a, b, carriers, alternate, alphabet, rng):
    slots = inventory(alphabet)
    truth = encode_copies((a,) * 3, carriers, alphabet, rng)
    observed = tuple(observe(packet["body_glyphs"], WHOLE) for packet in truth)
    replays = []
    for host, view in zip(alternate, observed):
        types = direct_types(body(b, host.text))[16:56]
        names = induced_bijection(types, view)
        assert names is not None
        refit = physical(b, host.text, finish_chart(slots, names))
        assert observe(refit["body_glyphs"], WHOLE) == view
        replays.append(refit)
    for text, packets in ((a, truth), (b, replays)):
        for packet in packets:
            verify_body(text, packet, slots)
    return {"genuine_bodies": truth, "rival_bodies": replays}


def exact_full_pairs(audit, network, alphabet, rng):
    counts = Counter()
    proven_sources = set()
    seen_sources = set()
    candidate_pairs = []
    examples = []
    digest = hashlib.sha256()
    for alternatives in audit.by_union.values():
        if len(alternatives) < 2:
            continue
        chunks = sorted(alternatives)
        history_classes = {text: exact_source_histories(text, network) for text in chunks}
        for a, b in combinations(chunks, 2):
            left, right = history_classes[a], history_classes[b]
            seen_sources.update((a, b))
            counts["candidate_pairs"] += 1
            counts["history_binding_checks"] += profiles(a, b, left, right)
            shared = sorted(left.keys() & right.keys())
            common_plans = 0
            witness = None
            left_pools = {sig: network.group(a, left[sig]) for sig in shared}
            right_pools = {sig: network.group(b, right[sig]) for sig in shared}
            for triple in combinations_with_replacement(shared, 3):
                counts["all_pattern_triples_tested"] += 1
                carriers = choose(tuple(left_pools[sig] for sig in triple))
                alternate = choose(tuple(right_pools[sig] for sig in triple))
                if carriers is None or alternate is None:
                    continue
                common_plans += 1
                if witness is None:
                    witness = final_witness(a, b, carriers, alternate, alphabet, rng)
            candidate_pairs.append({"source_pair": (a, b), "common_pattern_classes": len(shared),
                                    "feasible_pattern_triples": common_plans})
            if witness is not None:
                proven_sources.update((a, b))
                counts["certified_pairs"] += 1
                counts["fully_verified_bodies"] += 6
                certificate = {"source_pair": (a, b), **witness}
                digest.update(repr(certificate).encode())
                if len(examples) < 10:
                    examples.append(certificate)
    counts["candidate_sources"] = len(seen_sources)
    counts["certified_sources"] = len(proven_sources)
    return counts, candidate_pairs, examples, digest.hexdigest(), proven_sources


def role_lists(legal, audit, index):
    charts = {}
    links = {}
    checks = Counter()
    for text in legal:
        stream = audit.streams[text]
        pair = tuple(stream[span] for span in (LEFT, RIGHT))
        views = index.views((*pair, stream[FLANK]))
        first, second, third = views
        assert first <= second and third == audit.by_flank[equal_pairs(stream[FLANK])]
        joint = first & third
        oracle = audit.by_union[equal_pairs(stream[UNION])]
        assert oracle <= joint
        for other in third:
            fitted = audit.streams[other]
            bound = induced_bijection(stream[FLANK], fitted[FLANK])
            assert bound is not None
            if other in joint:
                assert induced_bijection(stream[LEFT], fitted[LEFT]) is not None
                assert induced_bijection(stream[RIGHT], fitted[RIGHT]) is not None
            checks["direct_single_flank_bindings"] += 1
        charts[text] = len(first), len(third), len(joint)
        winners, audit_count = minimum_links(text, joint - oracle, audit)
        if winners:
            links[text] = {"minimum_links": winners, "removed": sorted(joint - oracle),
                           "remaining": sorted(oracle)}
            checks["smaller_link_subsets_checked"] += audit_count
    return charts, links, checks


def physical_cohorts(long, candidates, links, collisions):
    cohorts = {name: Counter() for name in ("all", "line_starts")}
    histograms = {name: Counter() for name in cohorts}
    for row in long:
        if row.text not in candidates:
            continue
        first, third, joint = candidates[row.text]
        arms = ["all"]
        if row.rune >= 26 and row.word == 0:
            arms.append("line_starts")
        for arm in arms:
            counters = cohorts[arm]
            counters["population"] += 1
            counters["old_pair_singletons"] += first == 1
            counters["third_only_singletons"] += third == 1
            counters["both_singletons"] += joint == 1
            counters["joint_only_singletons"] += first > 1 and third > 1 and joint == 1
            counters["third_adds_even_alone"] += first > 1 and third == 1
            counters["has_full_source_collision"] += row.text in collisions
            link = links.get(row.text)
            if link:
                histograms[arm][len(link["minimum_links"])] += 1
    return cohorts, histograms


def run(language):
    begin, clock = W012.utc(), time.perf_counter()
    inputs = {}
    short, long, alphabet = corpus(language, inputs)
    old = load(f"results/work/W248/census_{language}.json", inputs)
    assert old["inputs"][W012.CORPORA[language]] == inputs[W012.CORPORA[language]]
    early = [row for row in short if row.rune <= 25]
    hosts = Carriers(early)
    index = Index(long, hosts)
    audit = SourceAudit(index)
    charts, links, checks = role_lists(index.legal, audit, index)
    rng = random.Random({"EN": 248007, "FI": 248107}[language])
    network = WarmCarriers(hosts, tuple(dict.fromkeys(row.text for row in early)))
    print(language, "source lists verified, starting complete-carrier histories", flush=True)
    counts, triples, examples, digest, collisions = exact_full_pairs(audit, network, alphabet, rng)
    cohorts, links_counts = physical_cohorts(long, charts, links, collisions)
    for found, expected in zip(cohorts.values(), ("all", "later_first_word")):
        prior = old["truth_and_absent"][expected]
        assert found["population"] == prior["starts"]
        assert found["old_pair_singletons"] == prior["pair_singletons"]
        assert found["both_singletons"] == prior["flank_singletons"]
        assert found["has_full_source_collision"] <= found["population"] - prior["oracle_singletons"]
    report = {
        "language": language, "inputs": inputs, "start": begin, "finish": W012.utc(),
        "seconds": time.perf_counter() - clock, "unique_sources_by_view": cohorts,
        "minimum_link_histograms": links_counts, "minimum_link_cases": links, "checks": checks,
        "full_source_counts": counts, "full_source_pair_states": triples,
        "full_source_witnesses": examples, "full_source_replay_digest": digest,
        "all_early_body_checks": network.counts,
    }
    write(f"identifiability_{language}.json", report)
    print(language, cohorts, links_counts, counts, network.counts, report["seconds"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=("EN", "FI"))
    run(parser.parse_args().language)
