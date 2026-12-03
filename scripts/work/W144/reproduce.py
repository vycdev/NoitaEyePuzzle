"""Replay public-text extraction, disjoint source draws and exact-bigram trails."""

from bisect import bisect_right
from itertools import accumulate
import random
import time

from packets import ALPHABETS, BOOK_NUMBERS, BULK, LENGTHS, RESULTS, bodies, dump, historical, load, pin, read_book
from verify_main import parse, replay_trail, replay_window


def decode(vector, alphabet, mapping):
    return ["".join(alphabet[mapping[site]] for site in row) for row in bodies(bytes.fromhex(vector))]


def verify_primary(language, late, cohort, control_packets, encoder):
    number = BOOK_NUMBERS[language]
    alphabet = ALPHABETS[language]
    occupied = [set() for _ in late]
    source_rng = random.Random(14400000 + number)
    key_rng = random.Random(14410000 + number)
    control_rng = random.Random(14420000 + number)
    cells, traversals = 0, 0
    for case in cohort:
        for width, observed, text in zip(LENGTHS, case["offsets"], case["source"]):
            rune, offset, _ = replay_window(late, occupied, width, source_rng)
            assert [rune, offset, width] == observed
            assert late[rune][offset:offset + width] == text
            cells += width
        key = encoder["single83"](key_rng, len(alphabet))
        assert key == case["physical_key"]
        packet = control_packets[case["case"]]
        order = case["orders"]["primary"]["bigram"]
        original_side = order.index(0)
        mapping = case["ring"]["lambda_"]
        assert decode(packet["vectors"][original_side], alphabet, mapping) == case["source"]
        for i, attempts in enumerate(case["attempts"], start=1):
            decoy = decode(packet["vectors"][order.index(i)], alphabet, mapping)
            for text, observed, total in zip(case["source"], decoy, attempts):
                for draw in range(1, (total or 32) + 1):
                    alternative = replay_trail(text, control_rng)
                    traversals += 1
                    assert (alternative != text) == (draw == total)
                assert alternative == observed
    return occupied, dict(source_characters=cells, control_traversals=traversals)


def reserve_source_intervals(late, occupied, cases):
    origins = tuple(accumulate((0, *(len(rune) + 1 for rune in late))))
    for case in cases:
        for row in case["offsets"]:
            if isinstance(row, int):
                rune = bisect_right(origins, row) - 1
                position, width = row - origins[rune], 700
            else:
                rune, position, width = row
            assert 0 <= position <= len(late[rune]) - width
            occupied[rune].update(range(position, position + width))


def verify_fresh(language, late, occupied, pairs, encoder):
    number = BOOK_NUMBERS[language]
    alphabet = ALPHABETS[language]
    source_rng = random.Random(14500000 + number)
    key_rng = random.Random(14510000 + number)
    windows, cells = 0, 0
    for ordinary, edited in pairs:
        assert ordinary["offsets"] == edited["offsets"]
        assert ordinary["ring"] == edited["ring"]
        for j, width in enumerate((*LENGTHS, 160)):
            rune, offset, _ = replay_window(late, occupied, width, source_rng)
            assert ordinary["offsets"][j] == [rune, offset, width]
            if j < len(LENGTHS):
                assert late[rune][offset:offset + width] == ordinary["sources"][j]
            windows += 1
            cells += width
        key = encoder["single83"](key_rng, len(alphabet))
        assert encoder["ring_key"](key) == ordinary["ring"]
        for plant in (ordinary, edited):
            ring = plant["ring"]
            tokens = plant["vectors"][0]
            assert decode(tokens, alphabet, ring["lambda_"]) == plant["sources"]
            assert encoder["encrypt_ring"](ring, list(bodies(bytes.fromhex(tokens)))) == plant["ciphertext"]
    return dict(new_disjoint_windows=windows, new_window_characters=cells, plaintexts=2 * len(pairs))


def run():
    begun = time.monotonic()
    initial = load(BULK / "evaluator.json")["cases"]
    source = load(BULK / "source/evaluator.json")["cases"]
    fresh = load(BULK / "match/evaluator.json")["cases"]
    payload = load(BULK / "primary.input.json")
    assert payload["evaluator_sha256"] == pin(BULK / "evaluator.json")["sha256"]
    controls = {p["case"]: p for p in payload["packets"] if p["menu"] == "bigram"}
    encoder = historical()
    receipts = {}
    for language, alphabet in ALPHABETS.items():
        other, digest = parse(language)
        independent = [" ".join("".join(c if c in alphabet else " " for c in rune).split()) for rune in other]
        early, late = read_book(language)
        assert independent == early + late
        cohort = [case for case in initial if case["language"] == language]
        occupied, audit = verify_primary(language, late, cohort, controls, encoder)
        reserve_source_intervals(late, occupied, [case for case in source if case["language"] == language])
        check = [case for case in fresh if case["case"].startswith(language)]
        fresh_audit = verify_fresh(language, late, occupied, list(zip(check[::2], check[1::2])), encoder)
        receipts[language] = dict(
            fresh=fresh_audit, primary=audit, book_sha256=digest, training_symbols=sum(map(len, early)),
            test_symbols=sum(map(len, late)), normalized_runes=len(independent),
        )
    dump(RESULTS / "source_replay.json", dict(books=receipts, elapsed_seconds=time.monotonic() - begun))
    print(receipts)


if __name__ == "__main__":
    run()
