"""Exact historical builders for the synthetic FLATLAW comparison."""
import collections
from hashlib import sha256
from itertools import chain, product
from pathlib import Path
import random
import re
from types import SimpleNamespace
import unicodedata

import numpy as np

from cr1413_common import definitions, opening, recipe
from cr1558_rules import direct_supports
from ds1484_packets import decrypt, encrypt
from gr1563_runtime import ROOT, load, pin

SCRIPTS = ROOT / "scripts"
GEOMETRY = ROOT / "results/eyegeom_1279_20261110/EYE_GEOMETRY.json"
REPAIRS = ROOT / "results/editcells_1267_20261110/REPAIRED_CONTRACT.json"
HISTORICAL = ROOT / "results/easyplant360_1561_20261121"
WIDTH = ROOT / "results/widthspec_1262_20261110/MANIFEST.json"
SOURCE_AUDITS = [
    ROOT / "results/copytie29_1544_20261121/INPUTS.json",
    ROOT / "results/tietrim360_1554_20261121/SOURCE_RESERVATION.json",
    ROOT / "results/tiecorrob360_1558_20261121/SOURCE_RESERVATION.json",
]
CARDS, ALPHABET = 83, 27
LAWS = ("L1249", "W4", "W8", "W16", "C0nd")
READERS = {"floor": [CARDS * x // ALPHABET for x in range(ALPHABET)],
           "3a": [3 * x for x in range(ALPHABET)]}
TEXTS = ("geometry", "independent")
LANGS = ("en", "fi")
ARMS = list(product(LAWS, READERS, TEXTS))
COHORTS = ("1544", "1554", "1558")
TAGS = ("en0", "en1", "fi1", "fi0")
EDIT_SEED_OFFSET = 3 * 10**12  # Exact eg1279_generator offset.
REDRAW_STRIDE = 10**13

BUILDERS = {
    "ws1262_common.py": {"key"},
    "kc1152_models.py": {"encode", "decode"},
    "tc2_1165_models.py": {"defect", "endpoint", "legal", "pulls", "uniform_key"},
    "wd1259_model.py": {"wide_local", "wide_legal", "wide_key"},
}
GEOMETRY_CODE = ("cr1413_common.py", "cr1413_prepare.py", "cr1558_rules.py",
                 "eg1279_common.py", "eg1279_priors.py", "eg1279_generator.py",
                 "ds1484_packets.py", "ep1561_run.py", "ep1561_features.py", "tq1283_common.py")


def key_builders():
    manifest = load(WIDTH)
    historical = {Path(r["path"]).name: r for r in manifest["own_code"] + manifest["frozen"]}
    pins = []
    for script in BUILDERS:
        current = pin(SCRIPTS / script)
        assert all(current[k] == historical[script][k] for k in ("bytes", "sha256")), script
        pins.append(current)
    builders = {}
    for name, readers in READERS.items():
        # Only the reader bank varies. Draw order, pull rows, row predicates and
        # the reset permutation all come from the byte-pinned 1262 definitions.
        env = dict(random=random, collections=collections, N=CARDS, A=ALPHABET,
                   READERS=readers, banks=lambda n, a, rs=readers: rs)
        for script, names in BUILDERS.items():
            definitions(SCRIPTS / script, names, env)
        builders[name] = env
    return builders, pins


def bibliography():
    rows = load(HISTORICAL / "STAGE0_INVENTORY.json")["plants"]
    indexed = {(r["cohort"], r["tag"]): r for r in rows}
    audits = [load(path) for path in SOURCE_AUDITS]
    books = {}
    for i, cohort in enumerate(COHORTS):
        for tag in TAGS:
            row = indexed[cohort, tag]
            book = row["book"]
            if i == 0:
                source = audits[i]["plants"][tag]
                assert (book["id"], book["title"]) == (source["book"], source["title"])
            else:
                source = audits[i]["books"][tag]
                assert (book["id"], book["title"]) == (source["id"], source["title"])
            assert book["body"]["sha256"] == source["body"]["sha256"]
            books[cohort, tag] = dict(book, language=row["language"], cohort=cohort, tag=tag)
    assert len({b["id"] for b in books.values()}) == 12
    assert len({b["body"]["sha256"] for b in books.values()}) == 12
    assert len({b["title"].casefold() for b in books.values()}) == 12
    return books


def load_corpora(books):
    def verify(record):
        assert pin(ROOT / record["path"]) == record
        return record

    code = dict(ROOT=ROOT, verify=verify, re=re, unicodedata=unicodedata)
    definitions(SCRIPTS / "cr1413_prepare.py", {"source_corpus"}, code)
    return {k: code["source_corpus"](book) for k, book in books.items()}


class Sources:
    def __init__(self):
        self.geometry = load(GEOMETRY)
        self.lengths = self.geometry["lengths"]
        self.branches = load(REPAIRS)["selections"]["S3"]["optimal_edit_sets"]
        assert len(self.branches) == 940 and len(self.geometry["S3"]["windows"]) == 18
        self.recipe = recipe()
        self.layout = self.geometry["S3"]
        self.copy_edges = list(direct_supports(self.layout["windows"]))
        direct_edges = set(self.copy_edges)
        self.coedited_branches = {i for i, pair in enumerate(self.branches)
                                  if tuple(sorted(map(tuple, pair))) in direct_edges}
        self.edit_seed = None
        self.edit_redraws = 0
        self.recipe["random"] = SimpleNamespace(Random=self.source_random)
        self.branch = None
        self.recipe["geometry"] = self.current_geometry
        self.books = bibliography()
        self.corpora = load_corpora(self.books)
        self.rosters = {lang: [k for k, book in self.books.items() if book["language"] == lang]
                        for lang in LANGS}
        assert all(len(v) == 6 for v in self.rosters.values())
        self.openings, self.dedup = self.masks()

    def current_geometry(self):
        edits = self.branches[self.branch]
        holes = set(map(tuple, edits))
        kept = [p for p in self.copy_edges if not holes.intersection(p)]
        return dict(self.geometry, S3=dict(self.layout, edit_cells=edits,
                                           retained_copy_equalities=kept))

    def source_random(self, seed):
        if seed == self.edit_seed and self.branch in self.coedited_branches:
            # The two cells have the same projected letter. The generator
            # maps distinct draws in 0..25 to distinct replacement letters.
            for attempt in range(100):
                alternate = seed + attempt * REDRAW_STRIDE
                probe = random.Random(alternate)
                if probe.randrange(ALPHABET - 1) != probe.randrange(ALPHABET - 1):
                    self.edit_redraws += attempt
                    return random.Random(alternate)
            raise RuntimeError("No unequal replacement pair after 100 proposals")
        return random.Random(seed)

    def masks(self):
        opening_edges = [((i, t), (j, t)) for i, j, length in self.geometry["opening_pairs"]
                         for t in range(length)]

        def representatives(edges):
            offsets = [sum(self.lengths[:b]) for b in range(len(self.lengths))]
            partition = self.recipe["partition"](self.lengths, edges)
            return np.array([offsets[b] + t for ((b, t), *_) in partition], dtype=np.intp)

        return representatives(opening_edges), representatives(opening_edges + self.copy_edges)

    def text(self, language, index, seed, branch_seed, model):
        work = self.rosters[language][index % len(self.rosters[language])]
        corpus = self.corpora[work]
        if model == "independent":
            text, _ = self.recipe["tree_source"](corpus, seed, "P")
            return text
        self.branch = random.Random(branch_seed).randrange(len(self.branches))
        self.edit_seed = seed + EDIT_SEED_OFFSET
        text, _ = self.recipe["source"](corpus, seed, "P")
        return text

    def historical_control(self, record):
        roster = list(self.books)
        work = roster[record["draw"] % len(roster)]
        assert record["source"] == self.books[work]["id"]
        assert record["branch"] == random.Random(15610300000 + record["draw"]).randrange(len(self.branches))

        def historical_context(readers):
            scope = dict(random=random, readers=lambda n, a: readers)
            definitions(SCRIPTS / "tq1283_common.py",
                        {"inverse", "defect", "legal", "keygen", "encrypt"}, scope)
            return scope

        context = dict(recipe=recipe, direct_supports=direct_supports,
                       make_context=historical_context, encrypt=encrypt, decrypt=decrypt, opening=opening)
        definitions(SCRIPTS / "ep1561_run.py", {"source_and_key"}, context)
        cipher, _, _, _ = context["source_and_key"](self.geometry, self.corpora[work],
                                                    record["seeds"], CARDS,
                                                    self.branches[record["branch"]])
        features = dict(Counter=collections.Counter, chain=chain, GAPS=range(4, 41, 3))
        definitions(SCRIPTS / "ep1561_features.py", {"basic_features"}, features)
        original, _ = features["basic_features"](cipher, CARDS)
        expected = record["features"]["glyph_flatness"]
        assert original["glyph_flatness"] == flatness(histograms(cipher, self)[0]) == expected
        digest = sha256(bytes(chain.from_iterable(cipher))).hexdigest()
        assert digest == record["ciphertext_sha256"]
        return dict(draw=record["draw"], flatness=expected, ciphertext_sha256=digest)


def histograms(cipher, sources):
    glyphs = np.fromiter(chain.from_iterable(cipher), dtype=np.uint8)
    assert glyphs.size == sum(sources.lengths)
    return np.stack([np.bincount(values, minlength=CARDS) for values in
                     (glyphs, glyphs[sources.openings], glyphs[sources.dedup])])


def flatness(counts):
    total = int(counts.sum())
    squared = int(counts @ counts)
    return (1 - squared / total**2) / (1 - 1 / CARDS)


def roundtrip(text, cipher, q, moves, readers):
    """Push the physical position of each glyph, independently of the 1262 pull."""
    pushes = []
    for move in moves:
        assert sorted(move) == list(range(CARDS))
        push = [0] * CARDS
        for destination, origin in enumerate(move):
            push[origin] = destination
        pushes.append(push)
    site_to_letter = dict(zip(readers, range(ALPHABET), strict=True))
    for row, letters in zip(cipher, text, strict=True):
        positions = q[:]
        out = []
        for glyph in row:
            letter = site_to_letter[positions[glyph]]
            out.append(letter)
            positions = [pushes[letter][p] for p in positions]
        assert out == letters
        positions = q[:]
        emitted = []
        for letter in letters:
            emitted.append(positions.index(readers[letter]))
            positions = [pushes[letter][p] for p in positions]
        assert emitted == row
