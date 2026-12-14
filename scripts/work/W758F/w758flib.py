"""W758F main implementation: eight encoders (seven first-hit-class rules + one fixed-consumption control),
random decks/pools/seeds, Kalevala edits, fork-length masks. Synthetic only; the Eye data enter only through eyefork().

Run from the work folder (inputs in ./in) or from scripts/work/W758F in the repository."""
import json
import math
import random
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
_REPO = HERE.parents[2] if len(HERE.parents) > 2 else HERE
if (_REPO / 'data/derived/messages.json').exists() and HERE.name == 'W758F' and HERE.parent.name == 'work':
    IN = {'messages.json': _REPO / 'data/derived/messages.json',
          'EN': _REPO / 'data/reference_texts/kalevala_english_pg5186.txt',
          'FI': _REPO / 'data/reference_texts/kalevala_finnish_pg7000.txt'}
    OUT = _REPO / 'results/work/W758F'
else:
    IN = {'messages.json': HERE / 'in/messages.json',
          'EN': HERE / 'in/kalevala_english_pg5186.txt',
          'FI': HERE / 'in/kalevala_finnish_pg7000.txt'}
    OUT = HERE / 'results'
OUT.mkdir(parents=True, exist_ok=True)

P = 2147483647
G = 16807
H = P // 2
NC = 83
RULES = ['T1', 'T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'N1']
CORE = ['T1', 'T2', 'T3', 'T4']
CLASS = ['T1', 'T2', 'T3', 'T4', 'T5', 'T6', 'T7']
RULE_NAMES = {'T1': 'tape, with replacement (W727)', 'T2': 'tape, swap-pop pack refilled when empty (W727)',
              'T3': 'restored pack per request (W758)', 'T4': 'deck cursor (cyclic first hit)',
              'T5': 'private letter streams, redraw on bar (W734)', 'T6': 'pause cursor (W711/W743)',
              'T7': 'bins with redraw on bar (W732-style)', 'N1': 'fixed bins, one draw per letter (control)'}
EN27 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ '
FI30 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ '
ALPHA = {'EN': EN27, 'FI': FI30}
CELLS = [(lang, A, alloc) for lang, As in (('EN', (27, 30, 37)), ('FI', (30, 37))) for A in As
         for alloc in ('natural', 'uniform')]
BURN = 20
WIN = 40
QS = (3, 4, 13)
EYE_FORKS = [('E1/W1 c25-c28', 4, 4), ('E1/W1 c33-c36', 4, 13), ('E4/E5 c21-c24', 4, 3), ('E4/E5 c28', 1, 3)]


class Impossible(Exception):
    pass


# ---------------------------------------------------------------- text
def clean(text, alphabet):
    lines = text.splitlines()
    a = next(i for i, l in enumerate(lines) if l.startswith('*** START'))
    b = next(i for i, l in enumerate(lines) if l.startswith('*** END'))
    t = unicodedata.normalize('NFC', '\n'.join(lines[a + 1:b])).upper()
    out, sp = [], False
    for ch in t:
        if ch in alphabet and ch != ' ':
            out.append(ch)
            sp = False
        elif not sp:
            out.append(' ')
            sp = True
    return ''.join(out).strip()


_BOOKS = {}


def book(lang):
    """Return (list of letter indices, alphabet)."""
    if lang not in _BOOKS:
        al = ALPHA[lang]
        t = clean(IN[lang].read_text(encoding='utf-8'), al)
        idx = {c: i for i, c in enumerate(al)}
        _BOOKS[lang] = ([idx[c] for c in t], al)
    return _BOOKS[lang]


_SIZES = {}


def natural_sizes(lang, A):
    if (lang, A) not in _SIZES:
        _SIZES[(lang, A)] = _natural_sizes(lang, A)
    return list(_SIZES[(lang, A)])


def _natural_sizes(lang, A):
    text, al = book(lang)
    K = len(al)
    cnt = [0] * K
    for x in text:
        cnt[x] += 1
    budget = NC - (A - K)
    tot = sum(cnt)
    # at least one card each, the rest by largest remainder on the proportional share
    quota = [budget * c / tot for c in cnt]
    size = [max(1, math.floor(q)) for q in quota]
    while sum(size) > budget:  # take back from the largest above its quota floor
        i = max(range(K), key=lambda i: (size[i] - quota[i] if size[i] > 1 else -1e9, -i))
        size[i] -= 1
    rem = sorted(range(K), key=lambda i: (-(quota[i] - size[i]), i))
    j = 0
    while sum(size) < budget:
        size[rem[j % K]] += 1
        j += 1
    return size + [1] * (A - K)


# ---------------------------------------------------------------- key context
class Ctx:
    __slots__ = ('B', 'pid', 'PL', 'A', 'K')


def make_ctx(rng, lang, A, alloc):
    K = len(ALPHA[lang])
    if alloc == 'natural':
        sizes = natural_sizes(lang, A)
    else:
        base, extra = divmod(NC, A)
        big = set(rng.sample(range(A), extra))
        sizes = [base + (1 if i in big else 0) for i in range(A)]
    assert sum(sizes) == NC and min(sizes) >= 1 and len(sizes) == A
    B = list(range(NC))
    rng.shuffle(B)
    lab = list(range(NC))
    rng.shuffle(lab)
    pid = [0] * NC
    k = 0
    for i, z in enumerate(sizes):
        for c in lab[k:k + z]:
            pid[c] = i
        k += z
    ctx = Ctx()
    ctx.B, ctx.pid, ctx.A, ctx.K = B, pid, A, K
    ctx.PL = [[c for c in B if pid[c] == i] for i in range(A)]
    return ctx


def init_state(rule, ctx, rng):
    """Mutable state list. Index 0 is always the bar (previous glyph, -1 = none)."""
    if rule == 'T2':
        return [-1, rng.randrange(1, P), list(ctx.B), NC]
    if rule == 'T4':
        return [-1, rng.randrange(NC)]
    if rule == 'T5':
        return [-1, [rng.randrange(1, P) for _ in range(ctx.A)]]
    return [-1, rng.randrange(1, P)]


def copy_state(rule, st):
    if rule == 'T2':
        return [st[0], st[1], list(st[2]), st[3]]
    if rule == 'T5':
        return [st[0], list(st[1])]
    return list(st)


def same_state(rule, a, b):
    if a[0] != b[0] or a[1] != b[1]:
        return False
    if rule == 'T2':
        return a[3] == b[3] and a[2][:a[3]] == b[2][:b[3]]
    return True


# ---------------------------------------------------------------- encoders (main implementation)
def step(rule, ctx, st, x):
    bar = st[0]
    PLx = ctx.PL[x]
    if len(PLx) == 1 and PLx[0] == bar:
        raise Impossible
    if rule == 'T1':
        s, B, pid = st[1], ctx.B, ctx.pid
        while True:
            s = s * G % P
            c = B[(82 * s + H) // P]
            if pid[c] == x and c != bar:
                break
        st[1] = s
    elif rule == 'T2':
        s, pack, m, pid = st[1], st[2], st[3], ctx.pid
        while True:
            s = s * G % P
            j = ((m - 1) * s + H) // P
            c = pack[j]
            pack[j] = pack[m - 1]
            pack[m - 1] = c
            m -= 1
            if m == 0:
                pack[:] = ctx.B
                m = NC
            if pid[c] == x and c != bar:
                break
        st[1], st[3] = s, m
    elif rule == 'T3':
        s, pid = st[1], ctx.pid
        cards = list(ctx.B)
        m = NC
        while True:
            s = s * G % P
            j = ((m - 1) * s + H) // P
            c = cards[j]
            if pid[c] == x and c != bar:
                break
            m -= 1
            cards[j] = cards[m]
        st[1] = s
    elif rule == 'T4':
        pos, B, pid = st[1], ctx.B, ctx.pid
        while True:
            pos += 1
            if pos == NC:
                pos = 0
            c = B[pos]
            if pid[c] == x and c != bar:
                break
        st[1] = pos
    elif rule == 'T5':
        ss = st[1]
        s = ss[x]
        m1 = len(PLx) - 1
        while True:
            s = s * G % P
            c = PLx[(m1 * s + H) // P]
            if c != bar:
                break
        ss[x] = s
    elif rule == 'T6':
        cand = [c for c in PLx if c != bar]
        if len(cand) == 1:
            c = cand[0]
        else:
            s = st[1] * G % P
            st[1] = s
            c = cand[((len(cand) - 1) * s + H) // P]
    elif rule == 'T7':
        s = st[1]
        m1 = len(PLx) - 1
        while True:
            s = s * G % P
            c = PLx[(m1 * s + H) // P]
            if c != bar:
                break
        st[1] = s
    elif rule == 'N1':
        cand = [c for c in PLx if c != bar]
        s = st[1] * G % P
        st[1] = s
        c = cand[((len(cand) - 1) * s + H) // P]
    else:
        raise ValueError(rule)
    st[0] = c
    return c


def encode(rule, ctx, st, letters):
    return [step(rule, ctx, st, x) for x in letters]


# ---------------------------------------------------------------- trials
def make_edit(rng, text, k):
    n = len(text)
    st0 = rng.randrange(n - BURN - WIN - 1)
    a = text[st0:st0 + BURN + WIN]
    e = BURN
    while True:
        r = rng.randrange(n - k)
        rep = text[r:r + k]
        if rep[0] != a[e] and rep[-1] != a[e + k - 1]:
            break
    b = a[:e] + rep + a[e + k:]
    return a, b


def trial(rng, rule, lang, A, alloc, k, early=True):
    """One matched pair. Returns the diff mask (int, bit i = offset i differs) or None if discarded."""
    text, al = book(lang)
    ctx = make_ctx(rng, lang, A, alloc)
    st = init_state(rule, ctx, rng)
    a, b = make_edit(rng, text, k)
    # a request is impossible exactly when a singleton-pool letter is doubled (its only card is the bar);
    # decide on the whole passages so early stopping cannot change which trials are discarded
    for t in (a, b):
        if any(x == y and len(ctx.PL[x]) == 1 for x, y in zip(t, t[1:])):
            return None
    try:
        for x in a[:BURN]:
            step(rule, ctx, st, x)
        sa, sb = st, copy_state(rule, st)
        mask = 0
        for i in range(WIN):
            ga = step(rule, ctx, sa, a[BURN + i])
            gb = step(rule, ctx, sb, b[BURN + i])
            if ga != gb:
                mask |= 1 << i
            if early and i >= k - 1 and same_state(rule, sa, sb):
                break
    except Impossible:
        return None
    return mask


def xq(mask, Q):
    """X_Q = smallest r >= 1 with offsets r..r+Q-1 all equal (inside the window), else None (censored)."""
    for r in range(1, WIN - Q + 1):
        if not (mask >> r) & ((1 << Q) - 1):
            return r
    return None


# ---------------------------------------------------------------- statistics
def binom_cdf(c, n, u):
    if u <= 0:
        return 1.0
    if u >= 1:
        return 1.0 if c >= n else 0.0
    lu, l1 = math.log(u), math.log1p(-u)
    if c >= n * u:  # at or above the mean: sum the upper tail instead
        return 1.0 - _sum_terms(c + 1, n, u, lu, l1, up=True)
    return min(1.0, _sum_terms(c, n, u, lu, l1, up=False))


def _sum_terms(i0, n, u, lu, l1, up):
    """Sum binomial pmf from i0 downward (up=False) or upward (up=True); terms shrink geometrically away from the
    mean, so stop once they are below 1e-17 of the running total."""
    if i0 < 0 or i0 > n:
        return 0.0
    t = math.exp(math.lgamma(n + 1) - math.lgamma(i0 + 1) - math.lgamma(n - i0 + 1) + i0 * lu + (n - i0) * l1)
    tot, i = t, i0
    r = (1 - u) / u
    while True:
        if up:
            if i == n:
                break
            t *= (n - i) / (i + 1) / r
            i += 1
        else:
            if i == 0:
                break
            t *= i / (n - i + 1) * r
            i -= 1
        tot += t
        if t < 1e-17 * tot:
            break
    return tot


def cp_upper(c, n, alpha=0.005):
    """One-sided Clopper-Pearson upper bound: largest u with P(Bin(n,u) <= c) >= alpha."""
    if c >= n:
        return 1.0
    lo, hi = c / n, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if binom_cdf(c, n, mid) > alpha:
            lo = mid
        else:
            hi = mid
    return hi


def fisher_bound(T, m=4):
    if T <= 0:
        return 0.0
    if T >= 1:
        return 1.0
    L = -math.log(T)
    return min(1.0, T * sum(L ** i / math.factorial(i) for i in range(m)))


# ---------------------------------------------------------------- eye input
def eyefork():
    msg = json.loads(IN['messages.json'].read_bytes())['messages']
    R = {'E1': msg['east1']['values'], 'W1': msg['west1']['values'],
         'E4': msg['east4']['values'], 'E5': msg['east5']['values']}
    out = []
    for a, b, start in (('E1', 'W1', 25), ('E4', 'E5', 21)):
        x, y = R[a], R[b]
        eq = [x[i] == y[i] for i in range(min(len(x), len(y)))]
        assert not eq[0] and all(eq[1:start])  # c0 external, shared opening up to the first fork
        i = start
        while True:
            assert not eq[i]
            j = i
            while not eq[j]:
                j += 1
            L = j - i
            q = j
            while eq[q]:
                q += 1
            out.append((a, b, i, L, q - j))
            if len(out) in (2, 4):
                break
            i = q
    return out
