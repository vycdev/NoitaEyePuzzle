"""One-sided W657 M test. Run with python3 -B from repository root."""
import hashlib
import itertools as it
import json
import random
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, 'scripts/work/W520')
import screen as base

P = base.P
OUT = Path('results/work/W657')


def rng(arm, replicate):
    key = f'W657|{arm}|{replicate}'.encode()
    return random.Random(int.from_bytes(hashlib.sha256(key).digest(), 'big'))


def inputs():
    raw = base.inputs()
    free = base.design(raw)[0]
    alphabet = sorted(set(it.chain.from_iterable(raw.values())))
    bodies = {p: [alphabet.index(x) for x in raw[p]] for p in P}
    spans = {}
    for p in P:
        spans[p] = []
        for _, g in it.groupby(enumerate(free[p]), lambda z: z[1]-z[0]):
            cells = [i for _, i in g]
            spans[p].append((cells[0], cells[-1]+1))

    # Inverse weave: assign each individual physical cell to a slot.
    rows = json.loads(Path('data/derived/messages.json').read_text())['messages']
    for p in P:
        msg = rows[{'W':'west','E':'east'}[p[0]] + p[1]]
        cells = {}
        for r, line in enumerate(msg['rows']):
            for c, digit in enumerate(line):
                side, place = (((0,0),(0,1),(1,2)), ((0,2),(1,1),(1,0)))[r%2][c%3]
                key = (r//2, c//3, side, place)
                assert key not in cells
                cells[key] = digit
        digits = [cells[k] for k in sorted(cells)]
        wire = [int(''.join(map(str, digits[i:i+3])), 5) for i in range(0,len(digits),3)]
        assert wire == msg['values'] and wire[1:] == raw[p]
        intervals = [(0,24)]
        for row in base.A:
            intervals.extend(tuple(v) for q,v in zip(row['bodies'],row['coordinates']) if p == q)
        gaps, end = [], 0
        for a,b in sorted(intervals):
            if a > end:
                gaps.append((end,a))
            end = max(end,b)
        if end < len(raw[p]):
            gaps.append((end,len(raw[p])))
        assert gaps == spans[p]
    return bodies, free, spans


def bits(x):
    m = 0
    for v in x:
        m |= 1 << v
    return m


def score(x, runs):
    masks = [bits(x[a:b]) for a,b in runs if b-a >= 5]
    return sum(bin(u & v).count('1')**2 for u,v in it.combinations(masks,2))


def replay(x, runs):
    # Every ordered rank pair contributes once per pair of runs containing it.
    pairs = Counter()
    for a,b in runs:
        if b-a >= 5:
            s = set(x[a:b])
            pairs.update(it.product(s,repeat=2))
    return sum(k*(k-1)//2 for k in pairs.values())


def tiny():
    cases = []
    runs = [(1,6),(7,12)]
    for pool in ['0011223344','0011223456']:
        hist = Counter()
        def visit(w, remains):
            if len(w)==6:
                if w[-1]==1:
                    return
                w = w+[1]
            if not remains:
                if w[-1]!=2:
                    v = score(w,runs)
                    assert v == replay(w,runs)
                    hist[v] += 1
                return
            for c in set(remains)-{w[-1]}:
                j = remains.index(c)
                visit(w+[c],remains[:j]+remains[j+1:])
        visit([0],list(map(int,pool)))
        assert len(hist)>1 and hist[max(hist)]>1
        cases.append(dict(pool=pool,hist=dict(hist),inclusive={
            s:sum(n for v,n in hist.items() if v>=s) for s in hist}))
    return cases


class Test:
    def __init__(self):
        self.body,self.free,self.runs = inputs()
        self.active = [p for p in P if sum(b-a>=5 for a,b in self.runs[p])>=2]
        self.moves = [(p,i,j) for p in self.active for i,j in it.combinations(self.free[p],2)]
        self.tries = Counter()

    def draw(self,r):
        packet = {}
        for p in P:
            x = self.body[p].copy()
            pool = [x[i] for i in self.free[p]]
            while True:
                self.tries[p] += 1
                r.shuffle(pool)
                for i,v in zip(self.free[p],pool):
                    x[i] = v
                if base.legal(x):
                    break
            packet[p] = x
        return packet

    def tally(self,packet):
        values = {}
        for p in P:
            x = packet[p]
            v = score(x,self.runs[p])
            assert v == replay(x,self.runs[p])
            values[p] = v
        return values

    def plant(self,packet,r):
        vals = self.tally(packet)
        history = []
        for t in range(10000):
            p,i,j = r.choice(self.moves)
            x = packet[p]
            x[i],x[j] = x[j],x[i]
            v = score(x,self.runs[p])
            if v>vals[p] and base.legal(x):
                history.append((t,p,i,j,v))
                vals[p] = v
            else:
                x[i],x[j] = x[j],x[i]
        for p,x in packet.items():
            assert Counter(x)==Counter(self.body[p]) and base.legal(x)
            assert all(x[i]==v for i,v in enumerate(self.body[p]) if i not in self.free[p])
        assert vals == self.tally(packet)
        return history

    def trial(self,arm,case):
        packet = self.body if arm=='eyes' else self.draw(rng(arm,case))
        start = self.tally(packet)
        history = self.plant(packet,rng('swaps',case)) if arm=='positive' else []
        vals = self.tally(packet)
        target = sum(vals.values())
        n = 999 if arm=='eyes' else 199
        hist = Counter()
        minus = {p:Counter() for p in P}
        for j in range(n):
            other = self.tally(self.draw(rng(f'{arm}-{case}-ref',j)))
            total = sum(other.values())
            hist[total] += 1
            if arm=='eyes':
                for p in P:
                    minus[p][total-other[p]] += 1
        ge = sum(k for v,k in hist.items() if v>=target)
        row = dict(case=case,start=start,terms=vals,history=history,score=target,
                   ties=hist[target],ge=ge,n=n,p=(ge+1)/(n+1),call=20*(ge+1)<=n+1,hist=hist)
        if arm=='eyes':
            row['minus'] = {p:dict(score=target-vals[p],ge=sum(k for v,k in h.items()
                                  if v>=target-vals[p]),hist=h) for p,h in minus.items()}
        return row

    def detail(self):
        out = {}
        for p,x in self.body.items():
            runs = self.runs[p]
            info = []
            for (a,b),(c,d) in it.combinations([t for t in runs if t[1]-t[0]>=5],2):
                s,t = set(x[a:b]),set(x[c:d])
                absent = 83-len(s)-len(t)+len(s&t)
                assert absent == len(set(range(83))-s-t)
                info.append(dict(sizes=[len(s),len(t)],common=sorted(s&t),absent=absent))
            out[p] = dict(runs=runs,pairs=info)
        return out


if __name__ == '__main__':
    tic = time.monotonic()
    report = dict(tiny=tiny())
    test = Test()
    report['moves'] = len(test.moves)
    for arm in ['positive','negative']:
        rows = [test.trial(arm,i) for i in range(24)]
        report[arm] = rows
        print(arm,sum(r['call'] for r in rows),flush=True)
    report['eyes'] = test.trial('eyes',0)
    report['detail'] = test.detail()
    report['attempts'] = test.tries
    report['seconds'] = time.monotonic()-tic
    print(report['detail'],report['eyes']['score'],report['eyes']['p'],report['seconds'])
    (OUT/'screen.json').write_text(json.dumps(report,indent=1)+'\n')
