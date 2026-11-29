"""Draw the step-2068 practice source with up to three moving letters."""

from collections import Counter
from functools import cache
from random import Random

from cd1917_intake import encode as coordinate_encrypt
from dr2012_model import IDENTITY, LENGTHS, N, SPACE
from el1774_model import universal_no_double
from ft1578_runtime import ROOT, read, verify
from nj1775_model import bank
from wc2048_sheets import Lexicon, audit_sheet, draw_source
from wl2011_cases import source_parts
from wm2068_sheets import random_move, seed

BASE = ROOT / "results/windowmove_2068_20261129"
BOOK_NAMES = ("G-EN1", "G-EN2", "G-FI1", "P-FI2")


@cache
def source_assets():
    geometry = read(BASE / "GEOMETRY.json")
    books = read(BASE / "INTAKE_BUILD.json")["inputs"]["books"]
    return geometry, source_parts(geometry), {name: books[name] for name in BOOK_NAMES}


@cache
def book_assets(name):
    _, _, books = source_assets()
    book = books[name]
    return book, Lexicon(ROOT / verify(book["file"])["path"], book["lex_limit"])


def physical_replay(key, *, plain=None, glyphs=None):
    """Push physical cards, resetting for each body. A bank miss ends replay."""
    assert (plain is None) != (glyphs is None)
    advance = key["advance"]
    sites = [a * advance % N for a in key["sites"]]
    names = {site: a for a, site in enumerate(sites)}
    pulls = {a: [row[p * pow(advance, -1, N) % N] * advance % N for p in IDENTITY]
             for a, row in key["moves"].items()}
    result = []
    for i, body in enumerate(plain if plain is not None else glyphs):
        deck = key["physical"][:]
        line = []
        for t, value in enumerate(body):
            if plain is None:
                letter = names.get(deck.index(value))
                if letter is None:
                    return None, dict(body=i + 1, clock=t + 1, glyph=value, site=deck.index(value))
                line.append(letter)
            else:
                letter = value
                line.append(deck[sites[letter]])
            deck = deck[advance:] + deck[:advance]
            if letter in pulls:
                deck = [deck[p] for p in pulls[letter]]
        result.append(line)
    return result, None


def verify_replay(key, text, glyphs):
    sites, advance = key["sites"], key["advance"]
    assert sorted(key["physical"]) == IDENTITY and 0 < advance < N
    assert len(sites) == len(set(sites)) == SPACE + 1 and set(sites) <= set(IDENTITY)
    assert all((p + 1) % N not in sites for p in sites)
    for a, row in key["moves"].items():
        assert 0 <= a <= SPACE and sorted(row) == IDENTITY
        assert universal_no_double(row, a, sites)
    q = [key["physical"][i * advance % N] for i in IDENTITY]
    rows = [key["moves"].get(a, IDENTITY) for a in range(SPACE + 1)]
    assert coordinate_encrypt(sites, q, rows, text) == glyphs
    assert physical_replay(key, plain=text) == (glyphs, None)
    assert physical_replay(key, glyphs=glyphs) == (text, None)
    assert list(map(len, glyphs)) == LENGTHS
    return LENGTHS


def draw(root, tag, book_name, check, extra=1):
    geometry, parts, _ = source_assets()
    book, lexicon = book_assets(book_name)
    for source_retry in range(32):
        source_root = root if source_retry == 0 else f"{root}/source-retry/{source_retry}"
        try:
            plain, source = draw_source(geometry, lexicon, parts, source_root, tag,
                                        book["lex_limit"], check)
            break
        except RuntimeError as error:
            if not str(error).startswith(f"{tag} exhausted "):
                raise
    else:
        raise RuntimeError(f"{tag} exhausted 32 source namespaces")
    source["outer_source_retries"] = source_retry
    counts = Counter(a for body in plain for a in body)
    eligible = [a for a in range(SPACE) if counts[a] >= 20]
    rng = Random(seed(root, tag, "mover-identity"))
    movers = [SPACE, *rng.sample(eligible, extra)]
    sizes_rng = Random(seed(root, tag, "move-sizes"))
    sizes = [sizes_rng.randint(8, 16) if extra else 16, *(sizes_rng.randint(4, 12) for _ in range(extra))]
    sites = list(bank("no-adjacent", seed(root, tag, "bank")))
    deck = Random(seed(root, tag, "deck")).sample(range(N), N)
    moves, attempts = {}, []
    for a, size in zip(movers, sizes, strict=True):
        rng = Random(seed(root, tag, "move", a))
        for attempt in range(1, 1001):
            check()
            row = random_move(rng, size, sites[a])
            if universal_no_double(row, a, sites):
                moves[a] = row
                attempts.append(attempt)
                break
        else:
            raise RuntimeError("No universally safe move in 1,000 draws")
    key = dict(physical=deck, advance=1, sites=sites, moves=moves)
    glyphs, _ = physical_replay(key, plain=plain)
    audit_sheet(geometry, plain, glyphs)
    verify_replay(key, plain, glyphs)
    return dict(key=key, plain=plain, glyphs=glyphs, book=book["id"], source=source,
                sizes=sizes, movers=movers, fires=[counts[a] for a in movers],
                eligible=eligible, move_draws=attempts)
