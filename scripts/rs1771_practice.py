"""One-worker practice-deck generation and checks for the reader-set pilot."""

from collections import Counter
from hashlib import sha256
from random import Random
from unittest.mock import patch

from ft1578_runtime import ROOT, read, verify
from rn1770_audit import domain_oracle, trie_hits
from rn1770_measure import candidate_sites
import rn1770_run
import rr1769_run
from rr1769_measure import geometry, occurrences

from rs1771_model import FLOOR, N, READERS, sightings

ARCHIVE = 'results/oraclewidth2_1766_20261125/PROTOCOL.json'
BOOKS = 'results/copyzero_1759_20261125/SOURCES.json'
BASE = 'results/commtrim_1761_20261125/PROTOCOL.json'
OLD_18 = 'results/resetname_1770_20261125/STAGE3.json'
ARCHIVE_FOLDS = tuple(f'generated/oraclewidth2_1766/{f}.json' for f in ('calibration', 'holdout'))

POSITIVE = ('L1249', 'W4', 'GENERIC')
NULL = ('C0nd', 'GENERIC-free')
LAWS = POSITIVE + NULL
LANGUAGES = ('en', 'fi')
DEPTHS = (18, 24, 36, 48, 72)


def seed(label):
    return int.from_bytes(sha256(f'READERSET_1771/{label}'.encode()).digest()[:8], 'big')


def rows_digest(rows):
    return sha256(bytes(x for row in rows for x in row)).hexdigest()


def book_specs():
    calibration = read(ROOT / ARCHIVE)['books']
    holdout = read(ROOT / BOOKS)['books']
    cal_ids = {book['id'] for book in calibration.values()}
    hold_ids = {book['id'] for book in holdout.values()}
    assert len(cal_ids) == len(hold_ids) == 4 and cal_ids.isdisjoint(hold_ids)
    assert {b['normalized_sha256'] for b in calibration.values()}.isdisjoint(
        b['normalized_sha256'] for b in holdout.values())
    for books in (calibration, holdout):
        for name, book in books.items():
            assert name[:2] == book['language']
            verify(book['raw'])
    return dict(calibration=calibration, holdout=holdout)


def archived_digests():
    prior = [x for path in ARCHIVE_FOLDS for x in read(ROOT / path)]
    return {field: {row[field] for row in prior}
            for field in ('text_sha256', 'source_seed', 'ciphertext_sha256', 'key_seed')}


def framing():
    frame = read(ROOT / BASE)['framing']
    assert [d for d, _ in frame['opening_tree']] == [2, 5, 9, 20, 24]
    assert len(frame['planted_windows']) == 18 and sum(frame['lengths']) == 1027
    return frame


class Practice:
    def __init__(self, books, tick):
        from cz1759_sources import read_body

        self.generator = rn1770_run.Practice()
        self.frame = framing()
        assert self.frame == self.generator.frame
        self.nodes = geometry(self.generator.pairs, max(DEPTHS))
        self.books = books
        self.tick = tick
        for fold, cohort in books.items():
            for name, book in cohort.items():
                self.generator.plants.books[f'{fold}/{name}'] = book
                self.generator.corpora[book['id']] = read_body(book)

    def source(self, fold, language, ordinal, label, draw_seed=seed):
        name = f'{language}{ordinal % 2}'
        text, offsets = self.generator.draw_source(label, f'{fold}/{name}', draw_seed)
        book = self.books[fold][name]
        return text, dict(book=book['id'], offsets=offsets, source_seed=draw_seed(label + '/text'),
                          text_sha256=rows_digest(text))

    def draw(self, law, text, label, draw_seed=seed):
        from cz1759_model import physical_windows, prefix_lengths
        from fm1577_common import decrypt, encrypt

        self.tick()
        if law not in ('GENERIC-free', 'pure-generic'):
            with patch.object(rn1770_run, 'elapsed', self.tick):
                return self.generator.draw(law, text, label, draw_seed)
        # Pair the generic free-control bank with the narrow law. The key draw
        # and its conditioning on all reader-to-reader no-double cases are new.
        rng = Random(draw_seed(label.rsplit('/', 1)[0] + '/GENERIC/readers'))
        while True:
            self.tick()
            bank = tuple(rng.sample(range(N), READERS))
            if (bank[0] - 1) % N not in bank:
                break
        key_seed = draw_seed(label + '/key')
        if law == 'GENERIC-free':
            scope = self.generator.generic_scope
            scope['readers'] = lambda n, a: bank
            key, _ = scope['keygen'](key_seed, N, law='C0nd')
            assert scope['legal'](key, N, law='C0nd')
            assert all(any(i != old for i, old in enumerate(row)) for row in key['T'])
        else:
            key = dict(q=Random(key_seed).sample(range(N), N), T=[list(range(N))] * READERS)
        cipher = encrypt(text, key['q'], key['T'], bank)
        key.update(plaintext=text, readers=bank)
        assert decrypt(cipher, key['q'], key['T'], bank) == text
        assert list(map(len, cipher)) == self.frame['lengths']
        assert prefix_lengths(cipher) == self.generator.pairs
        if law != 'pure-generic':
            assert all(g != h for body in cipher for g, h in zip(body, body[1:]))
        assert not physical_windows(dict(n=N, ciphertext=cipher), key, self.generator.plants.copies)
        return cipher, key

    def inspect(self, cipher):
        geometry_hits = occurrences(cipher, self.nodes)
        oracle = trie_hits(cipher, max(DEPTHS))
        assert {g: sorted(v) for g, v in geometry_hits.items()} == {
            g: sorted(v) for g, v in oracle.items()}
        summaries = {}
        for depth in DEPTHS:
            counted = Counter((g, t) for g, rows in geometry_hits.items()
                              for t, _ in rows if t < depth)
            assert counted == sightings(cipher, depth)
            raw, _, counts = candidate_sites(geometry_hits, depth, 'strict', self.generator.grid)
            assert tuple(raw) == tuple(map(frozenset, domain_oracle(oracle, depth, 'strict')))
            summaries[str(depth)] = dict(emissions=sum(counts),
                                         restricted_glyphs=sum(len(x) < N for x in raw),
                                         empty=sum(not x for x in raw))
        return summaries
