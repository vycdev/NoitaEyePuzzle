"""Frozen W358 sources, one-action catalogue, and truth-free donor selector."""

from collections import defaultdict
import hashlib
from itertools import accumulate
import os
from pathlib import Path
import random
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
BULK = ROOT / "generated/work_W358"
RESULTS = ROOT / "results/work/W358"
NOTE = ROOT / "notes/work/WORK_W358.md"
W338 = ROOT / "scripts/work/W338"
sys.path.insert(0, str(W338))

from core import ALPHABET, DOMAINS, LENGTHS, TOL, cpu, dump, load, pack, unpack, utc
sys.path.insert(0, str(ROOT / "scripts/work/W305"))
from decoys import book_runes, WindowDraws
from packets import RETOOL, bodies, disclose, encode_source, hidden_names, historical
from replay import epic, StartReplay
sys.path.insert(0, str(W338))
import challenge
import explain
import novel

KIVI = ROOT.parent / "NoitaEyePuzzle-work1/generated/work_W305/pg11940.txt"
KALEVALA = ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt"
KIVI_PIN = ROOT / "results/near_class_replication_20261025/SOURCES.json"
VERSE_PIN = ROOT / "data/reference_texts/kalevala_manifest.json"
BOOKINGS = (
    *(ROOT / f"results/work/W305/{name}.json" for name in ("novel", "primary", "interaction", "orders")),
    *(ROOT / f"results/work/W338/{name}.json" for name in ("primary", "diversity", "challenge")),
)
SEED = "W358:20261205"
ATTEMPTS = 96
TARGET = 12
CASE_CPU = 45.0
TOTAL_CPU = 3600.0
WIDTH = 32
SIZE = 10
FRAME = 66
OFFSETS = tuple(accumulate(LENGTHS, initial=0))
WINDOWS = tuple((body, offset, base + offset) for body, (base, length) in enumerate(zip(OFFSETS, LENGTHS))
                for offset in range(length - WIDTH + 1))


class Cap(Exception):
    """The registered CPU budget expired."""


def check(deadline):
    if cpu() >= deadline:
        raise Cap


def sha(data):
    return hashlib.sha256(data).hexdigest()


def pin(path):
    data = path.read_bytes()
    return dict(path=os.path.relpath(path, ROOT), bytes=len(data), sha256=sha(data))


def checked(path, expected):
    assert pin(path) == expected, path
    return unpack(path) if path.suffix == ".gz" else load(path)


def rng(tag, genre, attempt):
    return random.Random(f"{SEED}:{tag}:{genre}:{attempt}")


def case_id(genre, attempt):
    return f"{genre}-{attempt:02d}"


def prior_bookings():
    bookings = {genre: set() for genre in DOMAINS}
    for path in BOOKINGS:
        for row in load(path)["tickets"]:
            if row["status"] != "complete":
                continue
            if path.stem == "novel":
                genre, positions = "prose", row["positions"]
            elif path.parent.name == "W305":
                genre, positions = "verse", row["positions"]["verse"]
            else:
                genre, positions = "verse", row["domains"]["verse"]["positions"]
            bookings[genre].update(map(tuple, positions))
    return {genre: sorted(values) for genre, values in bookings.items()}


def sources(independent=False):
    novel.TEXT = KIVI
    novel.pin = pin
    prose_pin = load(KIVI_PIN)["corpora"]["fi"]
    actual = pin(KIVI)
    assert all(prose_pin[k] == actual[k] for k in ("sha256", "bytes"))
    prose = novel.independent_source() if independent else novel.source_chunks()
    verse = epic() if independent else book_runes("FI")[0]
    actual = pin(KALEVALA)
    expected, = [entry for entry in load(VERSE_PIN) if entry["path"] == actual["path"]]
    assert expected["sha256"] == actual["sha256"] and expected["size_bytes"] == actual["bytes"]
    boundary = 2 * sum(map(len, prose)) // 3
    prose_parts = []
    for section, text in enumerate(prose, 1):
        start = max(0, boundary)
        if start < len(text):
            prose_parts.append((section, start, text))
        boundary -= len(text)
    return verse[:16], dict(prose=prose_parts, verse=[(i, 0, verse[i - 1]) for i in range(26, 51)])


