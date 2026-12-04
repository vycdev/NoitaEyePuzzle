"""Partition the local Kalevala editions and assemble W240 synthetic banks."""

import random
import re
import sys
import unicodedata
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W122"))
import model


INVENTORIES = {
    "EN27": range(240010, 240022),
    "FI30": range(240030, 240042),
}


def stream(seed, role):
    return random.Random(f"W240:{seed}:{role}")


def split_book(inventory, raw):
    book = raw.decode("utf-8-sig").replace("\r\n", "\n")
    if inventory == "EN27":
        book = book[book.index("\nRUNE I.\n"):book.index("\nEPILOGUE\n")]
        heading = r"(?m)^RUNE [IVXLCDM]+\.\n[^\n]+\n"
    else:
        book = book[book.index("  Ensimmäinen runo"):book.index("*** END OF THE PROJECT GUTENBERG")]
        heading = r"(?m)^[ \t]+[^\W\d_]+ runo[ \t]*$"
    starts = list(re.finditer(heading, book))
    assert len(starts) == 50, (inventory, len(starts))
    limits = [match.start() for match in starts[1:]] + [len(book)]
    alphabet = model.ALPHABETS[inventory]
    return tuple(
        " ".join(
            "".join(
                ch if ch in alphabet else " "
                for ch in unicodedata.normalize("NFC", book[match.end():end]).upper()
            ).split()
        )
        for match, end in zip(starts, limits)
    )


def runes(inventory):
    return split_book(inventory, (ROOT / model.SOURCES[inventory]).read_bytes())


class VerseHalf:
    def __init__(self, chunks, first):
        self.chunks = chunks
        self.first = first
        self.cached_offsets = lru_cache(maxsize=256)(
            lambda context, word_start: tuple(self.offsets(context, word_start))
        )

    def offsets(self, context, word_start):
        for rune, text in enumerate(self.chunks):
            if not context:
                options = range(len(text))
            else:
                options = (
                    hit.end(1)
                    for hit in re.finditer(r"(?=(" + re.escape(context) + r"))", text)
                )
            for offset in options:
                if offset == len(text):
                    continue
                if word_start and (text[offset] == " " or (offset and text[offset - 1] != " ")):
                    continue
                yield rune, offset

    def matches(self, prefix, length, word_start, forbidden=(), different=None):
        for width in range(min(2, len(prefix)), -1, -1):
            context = prefix[-width:] if width else ""
            choices = [
                (rune, offset)
                for rune, offset in self.cached_offsets(context, word_start)
                if offset + length <= len(self.chunks[rune])
                and self.chunks[rune][offset] not in forbidden
                and (different is None or not self.chunks[rune].startswith(different, offset))
            ]
            if choices:
                return choices, width
        return [], None

    def draw(self, prefix, length, rng, forbidden):
        choices, width = self.matches(prefix, length, not prefix, forbidden)
        if not choices:
            raise ValueError(f"No source segment after {prefix!r}")
        rune, offset = rng.choice(choices)
        return self.chunks[rune][offset:offset + length], (rune + self.first, offset, width)

    def tails(self, stub, correct):
        choices, width = self.matches(stub, len(correct), True, different=correct)
        origins = {}
        for rune, offset in choices:
            candidate = self.chunks[rune][offset:offset + len(correct)]
            origins.setdefault(candidate, (rune + self.first, offset, width))
        return origins, width, len(choices)


def verse_halves(inventory):
    chunks = runes(inventory)
    return VerseHalf(chunks[:25], 1), VerseHalf(chunks[25:], 26)


def tree(verse, rng, lengths):
    """Use W122's topology and source rule, stopping each leaf at its requested length."""
    bodies = [""] * len(model.NAMES)
    origins = []

    def fill(node, prefix, forbidden):
        leaf = isinstance(node, int)
        stop = lengths[node] if leaf else node[0]
        if stop == len(prefix):
            assert leaf
            bodies[node] = prefix
            return None
        segment, origin = verse.draw(prefix, stop - len(prefix), rng, forbidden)
        origins.append((len(prefix), stop, *origin))
        text = prefix + segment
        if leaf:
            bodies[node] = text
        else:
            used = set()
            for child in node[1]:
                first = fill(child, text, used)
                if first is not None:
                    used.add(first)
        return segment[0]

    fill(model.TREE, "", ())
    model.check_tree(bodies, clipped=True)
    return tuple(bodies), origins


def first_boundary(crib, fork):
    return next(
        (i for i in range(fork + 1, len(crib)) if crib[i - 1] == " " and crib[i] != " "),
        None,
    )


def libraries(early, cribs):
    """Distinct late-source-tree replacements from the opposing source half."""
    for panel, (crib, fork) in enumerate(zip(cribs, model.FORKS)):
        boundary = first_boundary(crib, fork)
        if boundary is not None:
            tails, width, offsets = early.tails(crib[:boundary], crib[boundary:])
            if tails:
                yield panel, boundary, tails, width, offsets


def prepare(inventory, seed, menu):
    early, late = verse_halves(inventory)
    rng = stream(seed, "late-tree")
    for attempts in range(1, 129):
        bodies, origins = tree(late, rng, model.LENGTHS)
        cribs = tuple(row[:model.CRIB] for row in bodies)
        eligible = [row for row in libraries(early, cribs) if len(row[2]) >= 15]
        if eligible:
            break
    else:
        raise ValueError(f"No source-supported bank for {seed}")

    panel, boundary, tails, width, offsets = stream(seed, "terminal-branch").choice(eligible)
    members = [(cribs, "truth", None)]
    for tail in stream(seed, "terminal-tails").sample(sorted(tails), 15):
        replacement = cribs[:panel] + (cribs[panel][:boundary] + tail,) + cribs[panel + 1:]
        members.append((replacement, "terminal", tails[tail]))
    seen = {rows for rows, _, _ in members}
    rival_rng = stream(seed, "early-trees")
    for rival_attempt in range(1, 513):
        rival, segments = tree(early, rival_rng, (model.CRIB,) * len(model.NAMES))
        if rival not in seen:
            members.append((rival, "rival", segments))
            seen.add(rival)
        if len(members) == 32:
            break
    assert len(seen) == len(members) == 32
    stream(seed, "bank-order").shuffle(members)
    bank = [rows for rows, _, _ in members]
    for rows in bank:
        model.check_tree(rows, clipped=True)
    labels = [kind for _, kind, _ in members]
    schedule = stream(seed, "schedule").choice(menu)
    deck = list(range(model.SIZE))
    stream(seed, "deck").shuffle(deck)
    alphabet = model.ALPHABETS[inventory]
    a, b, depth = schedule
    ranks = {letter: (a * p + b) % model.SIZE for p, letter in enumerate(alphabet)}
    wire = [model.encrypt(body, deck, depth, ranks)[0] for body in bodies]
    model.check_tree(wire)
    assert all(x != y for row in wire for x, y in zip(row, row[1:]))
    return (
        {"bank": bank, "wire": [row[:model.CRIB] for row in wire]},
        {"wire": [row[model.CRIB:model.CRIB + model.HOLD] for row in wire]},
        {
            "labels": labels, "bodies": bodies, "deck": deck, "schedule": schedule,
            "wire": wire, "source_attempts": attempts, "rival_attempts": rival_attempt,
            "source_origins": origins, "alternative_origins": [o for _, _, o in members],
            "terminal": {
                "panel": panel, "boundary": boundary, "context": width, "distinct": len(tails),
                "offsets": offsets, "eligible_panels": [row[0] for row in eligible],
            },
        },
    )
