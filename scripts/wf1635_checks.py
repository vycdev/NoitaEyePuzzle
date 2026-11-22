"""Compare complete tiny key projections to direct physical practice walks."""
from dataclasses import replace
from itertools import permutations, product
from pathlib import Path
from random import Random
import sys

from cf1583_worker import prefix_packet, transfer
import cf1583_worker as prefix
from cg1426_pool import ProjectedModel
from ck1571_transport import CheckedCadical
from cl1466_engine import LayoutCase
from cs1590_toys import SEED, trials
from fm1577_common import decrypt, encrypt, legal, replay, write
from fm1577_encoding import witness
from fm1577_toys import check_rows, key_signature, packet
from lg1603_worker import key_hint, key_stream, restrict
from sc1409_sat import FixedValues
from wf1635_search import move_width


def step(deck, row):
    """Rotate, then push each old card through the row's inverse."""
    inverse = [0] * len(row)
    for to, origin in enumerate(row):
        inverse[origin] = to
    result = [0] * len(row)
    for origin, glyph in enumerate((*deck[1:], deck[0])):
        result[inverse[origin]] = glyph
    return result


def physical_encode(text, q, rows, readers):
    result = []
    for body in text:
        deck, line = q, []
        for letter in body:
            line.append(deck[readers[letter]])
            deck = step(deck, rows[letter])
        result.append(line)
    return result


def physical_decode(case, q, rows):
    reader = {slot: letter for letter, slot in enumerate(case.readers)}
    text = []
    for ciphertext, crib in zip(case.ciphertext, case.crib, strict=True):
        deck, line = q, []
        for glyph, known in zip(ciphertext, crib, strict=True):
            letter = reader.get(deck.index(glyph))
            if letter is None or (known is not None and known != letter):
                return None
            line.append(letter)
            deck = step(deck, rows[letter])
        text.append(line)
    return text


def oracle(case, candidates):
    signatures = set()
    for q, rows in candidates:
        text = physical_decode(case, q, rows)
        if text is not None:
            signatures.add(key_signature(dict(q=q, T=rows, plaintext=text)))
    return signatures


def prefix_projection(case):
    with CheckedCadical() as solver:
        pool = prefix.build(solver, case, "W4")
        values = ProjectedModel(FixedValues(solver))
        while solver.solve():
            key, _ = witness(pool, values)
            yield key_signature(key)
            pool.formula.add(*(-literal for literal in transfer(pool, key)))


def compare(case, candidates):
    data = packet(case)
    left = prefix_packet(data)
    crop = replace(case, ciphertext=left["ciphertext"], crib=left["crib"])
    prior = prefix.search("prefix", left, crop)["certificate"]
    expected_prefix = oracle(crop, candidates)
    assert (key_signature(prior) in expected_prefix) if prior else not expected_prefix
    prefix_keys = list(prefix_projection(crop))
    assert len(prefix_keys) == len(expected_prefix) and set(prefix_keys) == expected_prefix
    expected = oracle(case, candidates)
    expected_texts = {row[2] for row in expected}
    seed = key_hint(data, prior)
    assert seed is None or key_signature(seed) in expected
    keys = [key_signature(key) for key in key_stream(data, case, prior, seed, projection="key")]
    texts = [key_signature(key) for key in key_stream(data, case, prior, seed)]
    assert len(keys) == len(expected) and set(keys) == expected
    assert len(texts) == len(expected_texts) and {row[2] for row in texts} == expected_texts
    assert all(row in expected for row in texts)
    return dict(prefix_keys=len(prefix_keys), full_keys=len(keys), endings=len(texts),
                oracle_candidates=len(candidates), replay_seed=seed is not None)


def five_site_cases():
    n, readers = 6, [0, 2, 4]
    universe = list(permutations(range(n)))
    legal_rows = [list(row) for row in universe if sum(i != x for i, x in enumerate(row)) <= 5]
    assert len(legal_rows) == 455
    assert check_rows(n, readers, universe, "W5") == [len(legal_rows)] * 3
    shapes = {"cycle5": [1, 2, 3, 4, 0, 5], "cycle3_plus_swap": [1, 2, 0, 4, 3, 5]}
    too_wide = [1, 2, 3, 4, 5, 0]
    assert not legal(too_wide, 1, readers, "W5", n)
    assert all(legal(row, 1, readers, "W5", n) and not legal(row, 1, readers, "W4", n)
               for row in shapes.values())
    q = [2, 5, 1, 3, 0, 4]
    text = [[1, 1, 0, 2, 1, 2, 0, 1, 0, 2, 1],
            [0, 2, 1, 2, 0, 1, 1, 0, 2, 1, 0],
            [2, 1, 2, 0, 0, 1, 2, 2, 1, 0, 2]]
    names = {j: q[j] for j in (1, 3, 4)}
    free_slots = [j for j in range(n) if j not in names]
    identity = list(range(n))
    records = []
    for label, planted in shapes.items():
        other = shapes["cycle3_plus_swap" if label == "cycle5" else "cycle5"]
        fixed = {0: other, 2: identity}
        candidates = []
        for reset_order, row in product(permutations(q[j] for j in free_slots), legal_rows):
            reset = q[:]
            for slot, glyph in zip(free_slots, reset_order, strict=True):
                reset[slot] = glyph
            candidates.append((reset, [fixed[0], row, fixed[2]]))
        rows = [fixed[0], planted, fixed[2]]
        ciphertext = physical_encode(text, q, rows, readers)
        assert ciphertext == encrypt(text, q, rows, readers)
        assert decrypt(ciphertext, q, rows, readers) == text
        for length, cut in ((3, 1), (11, 2), (11, 5), (11, 11)):
            crib = [line[:cut] + [None]*(length-cut) for line in text]
            case = LayoutCase(n, 3, names, fixed, [line[:length] for line in ciphertext],
                              crib, "-", "-", readers)
            result = compare(case, candidates)
            assert result["full_keys"] > 0
            records.append(dict(shape=label, length=length, cut=cut, **result))

        # A fully supplied six-site row would otherwise re-encrypt this text.
        illegal_rows = [fixed[0], too_wide, fixed[2]]
        illegal_cipher = physical_encode(text, q, illegal_rows, readers)
        forbidden = LayoutCase(n, 3, dict(enumerate(q)), dict(enumerate(illegal_rows)),
                               illegal_cipher, text, "-", "-", readers)
        bad_packet = packet(forbidden)
        bad_key = dict(q=q, T=illegal_rows, plaintext=text)
        try:
            replay(bad_packet, bad_key, "W5")
        except AssertionError:
            pass
        else:
            raise AssertionError("A six-site row passed physical legality")
    assert any(row["endings"] > 1 for row in records)
    return records


def run(output):
    restrict([output, output.with_suffix(".json.tmp")])
    w4 = []
    rng = Random(SEED)
    with move_width(4):
        for cards in (5, 6, 7):
            for label, case, candidates in trials(cards, rng):
                w4.append(dict(cards=cards, label=label, **compare(case, candidates)))
    assert len(w4) == 84
    assert sum(row["full_keys"] for row in w4) == 8223
    assert sum(row["endings"] for row in w4) == 116
    with move_width(5):
        w5 = five_site_cases()
    write(output, dict(status="PASS", width_four=w4, width_five=w5,
                       six_site_rows_rejected=720-455, matrix_rows_checked=3*720))


if __name__ == "__main__":
    import ctypes

    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    output, _stop = sys.argv[1:]
    run(Path(output))
