"""Exact single-substitution sensitivity and a two-window near-copy filter."""

import json
import random
import time
from collections import Counter, defaultdict
from functools import lru_cache

from model import RESULTS, RANK, W012, WINDOWS, Index, pattern, tagged, verse_menu, write_receipt
from audit import brute_scan, direct_types, induced_bijection
from paired import ARMS
from registration import strict_sources

SEEDS = {"EN": 997701, "FI": 997702}


def change_string(text, position, replacement):
    return text[:position] + replacement + text[position + 1:]


def local_change(base, site, replacement):
    updated = list(base)
    original, tag = base[site]
    shift = RANK[replacement] - RANK[original]
    updated[site] = replacement, tag
    for lag in (1, 2):
        j = site + lag
        if j < len(base):
            letter, earlier_tag = base[j]
            updated[j] = letter, (earlier_tag + lag * shift) % 3
    return updated


def alternatives(text, alphabet):
    for site, letter in enumerate(text):
        for replacement in alphabet:
            if letter != replacement:
                yield site, replacement


def seed_cases(language, primary, strict, alphabet):
    rng = random.Random(SEEDS[language])
    def mutations(sources):
        chosen = []
        for text in sources:
            side = rng.randrange(2)
            site = rng.randrange(len(text))
            replacement = rng.choice([letter for letter in alphabet if letter != text[site]])
            chosen.append((text, side, site, replacement))
        return chosen

    original = mutations(case["source"]["text"] for case in primary)
    sample = rng.sample(strict, min(24, len(strict)))
    return {"primary": original, "strict": mutations(row.text for row in sample)}


