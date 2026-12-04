"""Finite decimal-Morse continuation on all common five-mark divider choices."""

import itertools
import json
from collections import Counter
from time import perf_counter

import divider_certificate as certificates
import oriented
import relations
import screen
from tier1_morse import DIGITS as DECIMAL_CODES

ENCODE = screen.TO_MORSE | DECIMAL_CODES
DECODE = {word: letter for letter, word in ENCODE.items()}
SUFFIXES = {token[i:] for token in DECODE for i in range(len(token) + 1)}
PREFIXES = {token[:i] for token in DECODE for i in range(len(token) + 1)}


def strict(wire):
    if not wire.endswith("/"):
        return None
    symbols = wire[:-1].split("/")
    return "".join(DECODE[word] for word in symbols) if all(word in DECODE for word in symbols) else None


def factor(wire):
    lead, *inside, tail = wire.split("/")
    return lead in SUFFIXES and tail in PREFIXES and all(word in DECODE for word in inside)


def qualify():
    test_word = "ET0123456789"
    terms = [ENCODE[letter] + "/" for letter in test_word]
    wire = "".join(terms)
    assert strict(wire) == test_word
    edge = 0
    for term in terms[2:]:
        carrier = term + "./" + "-/" + term
        for left, right in itertools.product(range(len(term)), repeat=2):
            assert factor(carrier[left:len(carrier) - right])
            edge += 1
    invalid_marks = 0
    for marks in itertools.product(".-", repeat=5):
        word = "".join(marks)
        if word not in DECODE:
            assert strict("./" + word + "/-/") is None
            assert not factor("/" + word + "/")
            invalid_marks += 1
    return {"decimal_terms": 10, "closed_letter_count": len(test_word), "valid_edge_crops": edge,
            "non_decimal_five_mark_words_rejected": invalid_marks}


def scan(bodies, faces, universe):
    glyph_columns = certificates.columns(bodies, faces)
    valid = certificates.jointly((certificates.feasible(seq, 5, universe) for seq in glyph_columns), universe)
    viable = list(relations.shape_pairs(valid))
    first_factor_failures = Counter()
    grades = {"factor": [], "strict": [], "even": []}
    pool_size = 0
    for x, y in viable:
        for i, j in itertools.product(relations.GROUPS[x][1], relations.GROUPS[y][1]):
            identifier = i * relations.SIZE + j
            pool_size += 1
            wires = [relations.project(body, layout, i, j) for body, layout in zip(bodies, faces)]
            for panel, wire in enumerate(wires):
                if not factor(wire):
                    first_factor_failures[panel] += 1
                    break
            else:
                grades["factor"].append(identifier)
                tokens = [strict(wire) for wire in wires]
                if all(text is not None for text in tokens):
                    grades["strict"].append(identifier)
                    if all(len(text) % 2 == 0 for text in tokens):
                        grades["even"].append(identifier)
    return {"shapes": viable, "expanded_settings": pool_size,
            "first_failed_factor_histogram": dict(first_factor_failures), "survivors": {
                name: sorted(entries) for name, entries in grades.items()}}


def main():
    before = perf_counter()
    qualification = qualify()
    data, faces = screen.eye_input()
    results = {"qualification": qualification}
    cohorts = list(screen.shuffles(data, oriented.ORIENTED_NULL_SEED, screen.NULL_COUNT, faces))
    for mode in ("split", "relation"):
        universe = certificates.MENUS[mode]
        observed = scan(data, faces, universe)
        control = [{"scan": scan(packet, faces, universe), "draws": draws,
                    "sha": screen.compact_sha([list(body) for body in packet])} for packet, draws in cohorts]
        tails = {grade: [1 + sum(len(row["scan"]["survivors"][grade]) >= len(values) for row in control),
                         1 + len(control)] for grade, values in observed["survivors"].items()}
        results[mode] = {"target": observed, "nulls": control, "tails": tails}
    results["seconds"] = perf_counter() - before
    screen.dump(screen.RESULTS / "decimal.json", results)
    print(json.dumps({mode: {"target": results[mode]["target"], "tails": results[mode]["tails"]}
                      for mode in ("split", "relation")}))


if __name__ == "__main__":
    main()
