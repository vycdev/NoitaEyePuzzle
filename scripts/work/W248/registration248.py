"""Re-encrypt all fully conditioned impostors and vary the third registration."""

import argparse
import random
import time
from collections import Counter, defaultdict
from functools import lru_cache

from model248 import (
    FLANK, LEFT, RIGHT, W012, Carriers, Index, bind_replay, corpus, direct_types,
    encode_copies, induced_bijection, inventory, load, observe, pattern, tagged, write,
)

OFFSETS = tuple(range(2, 13))
THIRD_READS = tuple(slice(offset, offset + 28) for offset in OFFSETS)


class Registration:
    def __init__(self):
        self.audit = Counter()

    @staticmethod
    @lru_cache(maxsize=16384)
    def typed(source):
        stream = tagged(source)
        return tuple(pattern(stream[span]) for span in THIRD_READS), direct_types(source)

    def options(self, source, glyphs):
        source_partitions, direct = self.typed(source)
        view = pattern(glyphs)
        expected = tuple(offset for offset, key in zip(OFFSETS, source_partitions) if key == view)
        replay = tuple(offset for offset, span in zip(OFFSETS, THIRD_READS)
                       if induced_bijection(direct[span], glyphs) is not None)
        assert replay == expected
        self.audit["direct_third_offsets"] += len(OFFSETS)
        return replay


def old_candidates(index, typed):
    return index.select((typed[LEFT], typed[RIGHT]), typed[FLANK], typed[RIGHT])["pair"]


def evaluate(base, observed, truth, audit):
    hits = {text: options for text in sorted(base) if (options := audit.options(text, observed))}
    unique = len(hits) == 1
    assignments = sum(map(len, hits.values()))
    exact = hits.get(truth, ()) == (12,)
    return {
        "n_sources": len(hits), "n_assignments": assignments,
        "true_source": truth in hits, "true_source_unique": unique and truth in hits,
        "true_start_supported": 12 in hits.get(truth, ()),
        "true_assignment_unique": assignments == 1 and exact,
        "source_singleton": unique,
    }


def count_grades(tally, result):
    tally["cases"] += 1
    tally["nonempty"] += result["n_sources"] > 0
    tally["total_assignments"] += result["n_assignments"]
    for field in ("true_source", "true_source_unique", "true_start_supported",
                  "true_assignment_unique", "source_singleton"):
        tally[field] += result[field]


def stress_registration(old, audit):
    result = Counter()
    retained = []
    for case in old["stress_cases"]:
        for hypothesis in case["aliases"]:
            if not hypothesis["replayable"]:
                continue
            result["aliases"] += 1
            if hypothesis["old_complete_32"]:
                result["complete32_aliases"] += 1
            observed = case["third_observations"]["flank"]
            proposals = {option["third_source"]: audit.options(option["third_source"], observed)
                         for option in hypothesis["assignments"]}
            assert any(12 in starts for starts in proposals.values()) == hypothesis["flank"]
            if any(proposals.values()):
                result["retained"] += 1
                result["complete32_retained"] += hypothesis["old_complete_32"]
                retained.append({"genuine": case["extended_truth"], "rival_offsets": proposals})
    return result, retained


def fresh_registration(old, index, audit):
    counts = {arm: Counter() for arm in ("truth", "removed", "shifted")}
    for case in old["fresh"]["cases"]:
        given = case["observations"]
        truth = case["source"]["text"]
        by_left, by_right, _ = index.views((*given["pair"], given["flank"]))
        fixed = by_left & by_right
        removed = {text for text in fixed if text != truth and any(
            row.rune != case["source"]["rune"] for row in index.occurrences[text]
        )}
        for arm, base, cells in (("truth", fixed, given["flank"]),
                                 ("removed", removed, given["flank"]),
                                 ("shifted", fixed, given["shifted_flank"])):
            count_grades(counts[arm], evaluate(base, cells, truth, audit))
    return counts


