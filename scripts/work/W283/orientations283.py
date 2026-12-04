"""Exhaust fully matched wrong donors in each registered W283 view."""

import argparse
import json
import random
import time
from collections import Counter
from itertools import chain, combinations

from census283 import Catalog, packed
from primary283 import (
    ANCHORS, CPU_CAP, OUT, READS, RESULTS, SEEDS, Capped, Menu, Placement, budget, chart,
    clock, encode, fingerprint, observation, overlaps_roster, read, used_truths, write,
)
from replay283 import Literal, binding, chart_inverse, direct_mask

ROLES = ("first", "middle", "third")
FIXED = ((0, 1, 3), (0, 1, 26), (0, 2, 13), (0, 2, 30), (1, 2, 14), (1, 2, 28))
ALL = tuple((a, b, site) for a, b in combinations(range(3), 2)
            for site in range(max(READS[a].start, READS[b].start), min(READS[a].stop, READS[b].stop)))
SETTINGS = ("zero", "original_six", "aligned_six", "all_aligned", "full_joint")


def types_in_views(streams):
    return tuple(chain.from_iterable(code[span] for code, span in zip(streams, READS)))


def competing(catalog, truth, role):
    pattern_key = catalog.readings[truth.text][role]
    packed_key = catalog.keys[truth.text][role]
    indexed = catalog.menu.index.indexes[role][pattern_key]
    independent = catalog.window_index[role][packed_key]
    assert indexed == independent
    expected = catalog.literal.windows[truth.text][role]
    for text in sorted(independent):
        area = READS[role]
        if text[area] == truth.text[area]:
            continue
        location = next((p for p in catalog.occurrences[text] if p.rune != truth.rune), None)
        if location is not None:
            assert binding(expected, catalog.literal.windows[text][role]) is not None
            yield location


def some_disagree(streams, coordinates):
    return any(streams[a][site] != streams[b][site] for a, b, site in coordinates)


def settings(catalog, base, expected_joint, observed):
    actual_six = direct_mask(observed[0], observed[2])
    recorded = types_in_views(observed)
    observed_joint = packed(recorded)
    return {
        "zero": base,
        "original_six": [text for text in base if catalog.reference[text][0] == actual_six],
        "aligned_six": [] if some_disagree(observed, FIXED) else base,
        "all_aligned": [] if some_disagree(observed, ALL) else base,
        "full_joint": [text for text in base if expected_joint[text] == observed_joint],
    }


def inverse_tags(tapes, literal):
    decoded = []
    for tape in tapes:
        inverse = chart_inverse(tape, literal.slot_codes)
        decoded.append(tuple(inverse[glyph] for glyph in tape["body_glyphs"][16:56]))
    return decoded


def verify(catalog, text, donor, role, choices, sources, carriers, rng):
    models = {only[0] for only in choices.values() if len(only) == 1}
    if not models:
        return None, 0
    menu, literal = catalog.menu, catalog.literal
    names = tuple(chart(menu.alphabet, rng) for _ in READS)
    actual = encode(sources, carriers, names)
    views = observation(actual)
    original_fixed = literal.audit(sources, actual, views, ANCHORS)
    observed_tags = inverse_tags(actual, literal)
    observed = types_in_views(observed_tags)
    assert original_fixed == direct_mask(observed_tags[0], observed_tags[2])
    for stage, coordinates in (("aligned_six", FIXED), ("all_aligned", ALL)):
        assert choices[stage] == ([] if some_disagree(observed_tags, coordinates) else choices["zero"])
    fits = {}
    for name in sorted(models):
        bodies = literal.render(name, views)
        fixed_profile = literal.audit((name,) * 3, bodies, views, ANCHORS)
        assert (name in choices["original_six"]) == (fixed_profile == original_fixed)
        fitted = types_in_views(inverse_tags(bodies, literal))
        pairwise = all((observed[i] == observed[j]) == (fitted[i] == fitted[j])
                       for i in range(len(fitted)) for j in range(i))
        assert pairwise == (name in choices["full_joint"])
        fits[name] = bodies
    return {"role": ROLES[role], "truth": vars(text), "donor": vars(donor), "answers": choices,
            "generating": actual, "fitted": fits}, 3 * (1 + len(fits))


