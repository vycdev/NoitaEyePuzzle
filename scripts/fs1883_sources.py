"""Locally pinned natural passages for the FORM and QUOTE controls."""

from collections import defaultdict
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
from random import Random
from hashlib import sha256

from el1774_model import proposal, universal_no_double
from fm1577_common import decrypt, encrypt, legal
from nj1775_model import bank
from ts1875_sources import ALPHABET, joined, normalize
from ts1875_tree import leaves, tree
from fs1883_geometry import LENGTHS, forks

TS = Path("results/treescan_1875_20261126")
PS = Path("results/phrasescan_1877_20261127")
FL = Path("results/forklang_1881_20261127/STAGE1.json")
BOOKS = {"dev": (19, 45985), "heldout": (3152, 49600)}
LAWS = ("L1249", "W4", "free")
GROUPS = ((0, 1, 2), (4, 6, 7, 8))
OPENING_LENGTH = 25


def rng(label):
    return Random(int.from_bytes(sha256(f"Noita/1883/v1/{label}".encode()).digest()[:8], "big"))


@dataclass
class Book:
    number: int
    text: str
    forbidden: tuple
    audit: dict

    def draw(self, generator, width, used):
        if width == 0:
            return ""
        # Avoid front/back matter and all exact earlier practice intervals.
        lo, hi = len(self.text) // 10, len(self.text) * 9 // 10
        for _ in range(1000):
            start = generator.randrange(lo, hi - width + 1)
            end = start + width
            if all(end <= a or b <= start for a, b in (*self.forbidden, *used)):
                used.append((start, end))
                return self.text[start:end]
        raise RuntimeError(f"Source draw exhausted in PG{self.number}")


def load_books(split, read, pin):
    manifest = read(TS / "ts1875_sources_v2.json")
    phrase_manifest = read(PS / "SOURCES.json")
    old_tree = read(TS / "ts1875_plants.json")["cases"]
    old_phrase = read(PS / "PLANTS.json")["cases"]
    fork_sources = read(FL)
    books = []
    for number in BOOKS[split]:
        edition = f"PG{number}"
        path = TS / "generated" / f"ts1875_pg{number}.txt"
        raw = path.read_bytes()
        raw_pin = pin(path, raw)
        assert all(any(all(source[k] == v for k, v in raw_pin.items()) for source in m["assets"])
                   for m in (manifest, phrase_manifest))
        try:
            decoded = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            decoded = raw.decode("iso-8859-1")
        lines = list(enumerate(decoded.splitlines(), 1))
        start = next(i for i, (_, line) in enumerate(lines) if line.startswith("*** START OF "))
        stop = next((i for i, (_, line) in enumerate(lines) if line.startswith("*** END OF ")), len(lines))
        lines = lines[start + 1:stop]
        if number == 19:
            lines = lines[next(i for i, (_, line) in enumerate(lines)
                               if line.strip().startswith("Should you ask me")):]
        spaced = normalize(joined(lines), "spaces")
        words = spaced.split()
        text = "".join(words)
        assert text == normalize(joined(lines), "letters")
        ordinal_positions = [0]
        for word in words:
            ordinal_positions.append(ordinal_positions[-1] + len(word))
        old_phrase_ranges = [
            (ordinal_positions[s], ordinal_positions[s] + length)
            for case in old_phrase if case["edition"] == edition
            for s, length in zip(case["starts"], LENGTHS, strict=True)
        ]

        line_ranges = {}
        cursor = 0
        for line_number, line in lines:
            end = cursor + len(normalize(line, "letters"))
            line_ranges[line_number] = (cursor, end)
            cursor = end
        assert cursor == len(text)
        old_pool_labels = {label for case in old_tree if case["edition"] == edition
                           for label in case["pool_units"]}
        line_text = dict(lines)
        old_tree_ranges = []
        for label in sorted(old_pool_labels):
            line_number = int(label.removeprefix("L"))
            p = line_number
            while line_text.get(p + 1, "").strip():
                p += 1
            old_tree_ranges.append((line_ranges[line_number][0], line_ranges[p][1]))
        prior_panels = []
        for name, receipt in (("1875", manifest), ("1877", phrase_manifest), ("1881", fork_sources)):
            if edition in str(receipt):
                prior_panels.append(name)
        audit = dict(book=edition, split=split, raw=raw_pin, normalized_chars=len(text),
                     normalized_sha256=sha256(text.encode()).hexdigest(), prior_panels=prior_panels,
                     blocked_1875_units=len(old_tree_ranges), blocked_1877_intervals=len(old_phrase_ranges),
                     blocks=[list(span) for span in old_tree_ranges + old_phrase_ranges])
        books.append(Book(number, text, tuple(audit["blocks"]), audit))
    return books


