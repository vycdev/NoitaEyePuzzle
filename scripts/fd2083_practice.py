"""Bilingual Noita practice sheets and physical controls for step 2083."""

from collections import defaultdict
from hashlib import sha256
from random import Random
import re
from unicodedata import combining, normalize

from pysat.examples.rc2 import RC2
from pysat.formula import WCNF

from cd1917_intake import encode as physical_encrypt
from cz1759_model import prefix_lengths
from el1774_model import proposal, universal_no_double
from fm1577_common import decrypt, encrypt
from nj1775_model import bank
from ra1941_model import derangement
from sc2082k_counts import audit_basics, protected_ends, shuffle
from wl2011_cases import source_parts, validate_sheet, word_clauses


N = 83
SPACE = 26
ALPHABET = 'abcdefghijklmnopqrstuvwxyz ä'
TOKENS = range(len(ALPHABET))
SEPARATORS = ('SEP8', 'SEP12', 'SEP16')
ARMS = (*SEPARATORS, 'SPARSE-2', 'SPARSE-4', 'FREE16', 'W4', 'INDEPENDENT', 'SHUFFLE')
MODELS = ('P', 'T')
LANGUAGES = ('en', 'fi')


def seed(label):
    return int.from_bytes(sha256(f'fd2083-v1/{label}'.encode()).digest()[:16], 'big')


