"""Distance certificates. Three cost models, no paths retained."""
import json
import subprocess
import time
from shared import GEN, IDS, L, OUT, book, cell, packets, rng, save, traces, validate_deal
from constraints import masks


def scalar(text, rows, binary='align'):
    # Shift byte codes into printable, whitespace-free ASCII on the pipe.
    blob = [bytes(j+65 for j in text).decode(), str(len(rows))]
    blob += [' '.join(map(str, [len(row)]+row)) for row in rows]
    res = subprocess.run([str(GEN/binary)], input='\n'.join(blob)+'\n',
                         capture_output=True, text=True, check=True)
    data = [list(map(int, row.split())) for row in res.stdout.splitlines()]
    assert len(rows) == len(data)
    ans = []
    for row, vals in zip(rows, data):
        n = len(row)
        assert len(vals)==3*n
        ans.append([vals[i*n:i*n+n] for i in range(3)])
    return ans, float(res.stderr)


class Locations:
    def __init__(self, x):
        bits = [bytearray((len(x)+8)//8) for _ in range(30)]
        for i,j in enumerate(x,1):
            bits[j][i//8] |= 1 << (i%8)
        self.at = [int.from_bytes(b,'little') for b in bits]
        self.full = (1 << (len(x)+1))-1

    def layers(self, support, mode):
        # Bit j means the current prefix can end just after text[:j].
        # Roll in increasing cost, not by minimizing scalar cells.
        legal = [sum(self.at[a] for a in letters) for letters in support]
        N = len(support)
        best = [None]*N
        prev = [0]*(N+1)
        for k in range(N+1):
            layer = [self.full]
            for i, ok in enumerate(legal):
                cur = (layer[i] << 1) & ok
                if k:
                    cur |= (prev[i] << 1) & self.full
                    if mode:
                        cur |= prev[i] | ((prev[i+1] << 1) & self.full)
                if mode==2 and 29 in support[i]:
                    cur |= layer[i]
                layer.append(cur)
                if cur and best[i] is None:
                    best[i] = k
            if layer[-1]:
                assert None not in best
                return best
            prev = layer
        raise AssertionError('no alignment')


def reference(text, support, mode):
    # Exhaust every substring and every alignment of retained position
    # subsets in order. Intended for tiny sources only.
    from itertools import combinations
    x = text.replace(b'\x1d', b'') if mode==2 else text
    res = []
    for n in range(1,len(support)+1):
        best = n
        for i in range(len(x)+1):
            for j in range(i,len(x)+1):
                m = j-i
                for a in range(min(m,n)+1):
                    if mode==0 and not (a==m==n):
                        continue
                    for p in combinations(range(n),a):
                        lost = sum(not(mode==2 and 29 in support[t]) for t in range(n) if t not in p)
                        for q in combinations(range(i,j),a):
                            cost = lost+m-a+sum(x[b] not in support[t] for t,b in zip(p,q))
                            best = min(cost,best)
        res.append(best)
    return res


def indices(text):
    return Locations(text), Locations(text.replace(b'\x1d', b''))


def cert(idx, support):
    return [idx[m==2].layers(support,m) for m in range(3)]


def supports(c, y):
    M = masks(c)
    primary = [sum(1 << j for j,v in enumerate(M[val]) if v & ((1 << (30+(t==0)))-1))
               for t,val in enumerate(y)]
    alt = [{j for j,k in enumerate(c.C) if any(q[k] == val for q in c.Q[:30+(t==0)])}
           for t,val in enumerate(y)]
    assert primary == [sum(1<<j for j in a) for a in alt]
    return primary,alt


def controls():
    r = rng('alignment')
    for _ in range(40):
        text = bytes(r.choices([0,1,29], k=5))
        s = [set(r.sample([0,1,2,29],r.randint(1,4))) for _ in range(4)]
        got,_ = scalar(text, [[sum(1<<j for j in a) for a in s]])
        assert got[0] == cert(indices(text),s) == [reference(text,s,m) for m in range(3)]
    for cid in IDS:
        c = cell(cid)
        text = bytes(r.choices(range(30), k=64))
        y = L.emit_y(c,30,r.sample(range(30),30),c.tape,text)
        ms,s = supports(c,y)
        for change in (False,True):
            source = bytearray(text)
            if change:
                for t in r.sample(range(64),6):
                    source[t] = next(j for j in range(30) if j not in s[t])
            got,_ = scalar(source,[ms])
            assert got[0] == cert(indices(source),s)
            h,l,p = (a[-1] for a in got[0])
            assert 0 <= p <= l <= h == 6*change


if __name__ == '__main__':
    validate_deal()
    controls()
    print('alignment controls passed',flush=True)
    start = time.process_time()
    text = book()
    idx = indices(text)
    prior = {(r['tag'],r['cid']):r for r in json.loads((OUT/'screen.json').read_text())['rows']}
    rows, scalar_cpu = [], 0
    for tag,w,decks in packets():
        cases = []
        for cid in IDS:
            c = cell(cid,decks)
            ys,ev = traces(c,w)
            assert ev == prior[tag,cid]['events']
            if ys is None:
                continue
            for p,n in [(0,24),(6,20)]:
                ms,s = supports(c,ys[p][:64])
                cases.append((cid,p,n,ms,s))
        values,elapsed = scalar(text,[x[3] for x in cases])
        scalar_cpu += elapsed
        for (cid,p,n,ms,s),ans in zip(cases,values):
            assert cert(idx,s)==ans
            assert all(pcost <= l <= h for h,l,pcost in zip(*ans))
            rows.append(dict(tag=tag,cid=cid,panel=p,HLP=[[a[t-1] for a in ans] for t in [n,40,64]]))
            assert max(scalar_cpu,time.process_time()-start)<1500
        print(tag,scalar_cpu,time.process_time()-start,flush=True)
    save('bounds',dict(tiny=40,plants=24,scalar_cpu=scalar_cpu,bitset_cpu=time.process_time()-start,rows=rows))
