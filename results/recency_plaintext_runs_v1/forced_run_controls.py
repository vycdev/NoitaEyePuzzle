#!/usr/bin/env python3
"""Generated controls for the depth-one consecutive-ABA plaintext invariant.

No repository corpus, source text, or Eye input is read. This file is both the
frozen control source and its standard-library-only synthetic test runner.
"""
from __future__ import annotations

import itertools
import json
from pathlib import Path


def partitions(n: int):
    """Yield restricted-growth strings representing all set partitions."""
    if n <= 0:
        yield ()
        return
    values = [0] * n

    def visit(i: int, maximum: int):
        if i == n:
            yield tuple(values)
            return
        for value in range(maximum + 2):
            values[i] = value
            yield from visit(i + 1, max(maximum, value))

    yield from visit(1, 0)


def legal_depth_one(bodies: list[list[int]], pool_of: tuple[int, ...]) -> bool:
    """Test no repeated ciphertext label in a plaintext class's body projection."""
    for body in bodies:
        last_by_pool: dict[int, int] = {}
        for label in body:
            pool = pool_of[label]
            if last_by_pool.get(pool) == label:
                return False
            last_by_pool[pool] = label
    return True


def aba_windows(bodies: list[list[int]]) -> list[tuple[int, int]]:
    """Return (body_index, start) for literal consecutive A,B,A windows."""
    found = []
    for body_index, body in enumerate(bodies):
        for i in range(len(body) - 2):
            if body[i] == body[i + 2] and body[i] != body[i + 1]:
                found.append((body_index, i))
    return found


def normalized_letters(text: str) -> str:
    return "".join(char for char in text.upper() if char.isalpha())


def normalized_letters_with_spaces(text: str) -> str:
    chunks = []
    for char in text.upper():
        if char.isalpha():
            chunks.append(char)
        elif char.isspace() and chunks and chunks[-1] != " ":
            chunks.append(" ")
    if chunks and chunks[-1] == " ":
        chunks.pop()
    return "".join(chunks)


def stationary_compatible(cipher: list[int], text: str) -> bool:
    if len(cipher) != len(text):
        return False
    assigned: dict[int, str] = {}
    for label, char in zip(cipher, text):
        if label in assigned and assigned[label] != char:
            return False
        assigned[label] = char
    return True


def required_forced_equalities_hold(
    bodies: list[list[int]], plain: list[list[str]],
) -> bool:
    if len(bodies) != len(plain) or any(len(a) != len(b) for a, b in zip(bodies, plain)):
        return False
    for body, decoded in zip(bodies, plain):
        for i in range(len(body) - 2):
            if body[i] == body[i + 2] and body[i] != body[i + 1]:
                if not (decoded[i] == decoded[i + 1] == decoded[i + 2]):
                    return False
    return True


def forced_run_spans(bodies: list[list[int]]) -> list[dict[str, int]]:
    """Merge overlapping forced triples, resetting span coordinates per body."""
    output = []
    for body_index, body in enumerate(bodies):
        forced = set()
        for i in range(len(body) - 2):
            if body[i] == body[i + 2] and body[i] != body[i + 1]:
                forced.update((i, i + 1, i + 2))
        if not forced:
            continue
        start = previous = min(forced)
        for position in sorted(forced)[1:]:
            if position != previous + 1:
                output.append({"body_index": body_index, "start": start,
                               "end_exclusive": previous + 1,
                               "min_equal_run_length": previous - start + 1})
                start = position
            previous = position
        output.append({"body_index": body_index, "start": start,
                       "end_exclusive": previous + 1,
                       "min_equal_run_length": previous - start + 1})
    return output


