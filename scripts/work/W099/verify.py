"""Reproduce the serialized primary screen through independent corpus and key routes."""

import ast
import hashlib
import itertools
import json
import random
import time
from collections import Counter, defaultdict
from dataclasses import asdict
from functools import lru_cache

from model import HERE, NOTE, RESULTS, ROOT, W012, WINDOWS, digest_text, write_receipt
from audit import audit_menu, direct_types, induced_bijection
from corpus_census import pair_bits

RECEIPTS = ("primary", "census", "exact_nulls", "free_tags", "registration",
            "strict_nulls", "body_support", "one_edit", "known_overlap", "table_bank",
            "false_copies", "overlap_strata", "clean_false_copies")


def load_run(name):
    return json.loads((RESULTS / f"{name}.json").read_text(encoding="utf-8"))


def seed_for(language):
    return 99001 if language == "EN" else 99101


def context_and_copies(states, early, source_list, recorded):
    rng_carrier, rng_alternate = states[1], states[4]
    original = asdict(source_list[0])
    assert recorded["source"] == original
    for tries in range(1, 10_001):
        pair = tuple(early[int(rng_carrier.random() * len(early))] for _ in range(2))
        if pair[0].text[14:16] != pair[1].text[14:16] and pair[0].text[16:] != pair[1].text[16:]:
            break
    else:
        raise AssertionError("Carrier draw did not complete")
    assert tries == recorded["carrier_attempt"]
    assert [asdict(row) for row in pair] == recorded["carriers"]
    left, right = source_list[1:]
    for tries in range(1, 10_001):
        other = left[rng_alternate.randrange(len(left))], right[rng_alternate.randrange(len(right))]
        texts = {original["text"], *(row.text for row in other)}
        if len(texts) == 3 and not other[0].overlaps(other[1]):
            break
    else:
        raise AssertionError("Different-source draw did not complete")
    assert tries == recorded["matched_attempt"]
    assert [asdict(row) for row in other] == recorded["matched_sources"]
    return pair, other


def publication_pair(sources, carriers, names, right_offset, iid):
    windows = []
    for i, (row, host, chart) in enumerate(zip(sources, carriers, names)):
        text = host.text[:16] + row.text + host.text[16:]
        tagged = (tuple((letter, iid.randrange(3)) for letter in text)
                  if iid is not None else direct_types(text))
        full = tuple(chart[pair] for pair in tagged)
        start, width = (18, 26) if i == 0 else (16 + right_offset, 24)
        windows.append(full[start:start + width])
    return windows


def independently_index(rows):
    names = {row.text: None for row in rows}
    marginals = defaultdict(list), defaultdict(list)
    paired = defaultdict(list)
    richness = {}
    for text in names:
        types = direct_types(text)
        pieces = types[2:28], types[6:30]
        keys = tuple(pair_bits(piece) for piece in pieces)
        richness[text] = tuple(len(set(piece)) for piece in pieces)
        paired[keys].append(text)
        for side, key in enumerate(keys):
            marginals[side][key].append(text)
    return marginals, paired, richness


