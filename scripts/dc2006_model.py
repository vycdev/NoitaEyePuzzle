"""Separator16 practice input, exact replay, and coincidence audit for step 2006."""

from collections import Counter
from hashlib import sha256
from itertools import pairwise
from math import exp, gcd
from pathlib import Path
from random import Random
import re
import shutil

from ft1578_runtime import ROOT, pin, verify
from cd1917_intake import encode
from cz1759_model import prefix_lengths
from cz1759_sources import normalize
from el1774_model import paired_moves, universal_no_double
from fm1577_common import decrypt
from ls1748_data import encode as tokens
from nj1775_model import separated
from ra1941_practice import shuffle_match
from sv1998_practice import physical_audit, practice_frame, seed as generator_seed
from sz1996_practice import seed as practice_seed
from sz1996_practice import N, SPACE, Practice, book_specs, digest, geometry
from ws1993_cases import separator_key

IDENTITY = list(range(N))
WIDTH = 16
CELLS = 1027
BOOKS = {
    "oracle": {"en": "en0", "fi": "fi0"},
    "pilot": {"en": "en1", "fi": "fi1"},
}


def seed(label):
    return int.from_bytes(sha256(f"dc2006-v1/{label}".encode()).digest()[:8], "big")


def book_sources(folder):
    folder.mkdir(exist_ok=True)
    records = {}
    previous_lane = ROOT.with_name("NoitaEyePuzzle-lane3")
    for name, spec in book_specs().items():
        target = folder / f"pg{spec['id']}.txt"
        candidates = [target, *(base / spec[key]["path"]
                                for base in (ROOT, previous_lane) for key in ("raw", "source_pin"))]
        for source in candidates:
            if source.is_file():
                verify(spec["raw"], source)
                if source != target:
                    shutil.copyfile(source, target)
                records[name] = dict(pin=pin(target), origin=str(source),
                                     normalized_sha256=spec["normalized_sha256"], id=spec["id"])
                break
        else:
            raise FileNotFoundError(f"Missing pinned Gutenberg {spec['id']} at {candidates}")
    return records