def run_controls() -> dict:
    # Exhaust all three-label words through length six and all partitions.
    checks = 0
    implication_checks = 0
    legal_cases = 0
    for length in range(1, 7):
        for word in itertools.product(range(3), repeat=length):
            bodies = [list(word)]
            for partition in partitions(3):
                if not legal_depth_one(bodies, partition):
                    continue
                legal_cases += 1
                for _body_index, i in aba_windows(bodies):
                    # A and B share the same pool; the stationary one-character
                    # class map therefore makes all three plaintext positions equal.
                    assert partition[word[i]] == partition[word[i + 1]]
                    implication_checks += 1
                checks += 1

    # A stationary full-window matcher alone permits ABA -> XYX. The depth-one
    # pool projection rejects it; the XXX positive is legal in a common pool.
    assert stationary_compatible([0, 1, 0], "XYX")
    assert not legal_depth_one([[0, 1, 0]], (0, 1, 2))
    assert stationary_compatible([0, 1, 0], "XXX")
    assert legal_depth_one([[0, 1, 0]], (0, 0, 1))
    assert required_forced_equalities_hold([[0, 1, 0]], [list("XXX")])
    assert not required_forced_equalities_hold([[0, 1, 0]], [list("XYX")])

    # Overlapping consecutive return windows extend the forced equal run.
    overlapping = [[0, 1, 0, 2, 0]]
    spans = forced_run_spans(overlapping)
    assert spans == [{"body_index": 0, "start": 0, "end_exclusive": 5,
                      "min_equal_run_length": 5}]
    assert required_forced_equalities_hold(overlapping, [list("XXXXX")])

    # A longer return gap is a disjunction, not a union of every interior label.
    longer_gap = [[0, 1, 2, 0]]
    gap_partition = (0, 0, 1)
    assert legal_depth_one(longer_gap, gap_partition)
    assert not aba_windows(longer_gap)
    assert gap_partition[0] == gap_partition[1] != gap_partition[2]
    assert forced_run_spans(longer_gap) == []

    # Reset at body boundaries: concatenating the streams creates an ABA that
    # neither independently reset body contains.
    separate_bodies = [[0, 1], [0]]
    assert aba_windows(separate_bodies) == []
    assert aba_windows([separate_bodies[0] + separate_bodies[1]]) == [(0, 0)]

    # Whitespace policy is fixed before any text scan. Letter-only normalization
    # gives XXX; retaining collapsed whitespace yields X X X, not a 3-unit run.
    spaced = "X \nX\tX"
    assert normalized_letters(spaced) == "XXX"
    assert normalized_letters_with_spaces(spaced) == "X X X"
    assert normalized_letters("XXX") == "XXX"
    assert normalized_letters_with_spaces("XXX") == "XXX"

    return {
        "format": "recency-forced-plaintext-run-controls-v1",
        "status": "GENERATED_CONTROLS_PASS",
        "hypothesis": "stationary one-character map; fixed disjoint plaintext-class pools; depth-one recency; body-local memory reset",
        "theorem": "Every literal consecutive ciphertext A,B,A with A!=B forces all three decoded characters equal. Overlapping such windows merge into a longer required equal-character run.",
        "longer_gap_rule": "A...A with multiple interior labels requires at least one interior label to share the endpoint pool; do not union all interiors.",
        "exhaustive_controls": {
            "cipher_alphabet_size": 3,
            "word_lengths": [1, 6],
            "all_set_partitions_checked": 5,
            "legal_word_partition_cases": legal_cases,
            "aba_implication_checks": implication_checks,
        },
        "generated_cases": {
            "stationary_match_XYX_but_recency_rejects": True,
            "stationary_match_XXX_and_recency_accepts": True,
            "overlapping_ABA_forces_five_equal_characters": True,
            "longer_gap_ABCA_legal_when_one_interior_shares_class": True,
            "body_boundary_does_not_create_cross_body_ABA": True,
            "letters_only_normalization": normalized_letters(spaced),
            "letters_with_collapsed_spaces_normalization": normalized_letters_with_spaces(spaced),
        },
        "named_source_test_assessment": {
            "new_conditional_predicate_vs_stationary_mapping": "Yes. A complete stationary match can map ABA to XYX, while fixed depth-one recency rejects that window.",
            "new_exclusion_for_already_closed_complete_named_source_menu": "No. A complete-window source menu already with zero stationary matches cannot gain a new exclusion from a stricter necessary filter; this invariant is redundant for the disposition of that already-closed menu.",
            "broad_language_or_cipher_inference": "None. A finite run count is a falsifiable constraint on a proposed candidate/source window, not a language probability or family exclusion.",
        },
        "corpus_access": {
            "actual_eye_input": False,
            "derived_actual_dataset": False,
            "public_reference_texts": False,
            "private_fixture_or_ninth": False,
        },
        "future_finite_book_menu_frozen_before_any_text_read": {
            "sources": [
                {"path": "data/reference_texts/kalevala_english_pg5186.txt", "role": "named English reference"},
                {"path": "data/reference_texts/kalevala_finnish_pg7000.txt", "role": "named Finnish reference"},
            ],
            "normalizations": ["letters_only", "letters_with_collapsed_spaces"],
            "window_statistics": [
                "body-specific contiguous window survivors under complete stationary-label consistency",
                "survivors after requiring every frozen forced run span to have one repeated character",
                "per-window longest forced equal-character run and exact matched spans",
            ],
            "normalization_and_boundaries": "Freeze normalization and preserve body boundaries; never join bodies or move forced offsets after seeing source matches.",
            "interpretation": "Counts describe only these pinned finite books and menus; they are not broad language probabilities.",
        },
    }


if __name__ == "__main__":
    result = run_controls()
    out = Path(__file__).with_name("FORCED_RUN_RESULT.json")
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], "legal_word_partition_cases": result["exhaustive_controls"]["legal_word_partition_cases"],
                      "aba_implication_checks": result["exhaustive_controls"]["aba_implication_checks"],
                      "result": str(out)}, sort_keys=True))
