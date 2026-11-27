"""Known-key synthetic Noita decks with matched opening and window geometry."""

from collections import Counter
from dataclasses import dataclass
from random import Random

from nc1957_decks import domains, exact_key
from nc1957_geometry import profile
from nc1957_model import audit
from cz1759_model import signature_hits
from fm1577_common import decrypt as fixed_decrypt
from ra1941_model import derangement

N = 83
SPACE = 26
IDENTITY = list(range(N))
PLANT = 'marked16'
CONTROLS = ('Separator16', 'W4', 'sites16')
ARMS = (PLANT, *CONTROLS)
PROFILE_KEY_SEED = 19570025
PROFILE_LAYOUT_SEED = 19570045
KEY_ATTEMPTS = 1000


@dataclass
class Key:
    readers: list
    reset: list
    ordinary: list
    space: list
    marked: frozenset


def columns(values, amount):
    amount %= len(values)
    return values[-amount:] + values[:-amount] if amount else values


def marked_step(advanced, marked, emitted):
    sites = [i for i, glyph in enumerate(advanced) if glyph in marked and glyph != emitted]
    for parity, amount in ((0, 1), (1, 3)):
        row = sites[parity::2]
        values = columns([advanced[i] for i in row], amount)
        for i, value in zip(row, values, strict=True):
            advanced[i] = value
    return advanced


def step(deck, key, rank, emitted):
    advanced = deck[1:] + deck[:1]
    if rank == SPACE and key.marked:
        return marked_step(advanced, key.marked, emitted)
    row = key.space if rank == SPACE else key.ordinary
    return [advanced[i] for i in row] if row is not IDENTITY else advanced


def encrypt(text, key):
    deck = key.reset
    output = []
    for rank in text:
        glyph = deck[key.readers[rank]]
        output.append(glyph)
        deck = step(deck, key, rank, glyph)
    return output


def decrypt(glyphs, key):
    """Replay by moving each glyph's slot, including inverse indices for the marked rings."""
    position = {glyph: slot for slot, glyph in enumerate(key.reset)}
    reader_at = {slot: rank for rank, slot in enumerate(key.readers)}
    output = []
    for emitted in glyphs:
        rank = reader_at[position[emitted]]
        output.append(rank)
        position = {glyph: (slot - 1) % N for glyph, slot in position.items()}
        if rank == SPACE and key.marked:
            order = sorted(key.marked - {emitted}, key=position.__getitem__)
            for offset, jump in ((0, 1), (1, 3)):
                line = order[offset::2]
                old = [position[glyph] for glyph in line]
                for i, glyph in enumerate(line):
                    position[glyph] = old[(i + jump) % len(line)]
        else:
            row = key.space if rank == SPACE else key.ordinary
            move = {old: new for new, old in enumerate(row) if new != old}
            if move:
                position = {glyph: move.get(slot, slot) for glyph, slot in position.items()}
    return output


def support_row(sites):
    row = IDENTITY.copy()
    for parity, amount in ((0, 1), (1, 3)):
        ring = sites[parity::2]
        for dst, src in zip(ring, columns(ring, amount), strict=True):
            row[dst] = src
    assert sum(a != b for a, b in enumerate(row)) == len(sites)
    return row


def wide_bank(logical_readers, rng):
    """Conjugate one ordinary W4 row composed with advance to a single physical orbit."""
    for _ in range(KEY_ATTEMPTS):
        a, b, c, d = sorted(rng.sample(range(N), 4))
        row = IDENTITY.copy()
        row[a], row[c], row[b], row[d] = c, a, d, b
        orbit = [0]
        for _ in range(N - 1):
            orbit.append((row[orbit[-1]] + 1) % N)
        assert len(set(orbit)) == N and (row[orbit[-1]] + 1) % N == 0
        readers = [orbit[i] for i in logical_readers]
        if all((x + 1) % N not in readers for x in readers):
            return row, readers
    raise RuntimeError('Frozen W4 bank draw exhausted')