def verify_primary(language, original):
    rows, letters = audit_menu(language, ROOT / W012.CORPORA[language])
    assert len(rows) == original["verse_placements"]
    assert letters == set(original["alphabet"])
    marginals, joint, richness = independently_index(rows)
    assert len(richness) == original["candidate_strings"]
    assert len(joint) == original["joint_partitions"]
    late = [row for row in rows if row.rune >= 26 and row.word == 0]
    early = [row for row in rows if row.rune <= 25]
    slots = [(letter, tag) for letter in W012.ALPHABET if letter in letters for tag in range(3)]
    assert len(slots) == original["legal_chart_size"]
    by_richness = defaultdict(list), defaultdict(list)
    for row in rows:
        for pool, n in zip(by_richness, richness[row.text]):
            pool[n].append(row)
    streams = [random.Random(seed) for seed in range(seed_for(language), seed_for(language) + 5)]
    seen_sources = []
    for attempt in range(1, 10_001):
        candidate = late[streams[0].randrange(len(late))]
        if all(not candidate.overlaps(row) and candidate.text != row.text for row in seen_sources):
            seen_sources.append(candidate)
            if len(seen_sources) == 24:
                break
    else:
        raise AssertionError("Plant draw did not complete")
    assert attempt == original["source_attempts"]
    match_checks = 0
    for row, recorded in zip(seen_sources, original["cases"]):
        left, right = (pool[n] for pool, n in zip(by_richness, richness[row.text]))
        carriers, replacements = context_and_copies(streams, early, (row, left, right), recorded)
        charts = [dict(zip(slots, streams[2].sample(range(len(slots)), len(slots)))) for _ in range(2)]
        bodies = (row, row)
        packets = {
            "copy": publication_pair(bodies, carriers, charts, 6, None),
            "independent_tags": publication_pair(bodies, carriers, charts, 6, streams[3]),
            "matched_sources": publication_pair(replacements, carriers, charts, 6, None),
            "displaced": publication_pair(bodies, carriers, charts, 7, None),
        }
        for arm, windows in packets.items():
            saved = recorded["arms"][arm]
            assert tuple(tuple(window) for window in saved["glyphs"]) == tuple(windows)
            keys = tuple(pair_bits(window) for window in windows)
            sides = [index.get(key, ()) for index, key in zip(marginals, keys)]
            matches = joint.get(keys, ())
            assert set(sides[0]) & set(sides[1]) == set(matches)
            assert saved["joint_digest"] == digest_text("\n".join(sorted(matches)))
            assert saved["richness"] == [len(set(window)) for window in windows]
            assert saved["window_counts"] == [len(hits) for hits in sides]
            assert saved["joint_count"] == len(matches)
            assert saved["original_retained"] == (row.text in matches)
            assert saved["overlap_agrees"] == (induced_bijection(windows[0][4:], windows[1][:22])
                                               is not None)
            assert saved["singleton"] == (matches[0] if len(matches) == 1 else None)
            match_checks += 1
    return rows, {
        "queries_exactly_replayed": match_checks, "cipher_glyphs": match_checks * 50,
        "seeded_source_carrier_match_charts_tags_replay": True,
    }


def shape_and_no_double(types):
    return tuple(sorted(Counter(types).values(), reverse=True)), all(
        a != b for a, b in zip(types, types[1:])
    )


def check_missing(strict, rows):
    unsupported = [r for r in strict["cases"]
                   if not r["same_edition"]["other_sources"]["denominator"]]
    if not unsupported:
        return []
    wanted = defaultdict(list), defaultdict(list)
    for case in unsupported:
        types = direct_types(case["text"])
        for side, span in enumerate(WINDOWS):
            target = shape_and_no_double(types[span])
            assert target[1]
            wanted[side].setdefault(target, [])
    for row in rows:
        types = direct_types(row.text)
        for span, pools in zip(WINDOWS, wanted):
            test = shape_and_no_double(types[span])
            if test in pools:
                pools[test].append(row)
    summary = []
    for case in unsupported:
        types = direct_types(case["text"])
        left, right = [
            [row for row in pools[shape_and_no_double(types[span])] if row.text != case["text"]]
            for pools, span in zip(wanted, WINDOWS)
        ]
        assert not any(a.text != b.text and not a.overlaps(b) for a in left for b in right)
        summary.append({"line": case["line"], "rune": case["rune"], "text": case["text"],
                        "left_pool": len(left), "right_pool": len(right)})
    return summary


def remove_one(values, target):
    spot = values.index(target)
    return values[:spot] + values[spot + 1:]


