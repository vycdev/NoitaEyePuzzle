"""Enumerate legal source starts and exact third-source overlap controls."""

import argparse
import random
import time
from collections import Counter, defaultdict
from math import fsum

from model248 import (
    FLANK, LEFT, RIGHT, W012, Carriers, Index, bind_replay, corpus, direct_types,
    encode_copies, equal_pairs, induced_bijection, inventory, load, observe,
    tagged, write,
)

UNION = slice(2, 40)
CONTROL_MENU = {
    "shared18_repeat": (slice(12, 30), RIGHT),
    "shared18_flank": (slice(12, 30), FLANK),
    "shared20_flank": (slice(12, 32), FLANK),
    "full28_flank": (FLANK, FLANK),
}


class SourceAudit:
    def __init__(self, index):
        self.by_left = defaultdict(set)
        self.by_flank = defaultdict(set)
        self.by_union = defaultdict(set)
        self.runes = {}
        self.streams = {}
        self.counts = Counter()
        for source in index.legal:
            independent = direct_types(source)
            self.streams[source] = independent
            self.runes[source] = {row.rune for row in index.occurrences[source]}
            for span, mapping in ((LEFT, self.by_left), (FLANK, self.by_flank), (UNION, self.by_union)):
                mapping[equal_pairs(independent[span])].add(source)

    def verify(self, source, index):
        observed = self.streams[source]
        old = self.by_left[equal_pairs(observed[LEFT])]
        flank = old & self.by_flank[equal_pairs(observed[FLANK])]
        oracle = self.by_union[equal_pairs(observed[UNION])]
        stream = tagged(source)
        indexed = index.select((stream[LEFT], stream[RIGHT]), stream[FLANK], stream[RIGHT])
        assert indexed["pair"] == indexed["repeat"] == old
        assert indexed["flank"] == flank and oracle <= flank
        for other in old:
            types = self.streams[other]
            for span in (LEFT, RIGHT):
                assert induced_bijection(types[span], observed[span]) is not None
                self.counts["direct_binding_checks"] += 1
            for span, choices in ((FLANK, flank), (UNION, oracle)):
                assert (induced_bijection(types[span], observed[span]) is not None) == (other in choices)
                self.counts["direct_binding_checks"] += 1
        for other in flank - oracle:
            types = self.streams[other]
            differences = [(i, j) for j in range(2, 40) for i in range(2, j)
                           if (types[i] == types[j]) != (observed[i] == observed[j])]
            assert differences and all(i < 12 and j >= 32 for i, j in differences)
            self.counts["cross_flank_missing_link_cases"] += 1
        return {"pair": old, "flank": flank, "oracle": oracle}


class Pool:
    def __init__(self, runes):
        self.rows = []
        self.runes = runes
        self.local = Counter()
        self.by_plain = Counter()
        self.plain_local = Counter()

    def add(self, source, identical_core):
        self.rows.append((source, identical_core))
        self.by_plain[identical_core] += 1
        locations = self.runes[source]
        if len(locations) == 1:
            rune = next(iter(locations))
            self.local[rune] += 1
            self.plain_local[identical_core, rune] += 1

    def count(self, truth, truth_core, has_truth):
        rune = truth.rune
        same_core = self.by_plain[truth_core] - self.plain_local[truth_core, rune]
        anywhere = len(self.rows) - self.local[rune]
        # A true string attested in a second rune must be excluded explicitly.
        equal_truth = has_truth and self.runes[truth.text] != {rune}
        return anywhere - equal_truth, anywhere - same_core

    def independent(self, truth, truth_core):
        return [(text, literal != truth_core) for text, literal in self.rows
                if text != truth.text and self.runes[text] != {truth.rune}]


