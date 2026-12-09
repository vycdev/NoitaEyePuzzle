"""Packet geometry, fixed controls, and prior implementations used by W443."""

from collections import Counter
from itertools import accumulate
from pathlib import Path
import random
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BULK = ROOT / "generated/work_W443"
RESULTS = ROOT / "results/work/W443"
NOTE = ROOT / "notes/work/WORK_W443.md"
sys.path.insert(0, str(ROOT / "scripts/work/W380"))

import method as w380
from method import ALPHABET, FRAME, LENGTHS, OFFSETS, BookDraws

GENRES = ("verse", "prose")
PACKETS = 16
KEY_TRIES = 32
CASE_CPU = 120.0
SEED = "W443:20261209"
SUFFIXES = (("SSA", "SSÄ"), ("STA", "STÄ"), ("LLA", "LLÄ"), ("LTA", "LTÄ"),
            ("NA", "NÄ"), ("LLE",), ("KSI",))
WORD = re.compile(r"[A-ZÅÄÖ]+")
CONTROLS = ("shuffle", "shift")
METHODS = ("morphology", "w380", "frequency")
PINNED = (
    w380.KALEVALA, w380.PROSE,
    ROOT / "data/reference_texts/kalevala_manifest.json",
    ROOT / "data/raw/manifest.json",
    ROOT / "notes/work/WORK_W380.md",
    ROOT / "notes/work/WORK_W409.md",
)


def rng(*parts):
    return random.Random(":".join(map(str, (SEED, *parts))))


def source_books():
    verse = w380.book_runes("FI")[0]
    prose = w380.read_tales()[0]
    assert len(verse) == len(prose) == 50
    assert sum(len(section) - 3 for section in verse[:16]) == 153_436
    return dict(verse=verse, prose=prose)


def configure_w380(genre):
    w380.GENRE = genre
    w380.design.BULK = BULK
    w380.design.rng = rng
    w380.anchor.rng = rng
    w380.rng = rng


def tickets():
    for genre in GENRES:
        sections = list(range(17, 51))
        rng("sections", genre).shuffle(sections)
        shifted = set(rng("shift-packets", genre).sample(range(1, PACKETS + 1), 8))
        for packet in range(1, PACKETS + 1):
            assigned = sorted(sections[2 * (packet - 1):2 * packet])
            yield genre, packet, assigned, packet in shifted


def draw(sections, genre, packet, assigned, independent=False):
    sampler = BookDraws([(s, 0, sections[s - 1]) for s in assigned], [], genre, independent)
    return sampler.draw(LENGTHS, rng("windows", genre, packet))


def rare_names(verse_training, text):
    train = Counter("".join(verse_training))
    test = Counter("".join(text))
    eligible = (letter for letter in ALPHABET if letter != " " and test[letter] and train[letter] >= 100)
    hidden = sorted(eligible, key=lambda letter: (test[letter], letter))[:5]
    if len(hidden) != 5:
        raise ValueError("fewer than five observed eligible letters")
    return sorted(map(ALPHABET.index, hidden))


def word_slots(sections, positions, text):
    """Keep only source words fully inside each cut window."""
    result = []
    for (section, start, width), row, base in zip(positions, text, OFFSETS):
        source = sections[section - 1]
        slots = []
        for match in WORD.finditer(row):
            lo, hi = match.span()
            begins_inside = lo == 0 and start > 0 and source[start - 1] != " "
            ends_inside = hi == width and start + width < len(source) and source[start + width] != " "
            if not (begins_inside or ends_inside):
                slots.append(list(range(base + lo, base + hi)))
        result.append(slots)
    return result


def shuffled_order(slots, genre, packet):
    order = list(range(sum(LENGTHS)))
    for body, words in enumerate(slots, 1):
        draw = rng("shuffle", genre, packet, body)
        for word in words:
            permutation = word[:]
            draw.shuffle(permutation)
            for dest, source in zip(word, permutation):
                order[dest] = source
    return order


def shifted_slots(slots, genre, packet):
    result = []
    for body, words in enumerate(slots, 1):
        widths = list(map(len, words))
        eligible = [i for i in range(len(widths) - 1) if abs(widths[i] - widths[i + 1]) in (1, 2)]
        rng("shift", genre, packet, body).shuffle(eligible)
        target = (len(eligible) + 1) // 2
        used = set()
        for i in eligible:
            if len(used) // 2 >= target:
                break
            if i not in used and i + 1 not in used:
                widths[i], widths[i + 1] = widths[i + 1], widths[i]
                used.update((i, i + 1))
        packed = [cell for word in words for cell in word]
        ends = list(accumulate(widths, initial=0))
        result.append([packed[lo:hi] for lo, hi in zip(ends, ends[1:])])
    return result


def groups(catalogue, truth, hidden, genre, packet, deadline, independent=False):
    configure_w380(genre)
    selection = w380.selection(catalogue, hidden, packet, deadline, independent=independent)
    reps = selection["representatives"]
    vectors = sorted(set(reps) | {truth})
    return vectors, dict(groups=-selection["rank"][0], crop=selection["start"],
                         representatives=len(reps), forced_admission=truth not in reps)
