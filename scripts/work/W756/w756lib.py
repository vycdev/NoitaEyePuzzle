"""W756: previous letter's row through an independent row alphabet pi, plus a shared clock digit.

Forward law (fixed before any eye run, see WORK_W756.md):
  y_0 = Q[r0][C(j_0)],  y_t = Q[(pi(j_{t-1}) + k[t]) mod A][C(j_t)]  (t > 0),
  y_t = index of the payload glyph in B minus the preceding glyph (SD), j = ordinary alphabet index.
Literal: r0 = A, pi(j) = keyed index of letter j, k = R(A) tape after all A+1 rows (k[0] consumed).
"""
import json
import os
import random
import sys
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
if (HERE / "lib").is_dir():                      # work-folder layout (lib/ and in/ copies)
    LIBS, IN = [HERE / "lib"], HERE / "in"
    GEN, OUT = HERE / "gen", HERE / "out"
else:                                            # repository layout: scripts/work/W756
    ROOT = HERE.parents[2]
    LIBS = [ROOT / "scripts/work/W720", ROOT / "scripts/work/W721"]
    IN = ROOT / "generated/work_W756/in"
    GEN = OUT = ROOT / "generated/work_W756"
    IN.mkdir(parents=True, exist_ok=True)
    for src in ("data/derived/messages.json", "data/derived/trigrams.csv", "results/work/W671/deck.json",
                "data/reference_texts/kalevala_english_pg5186.txt", "data/reference_texts/kalevala_finnish_pg7000.txt"):
        dst = IN / Path(src).name
        if not dst.exists():
            dst.write_bytes((ROOT / src).read_bytes())
GEN.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)
for p in LIBS:
    sys.path.insert(0, str(p))
os.environ.setdefault("W720_IN", str(IN))
import w720lib as base  # noqa: E402
import w721lib  # noqa: E402

base.IN = IN
P = base.P
EN, FI = base.LANGS
KEYS = base.KEYWORDS
# cell id order: continuation, orientation, alphabet, column rule, frame (last fastest)
CELLS = list(product(range(3), ("row", "inv"), (EN, FI), ("id", "spread"), (1, 3)))
TAPE_LEN = 160


def check_stream(n, count, s):
    """Independent swap-pop removal (W731), returns final list, state."""
    a = list(range(n))
    back = []
    for _ in range(count):
        s = 16807 * s % P
        q, r = divmod((len(a) - 1) * s, P)
        j = q + int(2 * r > P)
        back.append(a[j])
        a[j] = a[-1]
        a.pop()
    return a + back[::-1], s


class Cell:
    def __init__(self, cid, deck_override=None):
        self.cid = cid
        start, orient, lang, crule, frame = CELLS[cid]
        self.start, self.orient, self.lang, self.crule, self.frame = start, orient, lang, crule, frame
        st = base.Setting(start, orient, lang, KEYS[0], crule, frame,
                          None if deck_override is None else deck_override[base.STARTS[start][0]])
        self.B = st.B
        self.A = A = st.A
        self.Q, self.Qinv = st.Q, st.Qinv
        # independent check of the rows and the jump to the tape state
        s = base.STARTS[start][1]
        for r in range(A + 1):
            a, s = check_stream(82, 81, s)
            if orient == "inv":
                a = [a.index(i) for i in range(82)]
            assert tuple(a) == self.Q[r]
        post = base.STARTS[start][1] * pow(16807, 81 * (A + 1), P) % P
        assert s == post
        tape = []
        for t in range(TAPE_LEN):
            s, k = base.draw(s, A)
            z = post * pow(16807, t + 1, P) % P
            assert s == z and k == (2 * (A - 1) * z + P) // (2 * P)
            tape.append(k)
        self.tape = tape
        self.alpha = base.ALPHA[lang]                       # ordinary index -> letter
        self.C = base.colmap(crule, A)                      # ordinary index -> column
        self.Cinv = {c: j for j, c in enumerate(self.C)}
        # D[r][y] = ordinary letter index decoded from row r, or -1
        self.D = [[self.Cinv.get(self.Qinv[r][y], -1) for y in range(82)] for r in range(A + 1)]

    def first_prev(self):
        return self.B[0] if self.frame == 1 else 5

    def label(self):
        b, stop = base.STARTS[self.start]
        sn = {base.STOP9: "s9", base.STOP82: "s82", base.SINGLE: "single"}[stop]
        return f"{b}/{sn}/{self.orient}/{self.lang}/{self.crule}/c{self.frame}"

    def pi_keyed(self, word):
        key = base.keyed(word, self.lang)
        return [key.index(ch) for ch in self.alpha]       # ordinary j -> keyed index


