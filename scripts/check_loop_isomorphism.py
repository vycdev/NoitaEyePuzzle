"""Check a fixed loop-cipher counterexample without reading Eye data.

The complete closure of the allowed permutations, not a finite word-length
sample, verifies the all-word return-pattern property for this example.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path


def compose(left: tuple[int, ...], right: tuple[int, ...]) -> tuple[int, ...]:
    return tuple(left[right[x]] for x in range(len(left)))


def closure(generators: list[tuple[int, ...]]) -> set[tuple[int, ...]]:
    n = len(generators[0])
    identity = tuple(range(n))
    seen = {identity}
    pending = [identity]
    while pending:
        current = pending.pop()
        for generator in generators:
            following = compose(generator, current)
            if following not in seen:
                seen.add(following)
                pending.append(following)
    return seen


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    n = 8
    table = [[(a + b) % n for b in range(n)] for a in range(n)]
    for column in (1, 5):
        table[3][column], table[7][column] = table[7][column], table[3][column]
    elements = set(range(n))
    assert all(set(row) == elements for row in table)
    assert all({table[row][column] for row in range(n)} == elements
               for column in range(n))
    assert table[0] == list(range(n))
    assert [table[row][0] for row in range(n)] == list(range(n))

    selected = (1, 2, 5)
    generators = [tuple(table[symbol]) for symbol in selected]
    assert all(table[symbol][x] == (symbol + x) % n
               for symbol in selected for x in range(n))
    group = closure(generators)
    translations = {tuple((x + shift) % n for x in range(n))
                    for shift in range(n)}
    assert group == translations
    fixed_counts = Counter(sum(g[x] == x for x in range(n)) for g in group)
    assert fixed_counts == {0: 7, 8: 1}
    assert {g[0] for g in group} == elements
    assert all(table[symbol][x] != x for symbol in selected for x in range(n))
    assert all(len({table[symbol][x] for symbol in selected}) == len(selected)
               for x in range(n))

    q1, q2, state = 1, 2, 1
    product = table[q1][q2]
    left_inverse = next(q for q in range(n) if table[q][product] == 0)
    left_association = table[product][state]
    right_association = table[q1][table[q2][state]]
    failed_inverse_composition = table[left_inverse][table[product][state]]
    assert (product, left_inverse) == (3, 5)
    assert q1 in selected and q2 in selected and left_inverse in selected
    assert (left_association, right_association) == (0, 4)
    assert failed_inverse_composition == 5 != state

    # The omitted product row matters: admitting it yields a word with a
    # partial fixed-point set, which is forbidden by perfect isomorphism.
    witness_word = (3, 1, 1, 1, 1, 1)
    images = []
    for initial in range(n):
        current = initial
        for symbol in witness_word:
            current = table[symbol][current]
        images.append(current)
    fixed = [x for x in range(n) if images[x] == x]
    assert fixed == [0, 2, 3, 4, 6, 7]

    result = {
        "status": "VERIFIED_COUNTEREXAMPLE_TO_BROAD_LOOP_PREMISE",
        "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "eye_input_files_read": [],
        "loop": {"order": n, "table": table, "latin_rows_and_columns": True,
                 "two_sided_identity": 0},
        "selected_plaintext_elements": selected,
        "premise_witness": {"q1": q1, "q2": q2, "product": product,
                            "product_left_inverse": left_inverse, "state": state,
                            "(q1*q2)*state": left_association,
                            "q1*(q2*state)": right_association},
        "invalid_source_step": {"left_inverse_times_product": 0,
                                "L_left_inverse(L_product(state))": failed_inverse_composition,
                                "state": state},
        "all_word_certificate": {"complete_generated_group_order": len(group),
                                 "equals_all_mod8_translations": True,
                                 "fixed_point_count_histogram": dict(sorted(fixed_counts.items())),
                                 "transitive": True,
                                 "no_adjacent_repeats": True,
                                 "unique_plaintext_from_state_and_output": True},
        "expanded_alphabet_control": {"added_element": 3, "word": witness_word,
                                      "fixed_states": fixed, "perfect_isomorphism": False},
        "limits": "This is a fully specified mathematical counterexample, not blind key recovery or an Eye encoder. The selected set is not a subloop. The corrected multiplication-closed-subset theorem survives by a different proof. No inference of perfect isomorphism or plaintext equality is made for actual Eye data; hidden-state GAK is outside the fully observed-state theorem."
    }
    text = json.dumps(result, indent=2) + "\n"
    if args.output:
        with args.output.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(text)
    print(text, end="")


if __name__ == "__main__":
    main()