def census(plant_sources, alphabet, index):
    rows = {name: defaultdict(Counter) for name in plant_sources}
    audited = Counter()
    for cohort, texts in plant_sources.items():
        replay = {0, len(texts) // 2, len(texts) - 1}
        for idx, text in enumerate(texts):
            base = tagged(text)
            original = tuple(pattern(base[span]) for span in WINDOWS)
            for site, replacement in alternatives(text, alphabet):
                variant = local_change(base, site, replacement)
                if idx in replay:
                    assert tuple(variant) == direct_types(change_string(text, site, replacement))
                    audited[cohort] += 1
                for side, span in enumerate(WINDOWS):
                    keys = list(original)
                    modified = pattern(variant[span])
                    keys[side] = modified
                    result = index.joint.get(tuple(keys), ())
                    row = rows[cohort][side, site]
                    row["mutations"] += 1
                    row["visible_partition_change"] += modified != original[side]
                    row["original_source_retained"] += text in result
                    row["any_candidate"] += bool(result)
                    row["original_singleton"] += len(result) == 1 and text in result
                    row["wrong_singleton"] += len(result) == 1 and text not in result
                    assert (text in result) == (modified == original[side])
    outcomes = {}
    for cohort, detail in rows.items():
        total = Counter()
        for row in detail.values():
            total.update(row)
        outcomes[cohort] = {"totals": total, "by_side_and_site": {
            f"{side}/{site}": counts for (side, site), counts in detail.items()
        }}
    return outcomes, audited


class Repair:
    """Look up one exact side, then verify the other under the fixed edit budget."""

    def __init__(self, index, alphabet):
        self.index = index
        self.alphabet = alphabet

    @lru_cache(maxsize=2048)
    def edits(self, text, side):
        base = tagged(text)
        span = WINDOWS[side]
        accepted = {pattern(base[span]): None}
        for site, replacement in alternatives(text, self.alphabet):
            if span.start - 2 <= site < span.stop:
                updated = local_change(base, site, replacement)
                accepted.setdefault(pattern(updated[span]), (site, replacement))
        return accepted

    def recover(self, windows):
        keys = tuple(pattern(w) for w in windows)
        sides, exact = self.index.query_fingerprints(keys)
        repaired = {text: (None, None) for text in exact}
        for unchanged, candidates in enumerate(sides):
            other = 1 - unchanged
            for text in candidates:
                option = self.edits(text, other)
                if keys[other] in option:
                    repaired.setdefault(text, (other, option[keys[other]]))
        return exact, repaired

    def direct(self, windows):
        sides, exact = brute_scan(self.index.strings, windows)
        result = set(exact)
        for unchanged, candidates in enumerate(sides):
            other = 1 - unchanged
            span = WINDOWS[other]
            for text in candidates - result:
                for site, replacement in alternatives(text, self.alphabet):
                    amended = direct_types(change_string(text, site, replacement))
                    if induced_bijection(amended[span], windows[other]) is not None:
                        result.add(text)
                        break
        return exact, result


def record(repair, truth, windows, independently_check, extra):
    exact, repaired = repair.recover(windows)
    if independently_check:
        direct_exact, direct_repair = repair.direct(windows)
        assert direct_exact == set(exact) and direct_repair == set(repaired)
    samples = sorted(repaired)[:4]
    if truth in repaired and truth not in samples:
        samples.append(truth)
    for source in samples:
        edit_side, edit = repaired[source]
        for side, span in enumerate(WINDOWS):
            actual = change_string(source, *edit) if edit is not None and side == edit_side else source
            expected = direct_types(actual)[span]
            mapping = induced_bijection(expected, windows[side])
            assert mapping is not None
            assert tuple(mapping[item] for item in expected) == tuple(windows[side])
    return {
        **extra, "truth": truth, "exact_count": len(exact), "exact_retained": truth in exact,
        "repaired_count": len(repaired), "repair_retained": truth in repaired,
        "candidate_examples": [(text, repaired[text]) for text in samples],
        "direct_replay": independently_check,
    }


def sample_repair(language, original, strict, alphabet, index):
    chosen = seed_cases(language, original["cases"], strict, alphabet)
    repair = Repair(index, alphabet)
    cohorts = defaultdict(list)
    for name, cases in chosen.items():
        for case, (text, side, site, replacement) in enumerate(cases, 1):
            base = tagged(text)
            variant = local_change(base, site, replacement)
            # First-anchor names are valid in independently renamed local charts.
            windows = [pattern(base[span]) for span in WINDOWS]
            edited = pattern(variant[WINDOWS[side]])
            visible = edited != windows[side]
            windows[side] = edited
            entry = record(repair, text, windows, case in (1, 13), {
                "case": case, "edited_side": side, "site": site,
                "replacement": replacement, "edited_partition_visible": visible,
            })
            assert entry["repair_retained"]
            cohorts[name].append(entry)
    for case in original["cases"]:
        for arm in ARMS[1:]:
            windows = case["arms"][arm]["glyphs"]
            truth = case["source"]["text"]
            cohorts[arm].append(record(repair, truth, windows, case["case"] == 1, {
                "case": case["case"],
            }))

    def count(rows):
        return {
            "trials": len(rows),
            "exact_retained": sum(row["exact_retained"] for row in rows),
            "repair_retained": sum(row["repair_retained"] for row in rows),
            "repair_singletons": sum(row["repaired_count"] == 1 for row in rows),
            "repair_correct_singletons": sum(
                row["repaired_count"] == 1 and row["repair_retained"] for row in rows
            ),
            "repaired_nonempty": sum(bool(row["repaired_count"]) for row in rows),
            "independent_replays": sum(row["direct_replay"] for row in rows),
        }

    summary = {cohort: count(rows) for cohort, rows in cohorts.items()}
    for cohort in ("primary", "strict"):
        summary[cohort + "_visible"] = count(
            [row for row in cohorts[cohort] if row["edited_partition_visible"]]
        )
    plant = summary["primary"]
    return {
        "seed": SEEDS[language], "summary": summary, "cases": cohorts,
        "qualified": (
            plant["repair_retained"] >= 18 and plant["repair_correct_singletons"] >= 12
            and all(summary[arm]["repair_singletons"] <= 2 for arm in ARMS[1:])
        ),
    }


def edition(language, original, inputs):
    placements, alphabet = verse_menu(language, W012.CORPORA[language], inputs)
    index = Index(placements)
    assert len(placements) == original["verse_placements"]
    assert len(index.strings) == original["candidate_strings"]
    strict = strict_sources([row for row in placements if row.word == 0 and row.rune >= 26])
    assert len(strict) == (155 if language == "EN" else 31)
    plant_sources = {
        "primary": [case["source"]["text"] for case in original["cases"]],
        "strict": [row.text for row in strict],
    }
    stats, audits = census(plant_sources, alphabet, index)
    return {
        "census": stats, "independent_substitution_replays": audits,
        "sample": sample_repair(language, original, strict, alphabet, index),
    }


def main():
    utc = W012.utc()
    start = time.perf_counter()
    original = json.loads((RESULTS / "primary.json").read_text(encoding="utf-8"))
    inputs = {}
    editions = {language: edition(language, case, inputs)
                for language, case in original["editions"].items()}
    assert inputs == original["inputs"]
    write_receipt("one_edit.json", {
        "start": utc, "finish": W012.utc(), "seconds": time.perf_counter() - start,
        "inputs": inputs, "editions": editions,
    })
    for language, data in editions.items():
        print(language, data["sample"]["qualified"], data["sample"]["summary"], flush=True)


if __name__ == "__main__":
    main()
