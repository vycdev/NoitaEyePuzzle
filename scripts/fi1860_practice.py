"""Bilingual known-key practice packets for the Noita frame test."""

from collections import deque
from hashlib import sha256
from random import Random
from itertools import combinations

from el1774_model import paired_moves, verify_archive_predicates
from fm1577_common import decrypt, encrypt
from nj1775_model import bank, separated
from fi1860_score import N
from fi1860_setup import digest, tick
from fi1860_sources import Passages

FAMILIES = ("R1", "R2", "R3")
LANGUAGES = ("en", "fi")
LAWS = ("L1249", "W4")
PLANTS, CONTROLS = 10, 20
LEADER_LENGTH = 25
SHARED_LENGTH = 42
PHASE_SUPPORT = 32


def seed(label):
    return int.from_bytes(sha256(f"fi1860/v1/{label}".encode()).digest()[:8], "big")


def pair_depths(bodies):
    return [[i, j, next((k for k, (a, b) in enumerate(zip(bodies[i], bodies[j])) if a != b),
                        min(len(bodies[i]), len(bodies[j])))]
            for i, j in combinations(range(len(bodies)), 2)]


def impose_openings(rows, geometry, rng):
    for depth, children in geometry["opening_tree"]:
        prefix = rows[children[0][0]][:depth]
        used_letters = set()
        for child in children:
            letter = rows[child[0]][depth]
            if letter in used_letters:
                letter = rng.choice(sorted(set(range(27)) - used_letters))
            used_letters.add(letter)
            for i in child:
                rows[i][:depth+1] = prefix + [letter]
    assert pair_depths(rows) == geometry["opening_pairs"]


def leaf_order(tree, rng):
    nodes = {tuple(sorted(i for child in children for i in child)): children
             for _, children in tree}

    def leaves(group):
        if len(group) == 1:
            return group
        children = list(nodes[tuple(group)])
        rng.shuffle(children)
        return [i for child in children for i in leaves(child)]

    return leaves(list(range(9)))


def rotate(deck, shift):
    return deck[shift:] + deck[:shift]


def known_replay(text, cipher, deck, rows, readers):
    """Push/decrypt, pull/re-encrypt, and check explicit physical deck updates."""
    decoded = decrypt([cipher], deck, rows, readers)
    assert decoded == [text]
    assert encrypt(decoded, deck, rows, readers) == [cipher]
    physical = deque(deck)
    for letter, glyph in zip(text, cipher, strict=True):
        assert physical[readers[letter]] == glyph
        physical.rotate(-1)
        physical = deque(physical[src] for src in rows[letter])


def key(law, label):
    readers = bank("no-adjacent", seed(f"{label}/readers"), k=30)
    assert len(readers) == 30 and separated(readers, N)
    # The archived draw has 27 move rows. Add three rows with the identical
    # draw and conditioning law for Å, Ä and Ö with the 30-site reader bank.
    reset, _, moves, _, rejected = paired_moves(
        law, readers, readers, seed(f"{label}/moves"), tick
    )
    from el1774_model import proposal, universal_no_double
    rng = Random(seed(f"{label}/extra-moves"))
    for letter in range(len(moves), len(readers)):
        row = proposal(law, letter, rng)
        while not universal_no_double(row, letter, readers):
            tick()
            rejected += 1
            row = proposal(law, letter, rng)
        moves.append(row)
    # W4's archived verifier takes a fixed 27-row inventory. It is checked on
    # the inherited 27 rows below; all thirty get explicit shape and safety checks.
    verify_archive_predicates(law, reset, moves[:27], readers[:27])
    assert sorted(reset) == list(range(N)) and all(sorted(row) == list(range(N)) for row in moves)
    assert moves[0] == list(range(N))
    for letter, row in enumerate(moves):
        moved = [i for i, old in enumerate(row) if i != old]
        assert universal_no_double(row, letter, readers)
        if law == "W4":
            assert len(moved) == (4 if letter else 0)
        else:
            assert len(moved) in (0, 3, 4)
            assert len(moved) < 4 or all(row[row[i]] == i for i in moved)
    return reset, moves, readers, rejected


def choose_echo(plaintext, frames, deck, moves, readers, rng):
    position = rng.randint(25, 30)
    previous = set()
    for i, body in enumerate(plaintext):
        trial = list(range(len(readers)))
        rng.shuffle(trial)
        for letter in trial:
            glyph = encrypt([body[:position-1] + [letter]], deck, moves, readers)[0][-1]
            if glyph not in previous:
                previous.add(glyph)
                body[position-1] = letter
                frames[i] = glyph
                break
        else:
            raise AssertionError("One distinct glyph per reader guarantees a fresh echo")
    return position


