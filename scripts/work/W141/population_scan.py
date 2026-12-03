"""Exhaust fresh-eligible ambiguous cribs and exact matched unrelated controls."""

import argparse
import hashlib
import time
from collections import Counter
from dataclasses import asdict
from fractions import Fraction
from functools import lru_cache
from itertools import product

from anchors import (
    OUTPUT, OVERLAP, ROOT, W012, Carriers, Catalogue, Filter, audit_menu,
    carrier_labels, direct_bindings, equal_pairs, extend_bindings, options, packet,
    representatives, verse_menu, witness, write_receipt,
)
from binding_screen import Controls, census, excluded, load_previous
from independent import DirectCarriers
from price import clauses, leg_options, read, selected, surviving, train


def new_counts():
    return Counter(empty=0, singleton=0, multiple=0)


def bin_outcome(answer):
    return ("empty", "singleton")[len(answer)] if len(answer) < 2 else "multiple"


class Compare:
    def __init__(self, filter_, types, slots):
        self.filter = filter_
        self.carriers = filter_.carriers
        self.types = types
        self.slots = slots
        self.names = tuple(dict(zip(slots, range(len(slots)))) for _ in range(2))
        self.rotated = tuple({key: (number + offset) % len(slots) for number, key in enumerate(slots)}
                             for offset in (1, 3))
        self.audit = Counter()
        self.witness_digest = hashlib.sha256()

    @lru_cache(maxsize=None)
    def direct(self, text):
        streams = options(text)
        groups = self.filter.direct_carriers(text, streams)
        return {key: representatives(iter(group), carrier_labels) for key, group in groups.items()}

    def partner(self, text, history, *, direct):
        if not direct:
            return self.carriers.small(text, history)
        groups = self.direct(text)
        return tuple(host for key in history for host in groups.get(key, ()))

    def bind(self, sources, observed, anchors, *, direct):
        hosts = []
        for text, labels, bindings in zip(sources, observed, anchors):
            desired = equal_pairs(labels)
            histories = []
            for history, stream in options(text).items():
                if direct:
                    accepted = equal_pairs(stream) == desired and direct_bindings(stream, labels, bindings)
                else:
                    accepted = extend_bindings(stream, labels, bindings) is not None
                if accepted:
                    histories.append(history)
            if not histories:
                return None
            hosts.append(self.partner(text, tuple(histories), direct=direct))
        return self.carriers.pair(*hosts)

    def names_for(self, types, chart):
        return tuple(tuple((item, mapping[item]) for item in types) for mapping in chart)

    def attest(self, observed, names, remaining, independent):
        for text in sorted(remaining):
            row = self.filter.catalogue.locations[text][0]
            hosts = self.bind((text, text), observed, names, direct=independent)
            assert hosts is not None
            for host, glyphs, bindings in zip(hosts, observed, names):
                realization = witness(row, host, glyphs, bindings, self.slots)
                self.audit["re_encrypted_bodies"] += 1
                self.witness_digest.update(bytes(realization["glyphs"]))

    def histories(self, text, observed):
        legs = []
        for labels, names in zip(observed, self.names):
            histories = tuple(key for key, stream in options(text).items()
                              if extend_bindings(stream, labels, ()) is not None)
            legs.append(leg_options(text, histories, labels, names, self.slots))
        allowed = tuple((left, right) for left, right in product(*legs) if self.carriers.exists(
            text, ((left.history,), (right.history,))
        ))
        assert allowed
        return allowed

    @lru_cache(maxsize=None)
    def query(self, texts):
        sources = tuple(self.filter.catalogue.locations[text][0] for text in texts)
        carriers = self.carriers.support.pair(*texts)
        assert carriers is not None
        observed, body = packet(sources, carriers, self.names)
        possible = self.filter.catalogue.tail_pool(observed)
        baseline = {text for text in possible if self.bind((text, text), observed, ((), ()), direct=False)}
        independent = {text for text in possible if self.bind((text, text), observed, ((), ()), direct=True)}
        assert baseline == independent
        if texts[0] == texts[1]:
            assert texts[0] in baseline
        self.audit["generating_packets"] += 1
        if not baseline:
            return {name: () for name in self.types}, {}
        self.audit["renamed_packets"] += 1
        other, rotated_body = packet(sources, carriers, self.rotated)
        for cells, shifted, offset in zip(body, rotated_body, (1, 3)):
            assert tuple((glyph + offset) % len(self.slots) for glyph in cells) == shifted
        assert possible == self.filter.catalogue.tail_pool(other)
        groups = {}
        for name, types in self.types.items():
            first = self.names_for(types, self.names)
            second = self.names_for(types, self.rotated)
            a = {text for text in baseline if self.bind((text, text), observed, first, direct=False)}
            b = {text for text in possible if self.bind((text, text), other, second, direct=True)}
            assert a == b
            self.audit["renamed_menu_checks"] += 1
            self.attest(observed, first, a, False)
            self.attest(other, second, b, True)
            groups[name] = tuple(sorted(a))
        if texts[0] != texts[1] or len(baseline) < 2:
            return groups, {}
        return groups, {text: self.histories(text, observed) for text in baseline}


