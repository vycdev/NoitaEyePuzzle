"""Move the matched wrong donor to the W283 chart with no anchor."""

import argparse
import json
import random
import time
from collections import Counter

from census283 import CROSS, Catalog, profiles
from primary283 import (
    CPU_CAP, OUT, READS, RESULTS, SEEDS, Capped, Menu, Placement, budget, chart,
    clock, encode, fingerprint, observation, overlaps_roster, read, used_truths, write,
)
from replay283 import Literal, binding, chart_inverse

ALIGNED = (2, 4, 8, 14, 20, 26)
RIGHT = READS[1]
METRICS = ("zero", "two", "six", "full_cross", "middle_two", "middle_six", "middle_all",
           "both_two", "both_six")


def independent_donor_pool(catalog, truth):
    menu = catalog.menu
    names = catalog.readings[truth.text][1]
    packed = catalog.keys[truth.text][1]
    original = truth.text[RIGHT]
    indexed = menu.index.indexes[1][names]
    independently = catalog.window_index[1][packed]
    assert indexed == independently
    output = []
    for text in sorted(independently):
        if text[RIGHT] != original:
            location = next((p for p in catalog.occurrences[text] if p.rune != truth.rune), None)
            if location is not None:
                lhs = catalog.literal.windows[truth.text][1]
                rhs = catalog.literal.windows[text][1]
                assert binding(lhs, rhs) is not None
                output.append(location)
    return output


def alone(sets, truth, donor, catalog, carriers, rng):
    selected = {text for items in sets.values() if len(items) == 1 for text in items}
    if not selected:
        return None
    literal = catalog.literal
    names = tuple(chart(catalog.menu.alphabet, rng) for _ in READS)
    sources = (truth.text, donor.text, truth.text)
    generated = encode(sources, carriers, names)
    views = observation(generated)
    assert literal.audit(sources, generated, views, CROSS) == catalog.reference[truth.text][3]
    specified = set()
    a, b, _ = generated
    inv_a, inv_b = (chart_inverse(role, literal.slot_codes) for role in (a, b))
    for i in range(RIGHT.start, RIGHT.stop):
        if inv_a[a["body_glyphs"][16 + i]] != inv_b[b["body_glyphs"][16 + i]]:
            specified.add(i)
    verified = {i for i in range(RIGHT.start, RIGHT.stop)
                if literal.codes[truth.text][i] != literal.codes[donor.text][i]}
    assert specified == verified and specified
    for setting, allowed, base in (("middle_two", set(ALIGNED[:2]), "zero"),
                                   ("middle_six", set(ALIGNED), "zero"),
                                   ("middle_all", set(range(2, 30)), "zero"),
                                   ("both_two", set(ALIGNED[:2]), "six"),
                                   ("both_six", set(ALIGNED), "six")):
        assert sets[setting] == ([] if specified & allowed else sets[base])
    fits = {}
    for text in sorted(selected):
        bodies = literal.render(text, views)
        fitted_cross = literal.audit((text,) * 3, bodies, views, CROSS)
        assert fitted_cross == catalog.reference[text][3]
        assert (fitted_cross == catalog.reference[truth.text][3]) == (text in sets["full_cross"])
        fits[text] = bodies
    return {"truth": vars(truth), "middle_donor": vars(donor), "generated": generated,
            "candidates": sets, "fitted": fits, "mismatched_positions": sorted(specified)}


