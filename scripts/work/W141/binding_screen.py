"""Replay W114 aliases and run the frozen synthetic absolute-binding screen."""

import argparse
import json
import random
import time
from collections import Counter, defaultdict
from dataclasses import asdict
from itertools import permutations

from anchors import (
    OVERLAP, ROOT, SETTINGS, SPAN, W012, Carriers, Catalogue, Filter, Placement,
    audit_menu, bindings_for, chart, count_types, direct_bindings, direct_types,
    full_body, inventory, packet, pattern, rank_types, tagged, verse_menu, write_receipt,
)
from paired import sources_from
from registration import draw_fresh


CASES = 24
MIN_AMBIGUOUS = 12


def load_previous(prefix, language, inputs):
    path = f"results/work/W114/{prefix}_{language}.json"
    return json.loads(W012.read_input(path, inputs))


def generated_pair(rows, carriers, alphabet, rng):
    hosts = carriers.support.pair(*(row.text for row in rows))
    assert hosts is not None
    names = tuple(chart(alphabet, rng) for _ in rows)
    return hosts, names


def evaluate(rows, hosts, names, filter_, fixed, random_rng, error_rng):
    observed, physical = packet(rows, hosts, names)
    menus, swapped = bindings_for(names, fixed, filter_.slots, random_rng, error_rng)
    streams = tuple(direct_types(full_body(row, host.text)) for row, host in zip(rows, hosts))
    assert physical == tuple(tuple(names[side][item] for item in types)
                             for side, types in enumerate(streams))
    wrong_side = swapped["side"]
    wrong_conflicts = not direct_bindings(streams[wrong_side][SPAN], observed[wrong_side],
                                        menus["swapped_one"][wrong_side])
    answers = filter_.run(observed, menus)
    assert set(answers["fixed_four"]) <= set(answers["fixed_two"]) <= set(answers["zero"])
    assert all(set(answers[name]) <= set(answers["zero"]) for name in menus)
    if rows[0].text == rows[1].text:
        truth = rows[0].text
        assert all(truth in answers[name] for name in SETTINGS if name != "swapped_one")
        if not wrong_conflicts:
            assert truth in answers["swapped_one"]
    return {
        "sources": tuple(map(asdict, rows)), "observed": observed,
        "generating_carriers": tuple(host.text for host in hosts),
        "generating_charts": tuple(tuple(mapping.values()) for mapping in names),
        "generating_bodies": physical, "bindings": menus,
        "swapped": {**swapped, "contradicts_generating_history": wrong_conflicts},
        "answers": answers,
    }


def history(language, full, stress, carrier, alphabet, filter_, fixed):
    stream = random.Random(stress["seed"])
    prior = {}
    for row in stress["contested"]:
        truth = Placement(**row["truth"])
        generated = generated_pair((truth, truth), carrier, alphabet, stream)
        if row["survivors"]["both"]:
            prior[truth] = generated
    regular = random.Random(114601 if language == "EN" else 114602)
    offset = 0 if language == "EN" else 100
    random_rng, error_rng = (random.Random(141006 + offset), random.Random(141007 + offset))
    results = []
    for case in full["cases"]:
        truth = Placement(**case["truth"])
        hosts, names = prior.pop(truth) if truth in prior else generated_pair(
            (truth, truth), carrier, alphabet, regular
        )
        result = evaluate((truth, truth), hosts, names, filter_, fixed, random_rng, error_rng)
        assert result["observed"] == tuple(map(tuple, case["observations"]))
        expected = {truth.text: case["truth_carrier_assignments"]}
        for rival in case["candidates"]:
            if rival["relation"] == "different_source":
                assert rival["carrier_assignments"] == 0
                continue
            if rival["carrier_assignments"]:
                expected[rival["sources"][0]["text"]] = rival["carrier_assignments"]
        replay = {text: answer["carrier_pairs"] for text, answer in result["answers"]["zero"].items()}
        assert replay == expected
        results.append(result)
    assert not prior
    return results


def collides(row, previous):
    return any(row.text == other.text or row.overlaps(other) for other in previous)


