"""Matched public-prose sheets for the Noita return-gap experiment."""

from hashlib import sha256
import json
from pathlib import Path
from random import Random
import re
import unicodedata

from cz1759_model import prefix_lengths
from cz1760_packets import practice_recipe
from el1774_model import proposal, universal_no_double
from fm1577_common import decrypt as fixed_decrypt
from fm1577_common import encrypt as fixed_encrypt
from mk1961_practice import IDENTITY, N, SPACE, Key, build_bank, decrypt, encrypt
from nc1957_model import Components
from nc1957_run import EYE, FRAME, WINDOWS, frame, parse
from ra1941_model import derangement

ROOT = Path(__file__).resolve().parents[1]
CORPUS_RECEIPT = "results/near_class_replication_20261025/SOURCES.json"
EYE_PIN = "results/markedcards_1961_20261128/RULE.json"
LAWS = ("Separator16", "W4", "L1249")
PLANTS = tuple(f"shared/{law}" for law in LAWS)
INDEPENDENT = tuple(f"N1/{law}" for law in LAWS)
ARMS = (*PLANTS, *INDEPENDENT, "N2")


def sha(path):
    return sha256((ROOT / path).read_bytes()).hexdigest()


def seed(label):
    digest = sha256(f"RETURNGEOM1970/v1/{label}".encode()).digest()
    return int.from_bytes(digest[:8], "big")


class Practice:
    def __init__(self):
        # The frame and non-adjacent bank are the ones used by step 1961.
        self.frame = frame()
        self.forks = list(self.frame.forks)
        raw_frame = json.loads((ROOT / FRAME).read_text())["framing"]
        assert len(self.frame.windows) == 18 and len(self.forks) == 36
        assert sum(self.frame.lengths) == 1027
        self.tree = raw_frame["opening_tree"]
        self.recipe = practice_recipe(self.forks, self.tree)
        self.recipe["A"] = SPACE + 1

        # Apply the previously used literal-copy source layout in every law.
        # The cipher is never filtered on the resulting copy or return patterns.
        copies = Components()
        for i, start, j, other, width in self.frame.windows:
            for offset in range(width):
                copies.join((i, start + offset), (j, other + offset))
        self.copies = [(cell, copies.root(cell)) for cell in sorted(copies.parents)]
        cuts = self.frame.cuts(True)
        assert all(t >= cuts[i] for (i, t), _ in self.copies)

        specs = json.loads((ROOT / CORPUS_RECEIPT).read_text())["corpora"]
        self.corpora = {}
        self.source_pins = {}
        for lang, spec in specs.items():
            path = ROOT / spec["path"]
            raw = path.read_bytes()
            digest = sha256(raw).hexdigest()
            assert digest == spec["sha256"], path
            book = raw.decode("utf-8-sig")
            start = book.index("*** START OF")
            end = book.index("*** END OF", start)
            book = book[book.index("\n", start) + 1:end]
            book = unicodedata.normalize("NFKD", book.lower())
            book = "".join(ch for ch in book if not unicodedata.combining(ch))
            book = re.sub("[^a-z]+", " ", book)
            tokens = [SPACE if ch == " " else ord(ch) - 97 for ch in book]
            self.corpora[lang] = tokens[len(tokens) // 4:3 * len(tokens) // 4]
            self.source_pins[lang] = dict(book=spec["book"], path=spec["path"], sha256=digest,
                                         middle_half_tokens=len(self.corpora[lang]))

    def prose(self, lang, case_seed):
        text, _ = self.recipe["tree_source"](self.corpora[lang], case_seed, "P")
        for (i, t), (j, s) in self.copies:
            text[i][t] = text[j][s]
        assert prefix_lengths(text) == self.forks
        return text

    def packet(self, arm, plaintext, case_seed, replay=False):
        rng = Random(case_seed)
        if arm == "N2":
            cipher = [no_doubles(len(body), rng) for body in plaintext]
            if replay:
                assert cipher == n2_reference(plaintext, case_seed)
            return cipher, []

        mode, law = arm.split("/")
        keys = [draw_key(law, rng) for _ in range(1 if mode == "shared" else len(plaintext))]
        cipher = []
        for index, body in enumerate(plaintext):
            key = keys[0] if mode == "shared" else keys[index]
            reset, moves, readers = key
            if law == "Separator16":
                inherited = Key(readers, reset, IDENTITY, moves[SPACE], frozenset())
                glyphs = encrypt(body, inherited)
                if replay:
                    assert decrypt(glyphs, inherited) == body
                    assert fixed_encrypt([body], *key) == [glyphs]
            else:
                glyphs, = fixed_encrypt([body], *key)
            if replay:
                assert fixed_decrypt([glyphs], *key) == [body]
                assert fixed_encrypt(fixed_decrypt([glyphs], *key), *key) == [glyphs]
            assert all(a != b for a, b in zip(glyphs, glyphs[1:]))
            cipher.append(glyphs)
        if mode == "shared":
            assert prefix_lengths(cipher) == self.forks
        return cipher, keys


def draw_key(law, rng):
    readers = build_bank(rng)
    reset = rng.sample(range(N), N)
    if law == "Separator16":
        moves = [IDENTITY] * SPACE
        for _ in range(1000):
            row = derangement(rng, rng.sample(range(N), 16))
            if universal_no_double(row, SPACE, readers):
                return reset, moves + [row], readers
        raise RuntimeError("Separator16 move draw exhausted")
    moves = []
    for letter in range(SPACE + 1):
        for _ in range(1000):
            row = proposal(law, letter, rng)
            if universal_no_double(row, letter, readers):
                moves.append(row)
                break
        else:
            raise RuntimeError(f"{law} move draw exhausted")
    return reset, moves, readers


def no_doubles(length, rng):
    line = [rng.randrange(N)]
    for _ in range(1, length):
        rank = rng.randrange(N - 1)
        line.append(rank + (rank >= line[-1]))
    return line


def n2_reference(plaintext, case_seed):
    rng = Random(case_seed)
    output = []
    for body in plaintext:
        allowed = list(range(N))
        row = []
        for _ in body:
            row.append(allowed[rng.randrange(len(allowed))])
            allowed = [i for i in range(N) if i != row[-1]]
        output.append(row)
    return output
