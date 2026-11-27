"""Plant the 1886 split and the 18 coordinate windows on local practice decks."""

from collections import Counter, defaultdict
from dataclasses import replace
from itertools import chain

from cc1886_chart import bridges
from cc1886_run import FIRST, LAST, PAIR, geometry
from cr1768_geometry import partition
from el1774_model import proposal, universal_no_double
from es1884_load import CELLS, digest
from es1884_practice import merged, source_books
from es1884_rebuild import WINDOW_FIELDS, windows_by_id
from fm1577_common import decrypt, encrypt, legal
from fs1883_geometry import forks, trim
from fs1883_sources import ALPHABET, make_pair, rng
from nj1775_model import bank

from ce1888_score import charts_for


SEED = "ce1888/v1"
LANGUAGES = ("English", "Finnish")
LAWS = ("L1249", "W4", "W6", "free")
N = 83
KEY_ATTEMPTS = 24
SOURCE_ATTEMPTS = 6
SHUFFLE_ATTEMPTS = 48


def make_key(law, label):
    """Replay the 1886 83-card no-double proposal, also admitting width six."""
    generator = rng(f"{label}/key")
    reset = generator.sample(range(N), N)
    readers = bank("no-adjacent", generator.getrandbits(64), k=len(ALPHABET))
    moves = []
    for letter in range(len(readers)):
        for _ in range(256):
            move = proposal("C0nd" if law == "free" else law, letter, generator)
            if universal_no_double(move, letter, readers):
                assert sorted(move) == list(range(N))
                if law == "W6":
                    assert sum(k != x for k, x in enumerate(move)) == (6 if letter else 0)
                else:
                    assert legal(move, letter, readers, law, N)
                moves.append(move)
                break
        else:
            raise RuntimeError(f"Exhausted legal moves for {law}")
    return reset, moves, readers


def with_key(plain, key):
    letters = [[ALPHABET.index(c) for c in row] for row in plain]
    glyphs = encrypt(letters, *key)
    assert decrypt(glyphs, *key) == letters
    assert all(a != b for row in glyphs for a, b in zip(row, row[1:]))
    return glyphs


def project(text, passage, label, raw_windows):
    """Retain the exact geometry as plaintext copy coordinates, except at edits."""
    text, edits = geometry(text, passage, label)
    a, b = PAIR
    changed = {(b, p + 1) for p in edits}
    constraints = [((a, p), (b, p + 1)) for p in range(FIRST, LAST) if p not in edits]
    for w in raw_windows:
        i, s, j, t, n = (w[k] for k in WINDOW_FIELDS)
        constraints.extend(((i, s + k), (j, t + k)) for k in range(n)
                           if (i, s + k) not in changed and (j, t + k) not in changed)
    labels = partition(CELLS, constraints)
    clusters = defaultdict(list)
    for cell, code in zip(CELLS, labels, strict=True):
        clusters[code].append(cell)
    rows = [list(row) for row in text]
    for members in clusters.values():
        # Prefer the left edited-passage carrier when copies overlap it.
        carrier = [text[i][p] for i, p in members if i == a and FIRST <= p < LAST]
        values = carrier or [text[i][p] for i, p in members]
        chosen = Counter(values).most_common(1)[0][0]
        for i, p in members:
            rows[i][p] = chosen
    generator = rng(f"{label}/resolve-projected-edit")
    for p in edits:
        if rows[a][p] == rows[b][p + 1]:
            rows[b][p + 1] = generator.choice(ALPHABET.replace(rows[a][p], ""))
    plain = ["".join(row) for row in rows]
    assert [p for p in range(FIRST, LAST) if plain[a][p] != plain[b][p + 1]] == edits
    assert all(plain[i][p] == plain[j][q] for (i, p), (j, q) in constraints)
    changed_letters = sum(x != y for x, y in zip(chain.from_iterable(text),
                                                chain.from_iterable(plain), strict=True))
    return plain, list(clusters.values()), edits, changed_letters


def shuffle_source(text, clusters, edits, opening, label):
    """Shuffle like-shaped copy classes and filler, preserving each row's counts."""
    a, b = PAIR
    fixed = {(a, p) for p in edits} | {(b, p + 1) for p in edits}
    cuts = [max(n for i, j, n in opening if row in (i, j)) + 1 for row in range(len(text))]
    groups = defaultdict(list)
    for cells in clusters:
        if any(p < cuts[i] or (i, p) in fixed for i, p in cells):
            continue
        groups[tuple(i for i, _ in cells)].append(cells)
    generator = rng(label)
    rows = [list(row) for row in text]
    for members in groups.values():
        letters = [text[i][p] for [(i, p), *_] in members]
        generator.shuffle(letters)
        for cells, letter in zip(members, letters, strict=True):
            for i, p in cells:
                rows[i][p] = letter
    shuffled = ["".join(row) for row in rows]
    assert forks(shuffled) == opening
    assert all(Counter(x) == Counter(y) for x, y in zip(shuffled, text, strict=True))
    assert [p for p in range(FIRST, LAST) if shuffled[a][p] != shuffled[b][p + 1]] == edits
    assert all(len({shuffled[i][p] for i, p in cells}) == 1 for cells in clusters)
    return shuffled


def books_for(opening, phase):
    """Use disjoint normalized source regions for the pilot and main sets."""
    books = {}
    for book, audit, _ in source_books(opening):
        limit = 3 * len(book.text) // 10
        excluded = [(limit, len(book.text))] if phase == "pilot" else [(0, limit)]
        books[audit["language"]] = replace(book, forbidden=tuple(merged([*book.forbidden, *excluded])))
    return books


def split_found(native, rows):
    return bool(bridges(windows_by_id(trim(native.scan(rows)))))


def case(book, opening, raw, windows, released, native, label, law, index, main, check):
    attempts = Counter()
    for source_index in range(SOURCE_ATTEMPTS):
        check()
        source_label = f"{label}/source/{source_index}"
        cohort, used = make_pair(book, source_label, opening)
        arm = ("FORM", "QUOTE")[index % 2]
        text, _ = cohort[arm]
        passage = book.draw(rng(f"{source_label}/split-passage"), LAST - FIRST, used)
        plain, groups, edits, changed = project(text, passage, source_label, raw)
        assert forks(plain) == opening
        for k in range(KEY_ATTEMPTS):
            check()
            key = make_key(law, f"{source_label}/geometry-key/{k}")
            glyphs = with_key(plain, key)
            attempts["keys"] += 1
            charts = charts_for(glyphs, windows, released)
            if charts is None:
                continue
            attempts["trim_bijective"] += 1
            if not split_found(native, glyphs):
                continue
            attempts["natural_split"] += 1
            assert forks(glyphs) == opening
            control = None
            if main:
                for m in range(SHUFFLE_ATTEMPTS):
                    check()
                    shuffled = shuffle_source(plain, groups, edits, opening,
                                              f"{source_label}/matched-shuffle/{m}")
                    other = with_key(shuffled, key)
                    attempts["shuffles"] += 1
                    other_charts = charts_for(other, windows, released)
                    if other_charts is not None and split_found(native, other):
                        control = dict(rows=other, charts=other_charts, text=shuffled)
                        break
                if control is None:
                    attempts["shuffle_exhaustions"] += 1
                    continue
            return (dict(rows=glyphs, charts=charts, text=plain), control,
                    dict(seed=label, source=source_index, key=k, source_ranges=digest(used),
                         attempts=dict(attempts), edits=edits, projection_changes=changed))
    raise RuntimeError(f"Exhausted {SOURCE_ATTEMPTS} sources for {label}: {dict(attempts)}")
