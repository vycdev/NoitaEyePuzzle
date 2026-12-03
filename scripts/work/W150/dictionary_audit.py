"""Audit exact variable-unit search over 144 complete short dictionary settings."""

import argparse
import itertools

import prepare
import run

RESULTS = prepare.RESULTS
CASES = (
    (([0, 1], "AB"),),
    (([0, 1], "ABA"),),
    (([0, 1, 0], "AABA"),),
    (([1, 0], "ABB"), ([0, 2], "BAA")),
    (([0, 1, 0], "ABBAAB"),),
    (([0, 1, 2], "ABBABA"), ([2, 0], "BAA")),
)


def menus():
    pairs = ["".join(chars) for chars in itertools.product("AB", repeat=2)]
    triples = ["".join(chars) for chars in itertools.product("AB", repeat=3)]
    for included in itertools.product((False, True), repeat=4):
        base = ["A", "B"] + [unit for unit, use in zip(pairs, included) if use]
        yield base
        for third in triples:
            yield base + [third]


def check(shard):
    began = run.cpu()
    stats = dict(dictionaries=0, cases=0, feasibility_queries=0, forced_bindings=0)
    for index, units in enumerate(menus()):
        if index % 2 != shard:
            continue
        stats["dictionaries"] += 1
        for data in CASES:
            windows = [dict(glyphs=glyphs, source=source) for glyphs, source in data]
            all_keys = list(run.brute(windows, "variable", units, [], (-1, -1)))
            actual = run.invoke("primary", "project", "variable", units, [], windows, 1.)
            root = actual["results"][0]
            status = "SAT" if all_keys else "UNSAT"
            assert root["status"] == status
            if all_keys:
                initial = root["key"]
                comparisons = [(-1, -1)] + [(glyph, initial[glyph]) for glyph in sorted(all_keys[0])]
            else:
                comparisons = [(-1, -1)]
            second = run.invoke("audit", "feasible", "variable", units, [], windows, 1., comparisons)
            expected = ["SAT" if any(key.get(glyph) != value for key in all_keys) else "UNSAT"
                        for glyph, value in comparisons]
            assert [result["status"] for result in second["results"]] == expected
            for result, (g, value) in zip(second["results"], comparisons):
                if result["status"] == "SAT":
                    key = result["key"]
                    assert g < 0 or key[g] != value
                    run.key_witness("variable", units, [], windows, key)
            for query in run.negative_queries(actual, units, [], windows, "variable"):
                assert expected[comparisons.index(query)] == "UNSAT"
            validated = dict(queries=comparisons, results=second["results"])
            projected = run.certified(actual, validated, units)
            true_forced = {glyph: units[all_keys[0][glyph]] for glyph, value in comparisons[1:]
                           if all(key[glyph] == value for key in all_keys)}
            assert projected["status"] == status and projected["complete"]
            assert projected["forced"] == true_forced
            stats["cases"] += 1
            stats["feasibility_queries"] += len(comparisons)
            stats["forced_bindings"] += len(true_forced)
    prepare.write(RESULTS / f"dictionary_audit_{shard}.json", dict(time=prepare.utc(), cpu=run.cpu() - began,
                                                                  **stats))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("shard", type=int, choices=(0, 1))
    check(parser.parse_args().shard)
