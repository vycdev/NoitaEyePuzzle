"""Synthetic sheets, independent physical score and exact replay grading."""

from collections import Counter
from ctypes import CDLL, POINTER, c_int, c_uint8, c_void_p
from functools import cache
from itertools import accumulate, chain, combinations, pairwise
from random import Random

import tm2073_sheets as tm
from dr2012_model import CELLS, IDENTITY, LENGTHS, MIN_CORRECT, N, SPACE, replay, trace
from ft1578_runtime import ROOT, read, verify
from tr2087_build import API, WORK, pinned_file
from wm2068_sheets import scramble, seed

ROOT_SEED = "step-2087/2026-11-29/tr2087-v1"
GEOMETRY = tm.BASE / "GEOMETRY.json"
BOOK_INDEX = tm.BASE / "INTAKE_BUILD.json"
FINNISH_BOOK = ROOT / "results/near_class_replication_20261025/SOURCES.json"
DEV = ("P-EN1", "P-EN2", "G-EN1", "G-EN2", "P-FI1", "P-FI2", "G-FI1", "R-FI")
FRESH = ("P12-EN1", "P12-EN2", "P12-FI1", "P12-FI2")


@cache
def books():
    index = read(BOOK_INDEX)["inputs"]["books"]
    source = read(FINNISH_BOOK)["corpora"]["fi"]
    index["R-FI"] = dict(id=source["book"], lex_limit=16,
                         file={k: source[k] for k in ("path", "bytes", "sha256")})
    return index


def ingest_books():
    receipts = {}
    for name in (*DEV, *FRESH):
        spec = books()[name]["file"]
        receipts[name] = pinned_file(spec, WORK / "books" / f"pg{books()[name]['id']}.txt")
    return receipts


@cache
def local_book(name):
    row = books()[name]
    path = WORK / "books" / f"pg{row['id']}.txt"
    verify(row["file"], path)
    return row, tm.Lexicon(path, row["lex_limit"])


def draw(stage, label, book, check):
    # Use the committed generator exactly. Only supply the local byte-identical
    # book paths and the additional committed 2068 book labels.
    tm.book_assets = local_book
    root = f"{ROOT_SEED}/{stage}"
    sheet = tm.draw(root, label, book, check)
    assert all(a != b for g in sheet["glyphs"] for a, b in pairwise(g))
    return sheet


def load_sheet(path):
    sheet = read(path)
    key = sheet["key"]
    if "moves" in key:
        key["moves"] = {int(letter): move for letter, move in key["moves"].items()}
    return sheet


def packet(sheet, stage, label, true=False, random=False, omit=False, glyphs=None):
    reset = sheet["key"]["physical"]
    deck = (reset if true else Random(seed(ROOT_SEED, stage, label, "random-deck")).sample(range(N), N)
            if random else scramble(reset, f"{ROOT_SEED}/{stage}", label, 24))
    second = sheet["movers"][1]
    supplies = dict(glyphs=sheet["glyphs"] if glyphs is None else glyphs, deck=deck,
                    space=sheet["key"]["sites"][SPACE], space_pull=sheet["key"]["moves"][SPACE],
                    extra_pull=sheet["key"]["moves"][second], sizes=sheet["sizes"],
                    seed=seed(ROOT_SEED, stage, label, "kicks-and-names"))
    if not omit:
        supplies["extra"] = sheet["key"]["sites"][second]
    return supplies


def pull_support(pull):
    return {p for p, q in enumerate(pull) if p != q}


def bank_legal(bank, n, space, space_pull, extra, extra_pull):
    bank = set(bank)
    return (space in bank and (extra < 0 or extra in bank)
            and all((p + 1) % n not in bank for p in bank)
            and space_pull.index((space - 1) % n) not in bank
            and (extra < 0 or extra_pull.index((extra - 1) % n) not in bank))


def physical_paths(glyphs, deck, space, space_pull, extra, extra_pull):
    paths = []
    n = len(deck)
    for glyph_body in glyphs:
        cards = list(deck)
        body = []
        for glyph in glyph_body:
            p = cards.index(glyph)
            body.append(p)
            cards = cards[1:] + cards[:1]
            chosen = space_pull if p == space else extra_pull if p == extra else None
            if chosen is not None:
                cards = [cards[q] for q in chosen]
        assert all(0 <= p < n for p in body)
        paths.append(body)
    return paths


