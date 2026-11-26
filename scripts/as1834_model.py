"""Variable-reader practice decks and label-invariant Noita glyph counts."""

from collections import Counter, deque
from functools import cache
from hashlib import sha256
from math import log2
from operator import itemgetter
from pathlib import Path
from random import Random
import json
import re
import unicodedata
from zlib import crc32

from cz1759_model import physical_windows, prefix_lengths
from cz1760_packets import practice_recipe
from el1774_model import N, proposal
from fm1577_common import decrypt, encrypt
from jp1746_model import Components
from nj1775_model import bank, separated

ROOT = Path(__file__).resolve().parents[1]
FRAME = ROOT / "results/commtrim_1761_20261125/PROTOCOL.json"
IDENTITY = tuple(range(N))
SIZES = (20, 24, 27, 30, 36)
LANGUAGES = ("en", "fi")
LAWS = ("L1249", "W4")
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
GAPS = tuple(range(2, 13))
DEPTHS = (10, 20, 30, 50, 70)
MAPPING_MIN_FRACTION = 0.0015
SOURCE_DRAW_CAP = 2500
KEY_DRAW_CAP = 128
FOLDS = {
    "å": "ao", "ä": "ae", "ö": "oe", "b": "pv", "c": "ks", "d": "tb", "f": "vp",
    "g": "kj", "h": "k", "j": "iy", "k": "gc", "q": "k", "v": "wf", "w": "vu",
    "x": "ks", "y": "iu", "z": "s",
}


def seed(*parts):
    label = "/".join(map(str, (1834, *parts)))
    return int.from_bytes(sha256(label.encode()).digest()[:8], "big")


@cache
def frame():
    archive = json.loads(FRAME.read_text())["framing"]
    pairs = [tuple(pair) for pair in archive["opening_pairs"]]
    lengths = tuple(archive["lengths"])
    assert len(pairs) == 36 and sum(lengths) == 1027
    tree = [(level, groups) for level, groups in archive["opening_tree"]]
    windows = [tuple(window) for window in archive["planted_windows"]]
    return lengths, pairs, tree, windows


@cache
def cuts():
    lengths, pairs, _, _ = frame()
    last_fork = [0] * len(lengths)
    dedup = [0] * len(lengths)
    for i, j, depth in pairs:
        last_fork[i] = max(last_fork[i], depth)
        last_fork[j] = max(last_fork[j], depth)
        dedup[j] = max(dedup[j], depth)
    assert sum(dedup) == 109
    return tuple(last_fork), tuple(dedup)


@cache
def tree_source(size):
    lengths, pairs, tree, _ = frame()
    recipe = practice_recipe(pairs, tree)
    recipe.update(A=size, L=lengths)
    return recipe["tree_source"]


@cache
def copy_classes():
    components = Components()
    for i, start, j, end, width in frame()[3]:
        for shift in range(width):
            components.join((i, start + shift), (j, end + shift))
    return tuple(tuple(sorted(group)) for group in components.groups())


def text_parts(plain, language):
    allowed = "abcdefghijklmnopqrstuvwxyz" + ("åäö" if language == "fi" else "")
    normalized = []
    for ch in unicodedata.normalize("NFC", plain.lower()):
        if ch in allowed:
            normalized.append(ch)
            continue
        simple = unicodedata.normalize("NFKD", ch)[0]
        normalized.append(simple if simple in allowed else ch)
    return tuple(re.finditer(f"[{allowed}]+", "".join(normalized)))


