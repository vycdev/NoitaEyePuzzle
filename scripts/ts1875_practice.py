"""Test natural-tree recovery under the three Noita practice deck laws."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import permutations
from random import Random

from ts1875_sources import ALPHABET, normalize
from ts1875_stage0 import check
from ts1875_tree import Scanner, forks, glyph_windows, postfork_ties, score, tree, trim


LAWS = ("L1249", "W4", "C0nd")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)


def seed(label):
    return int.from_bytes(sha256(f"treescan-1875/v1/{label}".encode()).digest()[:8], "big")


def encode(rows, law, label):
    from el1774_model import paired_moves, proposal, universal_no_double, verify_archive_predicates
    from fm1577_common import decrypt, encrypt
    from nj1775_model import bank, separated

    readers = bank("no-adjacent", seed(f"{label}/{law}/readers"), k=len(ALPHABET))
    assert separated(readers, 83)
    reset, _, moves, _, rejects = paired_moves(law, readers, readers, seed(f"{label}/{law}/moves"), check)
    verify_archive_predicates(law, reset, moves, readers[:len(moves)])
    generator = Random(seed(f"{label}/{law}/extra_rows"))
    for letter in range(len(moves), len(readers)):
        move = proposal(law, letter, generator)
        while not universal_no_double(move, letter, readers):
            check()
            rejects += 1
            move = proposal(law, letter, generator)
        moves.append(move)
    assert all(universal_no_double(row, i, readers) for i, row in enumerate(moves))
    assert all(sorted(row) == list(range(83)) for row in moves)
    text = [[ALPHABET.index(char) for char in row] for row in rows]
    cipher = encrypt(text, reset, moves, readers)
    assert decrypt(cipher, reset, moves, readers) == text
    from collections import deque
    for clear, encoded in zip(text, cipher, strict=True):
        physical = deque(reset)
        for letter, glyph in zip(clear, encoded, strict=True):
            assert physical[readers[letter]] == glyph
            physical.rotate(-1)
            physical = deque(physical[src] for src in moves[letter])
    return cipher, rejects


def correctness():
    manual_rows = ["aba1qqq", "aba2qqq", "abb1xxx", "abb2xxx", "abd", "ab",
                   "aba1qqq", "ab", "xba8yyy"]
    manual_pairs = ((0, 1, 3), (0, 2, 2), (1, 2, 2))
    scanner = Scanner(manual_rows)
    fixture = tree(manual_pairs, 3)
    assert set(scanner.rows(fixture)) == {
        (a, b, c) for a, b in [(0, 1), (1, 0), (6, 1), (1, 6), (2, 3), (3, 2)]
        for c in ([2, 3, 4] if a in {0, 1, 6} else [0, 1, 4, 6])}
    assert scanner.count(fixture) == 20
    measured = score(["abxcopy", "abycopy", "acz"], [(0, 3, 1, 3, 4), (0, 3, 2, 2, 4)],
                     [(0, 1, 3), (0, 2, 4), (0, 1, 2)])
    assert measured == dict(w=1, t=1, window_hits=[0], window_unknown=[1],
                            tie_hits=[0], tie_unknown=[1])
    assert postfork_ties(["abxcopy", "abycopy", "acz"], ((0, 1, 2), (0, 2, 1), (1, 2, 1))) == [
        (0, 1, 3), (0, 1, 4), (0, 1, 5), (0, 1, 6)]
    a, b = tuple(range(28)), tuple(reversed(range(28)))
    expected_window = [(0, 1, 1, 2, 25)]
    assert glyph_windows([(91, *a[:25]), (92, 93, *b[:25])], ((0, 1, 0),)) == expected_window
    assert glyph_windows([(91, *a[:25]), (92, 93, *b[:25])], ((0, 1, 0),), expected_window) == expected_window
    assert trim(expected_window) == [(0, 10, 1, 11, 7)]
    assert normalize(" Ääni, Åbo  ÖL, don't. Ça! ", "spaces") == "ääni åbo öl dont ca"
    assert normalize(" Ääni, Åbo  ÖL, don't. Ça! ", "folded_letters") == "aaniabooldontca"
    rng = Random(seed("exhaustive"))
    case_counts = []
    for _ in range(100):
        rows = ["".join(rng.choices("abc", k=rng.randrange(1, 10))) for _ in range(7)]
        query_rows = rng.sample(rows, 4)
        try:
            pairs = forks(query_rows)
        except ValueError:
            continue
        node = tree(pairs, 4)
        scanner = Scanner(rows)
        expected = set()
        for indexes in permutations(range(len(rows)), 4):
            if all(len(rows[indexes[a]]) > d and len(rows[indexes[b]]) > d
                   and rows[indexes[a]][:d] == rows[indexes[b]][:d]
                   and rows[indexes[a]][d] != rows[indexes[b]][d] for a, b, d in pairs):
                expected.add(indexes)
        actual = list(scanner.rows(node))
        assert scanner.count(node) == len(actual) == len(set(actual))
        assert set(actual) == expected
        case_counts.append(len(actual))
    assert len(case_counts) >= 40, len(case_counts)
    return dict(hand_tests=7, exhaustive_cases=len(case_counts),
                exhaustive_tuples=len(case_counts) * 840, exact_hits=sum(case_counts))


def choose(pool, case, used):
    mode = ("letters", "spaces", "folded_letters", "folded_spaces")[case % 4]
    normalized = [normalize(text, mode) for _, text in pool.units]
    by_initial = defaultdict(dict)
    for i, text in enumerate(normalized):
        if len(text) >= 40 and i not in used:
            by_initial[text[0]].setdefault(text[:36], i)
    eligible = [list(units.values()) for initial, units in sorted(by_initial.items()) if len(units) >= 10]
    rng = Random(seed(f"heldout/{case}"))
    assert eligible
    sample = sorted(rng.sample(rng.choice(eligible), 10))
    shuffled = rng.sample(range(10), 9)
    used.update(sample)
    return mode, sample, shuffled, [normalized[i] for i in sample]


def plants(pools):
    receipts = []
    for pool_index, pool in enumerate(pools):
        used = set()
        for case in range(2 * pool_index, 2 * pool_index + 2):
            check()
            mode, sample, target, texts = choose(pool, case, used)
            plaintext = [texts[k][:LENGTHS[i]] for i, k in enumerate(target)]
            plain_pairs = forks(plaintext)
            scanner = Scanner(texts)
            decks = []
            for law in LAWS:
                encoded, rejects = encode(plaintext, law, f"plant/{case}")
                pairs = forks(encoded)
                assert pairs == plain_pairs
                node = tree(pairs, 9)
                matches = scanner.count(node)
                returned_at = next((i for i, row in enumerate(scanner.rows(node), 1)
                                    if list(row) == target), None)
                windows = glyph_windows(encoded, pairs)
                ties = postfork_ties(encoded, pairs)
                known = score(plaintext, windows, ties)
                trimmed = score(plaintext, trim(windows), ties)
                decks.append(dict(law=law, exact_tree_matches=matches, planted_return_index=returned_at,
                                  printed_symbols=sum(map(len, encoded)), row_rejects=rejects,
                                  windows=len(windows), w=known["w"], w_trimmed=trimmed["w"],
                                  ties=len(ties), t=known["t"]))
            receipts.append(dict(case=case, edition=pool.edition, normalization=mode,
                                 pool_units=[pool.units[i][0] for i in sample],
                                 planted_unit_ordinals=target, forks=plain_pairs, decks=decks,
                                 pass_all_laws=all(row["planted_return_index"] is not None for row in decks)))
    return dict(recall=sum(item["pass_all_laws"] for item in receipts), count=len(receipts),
                by_law=dict(Counter(row["law"] for item in receipts for row in item["decks"]
                                    if row["planted_return_index"] is not None)), cases=receipts)