@lru_cache(maxsize=None)
def attachment_count(exterior, repeat_sizes, target):
    """Assign whole exterior blocks to old classes, or give each its own name."""
    if not exterior:
        return int(repeat_sizes == target)
    now, remaining = exterior[0], exterior[1:]
    total = 0
    if now in target:
        total += attachment_count(remaining, repeat_sizes, remove_one(target, now))
    for size, names in Counter(repeat_sizes).items():
        if size + now in target:
            total += names * attachment_count(
                remaining, remove_one(repeat_sizes, size), remove_one(target, size + now),
            )
    return total


def exterior_partition_count(common, target, clean, side):
    outside_cells = (4, 2)[side]
    sizes = Counter(common)
    untouched = tuple(sorted(sizes.values(), reverse=True))
    adjoining_size = sizes[common[0 if side == 0 else -1]]
    common_clean = all(a != b for a, b in zip(common, common[1:]))
    unrestricted = proper = 0
    for assignments in itertools.product(range(outside_cells), repeat=outside_cells):
        order = tuple(dict.fromkeys(assignments))
        if order != tuple(range(len(order))):
            continue
        outside = Counter(assignments)
        total = attachment_count(tuple(outside.values()), untouched, target)
        unrestricted += total
        if common_clean and all(a != b for a, b in zip(assignments, assignments[1:])):
            neighbor = assignments[-1 if side == 0 else 0]
            merged = outside[neighbor] + adjoining_size
            boundary_collision = 0
            if merged in target:
                rest = tuple(size for block, size in outside.items() if block != neighbor)
                boundary_collision = attachment_count(
                    rest, remove_one(untouched, adjoining_size), remove_one(target, merged),
                )
            proper += total - boundary_collision
    assert 0 <= proper <= unrestricted
    return proper if clean else unrestricted - proper


def verify_conditioned(rows, known):
    """Use block attachment counts and a complete direct source-pair replay."""
    fingerprints = {}
    local_properties = {}
    by_shape = defaultdict(Counter)
    by_joint = Counter()
    wanted = defaultdict(list), defaultdict(list)
    for text in dict.fromkeys(row.text for row in rows):
        types = direct_types(text)
        pair = tuple(pair_bits(types[span]) for span in WINDOWS)
        common = pair_bits(types[6:28])
        features = tuple((shape_and_no_double(types[span]), common) for span in WINDOWS)
        fingerprints[text] = pair
        local_properties[text] = features
        by_shape[features][pair] += 1
        by_joint[pair] += 1
    tested = [case for cohort in known["cases"].values() for case in cohort]
    for case in tested:
        for by_condition, spec in zip(wanted, local_properties[case["truth"]]):
            by_condition.setdefault(spec, [])
    for row in rows:
        for pool, feature in zip(wanted, local_properties[row.text]):
            if feature in pool:
                pool[feature].append(row)

    natural_pairs = exterior_pairs = 0
    for case in tested:
        truth = case["truth"]
        conditions = local_properties[truth]
        observed = direct_types(truth)
        two_windows = [exterior_partition_count(observed[6:28], *condition[0], side)
                       for side, condition in enumerate(conditions)]
        assert two_windows == case["local_extension_counts"]
        product = two_windows[0] * two_windows[1]
        eligible = by_shape[conditions]
        this_pair = fingerprints[truth]
        exterior = {
            "denominator": product,
            "nonempty": len(eligible),
            "singleton": sum(n == 1 for n in eligible.values()),
            "source_truth": 1,
            "nonempty_without_truth": len(eligible) - (eligible[this_pair] == 1),
            "singleton_without_truth": sum(n == 1 for pair, n in eligible.items() if pair != this_pair)
            + (eligible[this_pair] == 2),
        }
        assert exterior == case["exterior_shuffles"]
        exterior_pairs += exterior["denominator"]

        left, right = [
            [row for row in pool[spec] if row.text != truth]
            for pool, spec in zip(wanted, conditions)
        ]
        ref = Counter()
        for a in left:
            for b in right:
                if a.text == b.text:
                    ref["excluded_same_source"] += 1
                elif a.overlaps(b):
                    ref["excluded_physical_overlap"] += 1
                else:
                    candidates = by_joint[fingerprints[a.text][0], fingerprints[b.text][1]]
                    ref["denominator"] += 1
                    ref["nonempty"] += candidates > 0
                    ref["singleton"] += candidates == 1
        assert all(value == ref[field] for field, value in case["different_passages"].items())
        natural_pairs += ref["denominator"]
    attachment_count.cache_clear()
    return {"case_replays": len(tested), "exterior_pairs_counted": exterior_pairs,
            "source_pairs_replayed": natural_pairs}


