"""Exhaustive independent toy-key enumeration and assigned practice checks."""
from itertools import chain, combinations, permutations
from math import factorial
from random import Random
import sys
from time import process_time

from ortools.sat.python import cp_model

from cp2001_data import (DEV, OUT, PAIRED, canonical_key, encode, packet, read, verify_key, write)
from cp2001_model import Model, ReplayClasses, solver

TOY_SEED = 200300
TOY_LAYOUTS = ((4, 2, 2), (4, 3, 3), (5, 3, 2), (5, 3, 3),
               (5, 4, 4), (6, 3, 2), (6, 4, 3), (7, 4, 2))
TOY_LABELS = ("EN", "FI")
TOY_ALPHABETS = {"EN": "aeit ", "FI": "äöåy "}


def key_tuple(key):
    return tuple(tuple(key[name]) for name in ("q", "sites", "separator_row"))


def moves(n, width):
    for support in combinations(range(n), width):
        for order in permutations(support):
            if all(a != b for a, b in zip(support, order, strict=True)):
                row = list(range(n))
                for a, b in zip(support, order, strict=True):
                    row[a] = b
                yield row


def toy(seed, language, dimensions, index):
    n, a, width = dimensions
    rng = Random(seed)
    alphabet = TOY_ALPHABETS[language][:a - 1] + " "
    count = 2 if index % 3 == 1 else 3
    letters = [0, a - 1] if index % 3 == 0 else list(range(a))
    shared = [rng.choice(letters), a - 1]
    plain = [shared + rng.choices(letters, k=2 + rng.randrange(3)) for _ in range(count)]
    if index == 6:
        plain = [[0, a - 1, 1, 0], [1, a - 1, 0, 1]]
    key = dict(q=rng.sample(range(n), n), sites=rng.sample(range(n), a),
               separator_row=rng.choice(list(moves(n, width))))
    k = 2 if index == 4 else index % 4
    glyphs = encode(key, plain)
    result = packet(glyphs, plain, n, a, width, k)
    renamed = rng.sample(range(a - 1), a - 1) + [a - 1]
    new_sites = [key["sites"][renamed.index(x)] for x in range(a)]
    new_plain = [[renamed[x] for x in row] for row in plain]
    assert encode(dict(key, sites=new_sites), new_plain) == glyphs
    assert packet(glyphs, new_plain, n, a, width, k) == result
    if index == 7:
        # A deterministic impossible branch: same state and glyph, opposite token.
        result["ciphertext"][1][0] = result["ciphertext"][0][0]
        result["pattern"][1][0] = (result["pattern"][0][0] + 1) % a
    corpus = ["".join(alphabet[x] for x in row) for row in plain]
    return result, corpus


def oracle(case):
    """Enumerate moves and readers, then complete every crib-compatible reset."""
    n, a, width = (case[k] for k in ("n", "reader_count", "width"))
    space = a - 1
    identity = list(range(n))
    rows = case["ciphertext"]
    cribs = case["pattern"]
    found = {}
    for move in moves(n, width):
        for sites in permutations(identity, a):
            slots = {}
            glyph_slots = {}
            for row, crib in zip(rows, cribs, strict=True):
                origins = identity
                for glyph, token in zip(row, crib):
                    slot = origins[sites[token]]
                    if slots.get(slot, glyph) != glyph or glyph_slots.get(glyph, slot) != slot:
                        break
                    slots[slot] = glyph
                    glyph_slots[glyph] = slot
                    shifted = origins[1:] + origins[:1]
                    origins = [shifted[p] for p in move] if token == space else shifted
                else:
                    continue
                break
            else:
                spare = [x for x in identity if x not in slots]
                for suffix in permutations(x for x in identity if x not in glyph_slots):
                    reset = [None] * n
                    for p, g in chain(slots.items(), zip(spare, suffix, strict=True)):
                        reset[p] = g
                    text = independent_decode(case, reset, sites, move)
                    if text is not None:
                        found[(tuple(reset), sites, tuple(move))] = signature(case, text)
    return found


def independent_decode(case, reset, sites, move):
    lines = []
    space = len(sites) - 1
    for glyphs, crib in zip(case["ciphertext"], case["pattern"], strict=True):
        deck = reset[:]
        text = []
        for t, g in enumerate(glyphs):
            location = deck.index(g)
            if location not in sites:
                return None
            a = sites.index(location)
            if t < len(crib) and crib[t] != a:
                return None
            text.append(a)
            deck = deck[1:] + deck[:1]
            if a == space:
                deck = [deck[src] for src in move]
        lines.append(text)
    return lines


def signature(case, text):
    space = case["reader_count"] - 1
    anchored = {space, *chain.from_iterable(case["pattern"])}
    anonymous = {}
    return tuple(tuple(a if a in anchored else anonymous.setdefault(a, len(anonymous) + space + 1)
                       for a in row) for row in text)


def add_expected_gauge(case, key):
    q, sites, move = key
    missing = sorted(set(range(len(sites) - 1)) - set(chain.from_iterable(case["pattern"])))
    return sites[-1] == 0 and all(sites[a] < sites[b] for a, b in zip(missing, missing[1:]))


