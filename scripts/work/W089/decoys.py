"""Shared book inputs, character language models, and Euler traversal."""

import hashlib
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W028"))
from hidden_cuts import ALPHABET, tokenize

SYMBOLS = ALPHABET + " "
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
BOOK_NUMBERS = {"EN": 5186, "FI": 7000}
BOOKS = {
    "EN": "data/reference_texts/kalevala_english_pg5186.txt",
    "FI": "data/reference_texts/kalevala_finnish_pg7000.txt",
}
GENERATED = ROOT / "generated/work_W089"
RESULTS = ROOT / "results/work/W089"
TOLERANCE = 1e-10


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def file_hash(path):
    return sha256(path.read_bytes())


def write_json(path, value):
    with path.open("x", encoding="utf-8") as handle:
        json.dump(value, handle, ensure_ascii=False, sort_keys=True, indent=2)
        handle.write("\n")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def book_runes(language):
    relative = BOOKS[language]
    book = (ROOT / relative).read_bytes()
    manifest = read_json(ROOT / "data/reference_texts/kalevala_manifest.json")
    entry, = (row for row in manifest if row["path"] == relative)
    if len(book) != entry["size_bytes"] or sha256(book) != entry["sha256"]:
        raise ValueError(f"Book differs from its manifest: {relative}")
    lines = book.decode("utf-8-sig").splitlines()
    if language == "EN":
        heading = re.compile(r"RUNE [IVXLCDM]+\.")
        final = lines.index("EPILOGUE")
        skip = 2
    else:
        heading = re.compile(r" +[^\W\d_]+ runo\s*$")
        final, = (i for i, line in enumerate(lines) if line.startswith("*** END OF THE PROJECT GUTENBERG"))
        skip = 1
    starts = [i for i, line in enumerate(lines[:final]) if heading.fullmatch(line)]
    if len(starts) != 50:
        raise ValueError(f"Found {len(starts)} rune headings in {relative}")
    runes = [
        " ".join(tokenize("\n".join(lines[start + skip:end])))
        for start, end in zip(starts, starts[1:] + [final])
    ]
    assert all(runes)
    return runes, entry["sha256"]


class WindowDraws:
    def __init__(self, runes, occupied=()):
        self.runes = runes
        self.occupied = [[] for _ in runes]
        for rune, start, width in occupied:
            self.occupied[rune].append((start, start + width))

    def draw(self, width, rng):
        sizes = [max(0, len(rune) + 1 - width) for rune in self.runes]
        for _ in range(4096):
            position = rng.randrange(sum(sizes))
            for rune, size in enumerate(sizes):
                if position < size:
                    break
                position -= size
            end = position + width
            if all(end <= lo or position >= hi for lo, hi in self.occupied[rune]):
                self.occupied[rune].append((position, end))
                return self.runes[rune][position:end], (rune, position, width)
        raise RuntimeError(f"No unused window of width {width} in 4096 draws")


def table(text, order):
    return Counter(zip(*(text[offset:] for offset in range(order))))


class LanguageModel:
    def __init__(self, texts, order):
        self.order = order
        self.joint = Counter()
        for text in texts:
            self.joint.update(table(text, order))
        self.prefix = Counter()
        for gram, count in self.joint.items():
            self.prefix[gram[:-1]] += count
        self.log_prob = {gram: self.log(gram) for gram in self.joint}

    def log(self, gram):
        return math.log((self.joint[gram] + 1) / (self.prefix[gram[:-1]] + len(SYMBOLS)))

    def score(self, text):
        parts = []
        for gram, count in sorted(table(text, self.order).items()):
            probability = self.log_prob.get(gram)
            if probability is None:
                probability = self.log(gram)
            parts.append(count * probability)
        return math.fsum(parts)

    def packet(self, bodies):
        return math.fsum(self.score(body) for body in bodies)


def score_side(scores):
    delta = scores[1] - scores[0]
    return None if abs(delta) <= TOLERANCE else int(delta > 0)


def draw_stack(vertices, rng):
    exits = defaultdict(list)
    for left, right in zip(vertices, vertices[1:]):
        exits[left].append(right)
    for outgoing in exits.values():
        rng.shuffle(outgoing)
    trail = []
    stack = [vertices[0]]
    while stack:
        node = stack[-1]
        if exits[node]:
            stack.append(exits[node].pop())
        else:
            trail.append(stack.pop())
    return trail[::-1]


def try_decoy(vertices, rng, draw=draw_stack):
    for attempt in range(1, 33):
        trail = draw(vertices, rng)
        if trail != vertices:
            return trail, attempt
    return vertices, None


def control_invariants(source, decoy, order=2):
    assert len(source) == len(decoy)
    boundary = order - 1
    assert source[:boundary] == decoy[:boundary] and source[-boundary:] == decoy[-boundary:]
    for k in range(1, order + 1):
        assert table(source, k) == table(decoy, k)