class BookDraws:
    def __init__(self, parts, previous, genre, independent=False):
        self.parts = parts
        self.independent = independent
        lookup = {section: (i, start) for i, (section, start, _) in enumerate(parts)}
        if independent:
            self.sampler = StartReplay(genre, [(s, a, len(t), t) for s, a, t in parts])
            for section, offset, width in previous:
                local = offset - lookup[section][1]
                used = self.sampler.used[section]
                assert 0 <= local <= local + width <= len(used)
                used[local:local + width] = bytes([1]) * width
        else:
            booked = [(lookup[s][0], a - lookup[s][1], w) for s, a, w in previous]
            assert all(0 <= a and a + w <= len(parts[i][2]) - parts[i][1] for i, a, w in booked)
            self.sampler = WindowDraws([text[start:] for _, start, text in parts], booked)

    def draw(self, widths, randomizer):
        positions, texts = [], []
        for width in widths:
            if self.independent:
                self.sampler.rng = randomizer
                value = self.sampler.draw(width)
                if value is None:
                    return positions, None
                position, text = value
            else:
                try:
                    text, (index, offset, _) = self.sampler.draw(width, randomizer)
                except RuntimeError:
                    return positions, None
                section, origin, _ = self.parts[index]
                position = [section, origin + offset, width]
            positions.append(position)
            texts.append(text)
        return positions, texts


def prepare_native():
    challenge.OUT = BULK
    challenge.BULK = BULK
    explain.BULK = BULK
    source1, native = challenge.reader_reference()
    source2, rotated = explain.compile_all(BULK, include_inactive=True)
    return dict(absolute=pin(native), rotated=pin(rotated), sources=[pin(source1), pin(source2)],
                compiler=subprocess.check_output(["clang++", "--version"], text=True).splitlines()[0])


def plant(encoder, texts, hidden_names, genre, attempt):
    key = encoder["single83"](rng("key", genre, attempt), len(ALPHABET))
    ring = encoder["ring_key"](key)
    assert encoder["ring_legal"](ring)
    by_name = {name: site for site, name in enumerate(ring["lambda_"]) if name >= 0}
    hidden = sorted(by_name[name] for name in hidden_names)
    truth = encode_source(texts, ALPHABET, by_name)
    cipher = encoder["encrypt_ring"](ring, list(bodies(truth)))
    assert tuple(map(len, cipher)) == tuple(LENGTHS)
    return key, ring, truth, cipher, hidden


def framing(cipher):
    flat = [glyph for row in cipher for glyph in (FRAME, *row)]
    missed = sorted(set(range(83)) - set(flat))
    doubles = [i for i, (a, b) in enumerate(zip(flat, flat[1:])) if a == b]
    assert len(flat) == sum(LENGTHS) + 9 and all(0 <= a < 83 for a in flat)
    return dict(missing=missed, doubles=doubles)


def catalogue(executable, key, ring, cipher, truth, hidden, names, encoder, deadline, independent=False):
    check(deadline)
    if independent:
        outcome = explain.gauge_catalogue(executable, ring, cipher, truth, hidden, deadline,
                                          encoder["ring_legal"], all_readers=True, all_vectors=True)
        if outcome is None:
            raise Cap
        counts, rows = outcome
    else:
        complete, counts, decoded, rows = challenge.enumerate_readers(executable, key, cipher, names, deadline - cpu())
        if not complete:
            raise Cap
        assert bytes.fromhex(decoded) == truth
    result = {bytes.fromhex(row["vector"]): row["witness"] for row in rows}
    assert len(result) == counts["distinct"] and truth not in result
    result[truth] = None
    check(deadline)
    return counts, result


def fingerprint(crop):
    labels = {}
    return bytes(labels.setdefault(site, len(labels)) for site in crop)


def partition_fingerprint(crop):
    position_sets = {}
    for offset, site in enumerate(crop):
        position_sets[site] = position_sets.get(site, 0) | (1 << offset)
    blocks = sorted(position_sets.values(), key=lambda mask: mask & -mask)
    output = bytearray(WIDTH)
    for identity, mask in enumerate(blocks):
        while mask:
            first = mask & -mask
            output[first.bit_length() - 1] = identity
            mask ^= first
    return bytes(output)


def choose(vectors, hidden, deadline):
    """Choose from an unordered vector set, without any evaluator data."""
    best, winning = None, None
    cache = {}
    for body, offset, start in WINDOWS:
        if offset == 0:
            check(deadline)
        profiles = defaultdict(lambda: defaultdict(list))
        for vector in vectors:
            crop = vector[start:start + WIDTH]
            if crop not in cache:
                cache[crop] = tuple(sorted(crop.count(site) for site in hidden)), fingerprint(crop)
            profile, pattern = cache[crop]
            profiles[profile][pattern].append(vector)
        for profile, groups in profiles.items():
            rank = (-len(groups), body, offset, profile)
            if best is None or rank < best:
                best, winning = rank, groups
    return best, winning