def make_pair(book, label, opening_pairs, toy=False):
    """Use the same natural passages and filler in paired layouts."""
    generator = rng(f"{label}/passages")
    used = []
    take = lambda n: book.draw(generator, n, used)
    skeleton = tree(opening_pairs, len(LENGTHS))
    rows = [None] * len(LENGTHS)

    def opening(node, prefix):
        if isinstance(node, int):
            rows[node] = prefix + take(OPENING_LENGTH - len(prefix))
            return
        depth, children = node
        common = prefix + take(depth - len(prefix))
        branches = set()
        for child in children:
            for _ in range(256):
                letter = take(1)
                if letter not in branches:
                    break
            else:
                raise RuntimeError("Opening branch draw exhausted")
            opening(child, common + letter)
            branches.add(letter)

    opening(skeleton, "")
    filler = [prefix + take(length - len(prefix)) for prefix, length in zip(rows, LENGTHS, strict=True)]
    assert forks(filler) == opening_pairs
    groups = ((0, 1),) if toy else GROUPS
    passages = [(take(40),)] if toy else [
        (take(generator.randint(25, 30)), take(generator.randint(27, 32))) for _ in groups
    ]

    output = {}
    for arm in ("FORM", "QUOTE"):
        bodies = [list(row) for row in filler]
        planted = []
        placement = rng(f"{label}/{arm}/positions")
        for group, words in zip(groups, passages, strict=True):
            widths = tuple(map(len, words))
            starts = defaultdict(list)
            form_base = (placement.randint(2, 7), placement.randint(2, 7))
            for i in group:
                slack = LENGTHS[i] - OPENING_LENGTH - sum(widths)
                assert slack >= 0
                if arm == "FORM":
                    lead = max(0, min(slack, form_base[0] + placement.randint(-3, 3)))
                    coords = [OPENING_LENGTH + lead]
                    if len(words) == 2:
                        gap = max(0, min(slack - lead, form_base[1] + placement.randint(-3, 3)))
                        coords.append(coords[0] + widths[0] + gap)
                else:
                    for _ in range(1000):
                        coords = [placement.randint(OPENING_LENGTH, LENGTHS[i] - w) for w in widths]
                        intervals = sorted(zip(coords, widths, strict=True))
                        if all(s + w <= t for (s, w), (t, _) in zip(intervals, intervals[1:])):
                            break
                    else:
                        raise RuntimeError("Independent quotation placement exhausted")
                for k, (s, word) in enumerate(zip(coords, words, strict=True)):
                    bodies[i][s:s + len(word)] = word
                    starts[k].append((i, s))
            for k, locations in sorted(starts.items()):
                planted.extend((i, s, j, t, widths[k]) for (i, s), (j, t) in combinations(locations, 2))
        output[arm] = (["".join(row) for row in bodies], planted)
    return output, used


def encode(text, law, label):
    generator = rng(f"{label}/key")
    deck = generator.sample(range(83), 83)
    readers = bank("no-adjacent", generator.getrandbits(64), k=len(ALPHABET))
    moves = []
    for letter in range(len(readers)):
        for _ in range(256):
            move = proposal("C0nd" if law == "free" else law, letter, generator)
            if universal_no_double(move, letter, readers):
                assert legal(move, letter, readers, law, 83)
                moves.append(move)
                break
        else:
            raise RuntimeError(f"Legal {law} move draw exhausted")
    letters = [[ALPHABET.index(c) for c in row] for row in text]
    cipher = encrypt(letters, deck, moves, readers)
    assert decrypt(cipher, deck, moves, readers) == letters
    assert all(a != b for row in cipher for a, b in zip(row, row[1:]))
    return cipher
