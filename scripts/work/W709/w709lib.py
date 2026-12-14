"""W709: keyword-rotated homophone alphabet on the seeded deck. Library (decoder, encoder, books, keys).

Run with python -I from anywhere; data paths are absolute under the work folder.
"""
import csv
import json
import os
import unicodedata
from collections import Counter
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = Path(os.environ.get("W709_WORK", str(HERE)))   # outputs go here
REPO_PATHS = {"messages.json": "data/derived/messages.json", "trigrams.csv": "data/derived/trigrams.csv",
              "kalevala_english_pg5186.txt": "data/reference_texts/kalevala_english_pg5186.txt",
              "kalevala_finnish_pg7000.txt": "data/reference_texts/kalevala_finnish_pg7000.txt",
              "W671_deck.json": "results/work/W671/deck.json",
              "W672_homophones.json": "results/work/W672/homophones.json"}


def dpath(name):
    """Input file: a copy under WORK/data if present, else the repository file (scripts/work/W709 -> root)."""
    local = WORK / "data" / name
    return local if local.exists() else HERE.parents[2] / REPO_PATHS[name]
P = 2147483647
G = 16807
S0 = 234899046
C0 = [50, 80, 36, 76, 63, 34, 27, 77, 33]
NAMES = "east1 west1 east2 west2 east3 west3 east4 west4 east5".split()
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
HEAD = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
ALPHA = {0: HEAD[:26] + " ", 1: HEAD}          # EN27, FI30
LANGS = ("EN27", "FI30")
CHARTS = ("group", "layers", "cycle")
KEYWORDS = ("NOITA", "SAMPO", "LUMIKKI", "SALAKIELI", "KIRJOKANSI", "TAIVAANNUPPI",
            "KORTITRIIMUJA", "EIVÄLTTÄMÄTTÄTIEDÄMITÄTULEE")
NOTEBOOK = ("KORTITRIIMUJA", "EIVÄLTTÄMÄTTÄTIEDÄMITÄTULEE")
STOP9, STOP82, SINGLE = 1465118639, 278659395, 1914101305
NB = 82


