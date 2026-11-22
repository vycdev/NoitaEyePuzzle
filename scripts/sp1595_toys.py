"""Compare complete projected key sets with independent brute force on tiny decks."""
from contextlib import ExitStack
import ctypes
from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path
from random import Random
import sys

from cl1466_engine import LayoutCase
from fm1577_common import awake, decrypt, draw_row, encrypt, write
from sp1595_search import SupportSearch

TOY_SEED = 1595007


def fingerprint(q, rows):
    return tuple(q), tuple(map(tuple, rows))


def toy(n, a, width, rng):
    sites = [n * x // a for x in range(a)]
    letters = ([[0] * 20] if a == 1 else
               [[0, 1] + [rng.randrange(a) for _ in range(15)],
                [1, 0] + [rng.randrange(a) for _ in range(14)]])
    reset = rng.sample(range(n), n)
    for _ in range(200):
        rows = [draw_row(rng, n, f"W{width}") for _ in range(a)]
        cipher = encrypt(letters, reset, rows, sites)
        if len({glyph for line in cipher for glyph in line}) == n:
            return LayoutCase(n, a, {}, {}, cipher, letters, "-", "-", sites)
    raise AssertionError("toy did not visit every glyph")


def brute(case, width):
    n = case.n
    legal_rows = [row for row in permutations(range(n))
                  if sum(dst != src for dst, src in enumerate(row)) <= width]
    keys = set()
    checked = 0
    for rows in product(legal_rows, repeat=case.a):
        checked += 1
        slot_names, name_slots = {}, {}
        for text, glyphs in zip(case.crib, case.ciphertext, strict=True):
            # Walk positions of named reset cards forward using a push map.
            positions = list(range(n))
            pushes = [{(src + 1) % n: dst for dst, src in enumerate(row)} for row in rows]
            for letter, glyph in zip(text, glyphs, strict=True):
                original = positions.index(case.readers[letter])
                if slot_names.get(original, glyph) != glyph or name_slots.get(glyph, original) != original:
                    break
                slot_names[original], name_slots[glyph] = glyph, original
                positions = [pushes[letter][p] for p in positions]
            else:
                continue
            break
        else:
            unnamed = sorted(set(range(n)) - set(slot_names))
            remaining = sorted(set(range(n)) - set(name_slots))
            for free in permutations(remaining):
                reset = (slot_names | dict(zip(unnamed, free, strict=True)))
                keys.add(fingerprint([reset[p] for p in range(n)], rows))
    return keys, checked


def enumerate_keys(case, width, deadline, prefix):
    found = set()
    with ExitStack() as stack:
        search = SupportSearch(stack, case, width, prefix=prefix)
        while awake() < deadline:
            status, certificate = search.step(deadline, lambda: None)
            if status == "UNSAT":
                return found, search.summary()
            if status == "REFUTED":
                continue
            assert status == "SAT", status
            signature = search.exact.support_signature(set(search.checker.get_model()))
            support = search.exact.support_assumptions(signature)
            while True:
                q, rows = certificate["q"], certificate["T"]
                key = fingerprint(q, rows)
                assert encrypt(case.crib, q, rows, case.readers) == case.ciphertext
                assert decrypt(case.ciphertext, q, rows, case.readers) == case.crib
                assert key not in found
                found.add(key)
                search.checker.add_clause([-lit for lit in search.exact.assumptions(q, rows)])
                more = search.solve_sliced(search.checker, support, deadline, lambda: None)
                assert more is not None
                if not more:
                    break
                certificate = search.exact.witness(set(search.checker.get_model()))
            search.exclude_last_witness(certificate)
    raise TimeoutError("toy enumeration")


def run(output, start, cap, prefix):
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    rng = Random(TOY_SEED)
    tests = []
    for n in (5, 6, 7):
        for width in (4, 8):
            plant = toy(n, 2 if n == 5 else 1, width, rng)
            wanted, count = brute(plant, width)
            assert wanted
            cases = [(plant, wanted, count, "plant")]
            for delta in range(1, n):
                changed = plant.ciphertext[0].copy()
                changed[-1] = (changed[-1] + delta) % n
                impossible = LayoutCase(n, plant.a, {}, {}, [changed, *plant.ciphertext[1:]],
                                        plant.crib, "-", "-", plant.readers)
                no_keys, count = brute(impossible, width)
                if not no_keys:
                    break
            else:
                raise AssertionError("no impossible last-symbol mutation")
            cases.append((impossible, no_keys, count, "impossible"))
            for case, wanted, count, name in cases:
                found, stats = enumerate_keys(case, width, start+cap-.6, prefix)
                assert found == wanted, (n, width, name, len(found), len(wanted))
                digest = sha256(json.dumps(sorted(found), separators=(",", ":")).encode()).hexdigest()
                tests.append(dict(cards=n, width=width, condition=name, rows=case.a,
                                  brute_move_tuples=count, matching_keys=len(found),
                                  keyset_sha256=digest, checker_calls=stats["checker_calls"],
                                  blocking_clauses=stats["blocking_clauses"]))
    write(output, dict(status="PASS", seed=TOY_SEED, prefix=prefix, tests=tests))


if __name__ == "__main__":
    output, start, cap, prefix = sys.argv[1:]
    run(Path(output), float(start), float(cap), int(prefix))
