"""W350 source law, framing, and exact legal-window sampling."""

import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts/work/W276"))
from model import LENGTHS, LABELS, BOOK, chart_rows, encode, non_double, seeded
from model import source_runes as finnish_runes
from lag4_isomorph_precision import EulerSampler

BOOKS = {
    "EN": ROOT / "data/reference_texts/kalevala_english_pg5186.txt",
    "FI": BOOK,
}
BULK = ROOT / "generated/work_W350"
RESULTS = ROOT / "results/work/W350"
PHASES = 34
PREFIX = 24
ANCHOR = 66
PACKETS = 16
PROPOSALS = 256
RANDOM_PAIRS = 39
popcount = getattr(int, "bit_count", lambda mask: bin(mask).count("1"))


def store(path, value):
    with path.open("x", encoding="utf-8") as handle:
        json.dump(value, handle, separators=(",", ":"), allow_nan=False)
        handle.write("\n")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def english_runes():
    book = BOOKS["EN"].read_text(encoding="utf-8").split("\nEPILOGUE\n", 1)[0].lower()
    sections = re.split(r"^rune [ivxl]+\.\n[^\n]*\n", book, flags=re.MULTILINE)[1:]
    runes = []
    for section in sections:
        letters = re.sub("[^a-z]", "", section)
        letters = re.sub(r"(.)\1+", r"\1", letters)
        runes.append(tuple(ord(letter) - ord("a") for letter in letters))
    assert len(runes) == 50 and min(map(len, runes)) >= 3 * max(LENGTHS)
    return runes


def interval(lo, hi):
    return ((1 << hi) - 1) ^ ((1 << lo) - 1) if lo < hi else 0


def mask_by_rank(values):
    masks = [bytearray((len(values) + 7) // 8) for _ in range(LABELS)]
    for index, value in enumerate(values):
        masks[value][index // 8] |= 1 << (index % 8)
    return tuple(int.from_bytes(mask, "little") for mask in masks)


def kth_bit(mask, rank):
    """Index of the zero-based rank among the set bits, low to high."""
    offset = 0
    while mask > 1:
        width = mask.bit_length() // 2
        low = mask & ((1 << width) - 1)
        below = popcount(low)
        if rank < below:
            mask = low
        else:
            rank -= below
            offset += width
            mask >>= width
    assert mask == 1 and rank == 0
    return offset


class Rune:
    def __init__(self, source):
        self.source = source
        self.ranks = mask_by_rank(source)
        self.deltas = mask_by_rank([(b - a) % LABELS for a, b in zip(source, source[1:])])

    def support(self, length, forbidden_first, forbidden_deltas, used):
        lo = 2 * len(self.source) // 3
        hi = len(self.source) - length + 1
        allowed = interval(lo, hi) & ~self.ranks[forbidden_first]
        for start, end in used:
            allowed &= ~interval(max(lo, start - length + 1), min(hi, end))
        for offset in range(length - 1):
            allowed &= ~(self.deltas[forbidden_deltas[offset % PHASES]] >> offset)
            if not allowed:
                break
        return allowed


def pairing(rng):
    order = list(range(PHASES))
    rng.shuffle(order)
    return list(zip(order[::2], order[1::2]))


def canonical(pairs):
    return sorted(sorted(pair) for pair in pairs)


def proposal(namespace, language, index, attempt, runes, occupied):
    def rng(*purpose):
        return seeded(namespace, language, index, attempt, *purpose)

    assigned = pairing(rng("phase-pairs"))
    values = rng("shifts").sample(range(LABELS), PHASES // 2)
    shifts = [0] * PHASES
    for (a, b), shift in zip(assigned, values):
        shifts[a] = shifts[b] = shift
    glyphs = list(range(LABELS))
    rng("glyph-order").shuffle(glyphs)
    first = (glyphs.index(ANCHOR) - shifts[0]) % LABELS
    deltas = [(shifts[r] - shifts[(r + 1) % PHASES]) % LABELS for r in range(PHASES)]
    rune_ids = rng("runes").sample(range(1, len(runes) + 1), len(LENGTHS))
    windows, texts = [], []
    for body, (number, framed_length) in enumerate(zip(rune_ids, LENGTHS)):
        rune = runes[number - 1]
        length = framed_length - 1
        mask = rune.support(length, first, deltas, occupied[number])
        count = popcount(mask)
        if not count:
            return f"empty_body_{body}", None
        rank = rng("start", body).randrange(count)
        start = kth_bit(mask, rank)
        end = start + length
        windows.append([number, start, end, count, rank])
        texts.append(rune.source[start:end])

    chart = chart_rows(shifts)
    panels = [[ANCHOR, *(glyphs[rank] for rank in encode(source, chart))] for source in texts]
    assert all(non_double(panel) for panel in panels)
    coverage = len({c for panel in panels for c in panel[1:]})
    if coverage != LABELS:
        return f"palette_{coverage}", None
    return "accepted", {
        "pairing": canonical(assigned), "phase_pairs_in_draw_order": assigned,
        "shifts": shifts, "glyph_order": glyphs, "windows": windows, "panels": panels,
    }


def euler_twin(panels, namespace, language, index):
    return [panel[:PREFIX - 1] + EulerSampler(panel[PREFIX - 1:]).draw(
        seeded(namespace, language, index, "euler", body))
            for body, panel in enumerate(panels)]


def ticket(namespace, language, index, arm):
    return hashlib.sha256(f"{namespace}|{language}|{index}|{arm}|ticket".encode()).hexdigest()[:24]
