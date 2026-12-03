"""Fit every deterministic tag table on nine histories to synthetic windows."""

import itertools
import json
import random
import time
from collections import Counter, defaultdict

from model import RESULTS, RANK, W012, WINDOWS, Index, pattern, tagged, verse_menu, write_receipt
from audit import RESIDUE, induced_bijection
from exact_tags import describe
from free_tags import FreeView
from known_overlap import OVERLAP, extensions, is_clean
from registration import strict_sources
from screen import POP_COUNT

SEEDS = {"EN": 999901, "FI": 999902}


def canonical_labels(sequence):
    seen = {}
    return tuple(seen.setdefault(x, len(seen)) for x in sequence)


def table_partitions(prefix=(0,), used=1):
    if len(prefix) == 9:
        yield prefix
        return
    for tag in range(min(used + 1, 3)):
        yield from table_partitions((*prefix, tag), max(used, tag + 1))


def make_bank():
    tables = tuple(table_partitions())
    independent = set(map(canonical_labels, itertools.product(range(3), repeat=9)))
    assert len(tables) == len(independent) == 3281 and set(tables) == independent
    truth = canonical_labels(tuple(
        (a + 2 * b) % 3 for b, a in itertools.product(range(3), repeat=2)
    ))
    expected_id = tables.index(truth)
    all_enabled = (1 << len(tables)) - 1
    same = {}
    different = {}
    for a in range(9):
        for b in range(9):
            bits = sum(1 << i for i, t in enumerate(tables) if t[a] == t[b])
            same[a, b] = bits
            different[a, b] = all_enabled ^ bits
    return tables, expected_id, all_enabled, same, different


def histories(source):
    padded = [0, 0, *(RANK[letter] % 3 for letter in source)]
    return tuple(3 * a + b for a, b in zip(padded[:-2], padded[1:-1]))


def table_mask(source, windows, bank):
    _, _, any_table, same, different = bank
    codes = histories(source)
    permitted = any_table
    for span, window in zip(WINDOWS, windows):
        classes = defaultdict(dict)
        glyph_letters = {}
        for letter, history, glyph in zip(source[span], codes[span], window):
            if glyph_letters.setdefault(glyph, letter) != letter:
                return 0
            for earlier, old_glyph in classes[letter].items():
                constrained = same if old_glyph == glyph else different
                permitted &= constrained[earlier, history]
                if not permitted:
                    return 0
            classes[letter][history] = glyph
    return permitted


def direct_mask(source, windows, tables):
    padded = (0, 0, *(RESIDUE[letter] for letter in source))
    result = 0
    for idx, table in enumerate(tables):
        predicted = tuple(
            (letter, table[older * 3 + newer])
            for letter, older, newer in zip(source, padded, padded[1:])
        )
        if all(induced_bijection(predicted[span], window) is not None
               for span, window in zip(WINDOWS, windows)):
            result |= 1 << idx
    return result


def observe(text, index, bank, windows, free, audit):
    queries = [role.lookup(window) for role, window in zip(free, windows)]
    free_hits = queries[0] & queries[1]
    masks = {}
    for possible in free_hits:
        legal = table_mask(possible, windows, bank)
        if legal:
            masks[possible] = legal
    _, fixed = index.query(windows)
    true_table = 1 << bank[1]
    fixed_from_masks = {source for source, mask in masks.items() if mask & true_table}
    assert set(fixed) == fixed_from_masks
    tested = 0
    if audit:
        alternate = sorted(free_hits - {text})
        examples = [text]
        if alternate:
            examples.append(alternate[0])
        correct_others = sorted(masks.keys() - {text})
        if correct_others and correct_others[0] not in examples:
            examples.append(correct_others[0])
        for source in examples:
            assert direct_mask(source, windows, bank[0]) == masks.get(source, 0)
            tested += len(bank[0])
    return {
        "free_tag_sources": len(free_hits),
        "fixed_sources": len(fixed), "fixed_truth": text in fixed,
        "table_sources": len(masks), "table_truth": text in masks,
        "true_source_table_count": POP_COUNT(masks.get(text, 0)),
        "total_tables_and_sources": sum(map(POP_COUNT, masks.values())),
        "compatible_alternatives": [(s, POP_COUNT(masks[s])) for s in sorted(masks.keys() - {text})[:4]],
        "literal_table_replays": tested,
    }


