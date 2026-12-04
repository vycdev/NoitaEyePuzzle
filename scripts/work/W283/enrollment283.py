"""Reproduce the W283 draw and bound access to six eliminated false calls."""

import argparse
import json
import random
import time
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from math import comb, prod

from census283 import Catalog, Witnesses, control_settings, profiles
from primary283 import (
    ANCHORS, ARMS, ATTEMPTS, CASES, CPU_CAP, OUT, RESULTS, SEEDS, Capped, Menu, Placement,
    budget, clock, fingerprint, overlaps_roster, read, used_truths, write,
)
from replay283 import Literal

PREFIXES = (512, 768, 1024, 1536, 2048, CASES * ATTEMPTS)
REQUIRED_ELIMINATIONS = 6


def key(row):
    return row.rune, row.offset


def observed_effect(truth, donor, arm):
    return (*key(truth), *key(donor), arm)


def prior_effects(language):
    path = OUT / f"baseline_disagreements_{language}.json"
    assert fingerprint(path) == read(RESULTS / f"census_{language}.json")["disagreement_stream"]
    return {(r["rune"], r["offset"], r["donor_rune"], r["donor_offset"], arm):
            r["fixed_disagreements"]
            for r in read(path) for arm in r["arms"] if arm in ("strict_overlap", "removed")}


def verify_draw(language, queue, legal, menu, manifest, pools):
    seed = SEEDS[language]
    r_sources, r_donors, r_charts, r_permute, r_order = (random.Random(seed + i) for i in range(5))
    r_sources.shuffle(queue)
    answers = manifest["answers"]
    packets = read(OUT / f"packets_{language}.json")
    assert fingerprint(OUT / f"packets_{language}.json") == read(RESULTS / f"seal_{language}.json")["packets"]
    drawn, role_ids = [], []
    cursor = 0
    counts = Counter()
    for ticket in range(1, CASES + 1):
        begin = cursor
        seen = next((pos for pos in range(cursor, min(len(queue), cursor + ATTEMPTS))
                     if key(queue[pos]) in legal and not overlaps_roster(queue[pos], drawn)), None)
        if seen is None:
            cursor = min(len(queue), cursor + ATTEMPTS)
            assert str(ticket) not in answers
            continue
        truth, cursor = queue[seen], seen + 1
        record = answers[str(ticket)]
        assert vars(truth) == record["truth"]
        counts["matched_source_draws"] += 1
        counters = manifest["trials"][str(ticket)]
        assert counters["starts_tried"] == cursor - begin
        source_donors = pools[key(truth)]
        assert len(source_donors) == counters["distinct_donor_pool"]
        donor = source_donors[r_donors.randrange(len(source_donors))]
        assert vars(donor) == record["donor"]
        counts["matched_donor_draws"] += 1
        slots = range(len(menu.slots))
        arrays = [r_charts.sample(slots, len(slots)) for _ in range(4)]
        assert arrays[:3] == [role["chart_in_inventory_order"] for role in record["intact"]]
        assert [*arrays[:2], arrays[3]] == [role["chart_in_inventory_order"] for role in record["replaced"]]
        counts["matched_independent_charts"] += len(arrays)
        drawn.append(truth)
        role_ids.append([record["ids"][arm] for arm in ARMS])
    assert len(drawn) == len(answers)
    for column in zip(*role_ids):
        calculated = dict.fromkeys(column, 0)
        for i in range(len(ANCHORS)):
            bits = [(packets[name]["actual"] >> i) & 1 for name in column]
            r_permute.shuffle(bits)
            for name, bit in zip(column, bits):
                calculated[name] |= bit << i
        assert calculated == {name: packets[name]["permuted"] for name in column}
        counts["matched_permuted_vectors"] += len(column)
    locations = [(i, arm) for i in range(len(drawn)) for arm in range(len(ARMS))]
    r_order.shuffle(locations)
    for n, (i, arm) in enumerate(locations, 1):
        assert f"{language}-{n:03}" == role_ids[i][arm]
        counts["matched_packet_order"] += 1
    counts["starts_scanned"] = cursor
    return counts


