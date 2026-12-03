"""Verse menu and equality lookup for W099's deterministic tag."""

import hashlib
import json
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "W072"))
from screen import HEADING, ROOT, W012
from joint import observable_labels

WIDTH = 32
WINDOWS = (slice(2, 28), slice(6, 30))
OVERLAP = (slice(4, 26), slice(0, 22))
RANK = {letter: rank for rank, letter in enumerate(W012.ALPHABET)}
NOTE = ROOT / "notes/work/WORK_W099.md"
RESULTS = ROOT / "results/work/W099"


@dataclass(frozen=True)
class Placement:
    rune: int
    line: int
    word: int
    offset: int
    text: str

    def overlaps(self, other):
        return self.rune == other.rune and abs(self.offset - other.offset) < WIDTH


def verse_menu(language, source_path, inputs):
    body, markers = W012.book_body(W012.read_input(source_path, inputs))
    lines = body.splitlines()
    headings = [i for i, line in enumerate(lines) if HEADING[language].fullmatch(line.rstrip())]
    assert len(headings) == 50
    end = lines.index("EPILOGUE") if language == "EN" else len(lines)
    assert headings[-1] < end
    menu = []
    alphabet = set()
    for rune, (heading, stop) in enumerate(zip(headings, headings[1:] + [end]), 1):
        verse = [(i, W012.WORDS.findall(lines[i])) for i in range(heading + 1, stop)]
        verse = [(i, words) for i, words in verse if words]
        if language == "EN":
            verse = verse[1:]
        letters = "".join(word for _, words in verse for word in words)
        alphabet.update(letters)
        offset = 0
        for i, words in verse:
            for word_index, word in enumerate(words):
                if offset + WIDTH <= len(letters):
                    menu.append(Placement(
                        rune, markers[0] + i + 1, word_index, offset,
                        letters[offset:offset + WIDTH],
                    ))
                offset += len(word)
    return menu, tuple(letter for letter in W012.ALPHABET if letter in alphabet)


def tagged(text):
    older = previous = 0
    types = []
    for letter in text:
        types.append((letter, (previous + 2 * older) % 3))
        older, previous = previous, RANK[letter]
    return tuple(types)


def pattern(sequence):
    """Canonical repeat partition. Anchors are positions of first occurrences."""
    anchors = observable_labels(sequence)
    return bytes(anchors[item] for item in sequence)


def fingerprints(tagged_text):
    return tuple(pattern(tagged_text[window]) for window in WINDOWS)


def chart(alphabet, rng):
    slots = [(letter, tag) for letter in alphabet for tag in range(3)]
    labels = rng.sample(range(len(slots)), len(slots))
    return dict(zip(slots, labels))


def write_receipt(filename, receipt):
    path = RESULTS / filename
    path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                    encoding="utf-8")


def digest_text(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


class Index:
    """Group distinct source strings by their two predicted window partitions."""

    def __init__(self, placements):
        self.strings = tuple(dict.fromkeys(row.text for row in placements))
        self.by_side = defaultdict(list), defaultdict(list)
        self.joint = defaultdict(list)
        self.richness = {}
        for source in self.strings:
            keys = fingerprints(tagged(source))
            self.richness[source] = tuple(len(set(key)) for key in keys)
            for index, key in zip(self.by_side, keys):
                index[key].append(source)
            self.joint[keys].append(source)

    def query(self, glyphs):
        keys = tuple(pattern(window) for window in glyphs)
        return self.query_fingerprints(keys)

    def query_fingerprints(self, keys):
        return (
            tuple(index.get(key, ()) for index, key in zip(self.by_side, keys)),
            self.joint.get(keys, ()),
        )