def verify_false_copy_witnesses(language, receiver, original):
    letters = original["alphabet"]
    slots = tuple(itertools.product(letters, range(3)))
    count = 0
    for rows in receiver["cases"].values():
        for row in rows:
            proof = row["witness"]
            if proof is None:
                assert row["exact_replacement_pairs"] == 0
                continue
            a, b = proof["sources"]
            assert a["text"] != b["text"] and row["truth"] not in (a["text"], b["text"])
            assert a["rune"] != b["rune"] or abs(a["offset"] - b["offset"]) >= 32
            same_core = a["text"][6:28] == b["text"][6:28]
            assert same_core == (row["exact_replacement_pairs_with_different_core"] == 0)
            for side, (span, source, carrier, chart, glyphs) in enumerate(zip(
                WINDOWS, proof["sources"], proof["carrier_texts"],
                proof["full_charts_in_inventory_order"], proof["window_glyphs"],
            )):
                assert sorted(chart) == list(range(len(slots)))
                inv = dict(zip(chart, slots))
                assigned = tuple(inv[glyph] for glyph in glyphs)
                plain = carrier[:16] + source["text"] + carrier[16:]
                expect = direct_types(plain)[16 + span.start:16 + span.stop]
                assert expect == assigned and len(assigned) == (26, 24)[side]
                count += 1
    assert count == receiver["body_witnesses"], language
    return count


def verify_clean_witnesses(receiver, original):
    slots = tuple(itertools.product(original["alphabet"], range(3)))
    count = 0
    for row in receiver["cases"]:
        proof = row["witness"]
        if proof is None:
            assert row["different_core_pairs_with_both_models_clean"] == 0
            continue
        assert proof["copy"]["window_glyphs"] == proof["replacement"]["window_glyphs"]
        truth = row["original_true_window_source"]
        assert all(source["text"] == truth for source in proof["copy"]["sources"])
        replacement = [source["text"] for source in proof["replacement"]["sources"]]
        assert truth not in replacement and replacement[0][6:28] != replacement[1][6:28]
        for scenario in proof.values():
            for span, source, carrier, chart, glyphs in zip(
                WINDOWS, scenario["sources"], scenario["carrier_texts"],
                scenario["full_charts_in_inventory_order"], scenario["window_glyphs"],
            ):
                assert sorted(chart) == list(range(len(slots)))
                encoding = dict(zip(slots, chart))
                body = carrier[:16] + source["text"] + carrier[16:]
                ciphertext = [encoding[latent] for latent in direct_types(body)]
                assert len(ciphertext) == 64 and all(
                    a != b for a, b in zip(ciphertext, ciphertext[1:])
                )
                assert ciphertext[16 + span.start:16 + span.stop] == glyphs
                count += 1
    assert count == receiver["physical_body_witnesses"]
    return count