def reference(glyphs, deck, space, space_pull, extra, extra_pull, readers=27, word=20, brute=False):
    """Enumerate toy banks or independently solve cardinality by dynamic programming."""
    n = len(deck)
    anchors = {space} if extra < 0 else {space, extra}
    if extra == space:
        return -1, None, None
    paths = physical_paths(glyphs, deck, space, space_pull, extra, extra_pull)
    counts = Counter(chain.from_iterable(paths))
    grammar = sum(
        sum(a == b == space for a, b in pairwise(body)) +
        sum(space not in body[i:i + word + 1] for i in range(len(body) - word))
        for body in paths)
    if brute:
        banks = (bank for bank in combinations(range(n), readers)
                 if bank_legal(bank, n, space, space_pull, extra, extra_pull))
        best = max(((sum(counts[p] for p in bank), bank) for bank in banks), default=None)
    else:
        blocked = {space_pull.index((space - 1) % n)}
        if extra >= 0:
            blocked.add(extra_pull.index((extra - 1) % n))
        if blocked & anchors or any((p + 1) % n in anchors for p in anchors):
            return -1, None, None
        forbidden = blocked | anchors | {(p + delta) % n for p in anchors for delta in (-1, 1)}
        prev2 = prev = {0: (0, ())}
        k = readers - len(anchors)
        for offset in range(1, n):
            p = (space + offset) % n
            curr = prev.copy()
            if p not in forbidden:
                for i, (weight, bank) in prev2.items():
                    if i < k and weight + counts[p] > curr.get(i + 1, (-1, ()))[0]:
                        curr[i + 1] = weight + counts[p], (*bank, p)
            prev2, prev = prev, curr
        best = prev.get(k)
        if best is not None:
            best = best[0] + sum(counts[p] for p in anchors), (*best[1], *sorted(anchors))
    if best is None:
        return -1, None, paths
    return counts.total() - best[0] + grammar, list(best[1]), paths


@cache
def scorer():
    api = CDLL(str(API))
    ints = POINTER(c_int)
    api.tr_create.argtypes = [c_int] * 4 + [ints, ints, ints, c_int, ints, c_int]
    api.tr_create.restype = c_void_p
    api.tr_destroy.argtypes = [c_void_p]
    api.tr_destroy.restype = None
    api.tr_score.argtypes = [c_void_p, POINTER(c_uint8), c_int]
    api.tr_score.restype = c_int
    return api


def scores(glyphs, deck, space, pull, extra, extra_pull, readers=27, word=20, trials=()):
    api = scorer()
    arrays = ([0, *accumulate(map(len, glyphs))], list(chain.from_iterable(glyphs)), pull, extra_pull)
    bounds, glyphs_flat, p1, p2 = [(c_int * len(row))(*row) for row in arrays]
    handle = api.tr_create(len(deck), readers, len(glyphs), word, bounds, glyphs_flat, p1, space, p2, extra)
    chart = c_uint8 * len(deck)
    try:
        base = api.tr_score(handle, chart(*deck), 1)
        return base, [(api.tr_score(handle, chart(*trial), 2), api.tr_score(handle, chart(*trial), 0))
                      for trial in trials]
    finally:
        api.tr_destroy(handle)


def cold(supplies, site):
    return scores(supplies["glyphs"], supplies["deck"], supplies["space"],
                  supplies["space_pull"], site, supplies["extra_pull"])[0]


def wire(supplies, deck, site, arm, budget, end, legacy=False):
    assert sorted(deck) == IDENTITY and list(map(len, supplies["glyphs"])) == LENGTHS
    rows = [[2, 1, supplies["seed"], budget, end], deck,
            *([len(body), *body] for body in supplies["glyphs"]), [supplies["space"], 0],
            supplies["space_pull"], [arm, 24]]
    if not legacy:
        rows.extend(([site], supplies["extra_pull"] if site >= 0 else IDENTITY))
    return "\n".join(" ".join(map(str, row)) for row in rows) + "\n"


def grade(supplies, result, sheet, legacy=False):
    deck, extra = result["deck"], result["site"]
    space, pull = supplies["space"], supplies["space_pull"]
    moves = IDENTITY if legacy else supplies["extra_pull"]
    glyphs = supplies["glyphs"]
    value, _, paths = reference(glyphs, deck, space, pull, extra, moves)
    assert value == result["score"] and (legacy or not result["names"] or value == 0)
    key = None
    text = None
    sites = result["names"]
    if sites:
        assert len(set(sites)) == len(sites) == SPACE + 1 and sites[SPACE] == space
        assert bank_legal(sites, N, space, pull, extra, moves)
        if legacy:
            key = dict(physical=deck, advance=1, sites=sites, row=pull)
            text = trace(key, glyphs)
            assert replay(key, text, glyphs) == LENGTHS
        else:
            second_letter = sites.index(extra)
            key = dict(physical=deck, advance=1, sites=sites, moves={SPACE: pull, second_letter: moves})
            text, miss = tm.physical_replay(key, glyphs=glyphs)
            assert miss is None and tm.verify_replay(key, text, glyphs) == LENGTHS
        assert len(paths) == len(text)
    truth = sheet["key"]["physical"]
    errors = {p for p in range(N) if deck[p] != truth[p]}
    support = pull_support(sheet["key"]["moves"][sheet["movers"][1]])
    differences = None
    if text is not None:
        differences = [[i, j] for i, (observed, expected) in enumerate(zip(text, sheet["plain"], strict=True))
                       for j, (a, b) in enumerate(zip(observed, expected, strict=True)) if a != b]
    correct = None if differences is None else CELLS - len(differences)
    certificate = None if key is None else dict(key=key, plaintext=text, differences=differences,
                                                 exact_bodies=len(LENGTHS))
    return dict(score=value, correct=correct, read=correct is not None and correct >= MIN_CORRECT,
                exact=correct == CELLS, wrong_cards=len(errors), wrong_on_second_support=len(errors & support),
                second_support=len(support), certificate=certificate)