def excluded(language, placements, full, old_extension):
    offset = 0 if language == "EN" else 100
    first_words = [row for row in placements if row.rune >= 26 and row.word == 0]
    primary, _ = sources_from(first_words, random.Random(99001 + offset))
    registered, _ = draw_fresh(first_words, primary, random.Random(99401 + offset))
    histories = [Placement(**row["truth"]) for row in full["cases"]]
    old_fresh = [Placement(**row["truth"]) for row in old_extension["fresh"]["cases"]]
    old_candidates = {rival["text"] for case in full["cases"]
                      for candidate in case["candidates"] for rival in candidate["sources"]}
    return tuple(primary + registered + histories + old_fresh), old_candidates


class Controls:
    def __init__(self, catalogue, carriers):
        self.catalogue = catalogue
        self.carriers = carriers
        self.by_bin = {}

    def legal_pairs(self, group):
        viable = [row for row in group if self.carriers.support.for_source(row.text)]
        return tuple((left, right) for left, right in permutations(viable, 2)
                     if left.text[OVERLAP] != right.text[OVERLAP] and not left.overlaps(right)
                     and self.carriers.support.pair(left.text, right.text))

    def match(self, truth):
        group = self.catalogue.control_bin(truth)
        if len(group) < 3:
            return ()
        key = id(group)
        if key not in self.by_bin:
            self.by_bin[key] = self.legal_pairs(group)
        return tuple((a, b) for a, b in self.by_bin[key]
                     if a.text != truth.text and b.text != truth.text)


def census(language, placements, filter_, controls, previous, prior_texts):
    skipped = Counter()
    strata = defaultdict(list)
    eligible = []
    for truth in placements:
        if truth.rune < 26:
            continue
        skipped["later_placements"] += 1
        if truth.text in prior_texts or collides(truth, previous):
            skipped["historical_exclusion"] += 1
            continue
        hosts = filter_.carriers.support.pair(truth.text, truth.text)
        if hosts is None:
            skipped["no_legal_clean_pair"] += 1
            continue
        typed = tuple(tagged(full_body(truth, host.text))[SPAN] for host in hosts)
        pool = filter_.catalogue.tail_pool(typed)
        # A generating witness already proves viability when no other tail matches.
        candidates = filter_.baseline(typed) if len(pool) > 1 else pool
        assert truth.text in candidates
        supported = bool(controls.match(truth))
        ambiguous = len(candidates) > 1
        strata[ambiguous, supported].append(truth)
        eligible.append(truth)
    strata_totals = {}
    for key in ((True, True), (True, False), (False, True), (False, False)):
        rows = strata[key]
        strata_totals[f"{int(key[0])}{int(key[1])}"] = {
            "placements": len(rows), "distinct_texts": len({row.text for row in rows}),
            "first_word_starts": sum(row.word == 0 for row in rows),
        }
    return strata, {"language": language, "skipped": skipped, "eligible": len(eligible),
                    "eligible_distinct_texts": len({row.text for row in eligible}),
                    "strata_ambiguous_control": strata_totals}


def fresh(language, placements, alphabet, fixed, filter_, full, old_extension):
    offset = 0 if language == "EN" else 100
    roster_rng, match_rng, chart_rng, random_rng, error_rng = (
        random.Random(seed + offset) for seed in range(141001, 141006)
    )
    previous, prior_texts = excluded(language, placements, full, old_extension)
    controls = Controls(filter_.catalogue, filter_.carriers)
    strata, population = census(language, placements, filter_, controls, previous, prior_texts)
    all_eligible = [row for rows in strata.values() for row in rows]
    all_eligible.sort(key=lambda row: (row.rune, row.offset))
    roster_rng.shuffle(all_eligible)
    rank = {row: i for i, row in enumerate(all_eligible)}
    roster = []
    for key in ((True, True), (True, False), (False, True), (False, False)):
        for truth in sorted(strata[key], key=rank.__getitem__):
            if len(roster) == CASES:
                break
            if not collides(truth, roster):
                roster.append(truth)
    output = []
    for number, truth in enumerate(roster, 1):
        hosts, names = generated_pair((truth, truth), filter_.carriers, alphabet, chart_rng)
        copy = evaluate((truth, truth), hosts, names, filter_, fixed, random_rng, error_rng)
        pairs = controls.match(truth)
        task = {"slot": number, "truth": asdict(truth), "copy": copy, "control": None,
                "matched_placements": len(filter_.catalogue.control_bin(truth)),
                "matched_ordered_pairs": len(pairs), "matched_pair_draw_index": None}
        if pairs:
            draw = match_rng.randrange(len(pairs))
            sources = pairs[draw]
            hosts, names = generated_pair(sources, filter_.carriers, alphabet, chart_rng)
            task["control"] = evaluate(sources, hosts, names, filter_, fixed, random_rng, error_rng)
            task["matched_pair_draw_index"] = draw
            assert len({pattern(labels[OVERLAP]) for labels in task["control"]["observed"]}
                       | {pattern(tagged(truth.text)[OVERLAP])}) == 1
        output.append(task)
    output.extend({"slot": i, "truth": None, "control": None}
                  for i in range(len(roster) + 1, CASES + 1))
    return {"population": population, "roster": output}


