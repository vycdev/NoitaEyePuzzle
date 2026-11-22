"""Literal practice codecs and complete-set checks for the row sweep."""

from itertools import permutations
from random import Random

from fm1577_common import awake, decrypt
from ore1638_search import WORK, native_records, native_sweep, witness


def literal_read(packet, key, fixed):
    n = packet["n"]
    readers = packet["sites"]
    result = []
    for ciphertext, constraint in zip(packet["ciphertext"], fixed, strict=True):
        deck = key["q"][:]
        body = []
        for glyph, required in zip(ciphertext, constraint, strict=True):
            matches = [x for x, slot in enumerate(readers) if deck[slot] == glyph]
            if not matches or required is not None and required != matches[0]:
                return None
            x = matches[0]
            body.append(x)
            rotated = deck[1:] + deck[:1]
            deck = [rotated[old] for old in key["T"][x]]
        result.append(body)
    return result


def literal_emit(text, key, readers):
    """Push cards to their inverse row destinations after a left rotation."""
    n = len(key["q"])
    result = []
    for line in text:
        deck = list(key["q"])
        glyphs = []
        for x in line:
            glyphs.append(deck[readers[x]])
            after = [None] * n
            for old_site, glyph in enumerate(deck):
                after[key["T"][x].index((old_site - 1) % n)] = glyph
            deck = after
        result.append(glyphs)
    return result


def legal_witness(packet, key):
    readers = packet["sites"]
    n = packet["n"]
    assert sorted(key["q"]) == list(range(n)) and len(key["T"]) == packet["a"]
    assert all(sorted(row) == list(range(n)) and sum(x != y for x, y in enumerate(row)) <= 4
               for row in key["T"])
    assert len(set(readers)) == packet["a"]
    assert literal_emit(key["plaintext"], key, readers) == packet["ciphertext"]
    for text, known in zip(key["plaintext"], packet["crib"], strict=True):
        assert len(text) == len(known)
        assert all(x == y or y is None for x, y in zip(text, known, strict=True))
    return len(packet["ciphertext"])


def literal_set(packet, seed, fixed, enforce_width=True):
    n, a = packet["n"], packet["a"]
    options = [(-1, None)]
    for x in range(a):
        for perm in permutations(range(n)):
            if list(perm) != seed["T"][x] and (
                not enforce_width or sum(i != old for i, old in enumerate(perm)) <= 4
            ):
                options.append((x, perm))
    matches = {}
    for x, row in options:
        key = seed.copy()
        if x >= 0:
            key["T"] = seed["T"].copy()
            key["T"][x] = list(row)
        output = literal_read(packet, key, fixed)
        if output is not None:
            matches[x, row] = tuple(map(tuple, output))
    return matches, len(options)


def is_four_cycle(row):
    active = [i for i, x in enumerate(row) if i != x]
    return len(active) == 4 and row[row[active[0]]] != active[0]


def make_toys():
    # The four-cycle witness is selected by physical, not language, criteria.
    rng = Random(1638001)
    n, a = 5, 4
    catalogue = [list(row) for row in permutations(range(n))
                 if sum(i != x for i, x in enumerate(row)) <= 4]
    found = {}
    for draw in range(1, 1801):
        weak = 1
        readers = sorted(rng.sample(range(n), a))
        seed = dict(q=rng.sample(range(n), n), T=[rng.choice(catalogue) for _ in range(a)])
        text = [[rng.randrange(a) for _ in range(length)] for length in (4, 5, 3)]
        cipher = literal_emit(text, seed, readers)
        cuts = [rng.randrange(1, len(line)) for line in text]
        crib = [line[:cut] + [None] * (len(line) - cut) for line, cut in zip(text, cuts, strict=True)]
        packet = dict(n=n, a=a, sites=readers, names=[], moves=[], crib=crib, ciphertext=cipher)
        fixed = [known if i == weak else line for i, (known, line) in enumerate(zip(crib, text))]
        expected, _ = literal_set(packet, seed, fixed)
        seed_text = tuple(map(tuple, text))
        variants = set(expected.values()) - {seed_text}
        if "no_repair" not in found and not variants:
            found["no_repair"] = (draw, packet, seed, fixed, weak, {})
        if "requires_four_cycle" not in found and variants:
            targets = sorted(variants)
            for target in targets:
                repairs = [(x, row) for (x, row), decoded in expected.items() if decoded == target]
                if all(x >= 0 and is_four_cycle(row) for x, row in repairs):
                    found["requires_four_cycle"] = (
                        draw, packet, seed, fixed, weak, dict(target_keys=len(repairs))
                    )
                    break
        if "protected_body_changes" not in found:
            relaxed, _ = literal_set(packet, seed, crib)
            violations = [(x, row) for (x, row), output in relaxed.items()
                          if any(output[i] != seed_text[i] for i in range(len(text)) if i != weak)]
            if violations:
                assert not any(key in expected for key in violations)
                found["protected_body_changes"] = (
                    draw, packet, seed, fixed, weak, dict(rejected_legal_changes=len(violations))
                )
        if len(found) == 3:
            break
    assert len(found) == 3
    return found


