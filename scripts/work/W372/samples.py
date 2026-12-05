"""Generate natural source packets and endpoint-fixed Euler controls."""

from collections import Counter
import sys
import unicodedata

from model import (
    ALPHABET, BASE_KEYS, BODY_NAMES, LENGTHS, MUTABLE, PACKET_DRAWS,
    PALETTES, PREFIX, RADIX, ROOT, SOURCES, START_DRAWS, TRAIN, encrypt,
    hamming, packet_shape, rng_for,
)

# W214's source module also imports the repository's uniform Euler sampler.
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts/work/W214"))
from work.W214.source import EulerSampler, ROMAN, load_books as load_w214


class Exhausted(RuntimeError):
    pass


def load_books():
    return {
        language: {n: bytes(rank for rank in body if rank < PALETTES[language])
                   for n, body in runos.items()}
        for language, runos in load_w214().items()
    }


def audit_books():
    books = {}
    for language, path in SOURCES.items():
        rank_for = {letter: rank for rank, letter in enumerate(ALPHABET[:PALETTES[language]])}
        sections = []
        heading = False
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            if line == "EPILOGUE" or line.startswith("*** END OF THE PROJECT GUTENBERG"):
                break
            if language == "EN":
                if len(sections) < 50 and line.rstrip() == f"RUNE {ROMAN[len(sections)]}.":
                    sections.append([])
                    heading = True
                    continue
                if heading:
                    assert line.strip()
                    heading = False
                    continue
            elif (len(line) - len(line.lstrip(" ")) in (2, 3, 4)
                  and line.strip().endswith(" runo")
                  and line.strip().split()[0].istitle()
                  and len(line.strip().split()) == 2):
                sections.append([])
                continue
            if sections:
                normalized = unicodedata.normalize("NFC", line).upper()
                sections[-1].extend(rank_for[letter] for letter in normalized if letter in rank_for)
        assert len(sections) == 50 and all(len(runo) >= max(LENGTHS) for runo in sections)
        books[language] = {n: bytes(runo) for n, runo in enumerate(sections, 1)}
    return books


def counts_for(books):
    counts = {}
    for language, runos in books.items():
        tally = Counter()
        for n in TRAIN:
            body = runos[n]
            tally.update(zip(body, body[1:], body[2:], body[3:]))
        counts[language] = [[*context, count] for context, count in sorted(tally.items())]
    return counts


class Starts:
    def __init__(self, runos, band):
        self.runos = runos
        self.band = tuple(band)
        self.index = {}
        self.source = {rank: [] for rank in range(len(ALPHABET))}
        for n in self.band:
            for start, rank in enumerate(runos[n]):
                self.source[rank].append((n, start))

    def eligible(self, head, length):
        cache_key = (head, length)
        if cache_key not in self.index:
            self.index[cache_key] = [
                (n, start) for n, start in self.source[head]
                if start + length <= len(self.runos[n])
            ]
        return self.index[cache_key]

    def head(self, rng):
        sizes = [len(self.eligible(h, max(LENGTHS))) for h in self.source]
        return rng.choices(list(self.source), weights=sizes, k=1)[0]

    def window(self, head, length, used, rng):
        pool = self.eligible(head, length)
        for _ in range(START_DRAWS):
            runo, start = rng.choice(pool)
            end = start + length
            if all(other != runo or end <= lo or start >= hi for other, lo, hi in used):
                return [runo, start, end], list(self.runos[runo][start:end])
        raise Exhausted(f"No nonoverlapping draw for length {length} and head {head}")


def full(wire):
    return len(set().union(*map(set, wire))) == RADIX + 1


def plant(starts, seed, base=None):
    if base is None:
        base = rng_for(*seed, "base-key").choice(BASE_KEYS)
    head = starts.head(rng_for(*seed, "first-letter"))
    key = [*base, head]
    rng = rng_for(*seed, "natural")
    for proposal in range(1, PACKET_DRAWS + 1):
        windows, plain = [], []
        for length in LENGTHS:
            interval, body = starts.window(head, length, windows, rng)
            windows.append(interval)
            plain.append(body)
        wire = [encrypt(body, key) for body in plain]
        if full(wire):
            packet_shape(wire)
            return {"key": key, "plain": plain, "wire": wire, "windows": windows,
                    "band": list(starts.band), "proposal": proposal}
    raise Exhausted("Full-palette packet proposal cap")


def shared_opening(parent, starts, seed):
    rng = rng_for(*seed, "shared")
    key = parent["key"]
    for proposal in range(1, PACKET_DRAWS + 1):
        donor, opening = starts.window(key[-1], PREFIX, parent["windows"], rng)
        plain = [opening + body[PREFIX:] for body in parent["plain"]]
        wire = [encrypt(body, key) for body in plain]
        if full(wire):
            packet_shape(wire)
            return {**parent, "plain": plain, "wire": wire, "donor": donor,
                    "proposal": proposal}
    raise Exhausted("Full-palette shared-opening proposal cap")


def null_wire(parent, previous, seed):
    rng = rng_for(*seed)
    samplers = [EulerSampler(body[PREFIX:]) for body in parent]
    for proposal in range(1, PACKET_DRAWS + 1):
        wire = [body[:PREFIX] + sampler.draw(rng) for body, sampler in zip(parent, samplers)]
        if 4 * hamming(parent, wire) >= MUTABLE and wire not in previous:
            return {"wire": wire, "proposal": proposal}
    raise Exhausted("Euler distance or distinctness cap")


def check_source(sample, runos, language):
    used = []
    real = []
    allowed = PALETTES[language]
    for (runo, start, end), length in zip(sample["windows"], LENGTHS):
        assert runo in sample["band"] and end - start == length
        assert 0 <= start < end <= len(runos[runo])
        assert all(runo != n or end <= lo or start >= hi for n, lo, hi in used)
        used.append((runo, start, end))
        real.append(list(runos[runo][start:end]))
        assert real[-1][0] == sample["key"][-1]
    if "donor" in sample:
        runo, start, end = sample["donor"]
        assert runo in sample["band"] and end - start == PREFIX
        assert 0 <= start < end <= len(runos[runo])
        assert all(runo != n or end <= lo or start >= hi for n, lo, hi in used)
        head = list(runos[runo][start:end])
        assert head[0] == sample["key"][-1]
        real = [head + body[PREFIX:] for body in real]
    assert len(sample["windows"]) == len(BODY_NAMES)
    assert real == sample["plain"] and all(max(body) < allowed for body in real)


def check_null(parent, wire):
    packet_shape(wire)
    for old, new in zip(parent, wire):
        assert old[:PREFIX + 1] == new[:PREFIX + 1] and old[-1] == new[-1]
        assert Counter(old) == Counter(new)
        assert Counter(zip(old, old[1:])) == Counter(zip(new, new[1:]))
    changed = hamming(parent, wire)
    assert 4 * changed >= MUTABLE
    return changed