def make_key(arm, logical_readers, rng):
    if arm == 'W4':
        ordinary, readers = wide_bank(logical_readers, rng)
    else:
        ordinary, readers = IDENTITY, list(logical_readers)
    # Keep the emitted space card fixed after the advance in every arm.
    available = [i for i in range(N) if i != (readers[SPACE] - 1) % N]
    sites = sorted(rng.sample(available, 4 if arm == 'W4' else 16))
    if arm == 'sites16':
        space = support_row(sites)
    elif arm == PLANT:
        space = IDENTITY
    else:
        space = derangement(rng, sites)
    marked = frozenset(rng.sample(range(N), 16)) if arm == PLANT else frozenset()
    return Key(readers, rng.sample(range(N), N), ordinary, space, marked)


def canonical(sequence):
    first = {}
    return tuple(first.setdefault(glyph, t) for t, glyph in enumerate(sequence))


def patterns(panel, frame):
    return [canonical(panel[i][s:s + w]) for i, s, _, _, w in frame.windows]


def build_template(frame, tick):
    key = exact_key('Separator16', PROFILE_KEY_SEED, tick)
    glyphs, _ = profile(frame, PROFILE_LAYOUT_SEED, tick, domains('Separator16', frame, key))
    rows, logical_readers = key
    text = fixed_decrypt(glyphs, IDENTITY, rows, logical_readers)
    assert all([t for t, letter in enumerate(body) if letter == SPACE] == [1] for body in text)
    return text, logical_readers, patterns(glyphs, frame)


def panel(arm, frame, template, seed, *, replay):
    """Use the shared protected geometry while allowing independent late space events."""
    source, logical_readers, window_patterns = template
    rng = Random(seed)
    key = make_key(arm, logical_readers, rng)
    pinned = frame.protected()
    ends = [max(t for body, t in pinned if i == body) for i in range(len(frame.lengths))]
    if replay:
        text = []
    cipher = []
    touched = set()
    opportunities = Counter()
    for i, original in enumerate(source):
        row = [source[0][0], SPACE]
        for t in range(2, len(original)):
            if (i, t) in pinned:
                row.append(original[t])
            else:
                # Uniform ordinary ranks and a separately drawn 20% space schedule after the guards.
                row.append(SPACE if t > ends[i] and rng.randrange(5) == 0 else rng.randrange(SPACE))
        if replay:
            text.append(row)
        deck = key.reset
        glyphs = []
        for rank in row:
            glyph = deck[key.readers[rank]]
            glyphs.append(glyph)
            next_deck = step(deck, key, rank, glyph)
            if rank == SPACE:
                touched.update(old for old, new in zip(deck[1:] + deck[:1], next_deck, strict=True) if old != new)
                opportunities[i] += 1
            deck = next_deck
        cipher.append(glyphs)
        if replay:
            assert decrypt(glyphs, key) == row and encrypt(row, key) == glyphs
    audit(cipher, frame, 'anchors')
    assert patterns(cipher, frame) == window_patterns
    if arm == PLANT:
        assert touched <= key.marked
    return cipher, key, dict(space_events=sum(opportunities.values()), space_identities_touched=len(touched),
                             per_body_spaces=[opportunities[i] for i in range(len(cipher))],
                             detected_windows=len(signature_hits(cipher)))


def extra_roundtrips(frame, seed, n, tick):
    rng = Random(seed)
    emitted_mark = 0
    cells = 0
    for i in range(n):
        tick()
        key = make_key(PLANT, build_bank(rng), rng)
        text = [rng.randrange(27) for _ in range(frame.lengths[i % len(frame.lengths)])]
        # Intermittent and consecutive spaces, including cases that read a marked card.
        text[6:8] = [SPACE, SPACE]
        glyphs = encrypt(text, key)
        assert decrypt(glyphs, key) == text
        assert all(a != b for a, b in zip(glyphs, glyphs[1:]))
        emitted_mark += sum(r == SPACE and g in key.marked for r, g in zip(text, glyphs, strict=True))
        cells += len(text)
    assert emitted_mark > 0
    return dict(messages=n, glyphs=cells, marked_space_emissions=emitted_mark)


def build_bank(rng):
    start = rng.randrange(N)
    cuts = sorted(rng.sample(range(N - 27 - 1), 26))
    last = -1
    sites = [start]
    for cut in cuts:
        sites.append((sites[-1] + cut - last + 1) % N)
        last = cut
    assert all((x + 1) % N not in sites for x in sites)
    rng.shuffle(sites)
    return sites