def rate_for(rows, method):
    copy = [row["copy"] for row in rows]
    controls = [row["control"] for row in rows]
    source_key = method + "_sources"
    truth_key = method + "_truth"
    retained = sum(candidate[truth_key] for candidate in copy)
    singletons = sum(candidate[truth_key] and candidate[source_key] == 1 for candidate in copy)
    false = sum(candidate[source_key] == 1 for candidate in controls)
    return {
        "truth_retained": retained, "correct_source_singleton": singletons,
        "control_singletons": false,
        "controls_nonempty": sum(candidate[source_key] > 0 for candidate in controls),
        "controls_return_truth": sum(candidate[truth_key] for candidate in controls),
        "qualified": retained >= 18 and singletons >= 12 and false <= 2,
    }


def edition(language, original, bank, inputs):
    placements, _ = verse_menu(language, W012.CORPORA[language], inputs)
    index = Index(placements)
    assert len(index.strings) == original["candidate_strings"]
    late = [row for row in placements if row.word == 0 and row.rune >= 26]
    strict = strict_sources(late)
    assert len(strict) == (155 if language == "EN" else 31)
    randomizer = random.Random(SEEDS[language])
    strict_sample = randomizer.sample(strict, 24)
    cohorts = {
        "primary": [(case["source"]["text"], case["source"]["line"]) for case in original["cases"]],
        "strict": [(row.text, row.line) for row in strict_sample],
    }
    views = tuple(FreeView(index.strings, span) for span in WINDOWS)
    result = {}
    summary = {}
    for cohort, selected in cohorts.items():
        rows = []
        for case, (text, line) in enumerate(selected, 1):
            types = tagged(text)
            glyphs = tuple(pattern(types[span]) for span in WINDOWS)
            overlap = pattern(types[OVERLAP])
            control = tuple(
                randomizer.choice(sorted(extensions(overlap, describe(key).shape, is_clean(key), side)))
                for side, key in enumerate(glyphs)
            )
            audit = case in (1, 13, 24)
            base = observe(text, index, bank, glyphs, views, audit)
            assert base["fixed_truth"] and base["table_truth"]
            null = observe(text, index, bank, control, views, audit)
            rows.append({"case": case, "source": text, "line": line, "copy": base, "control": null,
                         "same_partition_pair": glyphs == control})
        result[cohort] = rows
        summary[cohort] = {
            "fixed": rate_for(rows, "fixed"), "all_tables": rate_for(rows, "table"),
            "unique_truth_table": sum(row["copy"]["true_source_table_count"] == 1 for row in rows),
            "unique_source_and_table": sum(
                row["copy"]["total_tables_and_sources"] == 1 for row in rows
            ),
            "controls_equal_plant": sum(row["same_partition_pair"] for row in rows),
            "truth_table_count_distribution": Counter(
                row["copy"]["true_source_table_count"] for row in rows
            ),
            "literal_table_replays": sum(
                row[which]["literal_table_replays"] for row in rows for which in ("copy", "control")
            ),
        }
    extensions.cache_clear()
    return {"seed": SEEDS[language], "summary": summary, "cases": result}


def main():
    utc = W012.utc()
    start = time.perf_counter()
    prior = json.loads((RESULTS / "primary.json").read_text(encoding="utf-8"))
    inputs = {}
    bank = make_bank()
    editions = {language: edition(language, base, bank, inputs)
                for language, base in prior["editions"].items()}
    assert inputs == prior["inputs"]
    write_receipt("table_bank.json", {
        "start": utc, "finish": W012.utc(), "seconds": time.perf_counter() - start,
        "inputs": inputs, "canonical_tables": len(bank[0]), "labelled_tables": 3 ** 9,
        "editions": editions,
    })
    for language, data in editions.items():
        print(language, data["summary"], flush=True)


if __name__ == "__main__":
    main()
