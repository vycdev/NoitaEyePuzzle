"""Exact additions to the pinned W4 whole-text route formula."""
from collections import Counter
from math import comb, factorial, log2
from random import Random

from fm1577_common import LENGTHS, replay
from sc1409_replay_sat import FALSE

ARMS = ("S", "K1", "K2", "K3")
K3_SEED = 1592003
TOY_SEED = 1592007
DERANGEMENTS = (1, 0, 1, 2, 9)


def support(row):
    return tuple(p for p, old in enumerate(row) if p != old)


def supplied_letters(a):
    return sorted(Random(K3_SEED).sample(range(a), a // 2))


def clues(arm, q, rows):
    if arm == "S":
        return None
    if arm == "K1":
        return [list(support(row)) for row in rows]
    if arm == "K2":
        return q
    if arm == "K3":
        return [[x, rows[x]] for x in supplied_letters(len(rows))]
    raise ValueError(arm)


def free_choices(case):
    emitted = {g for body in case.ciphertext for g in body}
    fixed_glyphs = emitted | set(case.names.values())
    active = {x for body in case.crib for x in body[:-1]}
    return sorted(set(range(case.n)) - fixed_glyphs), sorted(set(range(case.a)) - active - case.moves.keys())


def canonicalize(case, q, rows):
    """Choose one key per unused-glyph / unused-action class for this text."""
    glyphs, letters = free_choices(case)
    positions = sorted(q.index(g) for g in glyphs)
    renumbered = list(q)
    for p, g in zip(positions, glyphs, strict=True):
        renumbered[p] = g
    canonical_rows = list(rows)
    for x in letters:
        canonical_rows[x] = list(range(case.n))
    return renumbered, canonical_rows


def add_arm(pool, arm, hint):
    if pool.names is None:
        return
    f = pool.formula
    with f.section("arm"):
        if arm == "S":
            assert hint is None
            glyphs, letters = free_choices(pool.case)
            for left, right in zip(glyphs, glyphs[1:]):
                smaller = FALSE
                for p in range(pool.case.n):
                    f.add(-pool.names.inverse[right].get(p, FALSE), smaller)
                    smaller = f.either((smaller, pool.names.inverse[left].get(p, FALSE)))
            for x in letters:
                f.add(pool.moves[x].options[0, ()])
        elif arm == "K1":
            for move, positions in zip(pool.moves, hint, strict=True):
                f.add(*(lit for (k, _), lit in move.options.items() if k == len(positions)))
                for j, p in enumerate(positions):
                    f.add(move.select[j][p])
        elif arm == "K2":
            for choices, glyph in zip(pool.names.forward, hint, strict=True):
                f.add(choices.get(glyph, FALSE))
        elif arm == "K3":
            assert [x for x, _ in hint] == supplied_letters(pool.case.a)
            for x, row in hint:
                for lit in pool.moves[x].assumptions(row):
                    f.add(lit)
        else:
            raise ValueError(arm)


def matches(case, arm, hint, q, rows):
    if arm == "S":
        return canonicalize(case, q, rows) == (q, rows)
    return clues(arm, q, rows) == hint


def information(n, rows):
    legal_rows = sum(comb(n, k) * count for k, count in enumerate(DERANGEMENTS))
    return dict(S=0.0, K1=sum(log2(legal_rows / DERANGEMENTS[len(support(row))]) for row in rows),
                K2=log2(factorial(n)), K3=len(supplied_letters(len(rows))) * log2(legal_rows))


def physical(packet, certificate):
    """Verify all reads forward, by ciphertext-driven decoding and in reverse."""
    assert list(map(len, packet["ciphertext"])) == list(LENGTHS)
    assert certificate["plaintext"] == packet["crib"]
    assert replay(packet, certificate, "W4") == 9
    n, readers = packet["n"], packet["sites"]
    q, rows = certificate["q"], certificate["T"]
    for body, glyphs in zip(certificate["plaintext"], packet["ciphertext"], strict=True):
        positions = [q.index(g) for g in range(n)]
        for x in body:
            push = [0] * n
            for dest, source in enumerate(rows[x]):
                push[(source + 1) % n] = dest
            positions = [push[p] for p in positions]
        deck = [None] * n
        for g, p in enumerate(positions):
            deck[p] = g
        for x, g in zip(reversed(body), reversed(glyphs), strict=True):
            previous = [None] * n
            for dest, source in enumerate(rows[x]):
                previous[(source + 1) % n] = deck[dest]
            assert previous[readers[x]] == g
            deck = previous
        assert deck == q
    return dict(messages=9, letters=sum(LENGTHS), forward=True, decoded=True, reverse=True)


def emission_entries(key, readers):
    """Return actual pull entries and reset sites on the path of each read."""
    q, rows, text = (key[field] for field in ("q", "T", "plaintext"))
    entries, initial = set(), set()
    for body in text:
        for t, x in enumerate(body):
            p = readers[x]
            for earlier in reversed(body[:t]):
                entries.add((earlier, p))
                p = (rows[earlier][p] + 1) % len(q)
            initial.add(p)
    return entries, initial


def grade(packet, planted, witness):
    result = physical(packet, witness)
    n = packet["n"]
    for label, key in (("planted", planted), ("witness", witness)):
        moves, sites = emission_entries(key, packet["sites"])
        result[label + "_paths"] = dict(
            move_agreement=sum(planted["T"][x][p] == witness["T"][x][p] for x, p in moves),
            move_entries=len(moves),
            reset_agreement=sum(planted["q"][p] == witness["q"][p] for p in sites),
            reset_entries=len(sites))
    result["reset_agreement"] = sum(planted["q"][p] == witness["q"][p] for p in range(n))
    result["reset_slots"] = n
    return result


def symmetry_audit(packet, case, answer):
    emitted = Counter(g for body in packet["ciphertext"] for g in body)
    text_counts = Counter(x for body in packet["crib"] for x in body[:-1])
    free_glyphs, unused_rows = free_choices(case)
    return dict(emitted_glyph_count=len(emitted), nonterminal_letter_count=len(text_counts),
                free_unseen_glyphs=free_glyphs, unused_unpinned_rows=unused_rows,
                unused_planted_support={x: list(support(answer["T"][x])) for x in unused_rows},
                natural_key_class_size=factorial(len(free_glyphs)) *
                (1 + comb(case.n, 2) + 2*comb(case.n, 3) + 9*comb(case.n, 4)) ** len(unused_rows))