def cross_receipts(runs, language):
    primary = runs["primary"]["editions"][language]
    population = runs["census"]["editions"][language]["later_verse_line_starts"]["by_group"]
    strict = population["no_doubles_at_most_two_excess"]
    counts = runs["strict_nulls"]["editions"][language]
    assert counts["strict_placements"] == strict["sources"]
    assert population["all"]["sources"] == primary["source_pool_size"] == counts["all_later_placements"]
    assert counts["summary"]["same_edition"]["correct_singletons"] == strict["views"]["joint"]["singletons"]
    free = runs["free_tags"]["editions"][language]["strict_summary"]
    assert free["deterministic"]["singletons"] == strict["views"]["joint"]["singletons"]
    frame = runs["registration"]["editions"][language]["stats"]
    assert frame["strict"]["both"]["copy"]["n"] == strict["sources"]
    assert frame["primary"]["fixed"]["copy"]["correct_source_singleton"] == 24
    body = runs["body_support"]["editions"][language]
    assert body["body_model"]["strict"]["placements"] == strict["sources"]
    strata = runs["overlap_strata"]["editions"][language]["by_overlap_excess"]
    witness = runs["false_copies"]["editions"][language]["summary"]["strict"]
    assert sum(group["placements"] for group in strata.values()) == strict["sources"]
    assert sum(group["exact_false_copy_with_different_core"] for group in strata.values()) == (
        witness["exact_false_copy_with_different_core"]
    )
    clean = runs["clean_false_copies"]["editions"][language]
    assert clean["contested_placements"] == witness["exact_false_copy_with_different_core"]
    assert clean["eligible_false_pairs"] <= witness["different_core_exact_pair_counts"]
    edit = runs["one_edit"]["editions"][language]
    for name, cohort in (("primary", 24), ("strict", strict["sources"])):
        outcomes = edit["census"][name]["totals"]
        assert outcomes["mutations"] == cohort * 32 * (len(primary["alphabet"]) - 1) * 2
        assert outcomes["visible_partition_change"] + outcomes["original_source_retained"] == outcomes["mutations"]


def main():
    utc = W012.utc()
    start = time.perf_counter()
    runs = {name: load_run(name) for name in RECEIPTS}
    for run in runs.values():
        assert run["inputs"] == runs["primary"]["inputs"]
    for path, state in runs["primary"]["inputs"].items():
        data = (ROOT / path).read_bytes()
        assert {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()} == state
    scripts = {}
    for script in sorted(HERE.glob("*.py")):
        source = script.read_text(encoding="utf-8")
        ast.parse(source, filename=script.name)
        scripts[script.name] = digest_text(source)
    for script, sha in runs["primary"]["script_hashes"].items():
        assert scripts[script] == sha
    frozen = NOTE.read_text(encoding="utf-8").split("## Test as fixed before running")[1]
    assert digest_text(frozen.split("## What was run")[0].split("### Follow-up")[0].strip()) == (
        runs["primary"]["test_sha256"]
    )
    editions = {}
    for language, report in runs["primary"]["editions"].items():
        rows, result = verify_primary(language, report)
        cross_receipts(runs, language)
        strict = runs["strict_nulls"]["editions"][language]
        result["strict_null_unsupported_absent_pairs"] = check_missing(strict, rows)
        result["conditioned_nulls"] = verify_conditioned(rows, runs["known_overlap"]["editions"][language])
        result["false_copy_witness_bodies"] = verify_false_copy_witnesses(
            language, runs["false_copies"]["editions"][language], report,
        )
        result["clean_false_copy_witness_bodies"] = verify_clean_witnesses(
            runs["clean_false_copies"]["editions"][language], report,
        )
        editions[language] = result
    artifacts = {}
    for name in RECEIPTS:
        data = (RESULTS / f"{name}.json").read_bytes()
        assert len(data) < 1024 ** 2
        artifacts[f"{name}.json"] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    assert sum(row["bytes"] for row in artifacts.values()) < 5 * 1024 ** 2
    write_receipt("verification.json", {
        "start": utc, "finish": W012.utc(), "seconds": time.perf_counter() - start,
        "inputs": runs["primary"]["inputs"], "script_sha256": scripts, "results": artifacts,
        "editions": editions,
    })
    for language, row in editions.items():
        print(language, row["queries_exactly_replayed"],
              len(row["strict_null_unsupported_absent_pairs"]), flush=True)


if __name__ == "__main__":
    main()