def loop(truth, catalog, rng, file):
    counters = {role: Counter() for role in ROLES}
    example = {}
    base = catalog.old_third(catalog.old_choices(truth.text), truth.text)
    assert truth.text in base
    lookup = catalog.literal.codes
    joined = {text: packed(types_in_views((lookup[text],) * 3)) for text in base}
    assert not some_disagree((lookup[truth.text],) * 3, ALL)
    for i, role in enumerate(ROLES):
        count = counters[role]
        other_visible = {site for other, span in enumerate(READS) if other != i
                         for site in range(span.start, span.stop)}
        for donor in competing(catalog, truth, i):
            sources = [truth.text] * len(ROLES)
            sources[i] = donor.text
            hosts = catalog.menu.hosts.assign(sources)
            assert bool(hosts) == catalog.mixed_legal(truth.text, donor.text)
            if hosts is None:
                continue
            count["supported_truth_donor_pairs"] += 1
            streams = [lookup[text] for text in sources]
            picks = settings(catalog, base, joined, streams)
            registered = range(READS[i].start, READS[i].stop)
            literal_differences = {p for p in registered if truth.text[p] != donor.text[p]}
            assert literal_differences
            if not (literal_differences & other_visible):
                count["literal_disagreement_only_outside_overlap"] += 1
                if some_disagree(streams, ALL):
                    count["outside_only_but_tag_disagreement_in_overlap"] += 1
                elif len(picks["full_joint"]) == 1:
                    count["outside_only_full_joint_false_singleton"] += 1
            for stage in SETTINGS:
                returned = picks[stage]
                count[f"{stage}_singletons"] += len(returned) == 1
                count[f"{stage}_returned_unchanged_source"] += returned == [truth.text]
                count[f"{stage}_eliminated_baseline"] += len(base) == 1 and not returned
                count[f"{stage}_created_singleton"] += len(base) > 1 and len(returned) == 1
                count[f"{stage}_confirmed_baseline_singletons"] += len(base) == 1 and len(returned) == 1
            record, checked = verify(catalog, truth, donor, i, picks, sources, hosts, rng)
            count["whole_body_replays"] += checked
            if record is not None:
                file.write(json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n")
                if len(picks["full_joint"]) == 1:
                    example.setdefault(f"{role}_survives_full_joint", record)
                if len(base) == 1 and not picks["aligned_six"]:
                    example.setdefault(f"{role}_rejected_aligned_six", record)
        count["supported_truth_starts"] += bool(count["supported_truth_donor_pairs"])
    return counters, example


def run(language):
    start, begun = clock(), time.process_time()
    menu = Menu(language)
    inputs = dict(menu.inputs)
    prior = used_truths(language, menu, inputs)
    literal = Literal(language, menu)
    catalog = Catalog(menu, literal, prior)
    path = OUT / f"answers_{language}.json"
    assert fingerprint(path) == read(RESULTS / f"primary_{language}.json")["answers_digest"]
    fresh = tuple(Placement(**row["truth"]) for row in read(path)["answers"].values())
    valid = [row for row in menu.long if row.rune >= 26 and row.word == 0 and row.text in menu.legal
             and not overlaps_roster(row, (*prior, *fresh))]
    assert len(valid) == read(RESULTS / f"census_{language}.json")["candidates"]
    seed = SEEDS[language] + 9
    rng = random.Random(seed)
    totals, capped, examples = {role: Counter() for role in ROLES}, [], {}
    evidence = OUT / f"orientations_{language}.jsonl"
    with evidence.open("w", encoding="utf-8") as file:
        for row in valid:
            try:
                with budget(CPU_CAP):
                    counts, sample = loop(row, catalog, rng, file)
            except Capped:
                capped.append((row.rune, row.offset))
                continue
            for role in ROLES:
                totals[role].update(counts[role])
            for name, packet in sample.items():
                examples.setdefault(name, packet)
    if not capped:
        old = read(RESULTS / f"middle_{language}.json")["counts"]
        assert totals["middle"]["supported_truth_donor_pairs"] == old["donor_trials"]
        assert totals["middle"]["zero_singletons"] == old["zero_false_singletons"]
        assert totals["middle"]["original_six_singletons"] == old["six_false_singletons"]
        assert totals["middle"]["all_aligned_singletons"] == old["middle_all_false_singletons"]
    write(RESULTS / f"orientations_{language}.json", {
        "language": language, "start": start, "end": clock(), "process_cpu_seconds": time.process_time() - begun,
        "candidate_truth_starts": len(valid), "capped": capped, "totals": totals, "inputs": inputs,
        "fixed_aligned_coordinates": FIXED, "all_aligned_coordinate_count": len(ALL), "seed": seed,
        "witness_stream": fingerprint(evidence), "example_keys": sorted(examples),
        "protocol": fingerprint(OUT / "protocol_followup_9.md"),
    })
    write(OUT / f"orientations_examples_{language}.json", examples)
    print(language, totals, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=tuple(SEEDS))
    run(parser.parse_args().language)
