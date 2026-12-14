"""Independent replay for W709: no list building, no calls to w709lib's decode/encode.

Positional arithmetic for the list B minus previous glyph, Schrage arithmetic for Park-Miller, remainder comparison
for rounding, and per-event enumeration of every letter's emitted card (forward), checked against the observed glyph.
"""
import unicodedata

M = 2147483647


def pm_next(state):
    hi, lo = divmod(state, 127773)
    state = 16807 * lo - 2836 * hi
    return state + M if state < 0 else state


def rounded(state, n):
    whole, frac = divmod(state * (n - 1), M)
    return whole + int(frac >= (M + 1) // 2)   # (n-1)s/p rounded half up; p odd so no exact half


def kv(word):
    return [ord(c) % 82 for c in unicodedata.normalize("NFC", word).upper()]


def forward_check(B, book, alpha, word, fb, sel, stop, prev0, glyphs):
    """Enumerate, at each event, the card each letter would emit; return (first failure, letters)."""
    pos = [0] * 83
    for i, c in enumerate(B):
        pos[c] = i
    k = kv(word)
    v, prev, s = 0, prev0, stop
    first = None
    letters = []
    for t, g in enumerate(glyphs):
        shift = (k[t % len(k)] + v) % 82
        # Each letter's copies in rotated order: rotated index r holds book[(r+shift)%82].
        emitted = {}
        for r in range(82):
            x = book[(r + shift) % 82]
            emitted.setdefault(x, []).append(r)
        if sel == "draw":
            s = pm_next(s)
        chosen = {}
        for x, rs in emitted.items():
            q = rounded(s, len(rs)) if sel == "draw" else k[t % len(k)] % len(rs)
            r = rs[q]
            # card at rotated list index r of B-minus-prev: skip prev's slot.
            slot = r if r < pos[prev] else r + 1
            chosen[x] = B[slot]
        owners = [x for x, rs in emitted.items()
                  for r in rs if B[r if r < pos[prev] else r + 1] == g]
        if g == prev or len(owners) != 1:
            if first is None:
                first = t
            letters.append("?")
            prev = g
            continue
        x = owners[0]
        if chosen[x] != g and first is None:
            first = t
        letters.append(x)
        r = (pos[g] - (pos[prev] < pos[g]))
        v = alpha.index(x) if fb == "rank" else (r + shift) % 82
        prev = g
    return first, "".join(letters)
