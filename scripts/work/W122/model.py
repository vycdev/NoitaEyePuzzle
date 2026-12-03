"""Synthetic W122 inputs built from the two local Kalevala editions."""

import hashlib
import itertools
import random
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from tier1_affine_rank_insertion import ALPHABETS, LENGTHS, eligible
from tier1_insertion_crib_projection import encrypt

NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
SOURCES = {
    "EN27": "data/reference_texts/kalevala_english_pg5186.txt",
    "FI30": "data/reference_texts/kalevala_finnish_pg7000.txt",
}
SEEDS = {"EN27": range(122010, 122014), "FI30": range(122020, 122024)}
TREE = (2, ((24, (0, 1, 2)), (5, (3, (9, (4, (20, (6, 7, 8)))), 5))))
FORKS = (24, 24, 24, 5, 9, 5, 20, 20, 20)
CRIB, HOLD = 24, 8
SIZE = 83
ARMS = ("true", "alternate", "swap")


def stream(seed, role):
    return random.Random(f"W122:{seed}:{role}")


def common_prefix(first, second):
    return next(
        (i for i, (x, y) in enumerate(zip(first, second)) if x != y),
        min(len(first), len(second)),
    )


def expected_prefix(i, j):
    for stop, group in (
        (24, {0, 1, 2}), (20, {6, 7, 8}), (9, {4, 6, 7, 8}), (5, set(range(3, 9)))
    ):
        if i in group and j in group:
            return stop
    return 2


def check_tree(rows, clipped=False):
    for i, j in itertools.combinations(range(len(rows)), 2):
        length = expected_prefix(i, j)
        if clipped:
            length = min(length, len(rows[i]), len(rows[j]))
        assert common_prefix(rows[i], rows[j]) == length, (i, j, length)


class Verse:
    def __init__(self, inventory):
        self.alphabet = ALPHABETS[inventory]
        path = SOURCES[inventory]
        raw = (ROOT / path).read_bytes()
        book = raw.decode("utf-8-sig")
        if inventory == "EN27":
            verse = book[book.index("RUNE I."):book.index("\nEPILOGUE\r\n")]
            verse = re.sub(r"(?m)^RUNE [IVXLCDM]+\.\r?\n[^\n]*\n", "", verse)
        else:
            verse = book[book.index("  Ensimmäinen runo"):book.index("*** END OF THE PROJECT GUTENBERG")]
            verse = re.sub(r"(?m)^ *[A-ZÅÄÖ][\w-]+ runo\r?$", "", verse)
        verse = unicodedata.normalize("NFC", verse).upper()
        self.text = " ".join(
            "".join(ch if ch in self.alphabet else " " for ch in verse).split()
        )
        self.offsets = {}
        self.source = {
            "path": path,
            "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "normalized_tokens": len(self.text),
        }

    def offsets_after(self, context):
        if context not in self.offsets:
            self.offsets[context] = tuple(
                hit.end(1) for hit in re.finditer(r"(?=(" + re.escape(context) + r"))", self.text)
            )
        return self.offsets[context]

    def draw(self, prefix, length, rng, forbidden=(), different=None):
        for width in range(min(2, len(prefix)), -1, -1):
            context = prefix[-width:] if width else ""
            if context:
                offsets = self.offsets_after(context)
            elif prefix:
                offsets = range(len(self.text))
            else:
                offsets = (0, *self.offsets_after(" "))
            choices = [
                i for i in offsets
                if i + length <= len(self.text)
                and self.text[i] not in forbidden
                and (different is None or not self.text.startswith(different, i))
            ]
            if choices:
                offset = rng.choice(choices)
                return self.text[offset:offset + length], (offset, width)
        raise ValueError(f"No natural continuation after {prefix!r}")


def draw_bodies(verse, rng):
    bodies = [""] * len(NAMES)
    segments = []

    def fill(node, prefix, forbidden):
        stop = LENGTHS[node] if isinstance(node, int) else node[0]
        addition, source = verse.draw(prefix, stop - len(prefix), rng, forbidden)
        segments.append((len(prefix), stop, *source))
        full = prefix + addition
        if isinstance(node, int):
            bodies[node] = full
        else:
            used = set()
            for child in node[1]:
                used.add(fill(child, full, used))
        return addition[0]

    fill(TREE, "", ())
    check_tree(bodies)
    return bodies, segments


def swap_choices(cribs):
    choices = []
    for body, (crib, fork) in enumerate(zip(cribs, FORKS)):
        frozen = crib[:fork + 1]
        tail = crib[fork + 1:]
        repeated = sorted(ch for ch in set(tail) if tail.count(ch) >= 2 and ch not in frozen)
        choices.extend((body, a, b) for a, b in itertools.combinations(repeated, 2))
    return choices


def swap_classes(cribs, choice):
    changed = list(cribs)
    body, a, b = choice
    changed[body] = changed[body].translate(str.maketrans(a + b, b + a))
    check_tree(changed, clipped=True)
    return changed


def alternate_tails(verse, cribs, seed):
    rng = stream(seed, "alternate")
    changed, locations = [], []
    for crib, fork in zip(cribs, FORKS):
        if fork >= CRIB - 1:
            changed.append(crib)
            locations.append(None)
            continue
        prefix, previous = crib[:fork + 1], crib[fork + 1:]
        tail, source = verse.draw(prefix, len(previous), rng, different=previous)
        changed.append(prefix + tail)
        locations.append(source)
    assert changed != cribs
    check_tree(changed, clipped=True)
    return changed, locations


def plant_packet(verse, inventory, seed, menu):
    schedule = stream(seed, "schedule").choice(menu)
    deck = list(range(SIZE))
    stream(seed, "deck").shuffle(deck)
    rng = stream(seed, "verse")
    for attempt in range(1, 129):
        bodies, segments = draw_bodies(verse, rng)
        cribs = [row[:CRIB] for row in bodies]
        choices = swap_choices(cribs)
        if choices:
            break
    else:
        raise ValueError(f"No eligible repeated-class control for {seed}")

    choice = stream(seed, "swap").choice(choices)
    alternate, alt_locations = alternate_tails(verse, cribs, seed)
    swap = swap_classes(cribs, choice)
    a, b, depth = schedule
    ranks = {ch: (a * p + b) % SIZE for p, ch in enumerate(verse.alphabet)}
    assert depth not in ranks.values()
    cipher = [encrypt(body, deck, depth, ranks)[0] for body in bodies]
    check_tree(cipher)
    assert all(x != y for row in cipher for x, y in zip(row, row[1:]))
    packet = {
        "seed": seed,
        "inventory": inventory,
        "cribs": dict(zip(ARMS, (cribs, alternate, swap))),
        "cipher": [row[:CRIB] for row in cipher],
    }
    hold = {"seed": seed, "cipher": [row[CRIB:CRIB + HOLD] for row in cipher]}
    truth = {
        "seed": seed, "schedule": schedule, "deck": deck, "bodies": bodies, "cipher": cipher,
        "attempts": attempt, "source_segments": segments, "alternate_locations": alt_locations,
        "swap_choice": choice, "eligible_swaps": len(choices),
    }
    return packet, hold, truth
