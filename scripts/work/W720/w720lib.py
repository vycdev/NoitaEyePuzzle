"""W720: rows of generator shuffles addressed by the preceding plaintext letter.

Forward law: glyph_t = L_t[Q[prev][C(x_t)]], L_t = B minus preceding glyph (stable), prev = sentinel row A at t=0,
else keyed rank of x_{t-1} (literal) or pi(x_{t-1}) (free bijection). Nothing fitted.
"""
import csv
import json
import os
import random
import unicodedata
from functools import lru_cache
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
IN = Path(os.environ.get("W720_IN", str(HERE / "in")))
P = 2147483647
G = 16807
S0 = 234899046
HALF = P // 2
C0 = [50, 80, 36, 76, 63, 34, 27, 77, 33]
NAMES = "east1 west1 east2 west2 east3 west3 east4 west4 east5".split()
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
HEAD = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
ALPHA = {"EN27": HEAD[:26] + " ", "FI30": HEAD}
LANGS = ("EN27", "FI30")
KEYWORDS = ("NOITA", "SAMPO", "LUMIKKI", "SALAKIELI", "KIRJOKANSI", "TAIVAANNUPPI",
            "KORTITRIIMUJA", "EIVÄLTTÄMÄTTÄTIEDÄMITÄTULEE")
STOP9, STOP82, SINGLE = 1465118639, 278659395, 1914101305
STARTS = (("D9", STOP9), ("D", STOP82), ("D", SINGLE))
NL = 82  # deletion list length