class Null:
    def __init__(self, condition, reading, audit):
        self.condition = condition
        self.reading = reading
        self.keys = {}
        self.overlap = defaultdict(lambda: Pool(audit.runes))
        self.observed = defaultdict(lambda: Pool(audit.runes))
        self.audit = audit
        self.buckets_replayed = 0
        self.straight_counts = 0
        for text, typed in audit.streams.items():
            overlap = equal_pairs(typed[condition])
            reading_key = equal_pairs(typed[reading])
            self.keys[text] = overlap, reading_key
            core = text[condition]
            self.overlap[overlap].add(text, core)
            self.observed[overlap, reading_key].add(text, core)

    def check_menu(self, truth, base, expected):
        given = self.audit.streams[truth.text]
        core = truth.text[self.condition]
        pool = tuple(text for text, typed in self.audit.streams.items()
                     if text != truth.text and self.audit.runes[text] != {truth.rune}
                     and induced_bijection(given[self.condition], typed[self.condition]) is not None)
        calculated = [Counter(support=0, any_candidate=0, singleton=0, returns_truth=0) for _ in range(2)]
        for donor in pool:
            third = self.audit.streams[donor][self.reading]
            results = {text for text in base if induced_bijection(
                self.audit.streams[text][self.reading], third,
            ) is not None}
            slots = calculated if donor[self.condition] != core else calculated[:1]
            for entry in slots:
                entry["support"] += 1
                entry["any_candidate"] += bool(results)
                entry["singleton"] += len(results) == 1
                entry["returns_truth"] += results == {truth.text}
        assert calculated == expected
        self.straight_counts += 1

    def count(self, truth, base, brute):
        overlap, exact = self.keys[truth.text]
        core = truth.text[self.condition]
        counts = [Counter(support=denom, any_candidate=0, singleton=0, returns_truth=0)
                  for denom in self.overlap[overlap].count(truth, core, True)]
        bucket = defaultdict(set)
        for candidate in base:
            key = self.keys[candidate][1]
            bucket[key].add(candidate)
        examples = [None, None]
        for key in sorted(bucket):
            pool = self.observed.get((overlap, key))
            if pool is None:
                continue
            choices = bucket[key]
            by_group = pool.count(truth, core, has_truth=(key == exact))
            direct = pool.independent(truth, core)
            assert by_group == (len(direct), sum(different for _, different in direct))
            self.buckets_replayed += 1
            for i, (entry, n) in enumerate(zip(counts, by_group)):
                entry["any_candidate"] += n
                entry["singleton"] += n * (len(choices) == 1)
                entry["returns_truth"] += n * (choices == {truth.text})
                if n and len(choices) == 1 and examples[i] is None:
                    donor = next(text for text, different in direct if not i or different)
                    examples[i] = donor, next(iter(choices))
        if brute:
            self.check_menu(truth, base, counts)
        return counts, examples


def update_cohort(entry, arm, answers, truth, prior, audit):
    entry["starts"] += 1
    entry["pair_singletons"] += len(answers["pair"]) == 1
    entry["flank_singletons"] += len(answers["flank"]) == 1
    entry["oracle_singletons"] += len(answers["oracle"]) == 1
    entry["flank_gain"] += len(answers["pair"]) > 1 and len(answers["flank"]) == 1
    entry["oracle_gain"] += len(answers["flank"]) > 1 and len(answers["oracle"]) == 1
    entry["old_matched_same_plaintext32"] += any(
        text != truth.text and text[:32] == truth.text[:32] for text in answers["pair"]
    )
    entry["flank_matched_same_plaintext32"] += any(
        text != truth.text and text[:32] == truth.text[:32] for text in answers["flank"]
    )
    entry["old_matched_distinct_plaintext32"] += any(
        text[:32] != truth.text[:32] for text in answers["pair"]
    )
    entry["flank_matched_distinct_plaintext32"] += any(
        text[:32] != truth.text[:32] for text in answers["flank"]
    )
    if arm == "later_first_word":
        entry["previous_stress_locations"] += (truth.rune, truth.offset) in prior
    for setting, choices in answers.items():
        absent = {text for text in choices if text != truth.text and audit.runes[text] != {truth.rune}}
        entry[f"{setting}_removed_nonempty"] += bool(absent)
        entry[f"{setting}_removed_singletons"] += len(absent) == 1


def witness(truth, donor, chosen, arm, index, hosts, alphabet, rng):
    condition, reading = CONTROL_MENU[arm]
    sources = (truth.text, truth.text, donor)
    carriers = hosts.assign(sources)
    assert carriers is not None
    packets = encode_copies(sources, carriers, alphabet, rng)
    own = observe(packets[2]["body_glyphs"], condition)
    assert induced_bijection(direct_types(truth.text)[condition], own) is not None
    observations = tuple(observe(packet["body_glyphs"], span)
                         for packet, span in zip(packets, (LEFT, RIGHT, reading)))
    names = inventory(alphabet)
    alternative = tuple(bind_replay(chosen, host, cells, span, names)
                        for host, cells, span in
                        zip(hosts.assign((chosen,) * 3), observations, (LEFT, RIGHT, reading)))
    assert all(alternative)
    location = next(row for row in index.occurrences[donor] if row.rune != truth.rune)
    return {
        "truth": truth.__dict__, "third_passage": location.__dict__, "returned": chosen,
        "true_replays": packets, "single_copy_replays": alternative,
    }


