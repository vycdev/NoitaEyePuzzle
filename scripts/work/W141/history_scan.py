"""Vary the producing histories and weight by all legal early carrier placements."""

import argparse
import hashlib
import time
from collections import Counter
from dataclasses import asdict
from fractions import Fraction
from functools import lru_cache
from itertools import product

from anchors import (
    HISTORIES, OUTPUT, ROOT, W012, Carriers, Catalogue, Filter, audit_menu,
    compatible_count, counts, direct_bindings, equal_pairs, extend_bindings,
    last_thirty, options, packet, pattern, residue_history, verse_menu, witness,
    write_receipt,
)
from binding_screen import Controls, census, excluded, load_previous
from population_scan import bin_outcome, new_counts
from price import best_single_case, bits, clauses, leg_options, read, selected, surviving


class HistorySweep:
    def __init__(self, filter_, settings):
        self.filter = filter_
        self.carriers = filter_.carriers
        self.slots = filter_.slots
        self.names = dict(zip(self.slots, range(len(self.slots))))
        self.settings = settings
        self.masks = {setting: selected(self.names[item] for item in types)
                      for setting, types in settings.items()}
        self.anchors = {setting: tuple((item, self.names[item]) for item in types)
                        for setting, types in settings.items()}
        self.audit = Counter()
        self.witness_digest = hashlib.sha256()

    def glyph_stream(self, stream):
        return tuple(self.names[item] for item in stream)

    @lru_cache(maxsize=16384)
    def leg(self, candidate, observed):
        desired = equal_pairs(observed)
        feasible = []
        for key, stream in options(candidate).items():
            explicit = extend_bindings(stream, observed, ()) is not None
            assert explicit == (equal_pairs(stream) == desired)
            self.audit["independent_history_checks"] += 1
            if explicit:
                feasible.append(key)
        good = leg_options(candidate, feasible, observed, self.names, self.slots)
        for leg in good:
            for name, anchor in self.anchors.items():
                assert (leg.available & self.masks[name] == self.masks[name]) == direct_bindings(
                    leg.stream, leg.observed, anchor
                )
                self.audit["independent_anchor_checks"] += 1
        return good

    def profile(self, maybe, observed):
        viable = {}
        for text in maybe:
            legends = tuple(self.leg(text, labels) for labels in observed)
            history_pairs = tuple((left, right) for left, right in product(*legends)
                                  if self.carriers.exists(text, ((left.history,), (right.history,))))
            if history_pairs:
                viable[text] = history_pairs
        return viable

    def replay(self, observed, profile, setting, survivors, witnessed):
        for text in sorted(survivors):
            if (setting, text) in witnessed:
                continue
            chosen = self.masks[setting]
            a, b = next((a, b) for a, b in profile[text]
                        if a.available & chosen == chosen and b.available & chosen == chosen)
            hosts = self.carriers.pair(self.carriers.small(text, (a.history,)),
                                       self.carriers.small(text, (b.history,)))
            assert hosts is not None
            row = self.filter.catalogue.locations[text][0]
            for host, glyphs in zip(hosts, observed):
                realization = witness(row, host, glyphs, self.anchors[setting], self.slots)
                self.witness_digest.update(bytes(realization["glyphs"]))
                self.audit["candidate_body_witnesses"] += 1
            witnessed.add((setting, text))

    @lru_cache(maxsize=None)
    def sweep(self, texts):
        source_rows = tuple(self.filter.catalogue.locations[text][0] for text in texts)
        paths = tuple(options(text) for text in texts)
        canonical_hosts = self.carriers.support.pair(*texts)
        canonical = tuple(residue_history(host) for host in canonical_hosts)
        counts_by_history = tuple({
            history: self.carriers.all_counts(text, (history,)) for history in HISTORIES
        } for text in texts)
        unrestricted = compatible_count(*(self.carriers.all_counts(text, HISTORIES) for text in texts))
        total, maybe, changed, canonical_out = 0, None, set(), None
        generated = Counter()
        all_requirements = set()
        assumptions = {name: new_counts() for name in self.settings}
        collapse = Counter()
        witnessed = set()
        truth = texts[0] if texts[0] == texts[1] else None
        for history_a, history_b in product(HISTORIES, repeat=2):
            cardinality = compatible_count(counts_by_history[0][history_a], counts_by_history[1][history_b])
            if cardinality == 0:
                continue
            represented = (history_a, history_b)
            total += cardinality
            self.audit["legal_generating_history_pairs"] += 1
            observed = tuple(self.glyph_stream(path[history]) for path, history in zip(paths, represented))
            if maybe is None:
                maybe = self.filter.catalogue.tail_pool(observed)
            profile = self.profile(sorted(maybe), observed)
            if profile:
                pair = self.carriers.pair(*(self.carriers.small(text, (history,))
                                             for text, history in zip(texts, represented)))
                assert pair is not None
                read_back, _ = packet(source_rows, pair, (self.names, self.names))
                assert read_back == observed
                self.audit["generating_bodies_replayed"] += 2
            outcomes = {setting: surviving(profile, mask) for setting, mask in self.masks.items()}
            if represented == canonical:
                canonical_out = {setting: sorted(answers) for setting, answers in outcomes.items()}
            for setting, answers in outcomes.items():
                self.replay(observed, profile, setting, answers, witnessed)
                assumptions[setting][bin_outcome(answers)] += cardinality
                if truth is not None:
                    assert truth in answers
                    if len(profile) > 1:
                        collapse[setting] += cardinality * (answers == {truth})
            if truth is not None and len(profile) > 1:
                changed.add(len(outcomes["fixed_four"]) == 1)
                generated["ambiguous_histories"] += 1
                all_requirements.update(clauses(profile, truth, (1 << len(self.slots)) - 1))
        assert total == unrestricted and total > 0 and canonical_out is not None
        possible_ambiguity = assumptions["zero"]["multiple"] if truth is not None else None
        return {
            "legal_carrier_pairs": total, "weighted_outcomes": assumptions, "collapse": collapse,
            "ambiguous_carrier_pairs": possible_ambiguity, "ambiguous_histories": generated["ambiguous_histories"],
            "fixed_four_changes_with_history_among_ambiguous": len(changed) > 1,
            "all_history_oracle_types": tuple(self.slots[i] for i in bits(best_single_case(
                tuple(sorted(all_requirements))
            ))),
            "canonical": canonical_out,
        }

    def independent_weight(self, texts):
        physical_groups = tuple(self.filter.direct_carriers(text, options(text)) for text in texts)
        exact_groups = tuple({
            hist: self.carriers.all_counts(text, (hist,)) for hist in HISTORIES
        } for text in texts)
        for direct, calculated in zip(physical_groups, exact_groups):
            for hist in HISTORIES:
                assert counts(direct.get(hist, ())) == calculated[hist]
        self.audit["direct_weight_packet_audits"] += 1