def trace(cell, wire):
    ys = base.index_seq(cell.B, wire[cell.frame:], cell.first_prev())
    assert w721lib.y_sd(cell.B, wire, cell.frame) == (ys, None)
    assert w721lib.enc_sd(cell.B, ys, cell.frame, wire[:cell.frame]) == wire
    return ys


def eye_wires():
    wires = base.load_wires()
    assert wires == w721lib.load_messages(str(base.IN / "messages.json"))
    assert wires == w721lib.load_trigrams(str(base.IN / "trigrams.csv"))
    assert all(w[1:3] == [66, 5] for w in wires)
    return wires


# ---------------------------------------------------------------- forward model
def emit_y(cell, r0, pi, k, js):
    """forward: letters (ordinary indices) -> y trace."""
    A = cell.A
    out = []
    prev = None
    for t, j in enumerate(js):
        row = r0 if t == 0 else (pi[prev] + k[t]) % A
        out.append(cell.Q[row][cell.C[j]])
        prev = j
    return out


def encode_wire(cell, head, r0, pi, k, js):
    """physical: letters -> raw glyphs with stable deletion lists, frame kept verbatim."""
    ys = emit_y(cell, r0, pi, k, js)
    msg = list(head)
    for t, y in enumerate(ys):
        c = cell.frame + t
        prev = (cell.B[0] if cell.frame == 1 else msg[2]) if c == cell.frame else msg[c - 1]
        lst = [g for g in cell.B if g != prev]
        msg.append(lst[y])
    return msg


def decode_literal(cell, ys, r0, pi, k):
    """inverse decode; returns letters (ordinary indices) up to first illegal symbol, and fail index or None."""
    A = cell.A
    js = []
    for t, y in enumerate(ys):
        row = r0 if t == 0 else (pi[js[-1]] + k[t]) % A
        j = cell.D[row][y]
        if j < 0:
            return js, t
        js.append(j)
    return js, None


def decode_forward(cell, wire, r0, pi, k):
    """independent route: try every letter forward with physical lists."""
    A = cell.A
    js = []
    for t in range(len(wire) - cell.frame):
        c = cell.frame + t
        prev = (cell.B[0] if cell.frame == 1 else wire[2]) if c == cell.frame else wire[c - 1]
        lst = list(cell.B)
        lst.remove(prev)
        row = r0 if t == 0 else (pi[js[-1]] + k[t]) % A
        hits = [j for j in range(A) if lst[cell.Q[row][cell.C[j]]] == wire[c]]
        assert len(hits) <= 1
        if not hits:
            return js, t
        js.append(hits[0])
    return js, None


# ---------------------------------------------------------------- export for the C++ searches
def write_case(f, tag, cell, yss, arm, k=None, preset=()):
    """arm 'S' uses the supplied tape, 'F' free digits."""
    A = cell.A
    print(tag, A, len(cell.D[0]), 1 if arm == "S" else 0, len(yss), file=f)
    for r in range(A + 1):
        print(*cell.D[r], file=f)
    tape = cell.tape if k is None else k
    print(len(tape), *tape, file=f)
    for ys in yss:
        print(len(ys), *ys, file=f)
    print(len(preset), *[v for q in preset for v in q], file=f)


def text_letters(cell, s):
    return [cell.alpha.index(ch) for ch in s]
