"""Audit the compiled path objective and certify whole-bank comparisons."""
from collections import Counter
from itertools import permutations
from math import log
from random import Random
from time import process_time
from unittest.mock import patch

import numpy as np

from ft1578_runtime import read, write
from jl1778_signal import Residual
import jl1778_signal as signal
from nj1775_model import bank as draw_bank, separated
import sp1788_paths as paths

from js1789_fit import Objective, packed, search


def reference(packet, bank, source_paths, n=83):
    """Direct scalar replay of each frozen, withheld-letter path."""
    hard, cost = Residual(packet).score(bank)
    total = 0.
    local = []
    for x in range(packet["a"]):
        move, enabled, confidence, _ = paths.learn_moves(source_paths, bank, x)
        value = 0.
        for a, b, t, u, equal, _, hops in source_paths:
            if x not in (a, b):
                continue
            selected = [(r, clock, d) for r, clock, d in hops if enabled[r]]
            if not selected:
                continue
            p, q = (bank[a] + t) % n, (bank[b] + u) % n
            end = p
            for r, clock, d in selected:
                end = (int(move[int(d > 0), r, (end - clock) % n]) + clock) % n
            reliability = min(confidence[r] for r, _, _ in selected)
            survival = (1. - 4. / n) ** len(hops)
            base = (1. - survival) / n
            pure = base + survival * (p == q)
            informed = base + survival * ((1 - reliability) * (p == q) + reliability * (end == q))
            correction = log(informed if equal else 1 - informed) - log(pure if equal else 1 - pure)
            value += correction
            total += correction if a == b else correction / 2
        local.append(value)
    return hard, -cost, total, local


def fill(sites, used, a, n=83):
    occupied = set(sites)
    partial = dict(zip(used, sites, strict=True))
    assert len(occupied) == len(sites) and separated(sites, n)
    for x in range(a):
        if x not in partial:
            forbidden = {(s + d) % n for s in occupied for d in (-1, 0, 1)}
            site = next(p for p in range(n) if p not in forbidden)
            partial[x] = site
            occupied.add(site)
    return [partial[x] for x in range(a)]


def tiny(i):
    n = 9 + i % 4
    a = 3 if i < 5 else 4
    rng = Random(1789000 + i)
    sites = draw_bank("no-adjacent", 1789030 + i, n=n, k=a)
    q = rng.sample(range(n), n)
    rows = [list(range(n)) for _ in range(a)]
    for x in range(1, a):
        moved = rng.sample(range(n), 3 + x % 2)
        if len(moved) == 3:
            for p, d in zip(moved, moved[1:] + moved[:1], strict=True):
                rows[x][p] = d
        else:
            for p, d in zip(moved, moved[1::-1] + moved[3:1:-1], strict=True):
                rows[x][p] = d
    root = [rng.randrange(a) for _ in range(4)]
    text = [root[:i] + rng.sample(range(a), a) + [rng.randrange(a) for _ in range(15)] for i in range(3)]
    cipher = []
    for body in text:
        deck = q.copy()
        glyphs = []
        for x in body:
            glyphs.append(deck[sites[x]])
            deck = [deck[(r + 1) % n] for r in rows[x]]
        cipher.append(glyphs)
    return dict(a=a, crib=text, ciphertext=cipher), sites, n


