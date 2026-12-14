"""Table-driven decoder for W709 (used for the full menu, renderings and the null decks)."""
import math
import sys
from collections import Counter
from functools import lru_cache

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from w709lib import (NB, P, G, ALPHA, CHARTS, KEYWORDS, STOP9, STOP82, SINGLE, allocation, keyvec, normalize_text,
                     dpath)

MAXT = 160


@lru_cache(maxsize=None)
def stream(stop):
    s, out = stop, []
    for _ in range(MAXT):
        s = G * s % P
        out.append(s)
    return tuple(out)


@lru_cache(maxsize=None)
def tables(lang, chart):
    book = allocation(lang, NB, chart)
    alpha = ALPHA[lang]
    cnt = {x: book.count(x) for x in alpha}
    # ordtab[shift][i] = ordinal of rotated index i among the copies of its letter (rotated order)
    ordtab = []
    for shift in range(NB):
        seen = Counter()
        row = []
        for i in range(NB):
            x = book[(i + shift) % NB]
            row.append(seen[x])
            seen[x] += 1
        ordtab.append(row)
    rank = {x: alpha.index(x) for x in alpha}
    return book, alpha, cnt, ordtab, rank


def render(B, start, lang, chart, word, fb, glyphs):
    """Decode a payload by slot. Returns letters, ordinals, counts, v-trace."""
    book, alpha, cnt, ordtab, rank = tables(lang, chart)
    k = keyvec(word)
    lk = len(k)
    pos = [0] * 83
    for i, c in enumerate(B):
        pos[c] = i
    prev = B[0] if start == 1 else 5
    v = 0
    letters, ords, cnts, vs = [], [], [], []
    for t, c in enumerate(glyphs):
        vs.append(v)
        pc = pos[c]
        i = pc - (pos[prev] < pc)
        shift = (k[t % lk] + v) % NB
        b = (i + shift) % NB
        x = book[b]
        letters.append(x)
        ords.append(ordtab[shift][i])
        cnts.append(cnt[x])
        v = rank[x] if fb == "rank" else b
        prev = c
    return "".join(letters), ords, cnts, vs


def first_fail(sel, stop, word, ords, cnts):
    """Index of the first event whose observed copy differs from the selector's; len(ords) if none."""
    if sel == "draw":
        ss = stream(stop)
        for t, (o, n) in enumerate(zip(ords, cnts)):
            if ((n - 1) * ss[t] + P // 2) // P != o:
                return t
        return len(ords)
    k = keyvec(word)
    for t, (o, n) in enumerate(zip(ords, cnts)):
        if k[t % len(k)] % n != o:
            return t
    return len(ords)


def selectors(deck):
    if deck == "D9":
        return (("draw", STOP9), ("key", None))
    return (("draw", STOP82), ("draw", SINGLE), ("key", None))


@lru_cache(maxsize=2)
def trigram_model(lang):
    name = ("kalevala_english_pg5186.txt", "kalevala_finnish_pg7000.txt")[lang]
    alpha = ALPHA[lang]
    txt = normalize_text(dpath(name).read_text(encoding="utf-8"), alpha)
    tri = Counter(txt[i:i + 3] for i in range(len(txt) - 2))
    bi = Counter(txt[i:i + 2] for i in range(len(txt) - 2))
    A = len(alpha)
    def lp(a, b, c):
        return math.log2((tri.get(a + b + c, 0) + 0.5) / (bi.get(a + b, 0) + 0.5 * A))
    table = {}
    for a in alpha:
        for b in alpha:
            for c in alpha:
                table[a + b + c] = lp(a, b, c)
    return table, txt


def score(lang, s):
    table, _ = trigram_model(lang)
    if len(s) < 3:
        return float("nan")
    return sum(table[s[i:i + 3]] for i in range(len(s) - 2)) / (len(s) - 2)
