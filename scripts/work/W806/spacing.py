"""Both ends may grow by one FI30 letter or a space."""
import ctypes as C
from collections import Counter
from functools import lru_cache
import time
from inputs806 import (TMP, eyes, packets, slots, rng, source, save)
from screen import indexed_pairs, signature, LIMIT
from practice import exercise, check

lib = C.CDLL(str(TMP/'spacing.so'))
lib.expand.argtypes = [C.c_int,C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_void_p,
                       C.c_void_p,C.c_int,C.c_void_p,C.c_double]
lib.expand.restype = C.c_int


def order(wire,sizes,p):
    # This heuristic affects only traversal order. Price each partial
    # interval by a polynomial in the number of cards that own spaces.
    @lru_cache(None)
    def cost(i,j):
        if j==i:
            return 0,()
        poly = [1.]
        for k in Counter(wire[i:j]).values():
            q = p**(k-1)
            poly = [a*q+b for a,b in zip(poly+[0],[0]+poly)][:sizes[29]+1]
        a,L = cost(i+1,j)
        b,R = cost(i,j-1)
        return sum(poly)+min(a,b), L+(i,) if a<b else R+(j-1,)
    est,seq = cost(0,len(wire))
    for k in range(1,len(seq)+1):
        assert len(set(seq[:k])) == k == max(seq[:k])-min(seq[:k])+1
    return bytes(seq)


def expand(data,wire,sizes,r,seconds=1499,limit=4000000,expected=None):
    if r:
        data,wire = data[::-1],wire[::-1]
    n = len(wire)
    results = (C.c_uint64*(2*limit))()
    stats = (C.c_uint64*(n+1))()
    path = order(wire,sizes,.12 if r else .085)
    start = time.process_time()
    count = lib.expand(r,len(data),n,bytes(sizes),data,wire,path,results,limit,stats,seconds)
    printout = dict(spans=list(path),work=list(stats),cpu=time.process_time()-start,hits=count)
    if count<0:
        raise TimeoutError(printout)
    if expected is not None:
        assert any(results[2*j] == expected[0] and results[2*j+1] == expected[1] for j in range(count))
        return {expected},printout
    pairs = {(results[2*j],results[2*j+1]) for j in range(count)}
    assert len(pairs)==count
    return pairs,printout


def recover(data,n,i,mask):
    src = iter(data[i:i+n])
    return bytes(29 if mask>>j&1 else next(src) for j in range(n))


def tiny(sizes):
    r = rng('space-small')
    tot = 0
    for _ in range(70):
        n = r.randrange(2,10)
        data = bytes(r.choices([0,2,7,9,13,16], k=14))
        wire = bytes(r.choices(range(r.randrange(2,n+2)),k=n))
        good = set()
        for mask in range(1<<n):
            for i in range(len(data)-n+bin(mask).count('1')+1):
                t = recover(data,n,i,mask)
                by = {v:x for v,x in zip(wire,t)}
                if all(by[v]==x for v,x in zip(wire,t)) and all(m<=sizes[x] for x,m in Counter(by.values()).items()):
                    good.add((i,mask))
                tot += 1
        for route in (0,1):
            assert good == expand(data,wire,sizes,route,limit=10000)[0]
    return tot


def main():
    before = time.monotonic()
    data,starts,sizes,_ = source()
    cases = exercise(data,starts,sizes)[1]
    controls = tiny(sizes)
    planted = 0
    for events,g,s,mode,k in cases:
        if k>=6:
            continue
        for w,t in events:
            # 18-event injections including both edge offsets.
            n = 18
            src = t[:n].replace(b'\x1d',b'')
            mask = sum((x==29)<<i for i,x in enumerate(t[:n]))
            for r in (0,1):
                assert (0,mask) in expand(src,w[:n],sizes,r,expected=(0,mask))[0]
            planted += 1
    print('checks',controls,planted,flush=True)
    data = data.replace(b'\x1d',b'')
    rows,decks,_ = eyes()
    wires = tuple(bytes(rows[k][3:65]) for k in (0,6))
    shape = signature(wires,-1)
    aliases = 0
    for _,rr,dd in packets(rows,decks):
        for B,s in dd.values():
            for f in (1,3):
                pair = tuple(t[3-f:3-f+62] for t in slots(rr,B,f)[0])
                assert signature(pair,-1)==shape
                aliases += 1
    receipts = []
    hits = []
    spent = [0.,0.]
    for w in wires:
        audit = []
        answers = None
        for r in range(2):
            start = time.process_time()
            match,cert = expand(data,w,sizes,r,1490-spent[r])
            if r:
                assert answers==match
            else:
                answers=match
            audit.append(cert)
            spent[r] += time.process_time()-start
            print('side',len(hits),r,len(match),sum(cert['work']),spent,flush=True)
        strings = Counter(recover(data,len(w),i,mask) for i,mask in sorted(answers))
        for t in strings:
            assert check(sizes,[(w,t)],-1,0,'free',True)=='ok'
        hits.append(strings)
        receipts.append(dict(distinct=len(strings),weighted=sum(strings.values()),routes=audit))
    support = []
    for r in range(2):
        tried = 0
        ok = {}
        for a,b in indexed_pairs(wires,hits,r):
            tried += 1
            if tried>LIMIT:
                raise TimeoutError('joins')
            if check(sizes,list(zip(wires,(a,b))),-1,0,'free')=='ok':
                ok[a,b]=hits[0][a]*hits[1][b]
        support.append((tried,ok))
    assert support[0]==support[1]
    result = dict(controls=controls,planted=planted,letters=len(data),aliases=aliases,
                  receipts=receipts,tested=tried,survive=[len(ok),sum(ok.values())],
                  route_cpu=spent,wall=time.monotonic()-before)
    print('result',tried,result['survive'],spent)
    save('spacing.json',result)


if __name__ == '__main__':
    main()
