"""Train and measure disjoint 27-symbol character models for the puzzle."""
from functools import lru_cache
from hashlib import sha256
from math import log2
from pathlib import Path
import re

import numpy as np

from ft1578_runtime import ROOT, pin, read, verify
from ls1748_data import NORMAL, encode
from nj1775_run import parse_body

BASE = ROOT / 'results/near_class_replication_20261025'
REF = ROOT / 'data/reference_texts'
SOURCES = {
    'en': ((1400, 'Great Expectations'), (5186, 'The Kalevala')),
    'fi': ((11940, 'Seitsemän veljestä'), (7000, 'Kalevala')),
}
ALPHABET = len(NORMAL)
ORDER = 5
SMOOTH = (0.5, 4, 8, 12, 20)


def digest(data):
    return sha256(data).hexdigest()


def corpus(language, heldout):
    number, title = SOURCES[language][heldout]
    if heldout:
        source = next(row for row in read(REF / 'kalevala_manifest.json')
                      if row['path'].endswith(f'pg{number}.txt'))
        spec = dict(path=source['path'], bytes=source['size_bytes'], sha256=source['sha256'])
        url = source['url']
    else:
        source = read(BASE / 'SOURCES.json')['corpora'][language]
        assert source['book'] == number
        spec = {k: source[k] for k in ('path', 'bytes', 'sha256')}
        url = source['url']

    path = ROOT / verify(spec)['path']
    raw = path.read_text(encoding='utf-8-sig')
    try:
        _, body = parse_body(raw)
    except ValueError:
        # Earlier Gutenberg editions predate the current wrapper format.
        bounds = [re.search(pattern, raw, re.I | re.M) for pattern in (
            r'^\*\*\*\s*START OF[^\n]*', r'^\*\*\*\s*END OF[^\n]*')]
        assert all(bounds) and bounds[0].end() < bounds[1].start(), path
        from nj1775_run import normalize
        body = normalize(raw[bounds[0].end():bounds[1].start()])
    tokens = encode(body, ALPHABET)
    assert len(tokens) >= 25000
    return tokens, dict(id=number, title=title, url=url, raw=spec,
                        normalized_sha256=digest(body.encode()), token_sha256=digest(tokens),
                        letters=len(tokens))


def counts(text):
    values = np.frombuffer(text, dtype=np.uint8).astype(np.int32)
    context = np.zeros(len(values), dtype=np.int32)
    tables = []
    for order in range(ORDER):
        if order:
            context[order:] = 0
            for lag in range(order, 0, -1):
                context[order:] *= ALPHABET
                context[order:] += values[order-lag:len(values)-lag]
        packed = context[order:] * ALPHABET + values[order:]
        table = np.bincount(packed, minlength=ALPHABET ** (order+1)).astype(np.uint32)
        tables.append(table.reshape(-1, ALPHABET))
    return tables


class CharacterModel:
    def __init__(self, tables):
        self.tables = tables

    @lru_cache(maxsize=100000)
    def distribution(self, tail):
        if not tail:
            row = self.tables[0][0]
            return (row + SMOOTH[0]) / (row.sum() + ALPHABET * SMOOTH[0])
        index = 0
        for token in tail:
            index = index * ALPHABET + token
        row = self.tables[len(tail)][index]
        strength = SMOOTH[len(tail)]
        return (row + strength * self.distribution(tail[1:])) / (row.sum() + strength)

    def order(self, prefix):
        probabilities = self.distribution(tuple(prefix[-(ORDER-1):]))
        return np.argsort(-probabilities, kind='stable').tolist()

    def evaluate(self, text, deadline, awake):
        loss = top1 = top5 = 0
        for t, token in enumerate(text):
            if t % 4096 == 0 and awake() >= deadline:
                raise TimeoutError('Language model evaluation reached the awake limit')
            row = self.distribution(tuple(text[max(0, t-ORDER+1):t]))
            loss -= log2(row[token])
            rank = int(np.count_nonzero(row > row[token]) +
                       np.count_nonzero(row[:token] == row[token])) + 1
            top1 += rank == 1
            top5 += rank <= 5
        n = len(text)
        return dict(letters=n, bits_per_letter=loss/n, top1=top1/n, top5=top5/n,
                    top1_count=top1, top5_count=top5)


def train(model_dir, forbidden, deadline, awake):
    paths = []
    ids, titles, hashes = forbidden
    for language in SOURCES:
        training, source = corpus(language, False)
        heldout, evaluation = corpus(language, True)
        both = (source, evaluation)
        for item in both:
            assert item['id'] not in ids and title_key(item['title']) not in titles
            assert not {item['raw']['sha256'], item['normalized_sha256'],
                        item['token_sha256']} & hashes, item
        table = counts(training)
        output = model_dir / f'{language}.npz'
        # Sparse serialization of the 14 million dense count cells.
        sparse = {}
        for i, values in enumerate(table):
            flat = values.ravel()
            nonzero = flat.nonzero()[0].astype(np.uint32)
            sparse[f'i{i}'] = nonzero
            sparse[f'v{i}'] = flat[nonzero]
        np.savez_compressed(output, **sparse)
        model = load(output)
        assert all(np.array_equal(x, y) for x, y in zip(table, model.tables, strict=True))
        assert np.isclose(model.distribution((0, 1, 2, 3)).sum(), 1.0)
        samples = model.evaluate(heldout, deadline, awake)
        model.distribution.cache_clear()
        paths.append((language, dict(training=source, heldout=evaluation, metrics=samples,
                                     table=pin(output))))
    return dict(paths)


def load(path):
    tables = []
    with np.load(path, allow_pickle=False) as sparse:
        for i in range(ORDER):
            flat = np.zeros(ALPHABET ** (i+1), dtype=np.uint32)
            flat[sparse[f'i{i}']] = sparse[f'v{i}']
            tables.append(flat.reshape(-1, ALPHABET))
    return CharacterModel(tables)


def title_key(value):
    return ''.join(c for c in value.casefold() if c.isalnum()).removeprefix('the')
