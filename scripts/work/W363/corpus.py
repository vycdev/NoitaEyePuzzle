"""Pinned public books and disjoint word-start sampling for W363."""

import hashlib
import json
import random
import re
import unicodedata
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
BOOKS = {
    "EN": ROOT / "data/reference_texts/kalevala_english_pg5186.txt",
    "FI": ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt",
    "KIVI": ROOT.parent / "NoitaEyePuzzle-work1/generated/work_W305/pg11940.txt",
}
EPIC_PINS = ROOT / "data/reference_texts/kalevala_manifest.json"
KIVI_PIN = ROOT / "results/near_class_replication_20261025/SOURCES.json"
STAGE = "20261205:W363:primary"
MODES = ("spaced", "unspaced")
WIDTHS = (10, 20, 50)
CELLS = tuple((mode, width) for mode in MODES for width in WIDTHS)
SECTIONS = range(26, 51)
SOURCES = tuple(BOOKS)
SPACE = " "


def rng(*parts):
    return random.Random(":".join(map(str, (STAGE,) + parts)))


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def book_bytes(source):
    book = BOOKS[source].read_bytes()
    if source == "KIVI":
        pin = read_json(KIVI_PIN)["corpora"]["fi"]
        size = pin["bytes"]
    else:
        pin, = (row for row in read_json(EPIC_PINS)
                if ROOT / row["path"] == BOOKS[source])
        size = pin["size_bytes"]
    assert (len(book), digest(book)) == (size, pin["sha256"]), source
    return book


def normalize(text):
    text = unicodedata.normalize("NFC", text).upper()
    return SPACE.join("".join(ch if ch.isalpha() else SPACE for ch in text).split())


def sections(source, book):
    """Apply W089's epic and W305's Kivi boundaries before normalization."""
    lines = book.decode("utf-8-sig").splitlines()
    footer = next(i for i, line in enumerate(lines) if line.startswith("*** END OF THE PROJECT GUTENBERG"))
    if source == "EN":
        footer = lines.index("EPILOGUE")
        heading = re.compile(r"RUNE [IVXLCDM]+\.")
        skip = 2
    elif source == "FI":
        heading = re.compile(r" +[^\W\d_]+ runo\s*$")
        skip = 1
    else:
        heading = re.compile(r"[A-ZÄÖ]+ LUKU")
        skip = 1
    starts = [i for i in range(footer) if heading.fullmatch(lines[i])]
    assert len(starts) == (14 if source == "KIVI" else 50), source
    chunks = [normalize("\n".join(lines[lo + skip:hi]))
              for lo, hi in zip(starts, starts[1:] + [footer])]
    assert all(chunks)
    return dict(enumerate(chunks, 1))


def load_books():
    books, pins = {}, {}
    for source in SOURCES:
        book = book_bytes(source)
        books[source] = sections(source, book)
        pins[source] = {"sha256": digest(book), "bytes": len(book)}
    return books, pins


def inventory(chunks, mode):
    return sorted(set("".join(chunks.values())) - ({SPACE} if mode == "unspaced" else set()))


def starts(text, letters=50):
    letter_offsets = [i for i, ch in enumerate(text) if ch != SPACE]
    return [
        (offset, letter_offsets[index + letters - 1] + 1)
        for index, offset in enumerate(letter_offsets[:len(letter_offsets) - letters + 1])
        if offset == 0 or text[offset - 1] == SPACE
    ] if len(letter_offsets) >= letters else []


def greedy(positions, count=None):
    """Accept the first disjoint envelopes in the supplied order."""
    occupied = {}
    selected = []
    for section, lo, hi in positions:
        spans = occupied.setdefault(section, [])
        if all(hi <= a or b <= lo for a, b in spans):
            selected.append((section, lo, hi))
            spans.append((lo, hi))
            if len(selected) == count:
                break
    if count is not None:
        assert len(selected) == count, (len(selected), count)
    return selected


def train_roots(book):
    return greedy((section, lo, hi) for section in range(1, 17)
                  for lo, hi in starts(book[section]))


def quota(section):
    return 4 if section <= 46 else 3


def eval_roots(source, book):
    if source != "KIVI":
        selected = []
        for section in SECTIONS:
            candidates = [(section, lo, hi) for lo, hi in starts(book[section])]
            rng("draw", source, section).shuffle(candidates)
            selected.extend(greedy(candidates, quota(section)))
        return selected
    cut = 2 * sum(map(len, book.values())) // 3
    cursor = 0
    candidates = []
    for section, text in book.items():
        candidates.extend((section, lo, hi) for lo, hi in starts(text) if cursor + lo >= cut)
        cursor += len(text)
    rng("draw", source).shuffle(candidates)
    return greedy(candidates, 96)


def crop(text, lo, hi, mode, width):
    envelope = text[lo:hi]
    if mode == "unspaced":
        envelope = envelope.replace(SPACE, "")
    assert len(envelope) >= width
    return envelope[:width]


def ticket_order():
    ordered = [(source, index) for source in SOURCES for index in range(96)]
    rng("tickets").shuffle(ordered)
    return ordered


def label_window(body, alphabet, source, index, mode, width):
    labels = list(range(1, len(alphabet) + 1))
    rng("naming", source, index, mode, width).shuffle(labels)
    mapping = dict(zip(alphabet, labels))
    return [0] + [mapping[ch] for ch in body], labels
