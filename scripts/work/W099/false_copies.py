"""Witness distinct natural passages with exactly a plant's two fingerprints."""

import json
import time
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import asdict

from model import RESULTS, W012, WINDOWS, Index, pattern, tagged, verse_menu, write_receipt
from audit import audit_body, direct_types, induced_bijection
from exact_nulls import rate
from known_overlap import OVERLAP
from registration import strict_sources


def pooled_counts(left, right):
    left_texts = Counter(a.text for a in left)
    right_texts = Counter(b.text for b in right)
    same = sum(n * right_texts[text] for text, n in left_texts.items())
    left_core = Counter(a.text[OVERLAP] for a in left)
    right_core = Counter(b.text[OVERLAP] for b in right)
    core_agrees = sum(n * right_core[text] for text, n in left_core.items()) - same
    valid = len(left) * len(right) - same
    by_rune = defaultdict(list)
    for row in right:
        by_rune[row.rune].append(row)
    offsets = {rune: [p.offset for p in rows] for rune, rows in by_rune.items()}
    removed = 0
    for a in left:
        sites = offsets.get(a.rune, ())
        near = by_rune[a.rune][bisect_left(sites, a.offset - 31):bisect_right(sites, a.offset + 31)]
        for b in near:
            if a.text != b.text:
                removed += 1
                core_agrees -= a.text[OVERLAP] == b.text[OVERLAP]
    return valid - removed, core_agrees


def counterfeit_pairs(left, right):
    count = same_core = 0
    first = differing = None
    for a in left:
        for b in right:
            if a.text == b.text or a.overlaps(b):
                continue
            count += 1
            if first is None:
                first = a, b
            if a.text[OVERLAP] == b.text[OVERLAP]:
                same_core += 1
            elif differing is None:
                differing = a, b
    assert (count, same_core) == pooled_counts(left, right)
    return count, count - same_core, differing or first


def witness(rows, glyphs, carriers, alphabet):
    complete_charts = []
    for row, observed, carrier, span in zip(rows, glyphs, carriers, WINDOWS):
        body = carrier[:16] + row.text + carrier[16:]
        types = direct_types(body)
        i, j = 16 + span.start, 16 + span.stop
        matching = induced_bijection(types[i:j], observed)
        assert matching is not None
        full = tuple((letter, tag) for letter in alphabet for tag in range(3))
        spare_labels = sorted(set(range(len(full))) - set(matching.values()))
        spare_types = [slot for slot in full if slot not in matching]
        assert len(spare_labels) == len(spare_types)
        matching.update(zip(spare_types, spare_labels))
        coded = tuple(matching[key] for key in types)
        assert coded[i:j] == tuple(observed)
        audit_body(body, coded, matching, None)
        complete_charts.append([matching[slot] for slot in full])
    a, b = rows
    return {
        "sources": [asdict(row) for row in rows],
        "core_plaintext_distances": sum(x != y for x, y in zip(a.text[OVERLAP], b.text[OVERLAP])),
        "whole_source_distance": sum(x != y for x, y in zip(a.text, b.text)),
        "window_glyphs": [list(window) for window in glyphs],
        "carrier_texts": carriers,
        "full_charts_in_inventory_order": complete_charts,
    }


def subtract(old, removed, was_singleton):
    if removed == 0:
        return {key: old[key] for key in ("denominator", "nonempty", "singleton")}
    reduced = {
        "denominator": old["denominator"] - removed,
        "nonempty": old["nonempty"] - removed,
        "singleton": old["singleton"] - removed * was_singleton,
    }
    assert 0 <= reduced["singleton"] <= reduced["nonempty"] <= reduced["denominator"]
    return reduced


def aggregate(rows):
    stats = {}
    for law in ("exterior_changed", "unrelated_changed"):
        counts = [row[law] for row in rows]
        singleton = rate(counts, "singleton")
        n = len(rows)
        stats[law] = {
            "singleton": singleton,
            "has_half_support": 2 * singleton["observed"] >= n,
            "nonempty": rate(counts, "nonempty"),
        }
    return {
        **stats, "placements": len(rows),
        "with_exact_false_copy": sum(row["exact_replacement_pairs"] > 0 for row in rows),
        "exact_false_copy_with_different_core": sum(row["exact_replacement_pairs_with_different_core"] > 0
                                                  for row in rows),
        "exact_false_copy_despite_singleton": sum(row["exact_replacement_pairs"] > 0
                                                 and row["singleton_plant"] for row in rows),
        "different_core_despite_singleton": sum(row["exact_replacement_pairs_with_different_core"] > 0
                                               and row["singleton_plant"] for row in rows),
        "exact_false_copy_pair_counts": sum(row["exact_replacement_pairs"] for row in rows),
        "different_core_exact_pair_counts": sum(row["exact_replacement_pairs_with_different_core"]
                                               for row in rows),
        "irreducible_match_probability": rate([row["irreducible_ratio"] for row in rows], "matching"),
    }


