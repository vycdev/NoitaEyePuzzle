"""Exact number of unavoidable erasures with a free selector.

Bit i is candidate excerpt i. Costs of every pair are screened in parallel.
Route A adds penalties to individual loss. Route B maximizes the joint vote count.
"""
from collections import Counter
import ctypes as C
import time

from inputs806 import (TMP, eyes, packets, slots, rng, source, save)
from screen import signature, LIMIT
from practice import exercise, layouts

lib = C.CDLL(str(TMP/'cost.so'))
lib.optimum.argtypes = [C.c_void_p,C.c_int,C.c_void_p,C.c_void_p,C.c_int]
lib.optimum.restype = C.c_int


def assign(sizes,w,t):
    return lib.optimum(bytes(sizes),len(sizes),w,t,len(w))


def positions(w):
    return {v:[i for i,c in enumerate(w) if c==v] for v in set(w)}


def conflicts(w,t):
    score = 0
    for indices in positions(w).values():
        score += len(indices)-max(Counter(t[i] for i in indices).values())
    return score


def transpose(values,nbits):
    cols = [bytearray((len(values)+7)//8) for _ in range(nbits)]
    for i,k in enumerate(values):
        for j,c in enumerate(cols):
            if k>>j&1:
                c[i//8] |= 1<<(i%8)
    return [int.from_bytes(c,'little') for c in cols]


def add(cols):
    # Carry-save sum of bit masks.
    result = []
    while cols:
        carry = []
        while len(cols)>=3:
            a = cols.pop()
            b = cols.pop()
            c = cols.pop()
            d = a^b
            carry.append((a&b)|(c&d))
            cols.append(d^c)
        if len(cols)==2:
            a,b = cols
            carry.append(a&b)
            result.append(a^b)
        else:
            result.append(cols[0])
        cols = carry
    return result


def accumulate(total,addend):
    carry = 0
    for j in range(len(total)):
        q = addend[j] if j<len(addend) else 0
        left = total[j]
        total[j] = left^q^carry
        carry = (left&q)|(carry&(left^q))
    assert carry==0 and not any(addend[len(total):])
    return total


def minrow(cols,mask,high):
    # Select lexicographically on the bit planes.
    value = 0
    for bit in reversed(cols):
        preferred = mask & (bit if high else ~bit)
        if preferred:
            mask = preferred
        value = value*2+int(bool(preferred)==bool(high))
    return value,mask


def at_most(cols,target,mask):
    if target<0:
        return 0
    if target >= (1<<len(cols))-1:
        return mask
    good = mask
    for j,b in enumerate(cols):
        if target>>j&1:
            good |= mask ^ b
        else:
            good &= mask ^ b
    return good


class Scores:
    def __init__(self,wires,strings,alphabet,high):
        self.high = high
        self.left,self.right = map(positions,wires)
        self.w0,self.w1 = wires
        self.n = len(self.w0)+len(self.w1)
        self.mask = (1<<len(strings))-1
        self.table = {}
        # For each right card build bitsets for (max votes - x votes) <= d.
        values = [0]*len(strings)
        for v,indices in self.right.items():
            shared = v in self.left
            cols = [[bytearray((len(strings)+7)//8) for _ in range(alphabet)] for _ in indices]
            by_max = [bytearray((len(strings)+7)//8) for _ in range(len(indices)+1)]
            for j,text in enumerate(strings):
                if len(indices)==1:
                    peak = 1
                    if shared:
                        cols[0][text[indices[0]]][j>>3] |= 1<<(j&7)
                else:
                    hist = Counter(text[i] for i in indices)
                    peak = max(hist.values())
                    if shared:
                        bit = 1<<(j&7)
                        by_max[peak][j>>3] |= bit
                        for x,k in hist.items():
                            cols[peak-k][x][j>>3] |= bit
                values[j] += peak if high else len(indices)-peak
            if shared:
                ge = [[0]*alphabet]
                for d in range(len(indices)):
                    all_x = int.from_bytes(by_max[d],'little')
                    ge.append([ge[-1][x] | all_x | int.from_bytes(c,'little')
                               for x,c in enumerate(cols[d])])
                self.table[v] = ge[1:]
        self.base = transpose(values,self.n.bit_length())
        self.separate = [len(self.w1)-k if high else k for k in values]

    def row(self,text):
        extra = 0
        votes = []
        for v,idx in self.left.items():
            ge = self.table.get(v)
            if len(idx)==1:
                maximum = 1
                if ge is not None:
                    votes.append(ge[0][text[idx[0]]])
            else:
                hist = Counter(text[i] for i in idx)
                maximum = max(hist.values())
                if ge is not None:
                    for threshold in range(1,maximum+1):
                        hit = 0
                        for x,k in hist.items():
                            d = k-threshold
                            if d>=len(ge):
                                hit = self.mask
                                break
                            if d>=0:
                                hit |= ge[d][x]
                        votes.append(hit)
            if self.high:
                if ge is None:
                    extra += maximum
            else:
                extra += len(idx)-maximum
        # A gain of k votes equals k threshold hits. A loss is the
        # complement in the maximum number of additional votes.
        if not self.high:
            votes = [self.mask^u for u in votes]
        cols = accumulate(self.base.copy(),add(votes))
        return extra,cols

    def minimum(self,text):
        extra,cols = self.row(text)
        v,mask = minrow(cols,self.mask,self.high)
        return (self.n-v-extra if self.high else v+extra),mask

    def candidates(self,text,bound):
        extra,cols = self.row(text)
        if self.high:
            good = self.mask ^ at_most(cols,self.n-extra-bound-1,self.mask)
        else:
            good = at_most(cols,bound-extra,self.mask)
        while good:
            bit = good & -good
            j = bit.bit_length()-1
            q = extra+sum((1<<i) for i,col in enumerate(cols) if col & bit)
            yield (self.n-q if self.high else q),j
            good ^= bit


def solve(wires,groups,sizes,r,ceiling=None,verbose=False):
    before = time.process_time()
    if r:
        wires = wires[::-1]
    w = b''.join(wires)
    texts = list(groups)
    index = Scores(wires,texts,len(sizes),r)
    if verbose:
        print('index',r,len(texts),time.process_time()-before,flush=True)
    minima = []
    best = len(w)+1
    least = None
    for i,t in enumerate(texts):
        v,mask = index.minimum(t)
        minima.append(v)
        if v<best:
            best = v
            least = i,(mask&-mask).bit_length()-1
        if verbose and i%20000==0:
            print('row',r,i,best,time.process_time()-before,flush=True)
        if i%1000==0 and time.process_time()-before>700:
            raise TimeoutError('row budget')
    i,j = least
    cap = assign(sizes,w,texts[i]+texts[j]) if ceiling is None else ceiling
    hits = {}
    loose = {}
    tests = 0
    for i in sorted(range(len(texts)),key=minima.__getitem__):
        if minima[i]>cap:
            break
        for v,j in index.candidates(texts[i],cap):
            if v>cap:
                continue
            tests += 1
            if tests>LIMIT:
                raise TimeoutError('pairs')
            a,b = texts[i],texts[j]
            token = (j,i) if r else (i,j)
            count = groups[a]*groups[b]
            cost = assign(sizes,w,a+b)
            assert cost>=v
            if v==best:
                loose[token]=count
            if cost<cap:
                hits.clear()
                cap = cost
            if cost==cap:
                hits[token]=count
        if time.process_time()-before>730:
            raise TimeoutError('matching budget')
    assert hits and loose
    summary = dict(unlimited=best,named=cap,
                   n_unlimited=[len(loose),sum(loose.values())],
                   n_named=[len(hits),sum(hits.values())],
                   separate_min=min(index.separate),scanned=tests,
                   min_hist=Counter(minima),cpu=time.process_time()-before)
    return summary,(loose,hits)


def controls(sizes,cases):
    R = rng('mismatch')
    tiny = 0
    for m in ((2,1,1),(1,2,2),(2,2,2)):
        books = list(layouts(m))
        for _ in range(25):
            wires = tuple(bytes(R.choices(range(sum(m)),k=7)) for _ in range(2))
            w = b''.join(wires)
            groups = Counter(bytes(R.choices(range(3),k=7)) for _ in range(10))
            texts = list(groups)
            tables = [Scores(wires,texts,3,r) for r in (0,1)]
            for a in texts:
                exact = {}
                for j,b in enumerate(texts):
                    t = a+b
                    exact[j] = conflicts(w,t)
                    actual = min(sum(book[v]!=x for v,x in zip(w,t)) for book in books)
                    assert actual==assign(m,w,t)
                    tiny += 1
                for tab in tables:
                    assert tab.minimum(a)[0]==min(exact.values())
                    for limit in range(0,15,2):
                        assert {j:v for v,j in tab.candidates(a,limit)}=={j:v for j,v in exact.items() if v<=limit}
            c,hit = solve(wires,groups,m,0)
            assert solve(wires,groups,m,1,c['named'])[1]==hit
    planted = 0
    for events,g,s,mode,k in cases:
        if k>=6:
            continue
        w = b''.join(a for a,_ in events)
        text = b''.join(b for _,b in events)
        for edits in (0,1,2,4,8,16,32):
            t = bytearray(text)
            for i in R.sample(range(128),edits):
                t[i] = (t[i]+R.randint(1,29))%30
            assert conflicts(w,t)<=assign(sizes,w,bytes(t))<=edits
            planted += 1
    return [tiny,planted]


def main():
    before = time.monotonic()
    data,starts,sizes,_ = source()
    cases = exercise(data,starts,sizes)[1]
    checks = controls(sizes,cases)
    print('control',checks,flush=True)
    rows,decks,_ = eyes()
    out = {}
    groups = Counter(data[i:i+64] for i in starts)
    for f in (1,3):
        wires,g = slots(rows,list(range(83)),f)
        for _,rr,dd in packets(rows,decks):
            for B,s in dd.values():
                assert signature(*slots(rr,B,f)) == signature(wires,g)
        a,h = solve(wires,groups,sizes,0,verbose=True)
        print(f,a,flush=True)
        b,k = solve(wires,groups,sizes,1,a['named'],True)
        assert k==h
        for field in ('unlimited','named','n_unlimited','n_named'):
            assert a[field]==b[field]
        print(f,b,flush=True)
        out[f]=[a,b]
    save('cost.json',dict(controls=checks,cells=out,wall=time.monotonic()-before))


if __name__ == '__main__':
    main()