def max_blocked(rows):
    runes, identical = defaultdict(list), defaultdict(list)
    for row in rows:
        runes[row.rune].append(row.offset)
        identical[row.text].append(row)
    assert all(offsets == sorted(offsets) for offsets in runes.values())
    values = []
    for row in rows:
        offsets = runes[row.rune]
        nearby = bisect_left(offsets, row.offset + 40) - bisect_right(offsets, row.offset - 40)
        duplicates_elsewhere = sum(other.rune != row.rune or abs(other.offset - row.offset) >= 40
                                   for other in identical[row.text])
        values.append(nearby + duplicates_elsewhere)
    most = max(values, default=0)
    for i, count in enumerate(values):
        if count == most or i % 257 == 0:
            assert count == sum(overlaps_roster(other, (rows[i],)) for other in rows)
    return most


def census(language):
    start, begun = clock(), time.process_time()
    menu = Menu(language)
    inputs = dict(menu.inputs)
    prior = used_truths(language, menu, inputs)
    literal = Literal(language, menu)
    catalog = Catalog(menu, literal, prior)
    expected = prior_effects(language)
    found = {}
    manifest_path = OUT / f"answers_{language}.json"
    assert fingerprint(manifest_path) == read(RESULTS / f"primary_{language}.json")["answers_digest"]
    manifest = read(manifest_path)
    roster = tuple(Placement(**row["truth"]) for row in manifest["answers"].values())
    roster_locations = {key(row) for row in roster}
    draws = {}
    raw = [row for row in menu.long if row.rune >= 26 and row.word == 0]
    examined, site_records, timed_out = {}, [], []
    counts = Counter()
    seed = SEEDS[language] + 8
    rng = random.Random(seed)
    output = OUT / f"enrollment_witnesses_{language}.jsonl"
    with output.open("wb") as file:
        witnesses = Witnesses(catalog, rng, file)
        for row in raw:
            if row.text not in menu.legal or overlaps_roster(row, prior):
                continue
            try:
                with budget(CPU_CAP):
                    options = list(catalog.donors.legal_matches(row))
                    entry = calibrate(row, options, catalog, witnesses, roster, expected, found)
            except Capped:
                timed_out.append(key(row))
                continue
            if key(row) in roster_locations:
                draws[key(row)] = [donor for donor, _ in options]
            counts["candidate_legal_starts"] += 1
            counts["matched_donor_pairs"] += len(options)
            if options:
                examined[key(row)] = row
                if entry["donor_false"] or entry["removed_false"]:
                    site_records.append(entry)
            elif entry["removed_false"]:
                counts["removal_false_but_no_donor"] += 1
    if not timed_out:
        assert expected == found
    report = {
        "language": language, "start": start, "end": clock(), "process_cpu_seconds": time.process_time() - begun,
        "raw_start_count": len(raw), "eligible_starts": len(examined), "max_blocked_by_one_truth": max_blocked(list(examined.values())),
        "matched_controls": counts, "site_records": site_records, "timed_out": timed_out,
        "prior_false_singleton_records_replayed": len(found), "fresh_false_singleton_witnesses": witnesses.counts,
        "witness_stream": fingerprint(output), "inputs": inputs, "seed": seed,
        "protocol": fingerprint(OUT / "protocol_followup_6.md"),
    }
    if not timed_out:
        report["seeded_draw_replay"] = verify_draw(language, raw, examined, menu, manifest, draws)
    write(RESULTS / f"enrollment_{language}.json", report)
    print(language, report["eligible_starts"], "eligible starts,", len(site_records), "with a false-control opportunity",
          "after", report["process_cpu_seconds"], "seconds", flush=True)


def calibrate(row, options, cat, witnesses, roster, expected, found):
    known_roster = not overlaps_roster(row, roster)
    old = cat.old_choices(row.text)
    base = cat.old_third(old, row.text)
    left = cat.literal.codes[row.text]
    keep_signature = cat.reference[row.text]
    remove = [text for text in base if text != row.text
              and any(p.rune != row.rune for p in cat.menu.index.occurrences[text])]
    removed = len(remove) == 1
    removed_bits = cat.reference[remove[0]][0] ^ keep_signature[0] if removed else 0
    if removed:
        index = observed_effect(row, row, "removed")
        if known_roster:
            assert expected[index] == removed_bits
            found[index] = removed_bits
        else:
            homes = cat.menu.hosts.assign((row.text,) * 3)
            witnesses.verify(row, row, homes, control_settings(base, keep_signature, cat.reference),
                             control_settings(remove, keep_signature, cat.reference), keep_signature, ("removed",))
    roster_counts = Counter()
    partitions = cat.possible(old)
    for donor, homes in options:
        match = partitions.get(cat.keys[donor.text][2], ())
        if len(match) != 1:
            continue
        certified = cat.old_third(old, donor.text)
        assert certified == list(match)
        sig = profiles(left, cat.literal.codes[donor.text])
        diff = sig[0] ^ cat.reference[certified[0]][0]
        roster_counts["donor_false"] += 1
        roster_counts["donor_eliminated"] += bool(diff)
        if known_roster:
            index = observed_effect(row, donor, "strict_overlap")
            assert expected[index] == diff
            found[index] = diff
        else:
            selection = control_settings(certified, sig, cat.reference)
            witnesses.verify(row, donor, homes, selection, {}, sig, ("strict_overlap",))
    return {
        "truth": vars(row), "donor_count": len(options), "removed_false": removed,
        "removed_eliminated": bool(removed_bits), "donor_false": roster_counts["donor_false"],
        "donor_eliminated": roster_counts["donor_eliminated"],
    }


