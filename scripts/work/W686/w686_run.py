"""W686 tests: per-panel premise (Test 1), common same-world key (Test 2), plants and nulls."""
import json, sys, os, collections, random, time, re, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from w686lib import *

t_start = time.time()
msgs = load_messages()
D = check_D()
IDENT = list(range(83))
TU = json.load(open(os.path.join(HERE, 'tuples.json')))
OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)

# ---------- opening structure (from data, counted from c1)
def shared(a, b):
    n = 0
    while n + 1 < min(len(a), len(b)) and a[n + 1] == b[n + 1]:
        n += 1
    return n          # number of shared symbols c1..cn
L = [[shared(msgs[i], msgs[j]) for j in range(9)] for i in range(9)]
def eq_groups(start):
    """list of (t, [panel ids]) groups with >=2 members sharing ciphertext c1..ct, for t>=start."""
    out = []
    for t in range(start, 30):
        groups = collections.defaultdict(list)
        for j in range(9):
            groups[tuple(msgs[j][1:t + 1])].append(j)
        for g in groups.values():
            if len(g) > 1:
                out.append((t, g))
    return out
EQ = {1: eq_groups(1), 3: eq_groups(3)}
NEQ = {s: sum(len(g) - 1 for _, g in EQ[s]) for s in (1, 3)}
assert NEQ[1] == 109 and NEQ[3] == 93, NEQ
OPEN_END = max(t for t, _ in EQ[1])   # 24

# ---------- key decks (cached)
_kc = {}
def keydeck(state, base, idx):
    k = (state, base, idx)
    if k not in _kc:
        _kc[k] = shuffle(IDENT if base == 'I' else D, state, R if idx == 'R' else F)
    return _kc[k]

# ---------- decoder (position-map implementation)
def decode(body, prev, deck0, s, rule, A=None, upto=None):
    """Return (ranks, first_illegal_index or None). Stops at first rank>=A if A given and index>=upto."""
    deck = list(deck0); pos = [0] * 83
    for i, c in enumerate(deck): pos[c] = i
    ranks = []; bad = None
    for t, c in enumerate(body):
        pc, pp = pos[c], pos[prev]
        r = pc - (1 if pp < pc else 0)
        ranks.append(r)
        if A is not None and r >= A and bad is None:
            bad = t
            if upto is None or t >= upto:
                return ranks, bad
        if rule == 'U2':
            del deck[pc]; deck.append(c)
            for i in range(pc, 83): pos[deck[i]] = i
        elif rule == 'U3':
            s = step(s); q = R(82, s)
            o = deck[q]; deck[q], deck[pc] = c, o; pos[c], pos[o] = q, pc
        prev = c
    return ranks, bad

