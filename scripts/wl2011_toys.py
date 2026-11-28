"""Count projected toy models by independent exhaustive deck and word enumeration."""
from itertools import combinations, permutations, product
from random import Random
from time import process_time

from cz1759_model import prefix_lengths
from fm1577_common import encrypt
from wl2011_model import Encoding, check_closure_proof, closure_conflict
from wl2011_replay import verify
from wl2011_runtime import check_clock, seed

def legal_schedules(length, limit):
    def visit(prefix, age):
        if len(prefix) == length:
            yield prefix
            return
        if age < limit:
            yield from visit((*prefix, 0), age + 1)
        if age:
            yield from visit((*prefix, 1), 0)
    return list(visit((), 0))

def independent(packet, windows, bounds, limit):
    glyphs, n = packet["glyphs"], packet["n"]
    visible = [set() for _ in glyphs]
    for i, j, d in packet["opening_pairs"]:
        visible[i].update(range(d + 1))
        visible[j].update(range(d + 1))
    ties = []
    for i, s, j, t, width in windows:
        for d in range(width):
            visible[i].add(s + d)
            visible[j].add(t + d)
            ties.append((i, s + d, j, t + d))
    if any(body[t] == body[t + 1] for body, selected in zip(glyphs, visible, strict=True)
           for t in selected if t + 1 in selected):
        return set()
    schedules = [flags for flags in product(*(legal_schedules(len(row), limit) for row in glyphs))
                 if all(flags[i][:d] == flags[j][:d] and not (flags[i][d] and flags[j][d])
                        for i, j, d in packet["opening_pairs"])
                 and all(flags[i][s] == flags[j][t] for i, s, j, t in ties)]
    solutions = set()
    for move in permutations(range(n)):
        if not bounds[0] <= sum(i != p for i, p in enumerate(move)) <= bounds[1]:
            continue
        for deck in permutations(range(n)):
            for flags in schedules:
                states = []
                for sequence, body, selected in zip(flags, glyphs, visible, strict=True):
                    slots, q = {}, deck
                    for t, space in enumerate(sequence):
                        if t in selected:
                            slots[t] = q.index(body[t])
                            if (slots[t] == 0) != bool(space):
                                break
                        q = tuple(q[(a + 1) % n] for a in move) if space else q[1:] + q[:1]
                    else:
                        states.append(slots)
                if len(states) == len(glyphs) and all(states[i][s] == states[j][t] for i, s, j, t in ties):
                    solutions.add((deck, move, flags))
    return solutions

def sample(rng, index):
    n = (3, 4, 5)[index % 3]
    max_word = 2 + int(index % 4 == 0)
    widths = (2, min(4, n)) if index % 2 else (2, 2)
    text = [[0, 1, 2, 0, 2], [0, 2, 1, 2, 0, 2]]
    if index % 4 == 0:
        text[0] = [0, 1, 1, 2, 0]
        text[1] = [0, 2, 1, 1, 2, 0]
    windows = [[0, 1, 1, 2, 4]]
    candidates = [row for row in permutations(range(n))
                  if widths[0] <= sum(p != q for p, q in enumerate(row)) <= widths[1]]
    for _ in range(300):
        deck = rng.sample(range(n), n)
        move = list(rng.choice(candidates))
        readers = rng.sample(range(1, n), 2) + [0]
        glyphs = encrypt(text, deck, [list(range(n)), list(range(n)), move], readers)
        if all(a != b for row in glyphs for a, b in zip(row, row[1:])):
            break
    else:
        # With a tiny bank there may be no double-free key for this exact text.
        # Retain this exhaustively enumerable negative toy.
        pass
    if index % 3 != 1:
        q = 2 + index % 3
        glyphs[1][q] = (glyphs[1][q] + 1) % n
    packet = dict(n=n, lengths=list(map(len, glyphs)), opening_pairs=prefix_lengths(glyphs),
                  windows=windows, glyphs=glyphs)
    return packet, widths, max_word

def run():
    rng = Random(seed("toy"))
    rows = []
    for i in range(30):
        check_clock()
        packet, widths, limit = sample(rng, i)
        windows = packet["windows"]
        expected = independent(packet, windows, widths, limit)
        conflict = closure_conflict(packet, [(1, windows[0])])
        if conflict:
            assert not expected and check_closure_proof(packet, [(1, windows[0])], conflict)
        enc = Encoding(packet, widths, limit)
        start = process_time()
        try:
            enc.extend([1])
            actual = set()
            while True:
                status, found, _ = enc.solve(start + 12)
                assert status != "CAPPED"
                if status == "UNSAT":
                    break
                assert verify(packet, windows, found, *widths, limit)
                item = tuple(found["deck"]), tuple(found["move"]), tuple(map(tuple, found["schedule"]))
                assert item not in actual
                actual.add(item)
                enc.f.add([-lit for lit in enc.pin(found)])
            assert expected == actual, (i, len(expected), len(actual))
        finally:
            enc.close()
        rows.append(dict(case=i, n=packet["n"], bounds=widths, max_word=limit,
                         count=len(expected), closure_proof=bool(conflict)))
    assert sum(row["count"] > 0 for row in rows) >= 5
    assert sum(row["count"] == 0 for row in rows) >= 5
    return rows
