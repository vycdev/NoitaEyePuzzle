"""Build and check public-book practice sheets for the Noita order statistic."""

from collections import Counter
from hashlib import sha256
from itertools import pairwise
from pathlib import Path

from cd1917_intake import encode as independent_encrypt
from cz1759_model import prefix_lengths
from el1774_model import paired_moves, universal_no_double
from fm1577_common import decrypt, encrypt
from mk1961_practice import canonical
from ra1941_practice import shuffle_match
from sz1996_practice import BOOKS, N, SPACE, book_specs, corpora, digest, geometry, read
from pl1988_model import Sheets
from ws1993_cases import separator_key

SIZES = (0, 2, 4, 8, 16)
LANGUAGES = ('en', 'fi')
ARCHIVE = Path('results/valuedeck_1852_20261126/STAGE0.json')
LEGACY_ORDER = Path('results/sepvalue_1998_20261128/PROTOCOL.json')
EYE = Path('data/derived/messages.json')
REUSED = Path('results/tiesize_2034_20261128/generated/sheets/intake/intake-SEP16-en1.json')


def seed(label, width=16):
    return int.from_bytes(sha256(f'os2049-v1/{label}'.encode()).digest()[:width], 'big')


def selected_books(phase):
    return {lang: book_specs()[edition] for lang, edition in BOOKS[phase].items()}


def inverse(deck):
    assert sorted(deck) == list(range(N))
    return [deck.index(g) for g in range(N)]


def mask_cells():
    """Keep one cell per transitive opening/copy class, preferring the earliest clock."""
    frame = geometry()['frame']
    cells = [(i, t) for i, n in enumerate(frame['lengths']) for t in range(n)]
    parent = {cell: cell for cell in cells}

    def root(cell):
        while parent[cell] != cell:
            cell = parent[cell]
        return cell

    def join(left, right):
        a, b = sorted((root(left), root(right)), key=lambda cell: cell[::-1])
        parent[b] = a

    for i, j, depth in frame['opening_pairs']:
        for t in range(depth):
            join((i, t), (j, t))
    opening_cells = sum(root(cell) == cell for cell in cells)
    for i, left, j, right, width in frame['planted_windows']:
        for offset in range(width):
            join((i, left + offset), (j, right + offset))
    kept = [cell for cell in cells if root(cell) == cell]
    return kept, opening_cells


def audit(plain, glyphs, reset, rows, readers):
    assert all(universal_no_double(row, letter, readers) for letter, row in enumerate(rows))
    assert decrypt(glyphs, reset, rows, readers) == plain
    assert independent_encrypt(readers, reset, rows, plain) == glyphs
    assert prefix_lengths(glyphs) == prefix_lengths(plain)
    assert all(a != b for body in glyphs for a, b in pairwise(body))
    return sum(map(len, glyphs))


class Practice:
    def __init__(self, phase, check, excluded=()):
        self.check = check
        self.books = corpora(phase)
        self.frame = geometry()['frame']
        self.source = Sheets(self.frame, excluded)

    def encoded(self, plain, reset, rows, readers):
        glyphs = encrypt(plain, reset, rows, readers)
        assert audit(plain, glyphs, reset, rows, readers) == 1027
        assert list(map(len, glyphs)) == self.frame['lengths']
        assert prefix_lengths(glyphs) == self.source.forks
        for i, left, j, right, width in self.frame['planted_windows']:
            assert canonical(glyphs[i][left:left + width]) == canonical(glyphs[j][right:right + width])
        return glyphs

    def plant(self, label, lang, size):
        corpus = self.books[lang]
        plain, offsets, source_retry = self.source.source(corpus, label, self.check)
        for retry in range(1000):
            self.check()
            reset, rows, readers = separator_key(seed(f'{label}/bank'), seed(f'{label}/move/{retry}'), size)
            if universal_no_double(rows[SPACE], SPACE, readers):
                break
        else:
            raise RuntimeError(f'No legal Separator row for {label}')
        assert sum(pos != old for pos, old in enumerate(rows[SPACE])) == size
        glyphs = self.encoded(plain, reset, rows, readers)
        fragments = [sha256(bytes(corpus[o:o + self.source.width])).hexdigest() for o in offsets]
        return dict(label=label, language=lang, size=size, arm='plant', glyphs=glyphs,
                    reset=reset, readers=readers, text=plain, moves=rows, source_offsets=offsets,
                    fragments=fragments, source_retry=source_retry, move_retries=retry)

    def w4(self, parent):
        label = f'{parent["label"]}/W4'
        reset, readers = parent['reset'], parent['readers']
        _, _, rows, _, rejected = paired_moves('W4', readers, readers, seed(label), self.check)
        glyphs = self.encoded(parent['text'], reset, rows, readers)
        return dict(label=label, language=parent['language'], arm='W4', glyphs=glyphs, move_retries=rejected)


def shuffled(glyphs, label, language=None):
    opening = list(map(tuple, geometry()['frame']['opening_pairs']))
    control, attempts = shuffle_match(glyphs, (), opening, seed(label))
    assert all(Counter(a) == Counter(b) for a, b in zip(glyphs, control, strict=True))
    assert all(a != b for body in control for a, b in pairwise(body))
    assert prefix_lengths(control) == opening
    return dict(label=label, language=language, arm='shuffle', glyphs=control, attempts=attempts)


def replay_reused():
    if not REUSED.is_file():
        return None
    sheet = read(REUSED)
    key = sheet['known_key']
    glyphs = sheet['ciphertext']
    assert sum(i != old for i, old in enumerate(key['moves'][SPACE])) == 16
    assert key['shared_advance'] == 1 and list(map(len, glyphs)) == geometry()['frame']['lengths']
    n = audit(sheet['plaintext'], glyphs, key['q'], key['moves'], key['readers'])
    return dict(path=str(REUSED), body_cells=n, size=16, glyph_sha256=digest(glyphs))