def edition(language, original, known, inputs):
    placements, alphabet = verse_menu(language, W012.CORPORA[language], inputs)
    index = Index(placements)
    assert len(placements) == original["verse_placements"]
    assert len(index.strings) == original["candidate_strings"]
    truth_pools = [case["source"]["text"] for case in original["cases"]]
    later = [row for row in placements if row.word == 0 and row.rune >= 26]
    strict = strict_sources(later)
    assert len(strict) == len(known["cases"]["strict"])
    parent = [case["arms"]["copy"]["glyphs"] for case in original["cases"]]
    carrier_pairs = [tuple(row["text"] for row in case["carriers"]) for case in original["cases"]]
    strict_carriers = tuple(row["text"] for row in original["cases"][0]["carriers"])
    strict_keys = [tuple(pattern(tagged(row.text)[span]) for span in WINDOWS) for row in strict]
    cohorts = {
        "primary": list(zip(truth_pools, parent, carrier_pairs)),
        "strict": [(row.text, keys, strict_carriers) for row, keys in zip(strict, strict_keys)],
    }
    wanted = defaultdict(list), defaultdict(list)
    fixed_text_keys = {}
    for samples in cohorts.values():
        for truth, glyphs, _ in samples:
            keys = tuple(pattern(window) for window in glyphs)
            for pool, key in zip(wanted, keys):
                pool.setdefault(key, [])
            fixed_text_keys[truth] = keys
    for placement in placements:
        types = tagged(placement.text)
        for span, pool in zip(WINDOWS, wanted):
            key = pattern(types[span])
            if key in pool:
                pool[key].append(placement)
    cache = {}
    details = {}
    witness_checks = 0
    for name, samples in cohorts.items():
        results = []
        for (truth, glyphs, carriers), calibrated in zip(samples, known["cases"][name]):
            assert truth == calibrated["truth"]
            keys = fixed_text_keys[truth]
            assert keys == tuple(pattern(window) for window in glyphs)
            is_singleton = len(index.joint[keys]) == 1
            if truth not in cache:
                role_pools = tuple([row for row in pool[key] if row.text != truth]
                                   for key, pool in zip(keys, wanted))
                cache[truth] = counterfeit_pairs(*role_pools)
            exact_pairs, differs, example = cache[truth]
            applied = calibrated["different_passages"]
            checked_witness = None
            if example is not None:
                checked_witness = witness(example, glyphs, carriers, alphabet)
                assert (checked_witness["core_plaintext_distances"] > 0) == (differs > 0)
                witness_checks += 2
            results.append({
                "truth": truth, "line": calibrated["line"], "singleton_plant": is_singleton,
                "exact_replacement_pairs": exact_pairs, "exact_replacement_pairs_with_different_core": differs,
                "exterior_changed": subtract(calibrated["exterior_shuffles"], 1, is_singleton),
                "unrelated_changed": subtract(applied, exact_pairs, is_singleton),
                "irreducible_ratio": {"denominator": applied["denominator"], "matching": exact_pairs},
                "witness": checked_witness,
            })
        details[name] = results
    return {"body_witnesses": witness_checks, "summary": {
        name: aggregate(rows) for name, rows in details.items()
    }, "cases": details}


def main():
    utc = W012.utc()
    start = time.perf_counter()
    primary = json.loads((RESULTS / "primary.json").read_text(encoding="utf-8"))
    known = json.loads((RESULTS / "known_overlap.json").read_text(encoding="utf-8"))
    inputs = {}
    editions = {language: edition(language, base, known["editions"][language], inputs)
                for language, base in primary["editions"].items()}
    assert inputs == primary["inputs"] == known["inputs"]
    write_receipt("false_copies.json", {
        "start": utc, "finish": W012.utc(), "seconds": time.perf_counter() - start,
        "inputs": inputs, "editions": editions,
    })
    for language, results in editions.items():
        print(language, results["summary"], flush=True)


if __name__ == "__main__":
    main()