# ---------- independent forward encoder (physical list operations, no position map)
def encode(ranks, prev, deck0, s, rule):
    deck = list(deck0); out = []
    for r in ranks:
        lst = [x for x in deck if x != prev]
        c = lst[r]
        out.append(c)
        if rule == 'U2':
            deck.remove(c); deck.append(c)
        elif rule == 'U3':
            s = step(s); q = (82 * s + P // 2) // P
            i = deck.index(c); deck[i], deck[q] = deck[q], deck[i]
        prev = c
    return out

SETTINGS = [(b, ix, st, ru) for b in ('I', 'D') for ix in ('R', 'F') for st in (1, 3) for ru in ('U1', 'U2', 'U3')]
def body_of(j, st): return msgs[j][st:], msgs[j][st - 1]

def agreements(ranks, st):
    """ranks: list per panel (indexed from body start). count opening equalities that agree."""
    n = 0
    for t, g in EQ[st]:
        k = t - st
        ref_r = ranks[g[0]][k] if k < len(ranks[g[0]]) else None
        for j in g[1:]:
            if k < len(ranks[j]) and ranks[j][k] == ref_r and ref_r is not None:
                n += 1
    return n

# ---------- Test 1: per-panel keys
def test1(tuples, shift=0, A=30):
    rows = []
    for tu in tuples:
        sig = tu['sig'][shift:] + tu['sig'][:shift]
        for (b, ix, st, ru) in SETTINGS:
            ranks = []; legal_pref = []
            for j in range(9):
                deck, s = keydeck(sig[j], b, ix)
                body, prev = body_of(j, st)
                rr, bad = decode(body, prev, deck, s, ru, A=A, upto=OPEN_END - st + 1)
                ranks.append(rr); legal_pref.append(len(body) if bad is None else bad)
            rows.append(dict(w=tu['world'], m=tu['mask'], slot=tu['slot'], d=tu['d'], set=(b, ix, st, ru),
                             agree=agreements(ranks, st), first2=agreements_first2(ranks, st),
                             legal_pref=legal_pref, legal=all(lp == len(body_of(j, st)[0]) for j, lp in enumerate(legal_pref))))
    return rows
def agreements_first2(ranks, st):
    if st != 1: return None
    n = 0
    for t, g in EQ[1]:
        if t > 2: continue
        for j in g[1:]:
            if ranks[j][t - 1] == ranks[g[0]][t - 1]: n += 1
    return n

# ---------- Test 2: one common key from a same-world initializer
def test2(tuples, A=30, tag=''):
    rows = []; seen = {}
    for tu in tuples:
        for jslot in range(9):
            st_ = tu['sig'][jslot]
            alias = (st_ == S0)
            for (b, ix, st, ru) in SETTINGS:
                key = (st_, b, ix, st, ru)
                if key in seen:
                    seen[key] += 1; continue
                seen[key] = 1
                deck, s = keydeck(st_, b, ix)
                lp = []; legal = True
                for j in range(9):
                    body, prev = body_of(j, st)
                    rr, bad = decode(body, prev, deck, s, ru, A=A)
                    lp.append(len(body) if bad is None else bad)
                    if bad is not None:
                        legal = False
                        break           # one illegal panel kills the setting
                rows.append(dict(state=st_, alias=alias, w=tu['world'], m=tu['mask'], slot=tu['slot'], keyslot=jslot,
                                 set=(b, ix, st, ru), panels_done=len(lp), legal_pref=lp, legal=legal))
    return rows, sum(v - 1 for v in seen.values())

# ---------- plants
def norm_text(path, fi):
    txt = open(path, encoding='utf-8').read()
    txt = unicodedata.normalize('NFC', txt).upper()
    allowed = set('ABCDEFGHIJKLMNOPQRSTUVWXYZ' + ('ÅÄÖ' if fi else ''))
    txt = ''.join(ch if ch in allowed else ' ' for ch in txt)
    return re.sub(' +', ' ', txt)
def plant_packet(text, alpha, rng, st):
    A = len(alpha) + 1
    idx = {ch: i for i, ch in enumerate(alpha)}; idx[' '] = A - 1
    lens = [len(m) - st for m in msgs]
    pts = []
    for j in range(9):
        o = rng.randrange(0, len(text) - 400)
        p = [idx[ch] for ch in text[o:o + lens[j]]]
        if j > 0:
            ell = max(L[i][j] for i in range(j)) - (st - 1)
            src = [i for i in range(j) if L[i][j] - (st - 1) == ell][0]
            if ell > 0:
                p[:ell] = pts[src][:ell]
            bans = {pts[i][ell] for i in range(j) if L[i][j] - (st - 1) == ell and ell < len(pts[i])}
            while p[ell] in bans: p[ell] = (p[ell] + 1) % A
        pts.append(p)
    return pts, A
def plants():
    rng = random.Random(686)
    EN = norm_text(os.path.join(HERE, 'kalevala_english_pg5186.txt'), False)
    FI = norm_text(os.path.join(HERE, 'kalevala_finnish_pg7000.txt'), True)
    anchor = [t for t in TU['tuples'] if t['world'] == 44541219][0]
    res = []
    for lang, text, alpha in (('EN', EN, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'), ('FI', FI, 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ')):
        for k in range(4):
            for st in (1, 3):
                pts, A = plant_packet(text, alpha, rng, st)
                for (b, ix, st2, ru) in SETTINGS:
                    if st2 != st: continue
                    for mode in ('common', 'perpanel'):
                        sig = [anchor['sig'][0]] * 9 if mode == 'common' else anchor['sig']
                        cts = []
                        for j in range(9):
                            deck, s = keydeck(sig[j], b, ix)
                            prev = msgs[j][st - 1]
                            ct = encode(pts[j], prev, deck, s, ru)
                            rr, bad = decode(ct, prev, deck, s, ru, A=A)
                            assert rr == pts[j] and bad is None
                            cts.append(ct)
                        # opening-tree reproduction: equalities of the eyes' tree that hold in planted ciphertext
                        held = 0
                        for t, g in EQ[st]:
                            for jj in g[1:]:
                                if cts[jj][:t - st + 1] == cts[g[0]][:t - st + 1]: held += 1
                        distinct = max(len(set(c)) for c in cts)
                        gaps = []
                        for c in cts:
                            last = {}
                            for t, x in enumerate(c):
                                if x in last: gaps.append(t - last[x])
                                last[x] = t
                        res.append(dict(lang=lang, packet=k, set=(b, ix, st, ru), mode=mode, A=A, roundtrip=True,
                                        tree_held=held, tree_total=NEQ[st], max_distinct=distinct, min_gap=min(gaps) if gaps else None))
    return res

if __name__ == '__main__':
    pr = plants()
    summ = collections.defaultdict(list)
    for r in pr: summ[(r['mode'], r['set'][3])].append(r)
    print('PLANTS', len(pr), 'all round trips exact and legal')
    for k, v in sorted(summ.items()):
        print(' ', k, 'tree held mean %.3f' % (sum(r['tree_held'] / r['tree_total'] for r in v) / len(v)),
              'full tree %d/%d' % (sum(r['tree_held'] == r['tree_total'] for r in v), len(v)),
              'max distinct', max(r['max_distinct'] for r in v), 'min gap', min(r['min_gap'] for r in v))
    json.dump(pr, open(os.path.join(OUT, 'plants.json'), 'w'))
    print('time', round(time.time() - t_start, 1))
    T0 = [t for t in TU['tuples'] if t['target'] == 0] + TU['direct']
    TC = [t for t in TU['tuples'] if t['target'] != 0]
    r1 = test1(T0); print('T1 eye', len(r1), round(time.time() - t_start, 1))
    r1s = test1([t for t in TU['tuples'] if t['target'] == 0], shift=1); print('T1 shift', len(r1s), round(time.time() - t_start, 1))
    r1c = test1(TC); print('T1 ctrl', len(r1c), round(time.time() - t_start, 1))
    json.dump(dict(eye=r1, shift=r1s, ctrl=r1c), open(os.path.join(OUT, 'test1.json'), 'w'))
    r2, dup2 = test2(T0); print('T2 eye', len(r2), 'dup', dup2, round(time.time() - t_start, 1))
    r2c, dup2c = test2(TC); print('T2 ctrl', len(r2c), 'dup', dup2c, round(time.time() - t_start, 1))
    json.dump(dict(eye=r2, ctrl=r2c, dup=dup2, dupc=dup2c), open(os.path.join(OUT, 'test2.json'), 'w'))