def truth_rollup(rows, all_eligible, settings):
    alive = [row for row in rows if row["ambiguous_carrier_pairs"]]
    mass = sum((Fraction(r["ambiguous_carrier_pairs"], r["legal_carrier_pairs"]) for r in alive), Fraction())
    return {
        "possible_ambiguity": len(alive),
        "canonical_ambiguity": sum(len(r["canonical"]["zero"]) > 1 for r in alive),
        "fixed_four_changes_with_ambiguous_history": sum(
            r["fixed_four_changes_with_history_among_ambiguous"] for r in alive
        ),
        "weighted_ambiguous_probability": str(mass / all_eligible),
        "weighted_conditional_collapse": {
            setting: str(sum(Fraction(r["collapse"][setting], r["legal_carrier_pairs"]) for r in alive) / mass)
            if mass else None for setting in settings
        },
        "oracle_sizes": Counter(len(r["all_history_oracle_types"]) for r in alive),
    }


def control_rollup(row, data, settings):
    tally = {name: new_counts() for name in settings}
    for pair in data:
        for name in settings:
            tally[name][bin_outcome(pair["canonical"][name])] += 1
    mass = {}
    for setting in settings:
        mean = sum(Fraction(p["weighted_outcomes"][setting]["singleton"], p["legal_carrier_pairs"])
                   for p in data) / len(data)
        mass[setting] = str(mean)
    return {"source": asdict(row), "pairs": len(data), "canonical": tally,
            "mean_singleton": mass}


