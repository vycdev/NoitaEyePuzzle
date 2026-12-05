"""Finite forward controls and four natural, full-size development wires."""

from collections import Counter, defaultdict
from copy import deepcopy
from fractions import Fraction
from functools import lru_cache
from itertools import islice, product
from time import process_time

import audit
from common import OUT, Starts, check_plant, checked_books, model, plant
import factor

PREFLIGHT = OUT / "preflight.json"


def literal_mock(rows, score, palettes):
    ranked = []
    for base, panels in rows:
        for text in product(*panels):
            for language, size in palettes.items():
                if any(max(body) >= size for body in text):
                    continue
                value = Fraction(1)
                for body in text:
                    value *= score(language, body)
                ranked.append((value, (*base, *(p[0] for p in text)), language, text))
    peak = max(row[0] for row in ranked)
    best = [row[1:] for row in ranked if row[0] == peak]
    decision = ("selected", min(best)) if len({row[2] for row in best}) == 1 else ("tie", None)
    return peak, decision


def mock_ties():
    x, y, z = bytes([0, 0, 0, 0]), bytes([1, 0, 0, 0]), bytes([0, 1, 0, 0])
    first, second = (0, 1, 1), (1, 1, 1)
    palettes = {"EN": 2, "FI": 3}
    cross = {("EN", x): Fraction(2, 3), ("FI", y): Fraction(2, 3)}
    near = {("EN", x): Fraction(1, 2), ("FI", y): Fraction(2**100 + 1, 2**101)}
    assert float(near["EN", x]) == float(near["FI", y])
    scenarios = [
        ("cross_language_distinct", [(first, ((x, y), (z,)))], cross, "tie"),
        ("cross_language_identical", [(first, ((x,), (z,)))], {}, "selected"),
        ("local_tie", [(first, ((x, y), (z,)))], {}, "tie"),
        ("duplicate_key", [(second, ((x,), (z,))), (first, ((x,), (z,)))], {}, "selected"),
        ("unequal_exact_rounded_tie", [(first, ((x, y), (z,)))], near, "selected"),
    ]

    results = {}
    for label, rows, values, expected in scenarios:
        def score(language, body):
            return values.get((language, body), Fraction(1, 3))
        peak, winners = factor.nominate(rows, score, palettes)
        actual = factor.choose(winners)
        assert actual[0] == expected
        assert (peak, actual) == literal_mock(rows, score, palettes)
        results[label] = actual
    assert results["duplicate_key"][1][:2] == ((*first, 0, 0), "EN")
    assert results["cross_language_identical"][1][1] == "EN"
    assert results["unequal_exact_rounded_tie"][1][1:] == ("FI", (y, z))
    return {name: decision[0] for name, decision in results.items()}


def tiny(radix):
    head = radix - 1
    sizes = {"EN": 2, "FI": 3}
    counts = {"EN": [[0, 0, 0, 0, 3], [1, 0, 1, 0, 2]],
              "FI": [[0, 0, 0, 0, 4], [1, 0, 1, 0, 1], [2, 1, 0, 2, 2]]}
    bases = factor.base_menu(radix, ((1, 1), (-1, 1), (1, -1)))
    index = audit.forward_index((4, 5), radix, sizes["FI"], bases, head)
    oracle_model = audit.language_models(counts, sizes)
    score = factor.make_body_scorer(counts, sizes)
    body_support = defaultdict(set)
    per_base = defaultdict(lambda: [set(), set()])
    for base, tape in index:
        body_support[tape].add(base)
        per_base[base][len(tape) - 4].add(tape)
    wires = set()
    for parts in per_base.values():
        wires.update(product(*parts))
    impossible = ((left, right) for left, right in product(
        sorted(body for body in body_support if len(body) == 4),
        sorted(body for body in body_support if len(body) == 5))
        if not body_support[left].intersection(body_support[right]))
    controls = list(islice(impossible, 256))

    @lru_cache(maxsize=None)
    def literal_score(language, text):
        return audit.literal_probability(text, oracle_model[language])

    # The inverse for an individual tape is independent of its packet partner.
    # Cache those results once and enumerate every two-body join explicitly.
    inverse = {}
    for body in body_support:
        rows = factor.rectangle_rows([body], radix, sizes["FI"], bases)
        second = audit.rectangles([body], radix, sizes["FI"], bases, head, reemit=True)
        assert rows == list(second)
        inverse[body] = {base: pools[0] for base, pools in rows}
    assert controls
    decisions = Counter()
    legal_count = 0
    for wire in sorted(wires) + controls:
        left, right = map(inverse.__getitem__, wire)
        rows = [(base, (left[base], right[base])) for base in bases if base in left and base in right]
        legal, peak, decision = audit.brute(wire, bases, index, oracle_model, literal_score)
        assert {(base, text) for base, parts in rows for text in product(*parts)} == legal
        classes = len({text for _, text in legal})
        assert factor.distinct_count(rows) == audit.union_count(rows) == classes
        assert factor.key_count(rows, sizes["FI"]) == len(legal)
        prob, winners = factor.nominate(rows, score, sizes)
        assert (prob, factor.choose(winners)) == (peak, decision)
        decisions[decision[0]] += 1
        legal_count += len(legal)
    return {"radix": radix, "forward_tapes": len(index), "legal_packets": len(wires),
            "impossible_controls": len(controls), "legal_keys": legal_count,
            "decisions": decisions}


def main():
    begin = process_time()
    tiny_rows = [tiny(radix) for radix in (5, 7)]
    ties = mock_ties()
    books, counts = checked_books()
    development = []
    used = {language: [] for language in model.PALETTES}
    attacked = False
    for language, runos in books.items():
        for number, band in enumerate(model.DEVELOPMENT, 1):
            row = plant(Starts(runos, band), ("development", language, number))
            check_plant(row, runos, language, used[language])
            answer = factor.solve(row["wire"], counts)
            audit.check(row["wire"], answer, counts)
            offer = answer["offer"]
            correct = 0 if offer is None else model.CELLS - model.hamming(row["plain"], offer["text"])
            if offer is not None and not attacked:
                damage = deepcopy(answer)
                damage["offer"]["text"][0][0] = (offer["text"][0][0] + 1) % 29
                try:
                    audit.check(row["wire"], damage, counts)
                except AssertionError:
                    attacked = True
                else:
                    raise AssertionError("Corrupt selected body passed independent audit")
            development.append({"language": language, "band": list(band), "correct": correct,
                                "windows": row["windows"], "heads": row["key"][3:],
                                "proposal": row["proposal"], "legal_keys": answer["keys"],
                                "classes": answer["classes"], "legal_bases": answer["legal_bases"],
                                "later_66": sum(body[1:].count(66) for body in row["wire"]),
                                "decision": answer["decision"], "cpu_seconds": answer["cpu_seconds"]})
    assert attacked
    model.write(PREFLIGHT, {"utc": model.utc(), "status": "pass", "tiny": tiny_rows, "ties": ties,
                            "training_counts_sha256": model.digest(model.dumps(counts)),
                            "development": development, "bad_selection_rejected": attacked,
                            "cpu_seconds": process_time() - begin})


if __name__ == "__main__":
    main()