def choose_independently(vectors, hidden, deadline):
    best, winning = None, None
    ordered = sorted(vectors, reverse=True)
    fingerprints = {}
    for body, (origin, width) in enumerate(zip(OFFSETS, LENGTHS)):
        check(deadline)
        for offset in range(width - WIDTH + 1):
            start = origin + offset
            member = defaultdict(list)
            for vector in ordered:
                member[vector[start:start + WIDTH]].append(vector)
            index = defaultdict(dict)
            for crop, rows in member.items():
                if crop not in fingerprints:
                    counts = defaultdict(int)
                    for site in crop:
                        counts[site] += 1
                    fingerprints[crop] = tuple(sorted(counts[site] for site in hidden)), partition_fingerprint(crop)
                profile, pattern = fingerprints[crop]
                index[profile].setdefault(pattern, []).extend(rows)
            for profile in sorted(index):
                size = len(index[profile])
                if best is None or size > -best[0]:
                    best, winning = (-size, body, offset, profile), index[profile]
    return best, winning


def sample(selection, genre, attempt, independent=False):
    _, groups = selection
    randomizer = rng("representatives", genre, attempt)
    if independent:
        representatives = []
        for _, group in sorted(groups.items()):
            choices = sorted(group)
            representatives.append(choices[randomizer.randrange(len(choices))])
    else:
        representatives = [randomizer.choice(sorted(groups[g])) for g in sorted(groups)]
    rng("order", genre, attempt).shuffle(representatives)
    return representatives


def selection_record(selection, reps, truth):
    (negative, body, offset, profile), groups = selection
    start = OFFSETS[body] + offset
    collides = groups.get(fingerprint(truth[start:start + WIDTH]), [])
    if truth not in collides:
        state = "outside-profile"
    elif truth not in reps:
        state = "lost-representative"
    elif truth not in reps[:SIZE]:
        state = "truncated"
    else:
        state = "retained"
    return dict(body=body, offset=offset, profile=profile, fingerprints=-negative,
                profile_vectors=sum(map(len, groups.values())), truth_group_size=len(collides) if truth in collides else 0,
                truth_state=state, menu=sha(b"".join(reps[:SIZE])))


def disambiguated_controls(packet, ring, sampler, genre, attempt):
    hidden = [site for site in packet["sites"] if packet["mapping"][site] < 0]
    order = packet["hidden_names"][:]
    rng("unrelated-chart", genre, attempt).shuffle(order)
    inverse = {name: site for site, name in enumerate(ring["lambda_"]) if name >= 0 and site not in hidden}
    inverse.update(zip(order, hidden))
    positions, text = sampler.draw([WIDTH] * SIZE, rng("unrelated", genre, attempt))
    if text is None:
        return positions, None
    mapped = encode_source(text, ALPHABET, inverse)
    shuffled = list(range(WIDTH))
    rng("shuffled-donor", genre, attempt).shuffle(shuffled)
    return positions, dict(unrelated=[mapped[i:i + WIDTH].hex() for i in range(0, len(mapped), WIDTH)],
                           shuffle=shuffled)


def physical(key, ring, vector, witness):
    """Re-encrypt in absolute slots using a literal deck, then add external 66."""
    actions = [tuple(move) for move in key["transpositions"]]
    slot = {site: glyph for glyph, site in enumerate(ring["phi"])}
    if witness is not None:
        site, a, b = witness
        name = ring["lambda_"][site]
        assert name >= 0 and (a == b == -1 or 0 <= a < b < 83)
        replacement = (-1, -1) if a < 0 else tuple(sorted((slot[a], slot[b])))
        assert actions[name] != replacement
        actions[name] = replacement
    advance = {old: new for new, old in enumerate(key["S"])}
    readers = set(key["read"])
    assert len(readers) == len(ALPHABET) and not readers.intersection(advance[r] for r in readers)
    for read, (a, b) in zip(key["read"], actions):
        assert (a == b == -1 or 0 <= a < b < 83)
        next_slot = advance[read]
        successor = a if next_slot == b else b if next_slot == a else next_slot
        assert successor not in readers
    framed = []
    for tokens in bodies(vector):
        deck = list(range(83))
        row = [FRAME]
        for site in tokens:
            name = ring["lambda_"][site]
            assert name >= 0 and slot[site] == key["read"][name]
            row.append(deck[key["read"][name]])
            deck = [deck[origin] for origin in key["S"]]
            a, b = actions[name]
            if a >= 0:
                deck[a], deck[b] = deck[b], deck[a]
        framed.append(row)
    return framed