def load_wires():
    msg = json.loads(dpath("messages.json").read_bytes())["messages"]
    wires = [msg[n]["values"] for n in NAMES]
    rows = [[] for _ in NAMES]
    with dpath("trigrams.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            body = rows[NAMES.index(r["message"])]
            assert int(r["index"]) == len(body)
            v = int(r["value"])
            assert v == int(r["digits_base5"], 5) and 0 <= v < 83
            body.append(v)
    assert rows == wires and [w[0] for w in wires] == C0
    assert sum(len(w) - 1 for w in wires) == 1027
    assert all(a != b for w in wires for a, b in zip(w, w[1:]))
    return wires


def draw_round(s, n):
    """One rounded draw R(n) in 0..n-1: s <- G s mod p, then floor(((n-1)s + p//2)/p)."""
    s = G * s % P
    return s, ((n - 1) * s + P // 2) // P


def deal(nswaps):
    d = list(range(83))
    s = S0
    for i in range(82, 82 - nswaps, -1):
        s, j = draw_round(s, i + 1)
        d[i], d[j] = d[j], d[i]
    return d, s


@lru_cache(maxsize=None)
def decks():
    d9, s9 = deal(9)
    d82, s82 = deal(82)
    ref = json.loads(dpath("W671_deck.json").read_text())
    assert s9 == STOP9 and s82 == STOP82 and d9[74:] == C0 and d82[74:] == C0
    assert G * s82 % P == SINGLE
    # W671 deck.json: raw draws and j list; rebuild the deck from its j list independently.
    dd = list(range(83))
    for i, j in zip(range(82, 0, -1), ref["j"]):
        dd[i], dd[j] = dd[j], dd[i]
    assert dd == d82 and ref["raw_draws"][-1] == STOP82 and ref["raw_draws"][8] == STOP9
    return {"D9": tuple(d9), "D": tuple(d82)}


def normalize_text(text, alphabet):
    text = unicodedata.normalize("NFC", text).upper()
    out, space = [], True
    for ch in text:
        if ch in alphabet and ch != " ":
            out.append(ch)
            space = False
        elif not space:
            out.append(" ")
            space = True
    return "".join(out).strip()


@lru_cache(maxsize=2)
def source_counts(lang):
    name = ("kalevala_english_pg5186.txt", "kalevala_finnish_pg7000.txt")[lang]
    return Counter(dpath(name).read_text(encoding="utf-8").upper())


@lru_cache(maxsize=None)
def allocation(lang, n, chart):
    """Verbatim logic of scripts/work/W672/homophones.py allocation()."""
    a = ALPHA[lang]
    f = source_counts(lang)
    if chart == "cycle":
        book = (a * 4)[:n]
    else:
        total = sum(f[c] for c in a)
        units = {c: divmod(f[c] * (n - len(a)), total) for c in a}
        left = n - len(a) - sum(q for q, r in units.values())
        extra = sorted(a, key=lambda c: -units[c][1])[:left]
        depth = {c: 1 + units[c][0] + int(c in extra) for c in a}
        order = sorted(a, key=lambda c: -f[c])
        if chart == "group":
            book = "".join(c * depth[c] for c in order)
        else:
            book = "".join(c for j in range(max(depth.values())) for c in order if j < depth[c])
    assert len(book) == n and set(book) == set(a)
    return book


def check_books():
    pub = json.loads(dpath("W672_homophones.json").read_text(encoding="utf-8"))["books"]
    n = 0
    for key, book in pub.items():
        lang, size, chart = eval(key)  # keys are repr of (int, int, str) written by W672
        assert allocation(lang, size, chart) == book, key
        n += 1
    return n


def keyvec(word):
    w = unicodedata.normalize("NFC", word).upper()
    return tuple(ord(c) % NB for c in w)


class Setting:
    """deck in {D9, D}; stop in {STOP9, STOP82, SINGLE} or None for key selector; start 1 or 3."""

    def __init__(self, deck, stop, start, lang, chart, word, fb, sel):
        self.deck, self.stop, self.start, self.lang, self.chart = deck, stop, start, lang, chart
        self.word, self.fb, self.sel = word, fb, sel
        self.B = decks()[deck]
        self.book = allocation(lang, NB, chart)
        self.alpha = ALPHA[lang]
        self.k = keyvec(word)

    def label(self):
        stop = {STOP9: "s9", STOP82: "s82", SINGLE: "single", None: "-"}[self.stop]
        return f"{self.deck}/{stop}/c{self.start}/{LANGS[self.lang]}/{self.chart}/{self.word}/{self.fb}/{self.sel}"

    def initial_prev(self):
        return self.B[0] if self.start == 1 else 5


def encode(st, letters):
    """Forward encryption of a letter string under setting st (list-based reference)."""
    out = []
    prev = st.initial_prev()
    v = 0
    s = st.stop
    for t, x in enumerate(letters):
        L = [c for c in st.B if c != prev]
        assert len(L) == NB
        shift = (st.k[t % len(st.k)] + v) % NB
        rb = [st.book[(i + shift) % NB] for i in range(NB)]
        copies = [i for i in range(NB) if rb[i] == x]
        if st.sel == "draw":
            s, q = draw_round(s, len(copies))
        else:
            q = st.k[t % len(st.k)] % len(copies)
        i = copies[q]
        c = L[i]
        out.append(c)
        v = st.alpha.index(x) if st.fb == "rank" else (i + shift) % NB
        prev = c
    return out


def decode(st, glyphs, prev=None):
    """Decode by slot. Returns letters, ordinals, counts, first failure index (None if all legal), v-trace."""
    prev = st.initial_prev() if prev is None else prev
    v = 0
    s = st.stop
    letters, ords, counts, vs = [], [], [], []
    first = None
    for t, c in enumerate(glyphs):
        vs.append(v)
        if c == prev:
            if first is None:
                first = t
            letters.append("?"); ords.append(-1); counts.append(0)
            if st.sel == "draw":
                s, _ = draw_round(s, 1)
            prev = c
            continue
        L = [x for x in st.B if x != prev]
        i = L.index(c)
        shift = (st.k[t % len(st.k)] + v) % NB
        rb = [st.book[(j + shift) % NB] for j in range(NB)]
        x = rb[i]
        copies = [j for j in range(NB) if rb[j] == x]
        o = copies.index(i)
        if st.sel == "draw":
            s, q = draw_round(s, len(copies))
        else:
            q = st.k[t % len(st.k)] % len(copies)
        if q != o and first is None:
            first = t
        letters.append(x); ords.append(o); counts.append(len(copies))
        v = st.alpha.index(x) if st.fb == "rank" else (i + shift) % NB
        prev = c
    return "".join(letters), ords, counts, first, vs


def all_settings():
    out = []
    for deck in ("D9", "D"):
        stops = (STOP9,) if deck == "D9" else (STOP82, SINGLE)
        for start in (1, 3):
            for lang in (0, 1):
                for chart in CHARTS:
                    for word in KEYWORDS:
                        for fb in ("rank", "book"):
                            for stop in stops:
                                out.append(Setting(deck, stop, start, lang, chart, word, fb, "draw"))
                            out.append(Setting(deck, None, start, lang, chart, word, fb, "key"))
    return out


def payload(wire, start):
    return wire[start:]