def independent_pairs(truth, catalog, oracle):
    available = tuple(row for row in reversed(catalog.control_bin(truth)) if row.text != truth.text)
    return {(a, b) for b in available for a in available
            if a.text[OVERLAP] != b.text[OVERLAP] and not a.overlaps(b) and oracle.feasible(a, b)}


def grade_control(rows, settings):
    out = {}
    for arm in settings:
        pairs = sum(row["pairs"] for row in rows)
        affected = sum(row["settings"][arm]["singleton"] for row in rows)
        nonempty = sum(row["settings"][arm]["singleton"] + row["settings"][arm]["multiple"] for row in rows)
        mean = (sum(Fraction(row["settings"][arm]["singleton"], row["pairs"]) for row in rows) / len(rows)
                if rows else None)
        chart_free_matches = sum(row["chart_free_matches"] for row in rows)
        out[arm] = {"pairs": pairs, "nonempty": nonempty, "false_singletons": affected,
                    "mean_plant_false_singletons": str(mean) if mean is not None else None,
                    "fraction_of_chart_free_matches": (
                        str(Fraction(affected, chart_free_matches)) if chart_free_matches else None
                    )}
    return out


def evaluate(language, placements, filter_, full, old_extension, slots, fixed, trained, order):
    prior, blacklist = excluded(language, placements, full, old_extension)
    controls = Controls(filter_.catalogue, filter_.carriers)
    strata, population = census(language, placements, filter_, controls, prior, blacklist)
    settings = {
        "zero": (), "fixed_two": fixed[:2], "fixed_four": fixed,
        "historical_two": trained[2], "historical_four": trained[4],
    }
    comparison = Compare(filter_, settings, slots)
    high = []
    universe = (1 << len(slots)) - 1
    anchored = selected(slots.index(item) for item in fixed)
    for truth in strata[True, True] + strata[True, False]:
        answers, profile = comparison.query((truth.text, truth.text))
        assert len(profile) > 1 and truth.text in profile
        changed = sorted({i for text in profile if text != truth.text
                          for i, (a, b) in enumerate(zip(text, truth.text)) if a != b})
        by_leg = tuple(surviving(profile, left, right) == {truth.text}
                       for left, right in ((anchored, 0), (0, anchored)))
        high.append({"source": asdict(truth), "resolved": {name: answer == (truth.text,)
                                                         for name, answer in answers.items()},
                     "answers": answers, "difference_positions": changed,
                     "fixed_four_single_leg_resolves": by_leg,
                     "requirements": clauses(profile, truth.text, universe)})
    ceiling, effect_classes, total_clauses = train([row["requirements"] for row in high], order)
    distinct = {row["source"]["text"]: row for row in high}
    distinct_ceiling, _, _ = train([row["requirements"] for row in distinct.values()], order)
    for result in (ceiling, distinct_ceiling):
        for row in result.values():
            row["types"] = tuple(slots[i] for i in row["indices"])
            chosen = selected(row["indices"])
            replay = high if result is ceiling else list(distinct.values())
            assert row["resolved"] == sum(all(clause & chosen for clause in r["requirements"])
                                          for r in replay)
    oracle = DirectCarriers(row for row in placements if row.rune <= 25)
    matched = []
    for truth in strata[True, True] + strata[False, True]:
        pairs = controls.match(truth)
        assert pairs and set(pairs) == independent_pairs(truth, filter_.catalogue, oracle)
        comparison.audit["ordered_control_pairs_independently_replayed"] += len(pairs)
        result = {name: new_counts() for name in settings}
        chart_free_matches = 0
        for a, b in pairs:
            answers, _ = comparison.query((a.text, b.text))
            chart_free_matches += bool(answers["zero"])
            for name in settings:
                result[name][bin_outcome(answers[name])] += 1
        matched.append({"source": asdict(truth), "pairs": len(pairs), "settings": result,
                        "chart_free_matches": chart_free_matches})
    for case in full["cases"]:
        observed = tuple(map(tuple, case["observations"]))
        for rival in case["candidates"]:
            if rival["relation"] != "different_source":
                continue
            text_pair = tuple(source["text"] for source in rival["sources"])
            assert not comparison.bind(text_pair, observed, ((), ()), direct=False)
            assert not comparison.bind(text_pair, observed, ((), ()), direct=True)
            comparison.audit["prior_different_source_pairs_checked"] += 1
    return {
        "eligible_population": population, "binding_types": settings,
        "placements": {
            "ambiguous": len(high),
            "resolved": {name: sum(row["resolved"][name] for row in high) for name in settings},
            "ceiling": ceiling,
        },
        "texts": {
            "ambiguous": len(distinct),
            "resolved": {name: sum(row["resolved"][name] for row in distinct.values()) for name in settings},
            "ceiling": distinct_ceiling,
        },
        "effect_classes": effect_classes, "clauses": total_clauses,
        "matched_enrollments": len(matched), "matched_totals": grade_control(matched, settings),
        "ambiguous_cases": high, "matched_cases": matched,
        "witness_sha256": comparison.witness_digest.hexdigest(),
        "audit": {**comparison.audit, **filter_.audit}, "direct_control_audit": oracle.scans,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=("EN", "FI"))
    args = parser.parse_args()
    language = args.language
    start, clock = W012.utc(), time.monotonic()
    inputs = {}
    fresh = read(OUTPUT / f"{language}_fresh.json", inputs)
    priced = read(OUTPUT / f"{language}_price.json", inputs)
    full, extension = (load_previous(name, language, inputs) for name in ("full_source", "extension"))
    path = W012.CORPORA[language]
    placements, alphabet = verse_menu(language, path, inputs)
    independent, letters = audit_menu(language, ROOT / path)
    assert placements == independent and letters == set(alphabet)
    slots = tuple(map(tuple, fresh["chart_inventory"]))
    fixed = tuple(map(tuple, fresh["fixed_types"]))
    trained = {int(width): tuple(map(tuple, entry["types"])) for width, entry in priced["menus"].items()}
    order = [slots.index(tuple(item)) for item, _ in fresh["frequency_ranks"]]
    order += [i for i in range(len(slots)) if i not in order]
    filter_ = Filter(Catalogue(placements, independent),
                     Carriers(row for row in placements if row.rune <= 25), slots)
    report = evaluate(language, placements, filter_, full, extension, slots, fixed, trained, order)
    assert report["eligible_population"] == fresh["population"]
    report.update(start=start, finish=W012.utc(), seconds=time.monotonic() - clock, inputs=inputs)
    write_receipt(language, "population", report)
    print(language, report["placements"], report["texts"], report["matched_enrollments"], flush=True)
    print(language, report["matched_totals"], report["audit"], report["seconds"], flush=True)


if __name__ == "__main__":
    main()
