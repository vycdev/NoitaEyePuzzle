"""Exhaust the two-letter, 5- to 7-card withheld-reader and suffix toys."""

from itertools import permutations
from pathlib import Path
from random import Random
import ctypes
import sys

from cf1583_worker import prefix_packet
from cl1466_engine import LayoutCase
from fm1577_common import awake, encrypt
from hr1604_worker import ending_keys, finish_key, prefix_keys, root_result
from hr1604_runtime import write
from lf1458_family import family
from wr1580_toys import brute

SEED = 1604007


def signature(key):
    return tuple(key["q"]), tuple(map(tuple, key["T"]))


def ending_signature(key):
    return signature(key), tuple(map(tuple, key["plaintext"]))


def independent_ending(packet, names, rows):
    n = packet["n"]
    routes = [{(old+1) % n: new for new, old in enumerate(row)} for row in rows]
    readers = {site: x for x, site in enumerate(packet["sites"])}
    text = []
    for crib, glyphs in zip(packet["crib"], packet["ciphertext"], strict=True):
        positions = {glyph: site for site, glyph in enumerate(names)}
        body = []
        for known, glyph in zip(crib, glyphs, strict=True):
            got = readers.get(positions[glyph])
            if got is None or (known is not None and known != got):
                return None
            body.append(got)
            positions = {c: routes[got][site] for c, site in positions.items()}
        text.append(tuple(body))
    return tuple(text)


def checked_case(packet, layouts, moves, stop):
    prefix = prefix_packet(packet)
    oracle = brute(packet["n"], layouts, prefix["crib"], prefix["ciphertext"], moves)
    details = []
    for sites, expected in zip(layouts, oracle, strict=True):
        full = packet | {"sites": list(sites)}
        known = prefix | {"sites": list(sites)}
        to_case = lambda p: LayoutCase(**(p | dict(names={}, moves={})))
        root = root_result(to_case(known), stop)
        kernels = list(prefix_keys(to_case(known), known, exhaust=True))
        actual = {signature(key) for key in kernels}
        assert actual == expected and len(actual) == len(kernels)
        assert not expected or root["status"] == "ROOT_COMPLETE"
        want = {(key, ending) for key in expected
                if (ending := independent_ending(full, *key)) is not None}
        got = {ending_signature(key) for prior in kernels
               if (key := finish_key(full, prior)) is not None}
        assert got == want
        hints = kernels[0] if kernels else None
        enumerated = list(ending_keys(to_case(full), full, prior=hints))
        assert {ending_signature(key) for key in enumerated} == want
        assert len(enumerated) == len(want)
        details.append(dict(sites=list(sites), refuter=root["status"], root_layer=root["layer"],
                            prefix_keys=len(expected), full_keys=len(want),
                            distinct_endings=len({ending for _, ending in want})))
    return details


def main(output, stop):
    rng = Random(SEED)
    rows = []
    for n in (5, 6, 7):
        began = awake()
        layouts = [(0, 1), (0, 2), (0, n-1)]
        assert set(layouts) <= {row["readers"] for row in family(n, 2)}
        moves = [(row, tuple((old+1) % n for old in row)) for row in permutations(range(n))
                 if sum(i != x for i, x in enumerate(row)) <= 4]
        names = rng.sample(range(n), n)
        key = [rng.choice(moves)[0] for _ in range(2)]
        sites = rng.choice(layouts)
        cut, size = 2*n+1, 2*n+4
        text = [[rng.randrange(2) for _ in range(size)] for _ in range(4)]
        cipher = encrypt(text, names, key, sites)
        packet = dict(n=n, a=2, names=[], moves=[], crib=[p[:cut]+[None]*(size-cut) for p in text],
                      sites=None, lm="-", source_model="-", ciphertext=cipher)

        prefix_conflict = [cipher[0][:], cipher[0][:]]
        prefix_conflict[1][0] = (prefix_conflict[1][0]+1) % n
        prefix_bad = packet | dict(ciphertext=prefix_conflict, crib=[packet["crib"][0]]*2)
        # Each reset message follows the same prefix, so it has one deck at the cut.
        # Three distinct next glyphs cannot all occupy its two reader sites.
        suffix_conflict = [cipher[0][:cut] + [x] for x in range(3)]
        suffix_bad = packet | dict(ciphertext=suffix_conflict, crib=[text[0][:cut]+[None]]*3)
        for label, case in (("plant", packet), ("prefix_impossible", prefix_bad),
                            ("ending_impossible", suffix_bad)):
            result = checked_case(case, layouts, moves, stop)
            assert any(x["prefix_keys"] for x in result) == (label != "prefix_impossible")
            assert any(x["full_keys"] for x in result) == (label == "plant")
            if label == "prefix_impossible":
                assert all(x["refuter"] == "UNSAT" for x in result)
            rows.append(dict(cards=n, trial=label, row_pairs=len(layouts)*len(moves)**2,
                             layouts=result, elapsed_from_size_start=awake()-began))
    write(output, dict(status="PASS", seed=SEED, cases=rows,
                       row_pairs=sum(x["row_pairs"] for x in rows)))


if __name__ == "__main__":
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    main(Path(sys.argv[1]), float(sys.argv[2]))