def evaluate(language, placements, filter_, full, old, baseline):
    previous, withheld = excluded(language, placements, full, old)
    controls = Controls(filter_.catalogue, filter_.carriers)
    strata, population = census(language, placements, filter_, controls, previous, withheld)
    assert baseline["eligible_population"] == population
    fixed = {name: tuple(map(tuple, keys)) for name, keys in baseline["binding_types"].items()}
    sweeper = HistorySweep(filter_, fixed)
    eligible = sorted((row for rows in strata.values() for row in rows),
                      key=lambda row: (row.rune, row.offset))
    visible = {}
    recorded = {tuple(row["source"].values()): row for row in baseline["ambiguous_cases"]}
    outcomes = []
    for row in eligible:
        stream = last_thirty(row.text)
        if len(filter_.catalogue.tails[pattern(stream)]) < 2:
            continue
        result = sweeper.sweep((row.text, row.text))
        canonical = recorded.get(tuple(asdict(row).values()))
        assert (len(result["canonical"]["zero"]) > 1) == (canonical is not None)
        if canonical is not None:
            assert result["canonical"] == canonical["answers"]
        if result["ambiguous_carrier_pairs"]:
            visible[row.text] = result
            outcomes.append({"source": asdict(row), **result})
    for i in sorted({0, len(outcomes) // 2, len(outcomes) - 1}) if outcomes else ():
        text = outcomes[i]["source"]["text"]
        sweeper.independent_weight((text, text))
    control_outcomes = []
    control_texts = set()
    canonical_controls = {tuple(row["source"].values()): row for row in baseline["matched_cases"]}
    for row in strata[True, True] + strata[False, True]:
        data = []
        for a, b in controls.match(row):
            control_texts.add((a.text, b.text))
            data.append(sweeper.sweep((a.text, b.text)))
        result = control_rollup(row, data, fixed)
        expected = canonical_controls[tuple(asdict(row).values())]
        assert result["pairs"] == expected["pairs"] and result["canonical"] == expected["settings"]
        control_outcomes.append(result)
    if control_texts:
        sweeper.independent_weight(min(control_texts))
        if len(control_texts) > 1:
            sweeper.independent_weight(max(control_texts))
    control_total = {
        setting: str(sum(Fraction(row["mean_singleton"][setting]) for row in control_outcomes)
                     / len(control_outcomes)) if control_outcomes else None for setting in fixed
    }
    return {
        "population": population, "binding_types": fixed,
        "placements": truth_rollup(outcomes, len(eligible), fixed),
        "texts": truth_rollup(tuple(visible.values()), len({row.text for row in eligible}), fixed),
        "unrelated_equal_plant_mean": control_total,
        "truths": outcomes, "unrelated": control_outcomes,
        "audit": {**sweeper.audit, **filter_.audit}, "witness_sha256": sweeper.witness_digest.hexdigest(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=("EN", "FI"))
    args = parser.parse_args()
    language = args.language
    start, clock = W012.utc(), time.monotonic()
    inputs = {}
    previous = read(OUTPUT / f"{language}_population.json", inputs)
    fresh = read(OUTPUT / f"{language}_fresh.json", inputs)
    full, extension = (load_previous(name, language, inputs) for name in ("full_source", "extension"))
    path = W012.CORPORA[language]
    placements, alphabet = verse_menu(language, path, inputs)
    independent, letters = audit_menu(language, ROOT / path)
    assert placements == independent and letters == set(alphabet)
    slots = tuple(map(tuple, fresh["chart_inventory"]))
    filter_ = Filter(Catalogue(placements, independent),
                     Carriers(row for row in placements if row.rune <= 25), slots)
    report = evaluate(language, placements, filter_, full, extension, previous)
    report.update(start=start, finish=W012.utc(), seconds=time.monotonic() - clock, inputs=inputs)
    write_receipt(language, "histories", report)
    print(language, report["placements"], report["texts"], report["unrelated_equal_plant_mean"], flush=True)
    print(language, report["audit"], report["seconds"], flush=True)


if __name__ == "__main__":
    main()