def summarize(results, genuine):
    counts = {name: Counter(empty=0, singleton=0, ambiguous=0, truth_retained=0,
                           truth_singleton=0, ambiguous_to_truth=0)
              for name in SETTINGS}
    for result in results:
        truth = result["sources"][0]["text"] if genuine else None
        for name, answers in result["answers"].items():
            counts[name][("empty", "singleton")[len(answers)] if len(answers) < 2 else "ambiguous"] += 1
            counts[name]["truth_retained"] += truth in answers
            singleton = len(answers) == 1 and truth in answers
            counts[name]["truth_singleton"] += singleton
            counts[name]["ambiguous_to_truth"] += singleton and len(result["answers"]["zero"]) > 1
    return {"cases": len(results), "menus": counts,
            "swapped_actual_history_conflicts": sum(
                row["swapped"]["contradicts_generating_history"] for row in results
            )}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=("EN", "FI"))
    args = parser.parse_args()
    language = args.language
    clock, started = time.monotonic(), W012.utc()
    inputs = {}
    path = W012.CORPORA[language]
    placements, alphabet = verse_menu(language, path, inputs)
    audited, letters = audit_menu(language, ROOT / path)
    assert placements == audited and set(alphabet) == letters
    early = [row for row in placements if row.rune <= 25]
    frequencies = count_types(early)
    fixed = rank_types(frequencies)[:4]
    slots = inventory(alphabet)
    carrier = Carriers(early)
    filter_ = Filter(Catalogue(placements, audited), carrier, slots)
    full, stress, extension = (load_previous(name, language, inputs)
                               for name in ("full_source", "stress_census", "extension"))
    assert all(record["inputs"][path] == inputs[path] for record in (full, stress, extension))
    old = history(language, full, stress, carrier, alphabet, filter_, fixed)
    historical_ambiguous = [row for row in old if len(row["answers"]["zero"]) > 1]
    assert len(historical_ambiguous) == full["summary"]["truths_with_same_source_alternative_after"]
    old_report = {"full_diagnostics": len(old), "summary": summarize(historical_ambiguous, True),
                  "cases": old, "audit": dict(filter_.audit)}
    write_receipt(language, "historical", old_report)
    print(language, "historical", old_report["summary"], flush=True)
    report = fresh(language, placements, alphabet, fixed, filter_, full, extension)
    copies = summarize([row["copy"] for row in report["roster"] if row["truth"]], True)
    unrelated = summarize([row["control"] for row in report["roster"] if row["control"]], False)
    ambiguous = copies["menus"]["zero"]["ambiguous"]
    support = copies["cases"] == CASES and unrelated["cases"] == CASES and ambiguous >= MIN_AMBIGUOUS
    collapsed = copies["menus"]["fixed_four"]["ambiguous_to_truth"]
    grade = (4 * collapsed >= 3 * ambiguous
             and copies["menus"]["fixed_four"]["truth_retained"] == copies["cases"]
             and unrelated["menus"]["fixed_four"]["singleton"] <= 2)
    report.update(start=started, end=W012.utc(), seconds=time.monotonic() - clock, inputs=inputs,
                  dictionary_placements=len(placements), dictionary_texts=len(filter_.catalogue.locations),
                  early_placements=len(early), training_type_occurrences=sum(frequencies.values()),
                  fixed_types=fixed, frequency_ranks=[(item, frequencies[item])
                                                      for item in rank_types(frequencies)],
                  chart_inventory=slots, copy_summary=copies, unrelated_summary=unrelated,
                  qualification="PASS" if support and grade else "FAIL" if support else "UNCLEAR",
                  audit=dict(filter_.audit),
                  fresh_audit=dict(filter_.audit - Counter(old_report["audit"])))
    write_receipt(language, "fresh", report)
    print(language, report["qualification"], report["population"], copies, unrelated,
          report["audit"], report["seconds"], flush=True)


if __name__ == "__main__":
    main()
