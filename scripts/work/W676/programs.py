"""W676. Literal forward rules, deterministic partial inverses and controls."""
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from noita_native_rng import NativeRng

OUT = ROOT / "results/work/W676"
NAMES = "E1 W1 E2 W2 E3 W3 E4 W4 E5".split()
SEED, MOD = 234899046, 2147483647
POSTED = list(map(int, """
70 16 0 74 30 13 49 12 78 60 56 45 11 67 2 62 51 79 40 72 65 47 8 44 35 43
32 14 73 15 19 26 46 28 1 17 38 21 25 53 29 81 23 57 18 24 69 75 55 48 42
59 82 64 66 22 6 9 71 61 31 58 7 52 37 39 3 68 5 54 4 20 10 41
50 80 36 76 63 34 27 77 33
""".split()))
P = " ABCDEFGHIJKLMNOPQRSTUVWXYZ"
Q = P + "ÅÄÖ"
L = Q + Q[1:].lower() + "0123456789.,!?-"
M = L + """'":()/+*"""
ALPHA = dict(A=Q, B=Q, C=P, D=P, E=Q[1:]+" ", F=L, G=M, H=Q,
             I=Q+"0123456789.", J=M)


def draw_source(floor=False):
    rng = NativeRng.__new__(NativeRng)
    rng.state = SEED
    deck = list(range(83))
    for i in range(82, 0, -1):
        if floor:
            j = rng.draw(0, i)
        else:
            rng.state = (16807 * rng.state) % MOD
            j = (i * rng.state + MOD // 2) // MOD
        deck[i], deck[j] = deck[j], deck[i]
    return deck, rng


class Program:
    def __init__(self, mode, m):
        self.mode = mode
        self.alphabet = ALPHA[mode]
        self.d, self.rng = draw_source(mode == 'A')
        d = self.d
        self.header = [d[74+m]]
        self.pos = 0
        if mode == 'A':
            self.header.extend(d[:2])
            self.pos = 1
        elif mode == 'B':
            bag = d[:74]
            for _ in range(2):
                self.header.append(bag.pop(self.r(len(bag))))
            self.pos = d.index(self.header[-1])
        elif mode in 'CD':
            self.faces = [2]*27
            for x in [0, 14]:
                self.header.append(self.emit(x))
        elif mode == 'E':
            self.pos = d.index(66)
            self.header.extend([66, self.emit(13)])
        else:
            self.header.extend([66, 5])
            if mode == 'F':
                d.append(d.pop(d.index(5)))
            if mode in 'GI':
                self.pos = d.index(5)
            if mode == 'H':
                self.prev = 5
            if mode == 'J':
                i = d.index(5)
                d[i], d[82] = d[82], d[i]

    def r(self, n):
        return self.rng.draw(0, n-1)

    def emit(self, x):
        """Forward program. Each argument is one legal alphabet index."""
        mode, d = self.mode, self.d
        if mode in 'ABEGI':
            jump = 1+x
            if mode in 'BG':
                jump = 1 + (x+self.r(82)) % 82
            if mode == 'I':
                jump += 41*self.r(2)
            self.pos = (self.pos+jump) % 83
            return d[self.pos]
        if mode == 'C':
            y = d[27*self.faces[x]+x]
            self.faces[x] = (self.faces[x]+1+self.r(2)) % 3
        elif mode == 'D':
            a, b = 54+x, self.r(56)
            if b >= 54:
                b += 27
            y = d[a]
            d[a], d[b] = d[b], d[a]
        elif mode == 'F':
            y = d.pop(x)
            d.append(y)
        elif mode == 'H':
            for j in range(1, 84):
                self.pos = (self.pos+1) % 83
                if d[self.pos] % 30 == x:
                    self.prev = (self.prev+j) % 83
                    return self.prev
            raise AssertionError('missing letter')
        elif mode == 'J':
            y = d[x]
            d[x], d[82] = d[82], d[x]
            k = self.r(82)
            self.d = d[k:82]+d[:k]+d[82:]
        else:
            raise AssertionError(mode)
        return y

    def read(self, y):
        """Recover the only possible index, then check it by forward emission."""
        i = self.d.index(y)
        mode = self.mode
        if mode in 'ABEGI':
            jump = (i-self.pos) % 83
            if not jump:
                return None, 'zero jump'
            x = jump-1
            if mode in 'BG':
                old = self.rng.state
                x = (x-self.r(82)) % 82
                self.rng.state = old
            if mode == 'I':
                x %= 41
        elif mode == 'C':
            x = i % 27
        elif mode == 'D':
            x = i-54
        elif mode == 'H':
            x = self.d[(self.pos+y-self.prev) % 83] % 30
        else:
            x = i
        if not 0 <= x < len(self.alphabet):
            return None, 'outside alphabet'
        if self.emit(x) != y:
            return None, dict(C='inactive face', H='not nearest', I='wrong bank')[mode]
        return self.alphabet[x], None


def encode(mode, m, text):
    z = Program(mode, m)
    return z.header + [z.emit(z.alphabet.index(c)) for c in text]


def decode(mode, m, wire):
    z = Program(mode, m)
    if wire[:3] != z.header:
        return None, 'frame'
    s = ''
    for y in wire[3:]:
        c, fail = z.read(y)
        if fail:
            return s, fail
        s += c
    return s, None


def prose(lang, alphabet):
    name = dict(en='english_pg5186', fi='finnish_pg7000')[lang]
    path = ROOT / f'data/reference_texts/kalevala_{name}.txt'
    s = path.read_text(encoding="utf-8").upper()
    if 'Ä' not in alphabet:
        s = s.translate(str.maketrans('ÅÄÖ', 'AAO'))
    return re.sub('[^A-ZÅÄÖ]+', ' ', s).strip()


def controls():
    assert draw_source()[0] == POSTED and draw_source()[1].state == 278659395
    for a, n in zip(ALPHA.values(), [30,30,27,27,30,74,82,30,41,82]):
        assert n == len(a) == len(set(a))
    for ws, x, y, vals in [(123456789, 0, 0, [53,965,14867,765]),
                            (1, -3694, 1000, [4,761,78373,19])]:
        z = NativeRng(ws,x,y)
        assert [z.draw(*pair) for pair in [(1,100),(1,1000),(0,100000),(0,1000)]] == vals
    counts = dict(cases=0, letters=0, frame_rejections=0, repeats_rejected=0)
    for mode, alphabet in ALPHA.items():
        books = [prose(k, alphabet) for k in ['en', 'fi']]
        for m in range(9):
            i = 60000 + m*800
            for s in [a[i:i+200] for a in books]+[alphabet+alphabet[::-1], ''.join(c*4 for c in alphabet)]:
                w = encode(mode, m, s)
                assert decode(mode, m, w) == (s,None)
                assert all(a != b for a,b in zip(w[2:],w[3:]))
                counts['cases'] += 1
                counts['letters'] += len(s)
                for k in range(3):
                    v = w.copy()
                    v[k] = (v[k]+1) % 83
                    assert decode(mode,m,v) == (None,'frame')
                    counts['frame_rejections'] += 1
                # Inside payload, no successor may repeat the current label.
                assert decode(mode, m, w[:4]+[w[3]])[0] == s[:1]
                counts['repeats_rejected'] += 1
    return counts


def evaluate(mode, wires):
    frames = [encode(mode,m,'') for m in range(9)]
    ok = [sum(a[k] == b[k] for a,b in zip(frames,wires)) for k in range(3)]
    result = dict(frame=frames, matches=ok, rows={})
    if ok == [9,9,9]:
        for m,(name,w) in enumerate(zip(NAMES,wires)):
            s, why = decode(mode,m,w)
            c = len(s)+3
            assert encode(mode,m,s) == w[:c]
            assert (why is None) == (c == len(w))
            result['rows'][name] = dict(text=s, replay=c, stop=why,
                                       bad=None if why is None else [c,w[c]])
    return result


if __name__ == '__main__':
    t = perf_counter()
    meta = controls()
    print('positive and negative controls', meta, flush=True)
    if sys.argv[1:] == ['test']:
        sys.exit()
    assert sys.argv[1:] == ['eyes']
    raw = (ROOT / 'data/derived/messages.json').read_bytes()
    obj = json.loads(raw)['messages']
    wires = [obj[{'E':'east','W':'west'}[n[0]]+n[1]]['values'] for n in NAMES]
    assert list(map(len,wires)) == [99,103,118,102,137,124,119,120,114]
    runs = {mode:evaluate(mode,wires) for mode in ALPHA}
    stats = dict(controls=meta, source_sha256=sha256(raw).hexdigest(),
                 runs=runs, seconds=perf_counter()-t)
    (OUT/'literal.json').write_text(json.dumps(stats, indent=2, ensure_ascii=False)+'\n')
    for k,v in runs.items():
        print(k, v['matches'], v['frame'] if not v['rows'] else '')
        for n,r in v['rows'].items():
            print(n, repr(r['text']), r['stop'], r['bad'])
    print(stats['seconds'])