def audit(library, archived, out, rule_path=None):
    started = process_time()
    tiny_results = []
    rule = read(rule_path) if rule_path else None
    for i in range(10):
        packet, truth, n = tiny(i)
        with patch.multiple(signal, N=n, SURVIVAL=1 - 4/n), patch.multiple(
                paths, N=n, SURVIVAL=1 - 4/n, IDENTITY=np.arange(n, dtype=np.int16)):
            obj = Objective(packet, library, n=n)
            try:
                solver = dict((bank, score) for score, bank in obj.exact())
                source_paths = tuple(paths.pairs(packet))
                expected = {}
                for row in permutations(range(n), packet["a"]):
                    if row[obj.anchor] != 0 or not separated(row, n):
                        continue
                    hard, pair, path, _ = reference(packet, row, source_paths, n)
                    if hard == 0:
                        expected[bytes(row)] = pair + path
                assert set(solver) == set(expected)
                error = max(abs(solver[bank] - score) for bank, score in expected.items())
                if error >= 1e-8:
                    bad = max(expected, key=lambda bank: abs(solver[bank] - expected[bank]))
                    got = obj.path(np.frombuffer(bad, np.uint8).reshape(1, -1), by_letter=True)
                    raise AssertionError((i, list(bad), error, got, reference(packet, list(bad), source_paths, n)))
                assert abs(max(solver.values()) - max(expected.values())) < 1e-8
                rotated = [(site - truth[obj.anchor]) % n for site in truth]
                assert bytes(rotated) in expected
                true_pair = -Residual(packet).score(rotated)[1]
                best = max(expected.values())
                searched = None
                if rule is not None:
                    result, ranks = search(obj, rule)
                    assert result["status"] == "RANKED" and abs(ranks[0][3] - best) < 1e-8, (i, ranks[0], best)
                    searched = ranks[0][3]
                tiny_results.append(dict(cards=n, banks=len(expected), objective=best, searched_best=searched,
                                         max_error=error, true_path=expected[bytes(rotated)] - true_pair))
            finally:
                obj.close()

    full = {}
    for tag, case in read(archived).items():
        packet, true_sites = case["packet"], case["true_sites"]
        obj = Objective(packet, library)
        try:
            banks = [true_sites, *case.get("alternatives", [])]
            max_error = 0.
            for bank in banks:
                used = packed([[bank[x] for x in obj.used]])
                hard, pair = obj.pair(used)
                path, per = obj.path(used, by_letter=True)
                expected = reference(packet, bank, obj.paths)
                assert int(hard[0]) == expected[0]
                error = max(abs(float(pair[0]) - expected[1]), abs(float(path[0]) - expected[2]),
                            *(abs(float(per[0, i]) - expected[3][x]) for i, x in enumerate(obj.used)))
                max_error = max(max_error, error)
                assert error < 1e-8, (tag, error, path, per, expected)
            full[tag] = dict(banks=len(banks), max_error=max_error, path_pairs=len(obj.paths))
        finally:
            obj.close()

    write(out, dict(status="PASS", tiny=tiny_results, full=full, cpu_seconds=process_time() - started))


class SameRows:
    """Certify exact alternatives allowing a different reset with the planted rows."""
    def __init__(self, packet, key, anchor):
        import lr1776_data as plants

        self.packet = packet
        self.key = plants.rotate_key(key, packet["sites"][anchor])
        self.rows = self.key["T"]
        path = []
        for body, glyphs in zip(key["plaintext"], packet["ciphertext"], strict=True):
            clock = np.arange(83, dtype=np.uint8)
            for x, glyph in zip(body, glyphs, strict=True):
                path.append((x, glyph, clock))
                clock = clock[np.array([(r + 1) % 83 for r in self.rows[x]], dtype=np.intp)]
        self.paths = path
        self.used = tuple(sorted({x for x, _, _ in path}))

    def test(self, bank, *, replay=False):
        reset, inverse = [-1] * 83, [-1] * 83
        for letter, glyph, clock in self.paths:
            p = int(clock[bank[letter]])
            if reset[p] not in (-1, glyph) or inverse[glyph] not in (-1, p):
                return None
            reset[p], inverse[glyph] = glyph, p
        unused = iter(i for i, slot in enumerate(inverse) if slot < 0)
        q = [x if x >= 0 else next(unused) for x in reset]
        if replay:
            import lr1776_data as plants

            evaluated = self.packet | {"sites": bank}
            return plants.physical(evaluated, self.key | {"q": q}, "L1249") | {"reset": q}
        return q