def book_tokens(spec):
    path = Path(ROOT / spec["pin"]["path"])
    verify(spec["pin"])
    _, body, _ = re.split(r"^\*\*\*[ \t]*(?:START|END) OF [^\n]+\*\*\*[ \t]*$",
                          path.read_text(encoding="utf-8-sig"), maxsplit=2, flags=re.M)
    text = normalize(body)
    assert sha256(text.encode()).hexdigest() == spec["normalized_sha256"]
    corpus = tokens(text, SPACE + 1)
    return list(corpus[len(corpus) // 4:3 * len(corpus) // 4])


def positions(deck):
    result = [0] * len(deck)
    for slot, glyph in enumerate(deck):
        result[glyph] = slot
    return result


def physical_replay(plain, deck, advance, readers, move, space):
    """Ordinary deck arrays with the move given in physical pull coordinates."""
    emitted = []
    for body in plain:
        state = deck.copy()
        glyphs = []
        for letter in body:
            glyphs.append(state[readers[letter]])
            state = state[advance:] + state[:advance]
            if letter == space:
                state = [state[source] for source in move]
        emitted.append(glyphs)
    return emitted


def in_frame_replay(plain, deck, advance, readers, move, space):
    """Keep all deck coordinates fixed except when a space permutes them."""
    n = len(deck)
    emitted = []
    support = [(dst, source) for dst, source in enumerate(move) if dst != source]
    for body in plain:
        state = deck.copy()
        glyphs = []
        for t, letter in enumerate(body):
            glyphs.append(state[(readers[letter] + advance * t) % n])
            if letter == space:
                offset = advance * (t + 1)
                previous = [state[(source + offset) % n] for _, source in support]
                for (dst, _), glyph in zip(support, previous, strict=True):
                    state[(dst + offset) % n] = glyph
        emitted.append(glyphs)
    return emitted


def coordinate_key(deck, advance, readers, move, multiplier, shift=0):
    n = len(deck)
    inverse = pow(multiplier, -1, n)
    old = [(slot - shift) * inverse % n for slot in range(n)]
    return ([deck[i] for i in old], advance * multiplier % n,
            [(i * multiplier + shift) % n for i in readers],
            [(move[i] * multiplier + shift) % n for i in old])


def legal_unit(deck, readers, move):
    return (sorted(deck) == sorted(move) == IDENTITY and len(readers) == SPACE + 1
            and all(0 <= reader < N for reader in readers) and separated(readers, N)
            and sum(i != j for i, j in enumerate(move)) == WIDTH
            and universal_no_double(move, SPACE, readers))


def proof_checks():
    rng = Random(seed("toy/gauge"))
    tests = cells = 0
    for n in (5, 7, 9, 11, 13):
        for advance in range(1, n):
            if gcd(advance, n) != 1:
                continue
            for _ in range(5):
                deck = rng.sample(range(n), n)
                row = rng.sample(range(n), n)
                readers = rng.sample(range(n), 3)
                text = [[2, *(rng.randrange(3) for _ in range(30))],
                        [0, 2, 1, 2, 0, 2], []]
                glyphs = physical_replay(text, deck, advance, readers, row, 2)
                assert glyphs == in_frame_replay(text, deck, advance, readers, row, 2)
                for shift in range(n):
                    unit = coordinate_key(deck, advance, readers, row, pow(advance, -1, n), shift)
                    assert unit[1] == 1
                    assert glyphs == physical_replay(text, *unit, 2)
                    assert glyphs == in_frame_replay(text, *unit, 2)
                    tests += 1
                    cells += sum(map(len, glyphs))

    controls = 0
    relabels = (0, 1, 4, 16, 24, 40)
    for k in relabels:
        for _ in range(12):
            target = rng.sample(IDENTITY, N)
            candidate = target.copy()
            slots = rng.sample(IDENTITY, 2 * k)
            for i, j in zip(slots[::2], slots[1::2], strict=True):
                candidate[i], candidate[j] = candidate[j], candidate[i]
            phase = rng.randrange(N)
            scale = rng.randrange(1, N)
            rotated = [candidate[(i + phase) % N] for i in range(N)]
            physical = [rotated[(i * pow(scale, -1, N)) % N] for i in range(N)]
            unit = [physical[(i * scale) % N] for i in range(N)]
            assert distance(unit, target)["transpositions"] == k
            controls += 1
    return dict(toy_gauge_witnesses=tests, toy_replayed_characters=cells,
                gauge_perturbation_checks=controls, expected_transpositions=list(relabels))


def distance(candidate, truth):
    """Minimum transpositions after scaling both decks to unit advance."""
    n = len(candidate)
    assert sorted(candidate) == sorted(truth) == list(range(n))
    reference = positions(truth)
    base = [reference[glyph] for glyph in candidate]
    best = None
    for rotation in range(n):
        seen = 0
        cycles = 0
        fixed = sum(base[i] == (i + rotation) % n for i in range(n))
        for first in range(n):
            if (seen >> first) & 1:
                continue
            cycles += 1
            i = first
            while not ((seen >> i) & 1):
                seen |= 1 << i
                i = (base[i] - rotation) % n
        proposal = n - cycles, -fixed, rotation
        if best is None or proposal < best:
            best = proposal
    return dict(transpositions=best[0], matching_slots=-best[1], rotation=best[2])


def objective(glyphs, deck, *, capped=True):
    """Independent recount of weighted distinct-cell pairs at equal phase."""
    location = positions(deck)
    prefixes = set()
    bins = Counter()
    self_pairs = 0
    for body in glyphs:
        for t, glyph in enumerate(body):
            node = tuple(body[:t + 1])
            if node in prefixes:
                continue
            prefixes.add(node)
            phase = (location[glyph] - t) % N
            weight = int(6.5 + 58 * exp(-t / 28))
            self_pairs += weight * (weight - 1) // 2
            bins[phase] += weight
    cutoff = bins.total() // 27 if capped else bins.total()
    masses = [min(mass, cutoff) for mass in bins.values()]
    return sum(mass * (mass - 1) // 2 for mass in masses) - self_pairs


class PracticeDraws(Practice):
    def __init__(self, phase, check, sources):
        super().__init__(phase, check)
        self.books = {lang: book_tokens(sources[book]) for lang, book in BOOKS[phase].items()}

    def plant(self, label, language):
        self.check()
        plain, offsets, source_retry = self.source_factory.source(self.books[language], label, self.check)
        advance = Random(generator_seed(f"{label}/advance")).randrange(1, N)
        for retry in range(1000):
            self.check()
            _, rows, readers = separator_key(generator_seed(f"{label}/bank"),
                                             generator_seed(f"{label}/move/{retry}"), WIDTH)
            move = rows[SPACE]
            if universal_no_double(move, SPACE, readers):
                break
        else:
            raise RuntimeError("Separator space-row draw hit the rejection cap")
        physical = Random(generator_seed(f"{label}/reset")).sample(IDENTITY, N)
        unit = [physical[advance * i % N] for i in range(N)]
        assert legal_unit(unit, readers, move)
        glyphs = self.encode(plain, unit, rows, readers, independent=True)
        physical_key = coordinate_key(unit, 1, readers, move, advance)
        assert physical_key[0] == physical
        assert physical_replay(plain, *physical_key, SPACE) == glyphs
        assert in_frame_replay(plain, *physical_key, SPACE) == glyphs
        restored = coordinate_key(*physical_key, pow(advance, -1, N), seed(label) % N)
        assert legal_unit(restored[0], restored[2], restored[3])
        assert physical_replay(plain, *restored, SPACE) == glyphs
        assert [practice_frame(body, h) for body, h in zip(glyphs, geometry()["headers"],
                                                         strict=True)] == glyphs
        audit = physical_audit(plain, glyphs, physical, rows, readers, advance)
        record = dict(label=label, language=language, advance=advance, offsets=offsets,
                      source_retry=source_retry, move_rejections=retry, glyph_sha256=digest(glyphs),
                      source_sha256=digest(plain), key_sha256=digest([physical, rows, readers, advance]),
                      **audit)
        return glyphs, dict(role="plant", unit_deck=unit, readers=readers, move=move, plain=plain), record

    def control(self, label, glyphs, key, law):
        if law == "shuffle":
            control, attempts = shuffle_match(glyphs, (), self.source_factory.forks,
                                              practice_seed(f"{label}/shuffle"))
            self.validate(control)
            assert all(Counter(a) == Counter(b) for a, b in zip(control, glyphs, strict=True))
            record = dict(shuffle_attempts=attempts)
        else:
            assert law == "W4"
            deck, readers = key["unit_deck"], key["readers"]
            _, _, moves, _, rejects = paired_moves(law, readers, readers,
                                                  practice_seed(f"{label}/{law}"), self.check)
            control = self.encode(key["plain"], deck, moves, readers, independent=True)
            record = dict(move_rejections=rejects, key_sha256=digest([deck, moves, readers]))
        assert prefix_lengths(control) == prefix_lengths(glyphs)
        assert all(a != b for body in control for a, b in pairwise(body))
        return control, dict(glyph_sha256=digest(control), **record)


def reverse_replay(glyphs, deck, readers, move):
    """Return an exact legal text and re-encrypt it with the original and frame engines."""
    assert legal_unit(deck, readers, move)
    rows = [IDENTITY] * SPACE + [move]
    plain = decrypt(glyphs, deck, rows, readers)
    if plain is None:
        return None
    for engine in (physical_replay, in_frame_replay):
        assert engine(plain, deck, 1, readers, move, SPACE) == glyphs
    assert encode(readers, deck, rows, plain) == glyphs
    return plain
