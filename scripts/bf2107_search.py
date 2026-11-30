"""Canonical tree openings and exhaustive, corpus-ordered prefix proposals."""
from collections import Counter, defaultdict
import ctypes
from dataclasses import dataclass
from functools import lru_cache
import gzip
from itertools import pairwise
import json
import re
import unicodedata

from bf2107_runtime import BUILD, DEPTH, ROOT, SIZES, WORK, check, pin

BOOKS = (
    (1400, "EN", "results/near_class_replication_20261025/generated/sources/pg1400.txt"),
    (5186, "EN", "data/reference_texts/kalevala_english_pg5186.txt"),
    (11940, "FI", "results/near_class_replication_20261025/generated/sources/pg11940.txt"),
    (7000, "FI", "data/reference_texts/kalevala_finnish_pg7000.txt"),
)
LEXICON = WORK / "lexicon.json.gz"
SPACE = 26


@dataclass
class Tree:
    parents: tuple
    siblings: tuple
    paths: tuple
    depths: tuple
    ancestry: tuple

    @classmethod
    def build(cls, depth, bodies, match):
        paths = [[] for _ in range(bodies)]
        parents, siblings, depths, ancestry = [], [], [], []
        for t in range(depth):
            children = defaultdict(list)
            for b in range(bodies):
                same = next((a for a in range(b) if match(a, b, t)), None)
                if same is not None:
                    paths[b].append(paths[same][t])
                    continue
                parent = paths[b][-1] if t else -1
                cell = len(parents)
                parents.append(parent)
                siblings.append(tuple(children[parent]))
                children[parent].append(cell)
                depths.append(t + 1)
                ancestry.append(ancestry[parent] + (parent,) if parent >= 0 else ())
                paths[b].append(cell)
        return cls(tuple(parents), tuple(siblings), tuple(map(tuple, paths)), tuple(depths), tuple(ancestry))

    @classmethod
    def published(cls, geometry):
        forks = {(a, b): d for a, b, d in geometry["opening_pairs"]}
        assert set(forks.values()) == {2, 5, 9, 20, 24}
        return cls.build(DEPTH, 9, lambda a, b, t: t < forks[a, b])

    def gather(self, rows):
        cells = [None] * len(self.parents)
        for row, path in zip(rows, self.paths, strict=True):
            for a, cell in zip(row[:len(path)], path, strict=True):
                if cells[cell] is None:
                    cells[cell] = a
                assert a == cells[cell]
        assert all(cells[i] != cells[j] for i, earlier in enumerate(self.siblings) for j in earlier)
        return bytes(cells)

    def bodies(self, prefix):
        return [[prefix[i] for i in path if i < len(prefix)] for path in self.paths]


def canonical(values, space):
    names = {space: space}
    return bytes(names.setdefault(a, len(names) - 1) for a in values)


def choices(tree, prefix, used, space=SPACE):
    blocked = {prefix[i] for i in tree.siblings[len(prefix)]}
    # 'used' is also the canonical tag for the one permitted new letter.
    return [a for a in (*range(min(used + 1, space)), space) if a not in blocked]


class Refuter:
    def __init__(self, tree, glyphs, n=83, readers=27, sizes=SIZES, separated=True):
        lib = ctypes.CDLL(str(BUILD / "bf2107-v1.dylib"))
        self.call = lib.bf2107_refute
        self.call.argtypes = [ctypes.c_int] * 6 + [ctypes.POINTER(ctypes.c_int16),
                                                  ctypes.c_char_p, ctypes.c_char_p]
        self.call.restype = ctypes.c_int
        self.settings = (n, readers, *sizes, separated)
        self.parents = (ctypes.c_int16 * len(tree.parents))(*tree.parents)
        self.glyphs = tree.gather(glyphs)

    def __call__(self, prefix):
        code = self.call(*self.settings, len(prefix), self.parents, self.glyphs, prefix)
        if code < 0:
            raise ValueError("Invalid prefix refuter inputs")
        return code


def source_tokens(path):
    raw = path.read_text(encoding="utf-8-sig")
    start = re.search(r"^\*\*\* START OF [^\n]+", raw, re.M)
    end = re.search(r"^\*\*\* END OF [^\n]+", raw, re.M)
    assert start and end and start.end() < end.start(), path
    body = unicodedata.normalize("NFKD", raw[start.end():end.start()].lower())
    body = "".join(a for a in body if not unicodedata.combining(a))
    return [bytes(ord(a) - 97 for a in word) for word in re.findall(r"[a-z]+", body)]