def source_sections(plain, language):
    """Use 20% for letter ranking, then four disjoint contiguous source pools."""
    count = len(plain)
    split = [plain[i * count // 5:(i + 1) * count // 5] for i in range(5)]
    return tuple(text_parts(part, language) for part in split)


def choose_letters(sections, language, size):
    freqs = []
    for (lang, _), pages in sections.items():
        if language != lang:
            continue
        counts = Counter("".join(word[0] for word in pages[0]))
        freqs.append({char: count / counts.total() for char, count in counts.items()})
    assert len(freqs) == 2
    letters = set().union(*freqs)
    shared = {ch: min(book.get(ch, 0) for book in freqs) for ch in letters}
    order = sorted(letters, key=lambda ch: (-shared[ch], ch))
    eligible = [ch for ch in order if shared[ch] >= MAPPING_MIN_FRACTION]
    keep = sorted(eligible[:size - 1])
    assert len(keep) >= 18 and keep[0] == "a"
    fallback = max(keep, key=shared.__getitem__)
    mapping = {ch: ch if ch in keep else next(
        (alt for alt in FOLDS.get(ch, "") if alt in keep), fallback) for ch in sorted(letters)}
    return keep, mapping, fallback


def encode_corpus(words, size, keep, mapping, fallback):
    """Use punctuation boundaries and split plain boundaries by word context."""
    boundaries = size - len(keep)
    ids = {char: i for i, char in enumerate(keep)}
    encoded = bytearray()
    for index, match in enumerate(words):
        word = match[0]
        encoded.extend(ids[mapping.get(ch, fallback)] for ch in word)
        if index + 1 == len(words):
            break
        following = words[index + 1]
        between = match.string[match.end():following.start()]
        if boundaries == 1:
            bucket = 0
        elif any(char in between for char in ".,!?;:"):
            bucket = 0
        else:
            context = (word + "/" + following[0]).encode()
            bucket = 1 + crc32(context) % (boundaries - 1)
        encoded.append(len(keep) + bucket)
    if len(encoded) < 2 * max(frame()[0]) or set(encoded) != set(range(size)):
        raise ValueError(f"Insufficient mapped corpus coverage for K={size}")
    return encoded


def corpora(books):
    sections = {key: source_sections(plain, key[0]) for key, plain in books.items()}
    sources = {}
    maps = {}
    for language in LANGUAGES:
        for size in SIZES:
            keep, mapping, fallback = choose_letters(sections, language, size)
            maps[language, size] = dict(kept="".join(keep), merges=mapping, fallback=fallback,
                                        boundary_symbols=size - len(keep))
            for key, pages in sections.items():
                if key[0] == language:
                    sources[*key, size] = tuple(
                        encode_corpus(words, size, keep, mapping, fallback) for words in pages[1:])
    return sources, maps


def make_source(corpus, size, source_seed):
    text, offsets = tree_source(size)(corpus, source_seed, "P")
    for group in copy_classes():
        i, t = group[0]
        letter = text[i][t]
        for j, s in group[1:]:
            text[j][s] = letter
    return text, offsets


def size_entropy(text):
    counts = Counter(letter for body in text for letter in body)
    total = counts.total()
    return len(counts), -sum((v / total) * log2(v / total) for v in counts.values())


def sample_text(corpus, size, label, check):
    source = list(corpus)
    for attempt in range(SOURCE_DRAW_CAP):
        if attempt % 16 == 0:
            check()
        source_seed = seed(*label, "text", attempt)
        text, offsets = make_source(source, size, source_seed)
        used, entropy = size_entropy(text)
        if used == size:
            assert prefix_lengths(text) == frame()[1]
            return text, dict(used=used, entropy_bits=entropy, source_attempts=attempt + 1,
                              source_seed=source_seed, offset_sha256=sha256(bytes(
                                  ",".join(map(str, offsets)), "ascii")).hexdigest())
    raise RuntimeError(f"Source draw cap K={size}, {label}")


def make_key(size, law, label):
    readers = bank("no-adjacent", seed(*label, "bank"), k=size)
    rng = Random(seed(*label, "moves"))
    return rng.sample(range(N), N), [proposal(law, a, rng) for a in range(size)], readers


def zero_allowed(key, pairs):
    _, moves, readers = key
    return all((moves[a][readers[b]] + 1) % N != readers[a] for a, b in pairs)


def adjacent_letters(text):
    return {(a, b) for body in text for a, b in zip(body, body[1:])}


def doubles(cipher):
    return sum(a == b for body in cipher for a, b in zip(body, body[1:]))


def emit(text, key):
    reset, moves, readers = key
    gathers = [itemgetter(*((old + 1) % N for old in row)) for row in moves]
    out = []
    for body in text:
        deck = reset
        line = []
        for letter in body:
            line.append(deck[readers[letter]])
            deck = gathers[letter](deck)
        out.append(line)
    return out


def roundtrip(text, key, law):
    reset, rows, readers = key
    assert separated(readers, N) and len(rows) == len(readers)
    assert sorted(reset) == list(IDENTITY) and rows[0] == list(IDENTITY)
    for letter, row in enumerate(rows):
        assert sorted(row) == list(IDENTITY)
        moved = [i for i, old in enumerate(row) if i != old]
        if law == "W4":
            assert len(moved) == (4 if letter else 0)
        else:
            assert len(moved) in (0, 3, 4)
            assert len(moved) != 4 or all(row[row[i]] == i for i in moved)
    cipher = emit(text, key)
    assert encrypt(text, reset, rows, readers) == cipher
    assert decrypt(cipher, reset, rows, readers) == text
    for body, emitted in zip(text, cipher, strict=True):
        deck = deque(reset)
        for letter, glyph in zip(body, emitted, strict=True):
            assert deck[readers[letter]] == glyph
            deck.rotate(-1)
            deck = deque(deck[old] for old in rows[letter])
    direct = doubles(cipher)
    predicted = sum((rows[a][readers[b]] + 1) % N == readers[a]
                    for body in text for a, b in zip(body, body[1:]))
    assert predicted == direct
    return cipher, direct


def rank_body(body):
    ranks = {}
    return [ranks.setdefault(glyph, len(ranks)) for glyph in body]


def growth(body):
    seen = set()
    result = []
    for glyph in body:
        seen.add(glyph)
        result.append(len(seen))
    return result


def measure(cipher):
    last_fork, dedup = cuts()
    assert tuple(map(len, cipher)) == frame()[0]
    local = [growth(body[cut:]) for body, cut in zip(cipher, dedup, strict=True)]
    rank_windows = [rank_body(body)[cut:cut + 30]
                    for body, cut in zip(cipher, last_fork, strict=True)]
    raw_windows = [body[cut:cut + 30] for body, cut in zip(cipher, last_fork, strict=True)]

    def pooled(paths):
        seen = set()
        result = []
        for column in zip(*paths, strict=True):
            seen.update(column)
            result.append(len(seen))
        return result

    returns = [sum(body[i] == body[i - g]
                   for body, cut in zip(cipher, dedup, strict=True)
                   for i in range(max(g, cut), len(body))) for g in GAPS]
    return dict(pooled=pooled(rank_windows), raw_pooled=pooled(raw_windows),
                local=local, returns=returns)


def relabel(cipher, label):
    return [[permutation[glyph] for glyph in line]
            for index, line in enumerate(cipher)
            for permutation in [Random(seed(label, index)).sample(range(N), N)]]
