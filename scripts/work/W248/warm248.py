"""Enumerate every complete-source carrier-history alias of the fixed survivors."""

import argparse
import hashlib
import time
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product

from boundary import RANK, WHOLE, verify_body, whole_prediction
from model248 import (
    FLANK, LEFT, RIGHT, W012, Carriers, bind_replay, body, compatible_hosts, corpus,
    direct_types, equal_pairs, finish_chart, induced_bijection, inventory, load,
    no_double, observe, physical, representative_hosts, write,
)

HISTORIES = tuple(product(range(3), repeat=2))


def choose(group):
    return next((hosts for hosts in product(*group) if compatible_hosts(hosts)), None)


def history(host):
    return tuple(RANK[letter] % 3 for letter in host[14:16])


class WarmCarriers:
    def __init__(self, hosts, texts):
        self.hosts = hosts
        self.original = texts
        self.counts = Counter()

    @lru_cache(maxsize=None)
    def members(self, source):
        columns = defaultdict(list)
        for host in self.hosts.candidates(source):
            columns[history(host.text)].append(host)
        # Compare all contexts with a physical replay from the beginning of each body.
        direct = defaultdict(list)
        for context in self.original:
            types = direct_types(body(source, context))
            if no_double(types):
                residues = tuple(RANK[c] % 3 for c in context[14:16])
                direct[residues].append(context)
                assert types[16:56] == whole_prediction(source, residues)
        assert direct == {residues: [host.text for host in carriers]
                          for residues, carriers in columns.items()}
        self.counts["direct_complete_bodies"] += len(self.original)
        return columns

    @lru_cache(maxsize=None)
    def group(self, source, possible):
        hosts = self.members(source)
        combined = [host for residues in possible for host in hosts.get(residues, ())]
        return representative_hosts(combined)[0]


def same_patterns(genuine, opposite, truth_k, network, checks):
    observed = whole_prediction(genuine, truth_k)
    fit = []
    for residues in HISTORIES:
        tagged = whole_prediction(opposite, residues)
        bind = induced_bijection(tagged, observed) is not None
        assert bind == (equal_pairs(tagged) == equal_pairs(observed))
        checks["history_pattern_checks"] += 1
        if bind and network.group(opposite, (residues,)):
            fit.append(residues)
    return tuple(fit)


def witness(genuine, alternative, real, alt, givens, slots):
    known_spans = LEFT, RIGHT, FLANK
    initial = tuple(bind_replay(genuine, carrier, prior, span, slots)
                    for carrier, prior, span in zip(real, givens, known_spans))
    assert all(initial)
    observed = tuple(observe(packet["body_glyphs"], WHOLE) for packet in initial)
    differential = []
    for carrier, same in zip(alt, observed):
        types = direct_types(body(alternative, carrier.text))[16:56]
        partial = induced_bijection(types, same)
        assert partial is not None
        packet = physical(alternative, carrier.text, finish_chart(slots, partial))
        assert observe(packet["body_glyphs"], WHOLE) == same
        verify_body(alternative, packet, slots)
        differential.append(packet)
    return {"genuine_bodies": initial, "alternative_bodies": differential, "observed_source_regions": observed}


def enumerate_case(case, alternative, network, slots, fixed):
    own = case["extended_truth"]["text"]
    prior = (*case["first_two_observations"], case["third_observations"]["flank"])
    reachable = tuple(k for k in HISTORIES if network.group(own, (k,)))
    checks = Counter()
    transfer = {k: same_patterns(own, alternative, k, network, checks) for k in reachable}
    cannot = reachable and all(not values for values in transfer.values())
    observed_modes = set()
    aliased_modes = set()
    examples = []
    digest = hashlib.sha256()
    states = {}
    actual_hosts = (*case["first_two_replays"], case["third_body"])
    fixed_histories = tuple(history(packet["carrier"]) for packet in actual_hosts)
    for combination in product(HISTORIES, repeat=3):
        concrete = choose(tuple(network.group(own, (key,)) for key in combination))
        if concrete is None:
            continue
        checks["legal_genuine_combinations"] += 1
        key = tuple(equal_pairs(whole_prediction(own, k)) for k in combination)
        observed_modes.add(key)
        alias = None if cannot else choose(tuple(network.group(alternative, transfer[k])
                                                  for k in combination))
        states[combination] = alias is not None
        if alias is None:
            continue
        checks["matching_alternative_combinations"] += 1
        aliased_modes.add(key)
        replay = witness(own, alternative, concrete, alias, prior, slots)
        if not examples:
            examples.append({"true_histories": combination, "replay": replay})
        digest.update((repr(combination) + ";").encode())
    assert len(states) == checks["legal_genuine_combinations"]
    assert fixed_histories in states and states[fixed_histories] == fixed
    return {
        "genuine": case["extended_truth"], "alternative": alternative,
        "distinct_genuine_transcript_partitions": len(observed_modes),
        "distinct_aliased_transcript_partitions": len(aliased_modes),
        "checked_states": len(HISTORIES) ** 3, "checks": checks,
        "possible_alternative_histories": [{"truth": k, "rival": transfer[k]} for k in reachable],
        "fixed_histories": fixed_histories, "fixed_disclosure_still_aliased": fixed,
        "matching_history_digest": digest.hexdigest(), "examples": examples,
    }


def run(language):
    begin, clock = W012.utc(), time.perf_counter()
    inputs = {}
    short, _, alphabet = corpus(language, inputs)
    old = load(f"results/work/W248/screen_{language}.json", inputs)
    complete = load(f"results/work/W248/boundary_{language}.json", inputs)
    assert old["inputs"][W012.CORPORA[language]] == inputs[W012.CORPORA[language]]
    cleaned = {(proof["truth"]["rune"], proof["truth"]["offset"], test["rival"]): test["accepted"]
               for proof in complete["cases"] for test in proof["all40"]}
    early = [row for row in short if row.rune <= 25]
    hosts = Carriers(early)
    network = WarmCarriers(hosts, tuple(dict.fromkeys(row.text for row in early)))
    report = []
    for case in old["stress_cases"]:
        for hypothesis in case["aliases"]:
            if hypothesis["flank"]:
                rival = hypothesis["extension"][0]["text"]
                source = case["extended_truth"]
                key = source["rune"], source["offset"], rival
                report.append(enumerate_case(case, rival, network, inventory(alphabet), cleaned[key]))
    assert len(report) == len(cleaned) == old["stress_counts"]["all"]["flank_retained"]
    receipt = {"language": language, "inputs": inputs, "start": begin, "finish": W012.utc(),
               "seconds": time.perf_counter() - clock, "direct_audits": network.counts, "cases": report}
    write(f"warm_{language}.json", receipt)
    print(language, [p["checks"] for p in report], receipt["seconds"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=("EN", "FI"))
    run(parser.parse_args().language)