def pack_counts(counts):
    return [[key.hex(), sorted(row.items())] for key, row in sorted(counts.items())]


def make_lexicon():
    words, pairs = Counter(), Counter()
    files = []
    for book, language, path in BOOKS:
        check()
        tokens = source_tokens(ROOT / path)
        words.update(tokens)
        pairs.update(pairwise(tokens))
        files.append(dict(book=book, language=language, tokens=len(tokens), file=pin(ROOT / path)))
    word_ext = defaultdict(Counter)
    pair_ext = defaultdict(Counter)
    marker = bytes([SPACE])
    for word, freq in words.items():
        pattern = canonical(word + marker, SPACE)
        for i, a in enumerate(pattern):
            word_ext[pattern[:i]][a] += freq
    for (left, right), freq in pairs.items():
        pattern = canonical(left + marker + right + marker, SPACE)
        for i in range(len(left) + 1, len(pattern)):
            pair_ext[pattern[:i]][pattern[i]] += freq
    data = dict(books=files, word_contexts=pack_counts(word_ext), pair_contexts=pack_counts(pair_ext))
    LEXICON.write_bytes(gzip.compress(json.dumps(data, separators=(",", ":")).encode(), mtime=0))
    return dict(file=pin(LEXICON), books=files, named_words=len(words), named_pairs=len(pairs),
                word_contexts=len(word_ext), pair_contexts=len(pair_ext))


class Lexicon:
    def __init__(self):
        with gzip.open(LEXICON, "rt") as stream:
            data = json.load(stream)

        def load(rows):
            return {bytes.fromhex(key): dict(row) for key, row in rows}

        self.words = load(data["word_contexts"])
        self.pairs = load(data["pair_contexts"])

    def order(self, tree, prefix, used):
        options = choices(tree, prefix, used)
        path = tree.ancestry[len(prefix)]
        context = []
        spaces = 0
        for i in reversed(path):
            a = prefix[i]
            if a == SPACE:
                spaces += 1
                if spaces == 2:
                    break
            context.append(a)
        context.reverse()
        cut = context.index(SPACE) + 1 if spaces else 0

        def lookup(data, letters):
            names = {SPACE: SPACE}
            pattern = bytes(names.setdefault(a, len(names) - 1) for a in letters)
            row = data.get(pattern, {})
            aliases = Counter(names.get(a, len(names) - 1) for a in options)
            counts = [row.get(names.get(a, len(names) - 1), 0) /
                      aliases[names.get(a, len(names) - 1)] for a in options]
            return counts

        single = lookup(self.words, context[cut:])
        pair = lookup(self.pairs, context) if spaces else [0.0] * len(options)
        # Use matching pair evidence with eight pseudo-observations from the word
        # distribution. Uniform smoothing leaves unseen patterns in the search.
        norm = sum(single) + 1
        score = [p + 8 * (s + 1 / len(options)) / norm for p, s in zip(pair, single)]
        return [a for _, a in sorted(zip(score, options), key=lambda item: (-item[0], item[1]))]


def structural_counts(tree, space=SPACE):
    @lru_cache(None)
    def suffix(i, used, stop):
        if i == stop:
            return 1
        old = used + 1 - len(tree.siblings[i])
        if old < 0:
            return 0
        unchanged = old * suffix(i + 1, used, stop) if old else 0
        new = suffix(i + 1, used + 1, stop) if used < space else 0
        return unchanged + new

    return suffix


def rank(tree, lexicon, suffix, target):
    used = 0
    earlier_choices = []
    earlier = 0
    for i, true in enumerate(target):
        order = lexicon.order(tree, target[:i], used)
        before = order[:order.index(true)]
        earlier += sum(suffix(i + 1, used + (a == used and a != SPACE), len(target)) for a in before)
        earlier_choices.append(before)
        used += true == used and true != SPACE
    return earlier + 1, earlier_choices


def search(tree, lexicon, refute, heartbeat):
    """Depth-first over every legal pattern, dropping branches only on proof."""
    calls = 0

    def walk(prefix, used):
        nonlocal calls
        if len(prefix) == len(tree.parents):
            yield prefix
            return
        for a in lexicon.order(tree, prefix, used):
            calls += 1
            if calls % 256 == 0:
                heartbeat()
            child = prefix + bytes([a])
            if refute(child) == 0:
                yield from walk(child, used + (a == used and a != SPACE))

    yield from walk(b"", 0)
