"""Eye-shaped Separator practice sheets and paired glyph controls for step 1996."""

from collections import Counter
from functools import cache
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

from cd1917_intake import encode as independent_encrypt
from cz1759_model import prefix_lengths
from el1774_model import paired_moves, universal_no_double
from en1840_pilot import books
from fm1577_common import decrypt, encrypt
from ls1748_data import encode
from mk1961_practice import canonical
from pl1988_model import Sheets
from ra1941_practice import shuffle_match
from ws1993_cases import separator_key

N = 83
SPACE = 26
LANGUAGES = ("en", "fi")
GEOMETRY = Path("results/forkdrift3_1850_20261126/STAGE0.json")
BOOK_PROTOCOL = Path("results/editneigh2_1842_20261126/PROTOCOL.json")
BOOKS = {
    "intake": {"en": "en0", "fi": "fi0"},
    "development": {"en": "en0", "fi": "fi0"},
    "pilot": {"en": "en1", "fi": "fi1"},
}


def read(path):
    return json.loads(path.read_bytes())


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def seed(label):
    return int.from_bytes(sha256(f"sz1996-v1/{label}".encode()).digest(), "big")


@cache
def geometry():
    return read(GEOMETRY)["geometry"]


@cache
def book_specs():
    return read(BOOK_PROTOCOL)["pilot"]["books"]


@cache
def corpora(phase):
    specs = {label: book_specs()[label] for label in BOOKS[phase].values()}
    bodies = books({"pilot": {"books": specs}})
    result = {}
    for lang, label in BOOKS[phase].items():
        corpus = encode(bodies[specs[label]["id"]], SPACE + 1)
        result[lang] = list(corpus[len(corpus) // 4 : 3 * len(corpus) // 4])
    return result


class Practice:
    def __init__(self, phase, check, earlier_fragments=()):
        self.phase = phase
        self.check = check
        self.source_factory = Sheets(geometry()["frame"], earlier_fragments)
        self.seen_sources = set()
        self.seen_glyphs = set()

    def family(self, draw, *, size, independent=False):
        self.check()
        corpus = corpora(self.phase)[draw["language"]]
        plain, offsets, source_retry = self.source_factory.source(
            corpus, draw["seed_label"], self.check
        )
        source_hash = digest(plain)
        assert source_hash not in self.seen_sources
        self.seen_sources.add(source_hash)
        for retry in range(1000):
            self.check()
            reset, moves, readers = separator_key(
                seed(f'{draw["seed_label"]}/bank'),
                seed(f'{draw["seed_label"]}/move/{retry}'),
                size,
            )
            if universal_no_double(moves[SPACE], SPACE, readers):
                break
        else:
            raise RuntimeError("Separator space-row rejection cap")
        assert sum(i != j for i, j in enumerate(moves[SPACE])) == size
        glyphs = self.encode(plain, reset, moves, readers, independent)
        fragments = [sha256(bytes(corpus[o : o + self.source_factory.width])).hexdigest()
                     for o in offsets]
        meta = dict(source_sha256=source_hash, source_retry=source_retry,
                    source_offsets=offsets, fragment_sha256=fragments,
                    move_rejections=retry, key_sha256=digest([reset, moves, readers]))
        return glyphs, meta, (plain, reset, readers)

    def encode(self, plain, reset, moves, readers, independent=False):
        assert all(universal_no_double(row, rank, readers) for rank, row in enumerate(moves))
        assert sorted(reset) == list(range(N))
        assert all(sorted(row) == list(range(N)) for row in moves)
        glyphs = encrypt(plain, reset, moves, readers)
        self.validate(glyphs)
        assert decrypt(glyphs, reset, moves, readers) == plain
        if independent:
            assert independent_encrypt(readers, reset, moves, plain) == glyphs
        for i, left, j, right, length in geometry()["frame"]["planted_windows"]:
            assert canonical(glyphs[i][left : left + length]) == canonical(glyphs[j][right : right + length])
        return glyphs

    def validate(self, glyphs):
        assert list(map(len, glyphs)) == self.source_factory.frame["lengths"]
        assert prefix_lengths(glyphs) == self.source_factory.forks
        assert all(a != b for row in glyphs for a, b in zip(row, row[1:]))
        key = digest(glyphs)
        assert key not in self.seen_glyphs
        self.seen_glyphs.add(key)

    def controls(self, draw, family, parent):
        plain, reset, readers = parent
        for law in ("W4", "L1249"):
            self.check()
            _, _, moves, _, rejections = paired_moves(
                law, readers, readers, seed(f'{draw["seed_label"]}/{law}'), self.check
            )
            yield law, self.encode(plain, reset, moves, readers), dict(
                move_rejections=rejections, key_sha256=digest([reset, moves, readers])
            )
        self.check()
        shuffled, attempts = shuffle_match(
            family, (), self.source_factory.forks, seed(f'{draw["seed_label"]}/shuffle')
        )
        self.validate(shuffled)
        assert all(Counter(before) == Counter(after) for before, after in zip(family, shuffled))
        yield "shuffle", shuffled, dict(shuffle_attempts=attempts)


class Statistics:
    """Three counts of equal public glyphs, with known copy cells masked."""

    names = ("early_same_clock", "late_same_clock", "wrap83")

    def __init__(self, layout):
        lengths = layout["frame"]["lengths"]
        forks = {(i, j): t for i, j, t in layout["frame"]["opening_pairs"]}
        masks = list(map(set, layout["masks"]))
        bodies = range(len(lengths))
        # At a shared prefix, all bodies in a node carry the very same observation.
        representatives = {
            (i, t): (next((j for j in range(i) if t < forks[j, i]), i), t)
            for i in bodies for t in range(lengths[i])
        }
        early, late, wrap = set(), set(), set()
        for i, j in combinations(bodies, 2):
            fork = forks[i, j]
            for t in range(fork + 1, min(lengths[i], lengths[j])):
                if t not in masks[i] | masks[j]:
                    edge = tuple(sorted((representatives[i, t], representatives[j, t])))
                    (early if t - fork <= 24 else late).add(edge)
        for i in bodies:
            for j in bodies:
                for t in range(min(lengths[i], lengths[j] - N)):
                    if t not in masks[i] and t + N not in masks[j]:
                        wrap.add((representatives[i, t], representatives[j, t + N]))
        self.edges = tuple(tuple(sorted(edges)) for edges in (early, late, wrap))
        self.exposures = dict(zip(self.names, map(len, self.edges), strict=True))

    def __call__(self, glyphs):
        return [sum(glyphs[i][t] == glyphs[j][u] for (i, t), (j, u) in edges)
                for edges in self.edges]