def book_tokens(raw):
    """Use the middle half of Gutenberg prose, retaining ä as the 27th letter."""
    _, body, _ = re.split(r'^\*\*\*[^\S\n]*(?:START|END) OF [^\n]+\*\*\*[^\S\n]*$',
                         raw, maxsplit=2, flags=re.M)
    decomposed = normalize('NFKD', body.lower()).replace('a\u0308', 'ä')
    bare = ''.join(ch for ch in decomposed if not combining(ch))
    prose = re.sub('[^a-zä]+', ' ', bare).strip()
    middle = prose[len(prose) // 4:3 * len(prose) // 4]
    return [ALPHABET.index(c) for c in middle]


def tree_source(layout, corpus, label, model):
    """Adapt step 1272's prose and one-eighth template laws to the matched alphabet."""
    rng = Random(seed(f'{label}/source'))
    width = max(layout['lengths'])
    offsets = []

    def fresh():
        start = rng.randrange(len(corpus) - width)
        offsets.append(start)
        return corpus[start:start + width]

    rows = [fresh()] * len(layout['lengths'])
    for depth, children in layout['opening_tree']:
        parent = rows[children[0][0]]
        used = set()
        for index, child in enumerate(children):
            row = parent[:depth] + fresh()[depth:] if model == 'P' else parent.copy()
            if model == 'T' and index:
                for clock in range(depth, width):
                    if rng.randrange(8) == 0:
                        draw = rng.randrange(len(TOKENS) - 1)
                        row[clock] = draw + (draw >= row[clock])
            if row[depth] in used:
                row[depth] = rng.choice([token for token in TOKENS if token not in used])
            used.add(row[depth])
            for body in child:
                rows[body] = row
    return [row[:n] for row, n in zip(rows, layout['lengths'], strict=True)], offsets


class Sources:
    """Step 2034's opening/copy projection with step 1272's P and T donors."""

    def __init__(self, layout):
        self.layout = layout
        self.groups, flags, forks = source_parts(layout)
        self.clauses = word_clauses(layout, flags, forks, max_word=12)
        self.neighbors = defaultdict(set)
        for left, right in forks:
            self.neighbors[left].add(right)
            self.neighbors[right].add(left)

    def draw(self, corpus, label, model):
        prose, offsets = tree_source(self.layout, corpus, label, model)
        problem = WCNF()
        for clause in self.clauses:
            problem.append(list(clause))
        for group, cells in enumerate(self.groups, 1):
            spaces = sum(prose[i][t] == SPACE for i, t in cells)
            if spaces:
                problem.append([group], weight=spaces)
            if spaces < len(cells):
                problem.append([-group], weight=len(cells) - spaces)
        with RC2(problem, solver='cadical195') as solver:
            solution = solver.compute()
            assert solution is not None
            space_edits = solver.cost
        ranks = {lit: SPACE for lit in solution if 0 < lit <= len(self.groups)}
        rng = Random(seed(f'{label}/fork-colors'))
        rows = [[None] * n for n in self.layout['lengths']]
        for group, cells in enumerate(self.groups, 1):
            if group not in ranks:
                banned = {SPACE} | {ranks[h] for h in self.neighbors[group] if h in ranks}
                choices = [prose[i][t] for i, t in cells if prose[i][t] not in banned]
                ranks[group] = choices[0] if choices else rng.choice(sorted(set(TOKENS) - banned))
            for i, t in cells:
                rows[i][t] = ranks[group]
        assert prefix_lengths(rows) == list(map(tuple, self.layout['opening_pairs']))
        assert all(rows[i][s:s + n] == rows[j][t:t + n] for i, s, j, t, n in self.layout['windows'])
        edits = sum(a != b for row, raw in zip(rows, prose, strict=True)
                    for a, b in zip(row, raw, strict=True))
        return rows, dict(offsets=offsets, text_edits=edits, space_edits=space_edits)


def move_width(arm, token):
    if arm in SEPARATORS:
        return int(arm[3:]) if token == SPACE else 0
    if arm.startswith('SPARSE-'):
        return 16 if token == SPACE else int(arm[-1])
    if arm == 'FREE16':
        return 16
    assert arm == 'W4'
    return 0 if token == 0 else 4


def deck_key(arm, label, tick):
    readers = bank('no-adjacent', seed(f'{label}/bank'), k=len(TOKENS))
    reset = Random(seed(f'{label}/reset')).sample(range(N), N)
    moves, rejected = [], 0
    for token in TOKENS:
        rng = Random(seed(f'{label}/move/{token}'))
        width = move_width(arm, token)
        for attempt in range(1000):
            tick()
            row = (proposal('W4', token, rng) if arm == 'W4'
                   else derangement(rng, rng.sample(range(N), width)))
            if universal_no_double(row, token, readers):
                break
        else:
            raise RuntimeError(f'No-double row cap for {label}, token {token}')
        assert sorted(row) == list(range(N))
        assert sum(old != new for new, old in enumerate(row)) == width
        moves.append(row)
        rejected += attempt
    return (reset, moves, readers), rejected


def independent_resets(plain, key, forks, rng, tick):
    """Draw separate uniform resets conditional on the opening tree alone."""
    _, moves, readers = key
    lengths = list(map(len, plain))
    parents = [max(((d, i) for i, j, d in forks if j == body), default=(0, None))
               for body in range(len(plain))]
    # Emitting reset-slot labels identifies the positions occupied by the shared prefix,
    # including any repeated slots. It imposes no condition on the shared parent's glyphs.
    traces = encrypt(plain, list(range(N)), moves, readers)
    for attempt in range(1, 20_001):
        tick()
        resets, cipher = [], []
        for body, (depth, parent) in enumerate(parents):
            fixed = dict(zip(traces[body][:depth], cipher[parent][:depth], strict=True)) if depth else {}
            assert len(fixed) == len(set(fixed.values())) == len(set(traces[body][:depth]))
            remaining = sorted(set(range(N)) - set(fixed.values()))
            free_glyphs = iter(rng.sample(remaining, len(remaining)))
            reset = [fixed[slot] if slot in fixed else next(free_glyphs) for slot in range(N)]
            resets.append(reset)
            cipher.append([reset[slot] for slot in traces[body]])
        # A longest shared prefix supplies every equality to already drawn bodies.
        assert all(cipher[i][:d] == cipher[j][:d] for i, j, d in forks)
        if any(cipher[i][d] == cipher[j][d] for i, j, d in forks):
            continue
        audit_basics(cipher, lengths, forks)
        for clear, encoded, reset in zip(plain, cipher, resets, strict=True):
            decoded = decrypt([encoded], reset, moves, readers)
            assert decoded == [clear] and physical_encrypt(readers, reset, moves, decoded) == [encoded]
        return cipher, attempt
    raise RuntimeError('Independent-reset opening tree rejection cap')


def packets(layout, plain, label, index, tick, arms=ARMS):
    """Reuse one donor across arms and one varying Separator parent for both controls."""
    forks = list(map(tuple, layout['opening_pairs']))
    parent = SEPARATORS[index % len(SEPARATORS)]
    keyed = {}
    for arm in ARMS[:-2]:
        if arm not in arms and (arm != parent or not {'INDEPENDENT', 'SHUFFLE'}.intersection(arms)):
            continue
        key, rejected = deck_key(arm, f'{label}/{arm}', tick)
        reset, moves, readers = key
        cipher = encrypt(plain, *key)
        decoded = decrypt(cipher, *key)
        assert decoded == plain and physical_encrypt(readers, reset, moves, decoded) == cipher
        audit_basics(cipher, layout['lengths'], forks)
        assert len(validate_sheet(layout, cipher)) == 18
        if arm == parent:
            keyed[arm] = (key, cipher)
        if arm in arms:
            yield arm, cipher, rejected
    if 'INDEPENDENT' in arms:
        cipher, attempts = independent_resets(plain, keyed[parent][0], forks,
                                               Random(seed(f'{label}/independent')), tick)
        assert len(validate_sheet(layout, cipher)) == 18
        yield 'INDEPENDENT', cipher, attempts - 1
    if 'SHUFFLE' in arms:
        ends = protected_ends(layout['lengths'], forks)
        cipher, attempts = shuffle(keyed[parent][1], ends, Random(seed(f'{label}/shuffle')), tick)
        audit_basics(cipher, layout['lengths'], forks)
        yield 'SHUFFLE', cipher, sum(attempts) - len(attempts)
