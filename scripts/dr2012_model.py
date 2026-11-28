"""Independent physical replay and matched synthetic packet construction."""

from collections import Counter
from functools import cache
from itertools import pairwise
from random import Random
import re

from cd1917_intake import encode as coordinate_encrypt
from cz1759_model import prefix_lengths
from cz1759_sources import normalize
from el1774_model import paired_moves, universal_no_double
from ls1748_data import encode as tokens
from pl1988_model import Sheets
from ra1941_practice import shuffle_match
from sv1998_practice import seed as sheet_seed
from sz1996_practice import digest
from ws1993_cases import separator_key

N, SPACE, MIN_SIZE, MAX_SIZE = 83, 26, 2, 35
IDENTITY = list(range(N))
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119, 113]
CELLS = sum(LENGTHS)
MIN_CORRECT = (98 * CELLS + 99) // 100
BLANK = SPACE + 1


def support(key):
    return sum(i != p for i, p in enumerate(key["row"]))


def make_key(reset, advance, sites, row):
    inv = pow(advance, -1, N)
    return dict(physical=[reset[i * inv % N] for i in range(N)], advance=advance,
                sites=list(sites), row=list(row))


def split(values, bodies):
    out = []
    offset = 0
    for row in bodies:
        out.append(values[offset:offset + len(row)])
        offset += len(row)
    assert offset == len(values)
    return out


def legal(key):
    bank = set(key["sites"])
    advance, pull = key["advance"], key["row"]
    return (0 < advance < N and sorted(key["physical"]) == IDENTITY
            and sorted(pull) == IDENTITY and MIN_SIZE <= support(key) <= MAX_SIZE
            and len(key["sites"]) == BLANK == len(bank) and bank <= set(IDENTITY)
            and all((p + 1) % N not in bank and (pull[p] + 1) % N != key["sites"][SPACE]
                    for p in bank))


def physical(key):
    advance = key["advance"]
    inverse = pow(advance, -1, N)
    sites = [i * advance % N for i in key["sites"]]
    pull = [key["row"][i * inverse % N] * advance % N for i in IDENTITY]
    return sites, pull


def encrypt(key, text):
    """Emit from physical slots and push the cards through advance and space move."""
    sites, pull = physical(key)
    advance = key["advance"]
    bodies = []
    for row in text:
        deck = key["physical"][:]
        body = []
        for symbol in row:
            body.append(deck[sites[symbol]])
            deck = deck[advance:] + deck[:advance]
            if symbol == SPACE:
                deck = [deck[p] for p in pull]
        bodies.append(body)
    return bodies


def trace(key, glyphs):
    """Find each glyph on a physical deck, with a blank for off-bank glyphs."""
    sites, pull = physical(key)
    names = dict(zip(sites, range(BLANK), strict=True))
    advance = key["advance"]
    bodies = []
    for row in glyphs:
        deck = key["physical"][:]
        body = []
        for glyph in row:
            symbol = names.get(deck.index(glyph), BLANK)
            body.append(symbol)
            deck = deck[advance:] + deck[:advance]
            if symbol == SPACE:
                deck = [deck[p] for p in pull]
        bodies.append(body)
    return bodies


def replay(key, text, glyphs):
    assert legal(key) and all(0 <= a < BLANK for row in text for a in row)
    assert encrypt(key, text) == glyphs
    q = [key["physical"][i * key["advance"] % N] for i in IDENTITY]
    rows = [IDENTITY] * SPACE + [key["row"]]
    assert coordinate_encrypt(key["sites"], q, rows, text) == glyphs
    return [len(row) for row in glyphs]