def run_toys(deadline):
    entries = []
    hits, counts = WORK / "toy.hits", WORK / "toy.counts"
    fixtures = make_toys()
    rng = Random(1638002)
    for i in range(24):
        n = i % 3 + 4
        a = n - 1
        readers = sorted(rng.sample(range(n), a))
        options = [list(row) for row in permutations(range(n)) if sum(j != x for j, x in enumerate(row)) <= 4]
        seed = dict(q=rng.sample(range(n), n), T=rng.choices(options, k=a))
        text = [[rng.randrange(a) for _ in range(length)] for length in (7, 8, 9)]
        weak = i % len(text)
        crib = [line[:3] + [None] * (len(line) - 3) for line in text]
        cipher = literal_emit(text, seed, readers)
        if i % 4 == 0:
            cipher[weak][-1] = (cipher[weak][-1]+1) % n
        if i % 4 == 1:
            cipher[(weak + 1) % 3][0] = (cipher[(weak + 1) % 3][0] + 1) % n
        packet = dict(n=n, a=a, sites=readers, names=[], moves=[], crib=crib, ciphertext=cipher)
        fixed = [known if j == weak else line for j, (known, line) in enumerate(zip(crib, text))]
        fixtures[f"random_{i}"] = (i, packet, seed, fixed, weak, {})
    for label, (draw, packet, key, fixed, weak, audit) in fixtures.items():
        expected, tested = literal_set(packet, key, fixed)
        sweep = native_sweep(packet, key, fixed, weak, WORK / "sweep.dylib", hits, counts,
                             deadline, all_keys=True)
        exact = {}
        for x, row, tail in native_records(hits, packet["n"]):
            cert = witness(key, fixed, weak, x, row, tail)
            legal_witness(packet, cert)
            assert cert["plaintext"] == decrypt(packet["ciphertext"], cert["q"], cert["T"], packet["sites"])
            identifier = (x, tuple(row) if row is not None else None)
            assert identifier not in exact
            exact[identifier] = tuple(map(tuple, cert["plaintext"]))
        assert sweep["complete"] and sweep["tested_including_seed"] == tested
        assert exact == expected and len(exact) == sweep["legal_keys"]
        groups = set(exact.values())
        assert len(groups) == sweep["distinct_texts"]
        entries.append(dict(label=label, draw=draw, keys_tested=tested,
                            matches=len(exact), texts=len(groups), **audit))
    # Put the existing selector-side dedup boundary under the same oracle too.
    for label, (_, packet, key, fixed, weak, _) in fixtures.items():
        expected, _ = literal_set(packet, key, fixed)
        sweep = native_sweep(packet, key, fixed, weak, WORK / "sweep.dylib", hits, counts, deadline)
        actual = [tuple(map(tuple, witness(key, fixed, weak, x, row, tail)["plaintext"]))
                  for x, row, tail in native_records(hits, packet["n"])]
        assert sweep["complete"] and len(actual) == len(set(actual)) == sweep["distinct_texts"]
        assert set(actual) == set(expected.values()), label
    return entries