def case(catalog, truth, rng, evidence):
    literal = catalog.literal
    base = catalog.old_third(catalog.old_choices(truth.text), truth.text)
    reference = catalog.reference[truth.text]
    typed = literal.codes[truth.text]
    options = {
        "zero": base,
        "two": [text for text in base if catalog.reference[text][0] & 3 == reference[0] & 3],
        "six": [text for text in base if catalog.reference[text][0] == reference[0]],
        "full_cross": [text for text in base if catalog.reference[text][3] == reference[3]],
    }
    assert all(truth.text in choices for choices in options.values())
    counts, records, timing = Counter(), [], Counter()
    for donor in independent_donor_pool(catalog, truth):
        carriers = catalog.menu.hosts.assign((truth.text, donor.text, truth.text))
        assert bool(carriers) == catalog.mixed_legal(truth.text, donor.text)
        if carriers is None:
            continue
        different = literal.codes[donor.text]
        mismatches = {i for i in range(2, 30) if typed[i] != different[i]}
        lexical = {i for i in range(2, 30) if truth.text[i] != donor.text[i]}
        assert lexical and lexical <= mismatches
        timing["tag_before_letter"] += min(mismatches) < min(lexical)
        timing["tag_same_position_as_letter"] += min(mismatches) == min(lexical)
        timing["tag_after_letter"] += min(mismatches) > min(lexical)
        assert profiles(typed, typed) == reference
        settings = {**options,
                    "middle_two": [] if set(ALIGNED[:2]) & mismatches else options["zero"],
                    "middle_six": [] if set(ALIGNED) & mismatches else options["zero"],
                    "middle_all": [],
                    "both_two": [] if set(ALIGNED[:2]) & mismatches else options["six"],
                    "both_six": [] if set(ALIGNED) & mismatches else options["six"]}
        counts["donor_trials"] += 1
        for key in METRICS:
            counts[f"{key}_false_singletons"] += len(settings[key]) == 1
            counts[f"{key}_eliminated_baseline"] += len(base) == 1 and not settings[key]
            counts[f"{key}_new_singletons"] += len(base) > 1 and len(settings[key]) == 1
        witness = alone(settings, truth, donor, catalog, carriers, rng)
        if witness is not None:
            evidence.write(json.dumps(witness, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n")
            counts["witness_records"] += 1
            counts["replayed_bodies"] += 3 * (1 + len(witness["fitted"]))
            if len(records) < 3:
                records.append(witness)
    return counts, records, timing


def run(language):
    start, begun = clock(), time.process_time()
    menu = Menu(language)
    inputs = dict(menu.inputs)
    prior = used_truths(language, menu, inputs)
    manifest_path = OUT / f"answers_{language}.json"
    assert fingerprint(manifest_path) == read(RESULTS / f"primary_{language}.json")["answers_digest"]
    fresh = tuple(Placement(**row["truth"]) for row in read(manifest_path)["answers"].values())
    legal = Literal(language, menu)
    catalog = Catalog(menu, legal, prior)
    truths = [row for row in menu.long if row.rune >= 26 and row.word == 0 and row.text in menu.legal
              and not overlaps_roster(row, (*prior, *fresh))]
    assert len(truths) == read(RESULTS / f"census_{language}.json")["candidates"]
    seed = SEEDS[language] + 6
    rng = random.Random(seed)
    totals, alignment = Counter(), Counter()
    capped, examples = [], {}
    longest = 0.0
    path = OUT / f"middle_witnesses_{language}.jsonl"
    with path.open("w", encoding="utf-8") as evidence:
        for truth in truths:
            t0 = time.process_time()
            try:
                with budget(CPU_CAP):
                    counts, example_set, timing = case(catalog, truth, rng, evidence)
            except Capped:
                capped.append((truth.rune, truth.offset))
                continue
            longest = max(longest, time.process_time() - t0)
            totals.update(counts)
            alignment.update(timing)
            totals["supported_starts"] += counts["donor_trials"] > 0
            for witness in example_set:
                for setting, strings in witness["candidates"].items():
                    if len(strings) == 1:
                        examples.setdefault(f"{setting}_survives", witness)
                    if len(witness["candidates"]["zero"]) == 1 and not strings:
                        examples.setdefault(f"{setting}_eliminates", witness)
    report = {
        "language": language, "start": start, "end": clock(), "inputs": inputs,
        "process_cpu_seconds": time.process_time() - begun, "maximum_case_cpu_seconds": longest,
        "start_menu": len(truths), "capped": capped, "seed": seed,
        "counts": totals, "ordering_of_letter_and_tag_conflict": alignment,
        "protocol": fingerprint(OUT / "protocol_followup_4.md"),
        "candidates_witnessed": fingerprint(path), "example_keys": sorted(examples),
    }
    write(RESULTS / f"middle_{language}.json", report)
    write(OUT / f"middle_examples_{language}.json", examples)
    print(language, totals, alignment, report["process_cpu_seconds"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=tuple(SEEDS))
    run(parser.parse_args().language)