def hypergeom_lower(population, eligible, draws, limit):
    low, high = max(0, draws - (population - eligible)), min(limit, eligible, draws)
    if low > high:
        return Fraction(0)
    term = comb(eligible, low) * comb(population - eligible, draws - low)
    by_recurrence = term
    for x in range(low, high):
        dividend = term * (eligible - x) * (draws - x)
        divisor = (x + 1) * (population - eligible - draws + x + 1)
        term, remainder = divmod(dividend, divisor)
        assert remainder == 0
        by_recurrence += term
    direct = sum(comb(eligible, x) * comb(population - eligible, draws - x) for x in range(low, high + 1))
    assert direct == by_recurrence
    return Fraction(direct, comb(population, draws))


def enrolled_bound(edition, number):
    if not number:
        return Fraction(1), None
    total, eligible = edition["raw_start_count"], edition["eligible_starts"]
    limit = (CASES - 1) * edition["max_blocked_by_one_truth"]
    choices = []
    for size in PREFIXES:
        end = min(total, size)
        prefix = Fraction(comb(end, number), comb(total, number))
        assert prefix == Fraction(prod(end - i for i in range(number)), prod(total - i for i in range(number)))
        tail = Fraction(0) if size == PREFIXES[-1] else hypergeom_lower(total, eligible, end, limit)
        choices.append((min(prefix + tail, 1), size))
    return min(choices)


def analyze():
    begun = clock()
    editions = {lang: read(RESULTS / f"enrollment_{lang}.json") for lang in SEEDS}
    assert not any(row["timed_out"] for row in editions.values())
    events = []
    for language, report in editions.items():
        for entry in report["site_records"]:
            truth = Placement(**entry["truth"])
            if entry["removed_eliminated"]:
                events.append((language, truth, "removed", Fraction(1)))
            if entry["donor_eliminated"]:
                events.append((language, truth, "donor", Fraction(entry["donor_eliminated"], entry["donor_count"])))
    output, retries = [], {}
    bound, donor_bound = Fraction(0), Fraction(0)
    for joint in combinations(events, REQUIRED_ELIMINATIONS):
        locations = {lang: {row for code, row, _, _ in joint if code == lang} for lang in editions}
        if any(any(overlaps_roster(a, (b,)) for a, b in combinations(rows, 2)) for rows in locations.values()):
            continue
        event_probability = prod(probability for _, _, _, probability in joint)
        enrollment = Fraction(1)
        sizes = {}
        for lang, rows in locations.items():
            cache_key = lang, len(rows)
            if cache_key not in retries:
                retries[cache_key] = enrolled_bound(editions[lang], len(rows))
            upper, sizes[lang] = retries[cache_key]
            enrollment *= upper
        donor_bound += event_probability
        bound += enrollment * event_probability
        output.append({"events": [(lang, *key(row), arm, str(prob)) for lang, row, arm, prob in joint],
                       "prefixes": sizes, "upper_enrollment_probability": float(enrollment),
                       "conditional_donor_draw_probability": str(event_probability),
                       "joint_upper_bound": float(enrollment * event_probability)})
    result = {
        "start": begun, "end": clock(), "necessary_eliminations": REQUIRED_ELIMINATIONS,
        "potential_events": len(events), "compatible_combinations": len(output),
        "upper_bound_on_pass_with_donor_chance_only": float(min(1, donor_bound)),
        "upper_bound_on_pass_with_enrollment": float(min(1, bound)), "combination_bounds": output,
        "protocol": fingerprint(OUT / "protocol_followup_6.md"),
    }
    write(RESULTS / "enrollment_bound.json", result)
    print(result, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("edition", choices=(*SEEDS, "analyze"))
    edition = parser.parse_args().edition
    analyze() if edition == "analyze" else census(edition)
