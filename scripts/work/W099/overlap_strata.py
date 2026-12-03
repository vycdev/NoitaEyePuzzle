"""Recount strict calibration by the number of repeated overlap cells."""

import json
import random
import time
from collections import defaultdict

from model import RESULTS, W012, WINDOWS, chart, pattern, tagged, verse_menu, write_receipt
from audit import direct_types
from exact_nulls import rate
from registration import strict_sources


def load(name):
    return json.loads((RESULTS / f"{name}.json").read_text(encoding="utf-8"))


def group_data(rows):
    return {
        "placements": len(rows),
        "singletons": sum(row["singleton_plant"] for row in rows),
        "exact_false_copy_with_different_core": sum(row["exact_replacement_pairs_with_different_core"] > 0
                                                   for row in rows),
        "exact_false_copy_with_different_core_and_singleton": sum(
            row["singleton_plant"] and row["exact_replacement_pairs_with_different_core"] > 0
            for row in rows
        ),
        **{
            arm: rate([row[arm] for row in rows], "singleton")
            for arm in ("exterior_shuffles", "different_passages", "exterior_changed", "unrelated_changed")
        },
    }


def edition(language, inputs, known, proofs, free):
    placements, alphabet = verse_menu(language, W012.CORPORA[language], inputs)
    strict = strict_sources([row for row in placements if row.word == 0 and row.rune >= 26])
    charts = random.Random(free["strict_chart_seed"])
    groups = defaultdict(list)
    lookups = zip(strict, known["cases"]["strict"], proofs["cases"]["strict"], free["strict_cases"])
    for row, read, proof, recorded in lookups:
        assert row.text == read["truth"] == proof["truth"] == recorded["source"]["text"]
        types = tagged(row.text)
        glyphs = []
        for span in WINDOWS:
            names = chart(alphabet, charts)
            glyphs.append(tuple(names[item] for item in types[span]))
        left, right = glyphs[0][4:], glyphs[1][:22]
        assert pattern(left) == pattern(right)
        excess = 22 - len({pair for pair in direct_types(row.text)[6:28]})
        assert excess == 22 - len(set(left)) == 22 - len(set(right)) and 0 <= excess <= 2
        groups[excess].append({**read, **proof})
    assert sum(map(len, groups.values())) == len(strict)
    repeaters = group_data(groups[1] + groups[2])
    subset = repeaters["placements"]
    passes = (
        2 * subset >= len(strict) and 2 * repeaters["singletons"] >= subset
        and all(2 * repeaters[arm]["observed"] >= subset and
                repeaters[arm]["mean_exceeds_two_of_24"] is False
                for arm in ("exterior_shuffles", "different_passages"))
    )
    return {"by_overlap_excess": {n: group_data(groups[n]) for n in range(3)},
            "at_least_one_repeat": repeaters, "qualifies": passes}


def main():
    utc = W012.utc()
    start = time.perf_counter()
    known, witnesses, free = (load(name) for name in ("known_overlap", "false_copies", "free_tags"))
    inputs = {}
    editions = {language: edition(language, inputs, cases, witnesses["editions"][language],
                                  free["editions"][language])
                for language, cases in known["editions"].items()}
    assert inputs == known["inputs"] == witnesses["inputs"] == free["inputs"]
    write_receipt("overlap_strata.json", {
        "start": utc, "finish": W012.utc(), "seconds": time.perf_counter() - start,
        "inputs": inputs, "editions": editions,
    })
    for language, results in editions.items():
        print(language, results["qualifies"], results["at_least_one_repeat"], flush=True)


if __name__ == "__main__":
    main()