@cache
def corpus(path, normalized_hash):
    from hashlib import sha256

    raw = path.read_text(encoding="utf-8-sig")
    _, body, _ = re.split(r"^\*\*\*[ \t]*(?:START|END) OF [^\n]+\*\*\*[ \t]*$",
                          raw, maxsplit=2, flags=re.M)
    normalized = normalize(body)
    assert sha256(normalized.encode()).hexdigest() == normalized_hash
    letters = tokens(normalized, BLANK)
    return list(letters[len(letters) // 4:3 * len(letters) // 4])


def draw(factory, spec, path, label, size, check):
    middle = corpus(path, spec["normalized_sha256"])
    plain, offsets, retry = factory.source(middle, label, check)
    advance = Random(sheet_seed(f"{label}/advance")).randrange(1, N)
    reset = Random(sheet_seed(f"{label}/reset")).sample(range(N), N)
    for rejection in range(1000):
        check()
        _, rows, sites = separator_key(sheet_seed(f"{label}/bank"),
                                       sheet_seed(f"{label}/move/{rejection}"), size)
        if universal_no_double(rows[SPACE], SPACE, sites):
            break
    else:
        raise RuntimeError("No zero-double move in the draw cap")
    key = dict(physical=reset, advance=advance, sites=list(sites), row=rows[SPACE])
    glyphs = encrypt(key, plain)
    assert support(key) == size and tuple(map(len, glyphs)) == tuple(LENGTHS)
    assert prefix_lengths(glyphs) == prefix_lengths(plain) == factory.forks
    assert all(a != b for row in glyphs for a, b in pairwise(row))
    assert trace(key, glyphs) == plain
    replay(key, plain, glyphs)
    return dict(role="plant", glyphs=glyphs, key=key, plain=plain,
                source=dict(book=spec["id"], label=label, offsets=offsets,
                            source_rejections=retry, move_rejections=rejection))


def make_factory(frame, prior_cases, archive_specs, work_books):
    """Reject duplicate source windows even when a development book is reused."""
    from hashlib import sha256

    factory = Sheets(frame, ())
    for case in prior_cases:
        metadata = case.get("draws")
        if metadata:
            a = archive_specs[metadata["language"] + "0"]
            middle = corpus(work_books / f'pg{a["id"]}.txt', a["normalized_sha256"])
            offsets = metadata["source_offsets"]
            factory.known_fragments.update(
                sha256(bytes(middle[o:o + factory.width])).hexdigest() for o in offsets
            )
    return factory


def matched(parent, cipher, role, details):
    clean = parent["glyphs"]
    assert prefix_lengths(clean) == prefix_lengths(cipher)
    assert all(Counter(a) == Counter(b) for a, b in zip(clean, cipher, strict=True))
    assert all(a != b for row in cipher for a, b in pairwise(row))
    assert clean != cipher
    key = {name: parent["key"][name] for name in ("physical", "advance")}
    return dict(role=role, glyphs=cipher, key=key, matching=details)


def shuffle_control(parent, seed):
    clean = parent["glyphs"]
    cipher, attempts = shuffle_match(clean, (), prefix_lengths(clean), seed)
    return matched(parent, cipher, "shuffle", dict(shuffle_attempts=attempts))


def w4_control(parent, seed, check):
    """Generate W4 bodies under the same deck, bank, opening tree and exact counts."""
    clean, key, guide = (parent[field] for field in ("glyphs", "key", "plain"))
    rng = Random(seed)
    advance = key["advance"]
    q = [key["physical"][i * advance % N] for i in IDENTITY]
    sites = key["sites"]
    start = [1 + max(d for i, j, d in prefix_lengths(clean) if b in (i, j))
             for b in range(len(clean))]

    def step(deck, a):
        return [deck[(p + 1) % N] for p in rows[a]]

    for attempt in range(1, 129):
        check()
        _, _, rows, _, rejected = paired_moves("W4", sites, sites, rng.getrandbits(64), check)
        assert [sum(i != p for i, p in enumerate(row)) for row in rows] == [0] + [4] * SPACE
        counts = [Counter(body) for body in clean]
        deck = [q] * len(clean)
        text = [[] for _ in clean]
        glyphs = [[] for _ in clean]
        failed = False
        for t in range(max(start)):
            groups = {}
            for i in range(len(clean)):
                if t < start[i]:
                    groups.setdefault(tuple(guide[i][:t + 1]), []).append(i)
            used = {}
            for prefix, group in groups.items():
                i = group[0]
                used_here = used.setdefault(prefix[:-1], set())
                opts = [(a, deck[i][p]) for a, p in enumerate(sites)
                        if deck[i][p] not in used_here and all(counts[j][deck[i][p]] for j in group)]
                if not opts:
                    failed = True
                    break
                a, g = next((pair for pair in opts if pair[0] == prefix[-1]), rng.choice(opts))
                used_here.add(g)
                after = step(deck[i], a)
                for j in group:
                    glyphs[j].append(g)
                    text[j].append(a)
                    counts[j][g] -= 1
                    deck[j] = after
            if failed:
                break
        if failed:
            continue

        nodes = 0
        for i, body in enumerate(clean):
            left = counts[i]

            def fill(state, at):
                nonlocal nodes
                if at == len(body):
                    return True
                nodes += 1
                if nodes % 1024 == 0:
                    check()
                if nodes >= 60000:
                    return False
                opts = [(a, state[p]) for a, p in enumerate(sites) if left[state[p]]]
                rng.shuffle(opts)
                opts.sort(key=lambda pair: (left[pair[1]], pair[0] == guide[i][at]), reverse=True)
                for a, g in opts:
                    left[g] -= 1
                    if fill(step(state, a), at + 1):
                        text[i].append(a)
                        glyphs[i].append(g)
                        return True
                    left[g] += 1
                    if nodes >= 60000:
                        break
                return False

            if not fill(deck[i], start[i]):
                break
            text[i][start[i]:] = reversed(text[i][start[i]:])
            glyphs[i][start[i]:] = reversed(glyphs[i][start[i]:])
        else:
            assert all(not any(row.values()) for row in counts)
            assert coordinate_encrypt(sites, q, rows, text) == glyphs
            assert prefix_lengths(text) == prefix_lengths(guide)
            return matched(parent, glyphs, "W4", dict(
                attempts=attempt, completion_nodes=nodes, rejected_rows=rejected,
                generator_key=dict(physical=key["physical"], advance=advance, sites=sites, rows=rows),
                generator_text=text,
            ))
    raise RuntimeError("W4 exact-count control generator ran out of its fixed completion attempts")