def compare(case, expected, symmetry):
    model = Model(case, symmetry=symmetry)
    all_keys = solver(enumerate_all=True)
    found = {}

    def audit(key, plain):
        assert plain == verify_key(case, key)
        fingerprint = key_tuple(key)
        assert fingerprint not in found
        found[fingerprint] = signature(case, plain)

    collector = ReplayClasses(model, audit)
    status = all_keys.solve(model.model, collector)
    assert status == (cp_model.OPTIMAL if expected else cp_model.INFEASIBLE)
    assert found == expected
    classes = [signature(case, plain) for _, plain in collector.witnesses.values()]
    assert len(classes) == len(set(classes))
    assert set(classes) == set(expected.values())
    # Cross-check the class blocker on the smaller cases too. The enumerating
    # collector above tests the complete output set on every case.
    if len(classes) > 24:
        return len(classes), False
    represented = set()
    engine = solver()
    while True:
        status = engine.solve(model.model)
        if status == cp_model.INFEASIBLE:
            break
        assert status == cp_model.OPTIMAL
        key = model.key(engine.value)
        assert key_tuple(key) in expected
        plain = verify_key(case, key)
        label = signature(case, plain)
        assert label not in represented
        represented.add(label)
        model.block_replay(plain)
    assert represented == set(expected.values())
    return len(represented), True


def toy_suite(destination, seed):
    rows = []
    for language in TOY_LABELS:
        for index, dimensions in enumerate(TOY_LAYOUTS):
            sub = seed + 100 * TOY_LABELS.index(language) + index
            case, corpus = toy(sub, language, dimensions, index)
            expected = oracle(case)
            gauged = {key: sig for key, sig in expected.items() if add_expected_gauge(case, key)}
            factor = case["n"]
            unused = case["reader_count"] - 1 - len(set(chain.from_iterable(case["pattern"])) -
                                                   {case["reader_count"] - 1})
            factor *= factorial(unused)
            assert len(expected) == factor * len(gauged)
            assert set(expected.values()) == set(gauged.values())
            classes, blocker = compare(case, expected, False)
            assert compare(case, gauged, True) == (classes, blocker)
            rows.append(dict(language=language, alphabet=TOY_ALPHABETS[language], seed=sub,
                             n=dimensions[0], readers=dimensions[1], width=dimensions[2],
                             planted_symbols=corpus, raw_keys=len(expected), gauge_keys=len(gauged),
                             replay_classes=classes, gauge_factor=factor, repeated_blocker_checked=blocker))
            print(language, dimensions, len(expected), len(gauged), classes, flush=True)
    assert any(r["gauge_keys"] > r["replay_classes"] > 0 for r in rows)
    assert any(r["replay_classes"] > 1 for r in rows)
    assert sum(r["raw_keys"] == 0 for r in rows) >= 2
    write(destination, dict(status="PASS", seed=seed, cases=rows,
                            keys=sum(r["raw_keys"] for r in rows),
                            gauge_keys=sum(r["gauge_keys"] for r in rows),
                            classes=sum(r["replay_classes"] for r in rows),
                            cpu_seconds=round(process_time(), 6)))


def practice(destination, tag):
    from cp2001_data import ROOT

    record = read(OUT / "STAGE0.json")["cases"][tag]
    case = read(ROOT / record["packet"]["path"])
    key = read(ROOT / record["answer"]["path"])
    assert canonical_key(case, key) == key
    occupied = set(key["sites"])
    seen = set(chain.from_iterable(case["pattern"])) - {case["reader_count"] - 1}
    candidates = key["sites"][:]
    site = min(seen)
    candidates[site] = min(set(range(case["n"])) - occupied)
    wrong_site = dict(key, sites=candidates)
    assert independent_decode(case, key["q"], candidates, key["separator_row"]) is None
    moved = [p for p, v in enumerate(key["separator_row"]) if p != v]
    wrong_single = key["separator_row"][:]
    wrong_single[moved[0]] = wrong_single[moved[1]]
    legal_swap = None
    for a, b in combinations(moved, 2):
        other = key["separator_row"][:]
        other[a], other[b] = other[b], other[a]
        if a != other[a] and b != other[b] and independent_decode(
                case, key["q"], key["sites"], other) is None:
            legal_swap = other
            break
    assert legal_swap
    rows = {}
    tests = dict(planted=key, site_change=wrong_site, arrow_change=dict(key, separator_row=wrong_single),
                 legal_arrow_swap=dict(key, separator_row=legal_swap))
    for name, assignment in tests.items():
        start = process_time()
        model = Model(case, fixed=assignment)
        engine = solver()
        outcome = engine.solve(model.model)
        expected = cp_model.OPTIMAL if name == "planted" else cp_model.INFEASIBLE
        assert outcome == expected, (tag, name, engine.status_name(outcome))
        if outcome == cp_model.OPTIMAL:
            assert model.key(engine.value) == {k: key[k] for k in ("q", "separator_row", "sites")}
            for line, path in zip(key["plaintext"], model.paths, strict=True):
                assert line == [engine.value(model.observed[i]) for i in path]
        rows[name] = dict(status=engine.status_name(outcome), shape=model.shape(),
                          cpu_seconds=round(process_time() - start, 6))
        print(tag, name, rows[name], flush=True)
    write(destination, dict(tag=tag, cases=rows, status="PASS"))


if __name__ == "__main__":
    from pathlib import Path
    operation, path, argument = sys.argv[1:]
    if operation == "toys":
        toy_suite(Path(path), int(argument))
    else:
        assert argument in (*DEV, PAIRED)
        practice(Path(path), argument)
