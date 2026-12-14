"""W697 library: poro pre-2014 rounded Park-Miller with an optional singleton (i = 0) draw on every shuffle,
W675's continuous-stream shared constructor, transposition banks, and two independent decoders."""
import json, os, csv

P, G = 2147483647, 16807
S0 = 234899046
H82 = 278659395            # state after the 82-draw deal
H83 = 1914101305           # state after the singleton (83-draw deal), W686
C0 = [50, 80, 36, 76, 63, 34, 27, 77, 33]
NAMES = 'east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
LABELS = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
LENS = [99, 103, 118, 102, 137, 124, 119, 120, 114]
I83 = list(range(83))
SCALE = 4.656612875e-10    # poro's double constant
HERE = os.path.dirname(os.path.abspath(__file__))


class Stream:
    """Park-Miller stream. mode 'poro': Schrage step, Random(0,i) = (int)(i * s * 4.656612875e-10 + 0.5) in doubles.
    mode 'exact': Random(0,i) = floor((i*s + floor(p/2)) / p). Every draw is logged as (state, bound, result)."""
    def __init__(self, state, mode='poro', log=True):
        self.s = state; self.mode = mode; self.n = 0
        self.log = [] if log else None

    def rand(self, i):                     # Random(0, i), inclusive
        s = self.s
        hi = s // 127773; lo = s - hi * 127773
        s = 16807 * lo - 2836 * hi
        if s <= 0: s += 2147483647
        self.s = s; self.n += 1
        if self.mode == 'poro':
            j = int(float(i) * (float(s) * SCALE) + 0.5)
        else:
            j = (i * s + P // 2) // P
        if self.log is not None: self.log.append((s, i, j))
        return j

    def shuffle(self, items, low):
        a = list(items)
        for i in range(len(a) - 1, low - 1, -1):
            j = self.rand(i)
            a[i], a[j] = a[j], a[i]
        return a


def deal(mode, singleton):
    st = Stream(S0, mode)
    d = st.shuffle(I83, 0 if singleton else 1)
    return d, st


def shared(st, A, C, mixed, low):
    """W675 legal.py shared(): readers, optional class shuffle, per-class images/rest. low = shuffle loop bound."""
    read = st.shuffle(I83, low)[:A]
    classes = [a % C for a in range(A)]
    if mixed:
        classes = st.shuffle(classes, low)
    bank = []
    for cl in range(C):
        forbidden = {x for x, c in zip(read, classes) if c == cl}
        images = st.shuffle([i for i in I83 if i not in forbidden], low)[:A]
        rest = st.shuffle([i for i in I83 if i not in images], low)
        action = dict(zip(read, images))
        action.update(zip((x for x in I83 if x not in read), rest))
        bank.append([action[i] for i in I83])
    return read, [bank[c] for c in classes]


def transposed(st, read, base, m, cap=10000, stats=None):
    """Per reader in generated order: m transpositions x=R(0..82), y=R(0..81) lifted past x, applied in order to a
    copy of base; redraw the whole product until read[a] is outside q(readers). Returns actions or None (cap)."""
    acts = []
    rs = set(read)
    for a, p in enumerate(read):
        for attempt in range(cap):
            q = list(base)
            for _ in range(m):
                x = st.rand(82); y = st.rand(81)
                if y >= x: y += 1
                q[x], q[y] = q[y], q[x]
            if all(q[t] != p for t in read):
                break
            if stats is not None:
                stats['rejections'] += 1
                stats.setdefault('first_reject', (a, attempt, list(q)))
        else:
            return None
        acts.append(q)
    return acts


VARIANTS = {               # name: (singleton on deal, singleton on later lists)
    'V1_all': (True, True),
    'V2_deal_only': (True, False),
    'V3_later_only': (False, True),
    'V0_none_control': (False, False),
}
MS = [1, 2, 4, 8, 16, 32]


def build_banks(mode, variant, start_state=None, stats=None):
    """All 22 banks per A for one variant. Each bank is built from a fresh copy of the cursor after the deal
    (as W675's legal.py creates a fresh Draws per bank). Returns list of dicts."""
    sd, sl = VARIANTS[variant]
    if start_state is None:
        d, st = deal(mode, sd)
        cursor = st.s
    else:
        cursor = start_state
    low = 0 if sl else 1
    out = []
    for A in (27, 30):
        for mixed in (False, True):
            for C in (1, 2, 3, 5, A):
                st = Stream(cursor, mode)
                read, qs = shared(st, A, C, mixed, low)
                out.append(dict(A=A, mixed=mixed, kind='full' if C == A else 'class%d' % C, m=0, read=read, qs=qs,
                                draws=st.n, log=st.log, start=cursor))
            for m in MS:
                st = Stream(cursor, mode)
                read, qs = shared(st, A, 1, mixed, low)
                nb = st.n
                lst = dict(rejections=0)
                acts = transposed(st, read, qs[0], m, stats=lst)
                out.append(dict(A=A, mixed=mixed, kind='swap%d' % m, m=m, read=read, qs=acts, draws=st.n,
                                base_draws=nb, log=st.log, start=cursor, rejections=lst['rejections'],
                                first_reject=lst.get('first_reject'), capped=acts is None))
    return out


def certify(b):
    read, qs = b['read'], b['qs']
    A = b['A']
    assert len(set(read)) == A == len(qs)
    for q in qs:
        assert sorted(q) == I83
    pairs = 0
    for a in range(A):
        for bb in range(A):
            assert qs[a][read[bb]] != read[a]
            pairs += 1
    return pairs


def messages():
    js = json.load(open(os.path.join(HERE, 'messages.json'), encoding='utf-8'))['messages']
    data = [js[n]['values'] for n in NAMES]
    obj = {}
    with open(os.path.join(HERE, 'trigrams.csv'), newline='') as f:
        for row in csv.DictReader(f):
            v = obj.setdefault(row['message'], [])
            assert int(row['index']) == len(v)
            val = int(row['digits_base5'], 5)
            assert val == int(row['value'])
            v.append(val)
    assert [obj[n] for n in NAMES] == data
    assert [len(x) for x in data] == LENS
    assert [x[0] for x in data] == C0
    return data


def decode_phys(D, read, qs, ct):
    """Physical deck: emit at reader, gather new[j] = old[q[j]]. Returns letter list (stops at first failure)."""
    deck = list(D); ri = {r: a for a, r in enumerate(read)}
    out = []
    for c in ct:
        slot = deck.index(c)
        a = ri.get(slot)
        if a is None:
            return out, False
        out.append(a)
        q = qs[a]
        deck = [deck[q[j]] for j in range(83)]
    return out, True


def decode_inv(D, read, qs, ct):
    """Independent route: card -> slot map; card at old slot r moves to qinv[r]."""
    pos = [0] * 83
    for j, c in enumerate(D): pos[c] = j
    rset = [-1] * 83
    for a, r in enumerate(read): rset[r] = a
    qinv = []
    for q in qs:
        v = [0] * 83
        for j, k in enumerate(q): v[k] = j
        qinv.append(v)
    out = []
    for c in ct:
        a = rset[pos[c]]
        if a < 0:
            return out, False
        out.append(a)
        v = qinv[a]
        pos = [v[x] for x in pos]
    return out, True


def encode(D, read, qs, pt):
    deck = list(D); out = []
    for a in pt:
        out.append(deck[read[a]])
        q = qs[a]
        deck = [deck[q[j]] for j in range(83)]
    return out


BOOKS = {27: ['ABCDEFGHIJKLMNOPQRSTUVWXYZ ', ' ABCDEFGHIJKLMNOPQRSTUVWXYZ'],
         30: ['ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ ', ' ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ']}


def prose(path, letters):
    t = open(path, encoding='utf-8', errors='replace').read().upper()
    out = []; sp = True
    for ch in t:
        if ch in letters:
            out.append(ch); sp = False
        elif not sp:
            out.append(' '); sp = True
    return ''.join(out)