def load_wires():
    msg = json.loads((IN / "messages.json").read_bytes())["messages"]
    wires = [msg[n]["values"] for n in NAMES]
    rows = [[] for _ in NAMES]
    with (IN / "trigrams.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            body = rows[NAMES.index(r["message"])]
            assert int(r["index"]) == len(body)
            v = int(r["value"])
            assert v == int(r["digits_base5"], 5) and 0 <= v < 83
            body.append(v)
    assert rows == wires and [w[0] for w in wires] == C0
    assert all(a != b for w in wires for a, b in zip(w, w[1:]))
    return wires


def draw(s, n):
    s = G * s % P
    return s, ((n - 1) * s + HALF) // P


def deal(nswaps):
    d = list(range(83))
    s = S0
    for i in range(82, 82 - nswaps, -1):
        s, j = draw(s, i + 1)
        d[i], d[j] = d[j], d[i]
    return d, s


@lru_cache(maxsize=None)
def decks():
    d9, s9 = deal(9)
    d82, s82 = deal(82)
    assert s9 == STOP9 and s82 == STOP82 and d9[74:] == C0 and d82[74:] == C0
    assert G * s82 % P == SINGLE
    ref = json.loads((IN / "deck.json").read_text())
    dd = list(range(83))
    for i, j in zip(range(82, 0, -1), ref["j"]):
        dd[i], dd[j] = dd[j], dd[i]
    assert dd == d82
    return {"D9": tuple(d9), "D": tuple(d82)}


@lru_cache(maxsize=None)
def rows(start_state, nrows):
    """nrows fresh identity(82) shuffles, 81 draws each, from start_state."""
    s = start_state
    out = []
    for _ in range(nrows):
        r = list(range(NL))
        for i in range(NL - 1, 0, -1):
            s, j = draw(s, i + 1)
            r[i], r[j] = r[j], r[i]
        out.append(tuple(r))
    return tuple(out)


def invert(row):
    inv = [0] * len(row)
    for k, v in enumerate(row):
        inv[v] = k
    return tuple(inv)


def keyed(word, lang):
    a = ALPHA[lang]
    w = unicodedata.normalize("NFC", word).upper()
    order = []
    for ch in w:
        if ch in a and ch not in order:
            order.append(ch)
    order += [c for c in a if c not in order]
    return "".join(order)


def colmap(rule, A):
    return [x if rule == "id" else (82 * x) // A for x in range(A)]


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
def book(lang):
    name = "kalevala_english_pg5186.txt" if lang == "EN27" else "kalevala_finnish_pg7000.txt"
    return normalize_text((IN / name).read_text(encoding="utf-8"), ALPHA[lang])


class Setting:
    def __init__(self, start, orient, lang, word, crule, frame, deck_override=None):
        self.start, self.orient, self.lang, self.word, self.crule, self.frame = start, orient, lang, word, crule, frame
        bname, stop = STARTS[start]
        self.bname = bname
        self.B = tuple(deck_override) if deck_override is not None else decks()[bname]
        self.A = len(ALPHA[lang])
        Q = rows(stop, self.A + 1)
        self.Q = tuple(invert(r) for r in Q) if orient == "inv" else Q
        self.Qinv = tuple(invert(r) for r in self.Q)
        self.alpha = keyed(word, lang)          # keyed rank -> letter
        self.C = colmap(crule, self.A)          # keyed rank -> column
        self.Cinv = {c: x for x, c in enumerate(self.C)}

    def label(self):
        b, stop = STARTS[self.start]
        sn = {STOP9: "s9", STOP82: "s82", SINGLE: "single"}[stop]
        return f"{b}/{sn}/{self.orient}/{self.lang}/{self.word}/{self.crule}/c{self.frame}"

    def initial_prev(self):
        return self.B[0] if self.frame == 1 else 5


def all_settings(deck_override=None):
    out = []
    for start in range(3):
        for orient in ("row", "inv"):
            for lang in LANGS:
                for word in KEYWORDS:
                    for crule in ("id", "spread"):
                        for frame in (1, 3):
                            dov = None
                            if deck_override is not None:
                                dov = deck_override[STARTS[start][0]]
                            out.append(Setting(start, orient, lang, word, crule, frame, dov))
    return out


# ---------------------------------------------------------------- literal encoder / decoder (list based)
def encode(st, text, pi=None, prev_glyph=None):
    """pi: dict keyed rank -> row (None = literal identity)."""
    prev = st.initial_prev() if prev_glyph is None else prev_glyph
    row = st.A
    out = []
    for ch in text:
        x = st.alpha.index(ch)
        L = [c for c in st.B if c != prev]
        g = L[st.Q[row][st.C[x]]]
        out.append(g)
        prev = g
        row = x if pi is None else pi[x]
    return out


def decode(st, glyphs, prev_glyph=None):
    """Literal decode; returns (text, first_illegal_index or None)."""
    prev = st.initial_prev() if prev_glyph is None else prev_glyph
    row = st.A
    txt = []
    for t, g in enumerate(glyphs):
        L = [c for c in st.B if c != prev]
        if g not in L:
            return "".join(txt), t
        col = st.Qinv[row][L.index(g)]
        if col not in st.Cinv:
            return "".join(txt), t
        x = st.Cinv[col]
        txt.append(st.alpha[x])
        prev = g
        row = x
    return "".join(txt), None


def decode_forward(st, glyphs, prev_glyph=None):
    """Independent decode: try every letter forward with physical lists; must be unique."""
    prev = st.initial_prev() if prev_glyph is None else prev_glyph
    row = st.A
    txt = []
    for t, g in enumerate(glyphs):
        L = list(st.B)
        L.remove(prev)
        hits = [x for x in range(st.A) if L[st.Q[row][st.C[x]]] == g]
        assert len(hits) <= 1
        if not hits:
            return "".join(txt), t
        x = hits[0]
        txt.append(st.alpha[x])
        prev = g
        row = x
    return "".join(txt), None


def frame_payload(wire, frame):
    return wire[frame:]


def index_seq(B, payload, first_prev):
    """deletion index of each payload glyph in B minus preceding glyph."""
    pos = {c: k for k, c in enumerate(B)}
    out = []
    prev = first_prev
    for g in payload:
        out.append(pos[g] - (1 if pos[prev] < pos[g] else 0))
        prev = g
    return out


def control_decks(nrep=199, seed=720):
    """Per replicate one priority order over slot indices 0..73; in D9 and D the head cards other than 66 and 5
    move to the unpinned head slots taken in that priority order."""
    rng = random.Random(seed)
    base = decks()
    out = []
    for _ in range(nrep):
        prio = list(range(74))
        rng.shuffle(prio)
        rep = {}
        for name in ("D9", "D"):
            B = list(base[name])
            pinned = {B.index(66), B.index(5)}
            free_slots = sorted(k for k in range(74) if k not in pinned)
            cards = [B[k] for k in free_slots]
            target = [k for k in prio if k not in pinned]
            nb = list(B)
            for c, k in zip(cards, target):
                nb[k] = c
            assert sorted(nb) == list(range(83)) and nb[74:] == C0 and nb.index(66) == B.index(66)
            assert nb.index(5) == B.index(5)
            rep[name] = tuple(nb)
        out.append(rep)
    return out
