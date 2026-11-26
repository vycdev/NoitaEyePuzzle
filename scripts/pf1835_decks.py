"""Pushed panel generators with verified public prose and fresh seed namespaces."""

from collections import deque
from functools import cache
from hashlib import sha256
from pathlib import Path
from random import Random
from unittest.mock import patch

from pf1835_runtime import ROOT, WORK, read

import as1834_sources
import cz1759_packets
import lr1776_data
import lw1780_data
from cz1759_model import prefix_lengths
from el1774_model import IDENTITY, N, Practice, banks, paired_moves, proposal
from fm1577_common import decrypt, encrypt
from ls1748_data import encode
from nj1775_model import bank, separated
from nj1775_run import parse_body
from wr1784_checks import draw as draw_w4

FRAME_PATH = "results/commtrim_1761_20261125/PROTOCOL.json"
SOURCE_PATH = "results/driftrule_1810_20261126/SOURCES_FINAL.json"
CELLS = tuple((law, lang) for law in ("L1249", "W4") for lang in ("en", "fi"))


@cache
def frame():
    return read(FRAME_PATH)["framing"]


@cache
def books():
    return read(SOURCE_PATH)["selected"]


def seed(label):
    return int.from_bytes(sha256(f"PANELFIT1835/v1/{label}".encode()).digest()[:16], "big")


def reader_seed(namespace, master, purpose):
    return int.from_bytes(sha256(f"{namespace}/{master}/{purpose}".encode()).digest()[:8], "big")


def digest(rows):
    return sha256(bytes(glyph for row in rows for glyph in row)).hexdigest()


def setup(check, restore=False):
    with patch.object(as1834_sources, "WORK", WORK):
        as1834_sources.read_books(restore=restore, check=check)
    bodies = {}
    for specs in books().values():
        for book in specs:
            path = WORK / "sources" / Path(book["raw"]["path"]).name
            plain = parse_body(path.read_text(encoding=book["encoding"]))[1]
            assert sha256(plain.encode()).hexdigest() == book["normalized_sha256"]
            bodies[book["id"]] = plain
    return Practice(frame(), bodies)


def replay(text, cipher, reset, moves, sites):
    """Use a physical rotation in addition to the panel's pull-coordinate replay."""
    assert encrypt(text, reset, moves, sites) == cipher
    assert decrypt(cipher, reset, moves, sites) == text
    for plain, observed in zip(text, cipher, strict=True):
        deck = deque(reset)
        for letter, glyph in zip(plain, observed, strict=True):
            assert deck[sites[letter]] == glyph
            deck.rotate(-1)
            deck = deque(deck[old] for old in moves[letter])
    return len(text)


def panel_draw(model, book, namespace, label):
    master = seed(label)
    if namespace == "wr1784":
        return draw_w4(model, book, master)
    with patch.object(lr1776_data, "seed",
                      lambda purpose: reader_seed(namespace, master, purpose)):
        return lr1776_data.draw(model, book, "L1249", "no-adjacent", label)


def stage0_decks(model, check):
    controls = []
    for lang, specs in books().items():
        for namespace in ("fs1817", "fs1822", "wr1784"):
            check()
            label = f"stage0/{namespace}/{lang}"
            packet, key, details = panel_draw(model, specs[0], namespace, label)
            cipher = packet["ciphertext"]
            n = replay(key["plaintext"], cipher, key["q"], key["T"], packet["sites"])
            assert details["stats"]["doubles"] == 0
            controls.append(dict(generator=namespace, language=lang, book=specs[0]["id"],
                                 messages=n, attempts=details["attempts"], sha256=digest(cipher)))
        for law in ("L1249", "W4"):
            for generator in ("el1774", "nj1775"):
                label = f"stage0/{generator}/{lang}/{law}"
                text, _ = model.source(specs[1], seed(label + "/text"))
                if generator == "el1774":
                    sites, conditioned, _ = banks("random", seed(label + "/bank"), check)
                    reset, rows, _, _, _ = paired_moves(law, sites, conditioned,
                                                        seed(label + "/key"), check)
                else:
                    sites = bank("no-adjacent", seed(label + "/bank"))
                    rng = Random(seed(label + "/key"))
                    reset = rng.sample(range(N), N)
                    rows = [proposal(law, letter, rng) for letter in range(len(sites))]
                cipher = model.replay(text, reset, rows, sites)
                n = replay(text, cipher, reset, rows, sites)
                controls.append(dict(generator=generator, law=law, language=lang,
                                     book=specs[1]["id"], messages=n, sha256=digest(cipher)))
    return controls


def ensemble_draw(model, law, lang, label, ordinal, check, layout="no-adjacent"):
    """Keep one source per draw and independently redraw whole keys on doubles."""
    book = books()[lang][ordinal % 2]
    tag = f"{label}/{law}/{lang}/{ordinal}"
    text, _ = model.source(book, seed(tag + "/text"))
    limit = 4096 if law == "C0nd" else 64
    for attempt in range(1, limit + 1):
        if attempt % 16 == 1:
            check()
        sites = bank(layout, seed(f"{tag}/{attempt}/bank"))
        assert separated(sites, N)
        rng = Random(seed(f"{tag}/{attempt}/key"))
        reset = rng.sample(IDENTITY, N)
        moves = [proposal(law, letter, rng) for letter in range(len(sites))]
        # Predict the physical adjacent repeats without encrypting discarded keys.
        bad = {(a, b) for a in range(len(sites)) for b in range(len(sites))
               if (moves[a][sites[b]] + 1) % N == sites[a]}
        if any((a, b) in bad for body in text for a, b in zip(body, body[1:])):
            continue
        cipher = model.replay(text, reset, moves, sites)
        assert prefix_lengths(cipher) == model.pairs
        assert all(a != b for body in cipher for a, b in zip(body, body[1:]))
        if ordinal < 2:
            assert replay(text, cipher, reset, moves, sites) == 9
        return cipher, dict(book=book["id"], attempts=attempt, sha256=digest(cipher))
    raise RuntimeError(f"{tag} exhausted {limit} whole-key draws")


def cache_source_encoding(model):
    """The inherited source builder reads the same encoded books each draw."""
    corpus = {plain: encode(plain, 27) for plain in model.bodies.values()}
    return patch.object(cz1759_packets, "encode", lambda plain, a: corpus[plain])