def summarize_null(cases):
    sizes = [row["support"] for row in cases if row["support"]]
    report = Counter(cases=len(cases), supported=len(sizes))
    for row in cases:
        report.update(row)
    result = dict(report)
    result["support_range"] = [min(sizes), max(sizes)] if sizes else None
    for key in ("any_candidate", "singleton", "returns_truth"):
        result[f"mean_{key}"] = (fsum(row[key] / row["support"] for row in cases if row["support"]) / len(sizes)
                                 if sizes else None)
    result["low_acceptance_with_support"] = len(sizes) >= 24 and result["mean_singleton"] <= 2 / 24
    return result


def census(language):
    begin, clock = W012.utc(), time.perf_counter()
    inputs = {}
    short, long, alphabet = corpus(language, inputs)
    old = load(f"results/work/W248/screen_{language}.json", inputs)
    assert old["inputs"][W012.CORPORA[language]] == inputs[W012.CORPORA[language]]
    prior = {(case["truth"]["rune"], case["truth"]["offset"]) for case in old["stress_cases"]}
    hosts = Carriers([row for row in short if row.rune <= 25])
    index = Index(long, hosts)
    audit = SourceAudit(index)
    inputs_by_source = {text: audit.verify(text, index) for text in index.legal}
    cohorts = {name: Counter() for name in ("all", "later", "later_first_word")}
    later = [row for row in long if row.rune >= 26 and row.word == 0 and row.text in inputs_by_source]
    ranks = {i * (len(later) - 1) // 7 for i in range(8)}
    for row in long:
        lists = inputs_by_source.get(row.text)
        if lists is None:
            continue
        arms = ["all"]
        if row.rune >= 26:
            arms.append("later")
            if row.word == 0:
                arms.append("later_first_word")
        for arm in arms:
            update_cohort(cohorts[arm], arm, lists, row, prior, audit)
    later_counts = cohorts["later_first_word"]
    assert later_counts["starts"] == len(later)
    assert cohorts["all"]["starts"] == old["menus"]["legal_placements"]
    rng = random.Random({"EN": 248004, "FI": 248104}[language])
    nulls, clean_cases, checked = {}, {}, {}
    for arm, (condition, reading) in CONTROL_MENU.items():
        null = Null(condition, reading, audit)
        per_case = [[], []]
        witnesses = [None, None]
        for k, row in enumerate(later):
            results, offers = null.count(row, inputs_by_source[row.text]["pair"], brute=k in ranks)
            for i, (count, offer) in enumerate(zip(results, offers)):
                per_case[i].append(count)
                if witnesses[i] is None and offer is not None:
                    witnesses[i] = witness(row, *offer, arm, index, hosts, alphabet, rng)
        nulls[arm] = {"all": summarize_null(per_case[0]),
                      "different_overlap_plaintext": summarize_null(per_case[1])}
        clean_cases[arm] = witnesses
        checked[arm] = {"direct_group_replays": null.buckets_replayed,
                        "full_menu_scans": null.straight_counts}
        assert null.straight_counts == 8
    for arm in ("all", "different_overlap_plaintext"):
        assert nulls["shared18_repeat"][arm]["support"] == nulls["shared18_flank"][arm]["support"]
    report = {
        "language": language, "inputs": inputs, "start": begin, "finish": W012.utc(),
        "seconds": time.perf_counter() - clock, "truth_and_absent": cohorts,
        "gain_reaches_5pct": 20 * later_counts["flank_gain"] >= len(later),
        "audits": audit.counts, "conditioned_audits": checked,
        "conditioned": nulls, "physical_example_witnesses": clean_cases,
    }
    write(f"census_{language}.json", report)
    print(language, report["truth_and_absent"], nulls, report["seconds"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=("EN", "FI"))
    census(parser.parse_args().language)