def phased_bodies(plaintext, geometry, phases, common, deck, rows, readers, label):
    """Apply a frame-controlled reset at the start of the copied-passage phase."""
    leaders = [body[:LEADER_LENGTH] for body in plaintext]
    first = encrypt(leaders, deck, rows, readers)
    pads = [p - min(phases) for p in phases]
    rotations = [max(phases) - p for p in phases]
    suffixes = []
    for i, body in enumerate(plaintext):
        used = LEADER_LENGTH + pads[i] + SHARED_LENGTH
        suffixes.append([0] * pads[i] + common + body[used:])
    rng = Random(seed(f"{label}/suffix-reset"))
    for _ in range(N):
        q = rng.sample(range(N), N)
        suffix_decks = [rotate(q, d) for d in rotations]
        second = [encrypt([body], reset, rows, readers)[0]
                  for body, reset in zip(suffixes, suffix_decks, strict=True)]
        if all(a[-1] != b[0] for a, b in zip(first, second, strict=True)):
            break
    else:
        raise AssertionError("Could not draw an adjacent-distinct reset boundary")
    bodies = [a + b for a, b in zip(first, second, strict=True)]
    windows = []
    for w in geometry["windows"]:
        i, j, width, identifier = (w[k] for k in ("i", "j", "n", "id"))
        start = LEADER_LENGTH + (identifier % 9) + pads[i]
        other = LEADER_LENGTH + (identifier % 9) + pads[j]
        assert bodies[i][start:start + width] == bodies[j][other:other + width]
        assert other - start == phases[j] - phases[i]
        windows.append(dict(id=identifier, i=i, j=j, s=start, t=other, n=width, delta=other-start))
    assert len({(w["i"], w["j"], w["s"], w["t"]) for w in windows}) == len(windows)
    for a, b, observed, reset in zip(leaders, suffixes, bodies, suffix_decks, strict=True):
        known_replay(a, observed[:LEADER_LENGTH], deck, rows, readers)
        known_replay(b, observed[LEADER_LENGTH:], reset, rows, readers)
    text = [a + b for a, b in zip(leaders, suffixes, strict=True)]
    return text, bodies, windows, dict(phases=phases, rotations=rotations, pads=pads,
                                       leader_reset=deck, passage_base_reset=q)


def packet(family, kind, ordinal, geometry, source):
    label = f"{family}/{kind}/{ordinal}"
    tick()
    rng = Random(seed(label))
    law, language = LAWS[ordinal // 2 % 2], LANGUAGES[ordinal % 2]
    number = source.choices[language][ordinal // 4 % 2]
    draws = []
    plaintext = [source.fragment(number, draws)[:length] for length in geometry["lengths"]]
    impose_openings(plaintext, geometry, rng)
    deck, moves, readers, rejected = key(law, label)
    frames = rng.sample(range(N), 9)
    truth, windows = {}, []
    if family == "R2":
        band = rng.randrange(N - PHASE_SUPPORT + 1)
        support = range(band, band + PHASE_SUPPORT)
        frames = rng.sample(support, 9)
        phases = frames if kind == "plant" else rng.sample(support, 9)
        common = source.fragment(number, draws)[:SHARED_LENGTH]
        plaintext, bodies, windows, truth = phased_bodies(plaintext, geometry, phases, common, deck,
                                                          moves, readers, label)
    else:
        if kind == "plant" and family == "R1":
            order = leaf_order(geometry["opening_tree"], rng)
            for i, value in zip(order, sorted(frames), strict=True):
                frames[i] = value
            truth["leaf_order"] = order
        if kind == "plant" and family == "R3":
            truth["echo_position"] = choose_echo(plaintext, frames, deck, moves, readers, rng)
        bodies = encrypt(plaintext, deck, moves, readers)
        for text, cipher in zip(plaintext, bodies, strict=True):
            known_replay(text, cipher, deck, moves, readers)
    pairs = pair_depths(bodies)
    assert pairs == geometry["opening_pairs"] == pair_depths(plaintext)
    assert list(map(len, bodies)) == geometry["lengths"]
    assert len(set(frames)) == 9
    assert all(a != b for row in bodies for a, b in zip(row, row[1:]))
    if "echo_position" in truth:
        assert all(row[truth["echo_position"]-1] == f for f, row in zip(frames, bodies, strict=True))
    return dict(family=family, kind=kind, ordinal=ordinal, law=law, language=language,
                book=int(number), draws=draws, frames=frames, bodies=bodies, truth=truth,
                opening_pairs=pairs, windows=windows,
                replayed_messages=len(bodies), replayed_glyphs=sum(map(len, bodies)),
                body_sha256=digest(b"".join(map(bytes, bodies))), rejected_move_rows=rejected)