def audit_fully_matched(later, index, hosts, alphabet, rng):
    slots = inventory(alphabet)
    counters = defaultdict(Counter)
    examples = {}
    totals = Counter()
    supported = set()
    for truth in later:
        typed = direct_types(truth.text)
        left, right, third = index.views((typed[LEFT], typed[RIGHT], typed[FLANK]))
        candidates = left & right & third
        for donor in sorted(third - {truth.text}):
            other = next((row for row in index.occurrences[donor] if row.rune != truth.rune), None)
            if other is None:
                continue
            supported.add((truth.rune, truth.offset))
            matched = donor[12:32] == truth.text[12:32]
            same_flank = donor[32:40] == truth.text[32:40]
            same_tags = direct_types(donor)[FLANK] == typed[FLANK]
            key = "|".join(("same_shared" if matched else "different_shared",
                            "same_new" if same_flank else "different_new",
                            "same_tags" if same_tags else "different_tags"))
            counts = counters[key]
            counts["placements_by_donor"] += 1
            totals["eligible"] += 1
            counts["singleton"] += len(candidates) == 1
            totals["singleton"] += len(candidates) == 1
            sources = truth.text, truth.text, donor
            assigned = hosts.assign(sources)
            packets = encode_copies(sources, assigned, alphabet, rng)
            observed = tuple(observe(packet["body_glyphs"], span)
                             for packet, span in zip(packets, (LEFT, RIGHT, FLANK)))
            assert index.select(observed[:2], observed[2], observed[1])["flank"] == candidates
            totals["actual_bodies"] += 3
            if len(candidates) != 1:
                continue
            singleton = next(iter(candidates))
            assert singleton == truth.text
            alternate = tuple(bind_replay(singleton, host, cells, span, slots)
                              for host, cells, span in zip(hosts.assign((singleton,) * 3),
                                                           observed, (LEFT, RIGHT, FLANK)))
            assert all(alternate)
            totals["fitted_bodies"] += 3
            examples.setdefault(key, {"genuine": truth.__dict__, "third_passage": other.__dict__,
                                      "selected": singleton, "actual_bodies": packets,
                                      "single_copy_bodies": alternate})
    totals["supported_truths"] = len(supported)
    return dict(counters), totals, examples


def run(language):
    begin, clock = W012.utc(), time.perf_counter()
    inputs = {}
    short, long, alphabet = corpus(language, inputs)
    old = load(f"results/work/W248/screen_{language}.json", inputs)
    check = load(f"results/work/W248/census_{language}.json", inputs)
    assert old["inputs"][W012.CORPORA[language]] == inputs[W012.CORPORA[language]]
    hosts = Carriers([row for row in short if row.rune <= 25])
    index = Index(long, hosts)
    legal = set(index.legal)
    later = [row for row in long if row.rune >= 26 and row.word == 0 and row.text in legal]
    rng = random.Random({"EN": 248006, "FI": 248106}[language])
    conditioned, totals, examples = audit_fully_matched(later, index, hosts, alphabet, rng)
    estimate = check["conditioned"]["full28_flank"]["all"]
    assert totals["eligible"] == estimate["support"]
    assert totals["singleton"] == estimate["singleton"]
    assert totals["supported_truths"] == estimate["supported"]
    audit = Registration()
    stress, survivors = stress_registration(old, audit)
    fresh = fresh_registration(old, index, audit)
    later_counts = Counter()
    for truth in later:
        stream = direct_types(truth.text)
        base = old_candidates(index, stream)
        result = evaluate(base, stream[FLANK], truth.text, audit)
        count_grades(later_counts, result)
        later_counts["became_unique_source"] += len(base) > 1 and result["true_source_unique"]
    report = {
        "language": language, "inputs": inputs, "start": begin, "finish": W012.utc(),
        "seconds": time.perf_counter() - clock, "conditioned_strata": conditioned,
        "conditioned_totals": totals, "conditioned_witnesses": examples,
        "offsets": OFFSETS, "stress_registration": stress,
        "stress_retained_by_offset": survivors, "fresh_registration": fresh,
        "later_registration": later_counts, "registration_audits": audit.audit,
        "retains_75pct_elimination": stress["aliases"] >= 8 and 4 * stress["retained"] <= stress["aliases"],
        "retains_5pct_census_gain": 20 * later_counts["became_unique_source"] >= len(later),
    }
    write(f"registration_{language}.json", report)
    print(language, conditioned, totals, stress, later_counts, report["seconds"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=("EN", "FI"))
    run(parser.parse_args().language)
