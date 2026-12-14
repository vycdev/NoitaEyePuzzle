"""Position-independent fragment lengths and exact minimum piece lower bounds."""
import json
import time
from itertools import product
from shared import IDS, L, OUT, book, cell, packets, rng, save, traces, validate_deal
from align import indices, supports, scalar


def check(index, support, space):
    # Offset bits in the union of both possible directions are represented
    # separately. Shift only by one supplied character per consumed clock.
    at = [sum(index.at[a] for a in ok) for ok in support]
    spans = []
    for t in range(len(support)):
        here = index.full
        n = 0
        for i in range(t,len(support)):
            advanced = (here << 1) & at[i]
            here = here | advanced if space and 29 in support[i] else advanced
            if not here:
                break
            n += 1
        spans.append(n)
    return spans


def replay(idx, support):
    a,b = idx
    f = check(a[0],support,False)
    r = check(b[0],support,False)
    p = check(a[1],support,True)
    q = check(b[1],support,True)
    return [f, list(map(max,f,r)), list(map(max,p,q))]


def pieces(span, n):
    # Every shorter prefix of a supported fragment is supported.
    work = [0]+[n+1]*n
    for i in range(n):
        for j in range(i+1,min(n,i+span[i])+1):
            work[j] = min(work[j],work[i]+1)
    # Independent interval reachability, one layer per extra fragment.
    last = 0
    for k in range(1,n+1):
        reach = max(i+span[i] for i in range(last+1))
        if reach==last:
            assert work[n]>n
            return None
        if reach>=n:
            assert work[n]==k
            return k
        last = reach
    raise AssertionError


def brute(x, support, mode):
    all_text = [x] if mode==0 else [x,x[::-1]]
    if mode==2:
        all_text = [a.replace(b'\x1d',b'') for a in all_text]
    result = []
    for i in range(len(support)):
        n = 0
        for j in range(i+1,len(support)+1):
            # Enumerate literal tiny strings, independently of the book.
            strings = [bytes(w) for w in product(*support[i:j])]
            if mode==2:
                strings = [w.replace(b'\x1d',b'') for w in strings]
            if any(w in s for s in all_text for w in strings):
                n = j-i
        result.append(n)
    return result


def controls():
    r = rng('pieces')
    for _ in range(64):
        x = bytes(r.choices([0,1,29],k=7))
        support = [set(r.sample([0,1,2,29], r.randint(1,3))) for _ in range(6)]
        masks = [sum(1<<j for j in a) for a in support]
        values,_ = scalar(x,[masks],'pieces')
        assert values[0] == replay((indices(x),indices(x[::-1])),support)
        assert values[0] == [brute(x,support,m) for m in range(3)]
        for span in values[0]:
            pieces(span,6)
    for cid in IDS:
        c = cell(cid)
        text = bytes(r.choices(range(30),k=103))
        y = L.emit_y(c,30,r.sample(range(30),30),c.tape,text)
        ms,s = supports(c,y)
        for i,source in enumerate([text[12:76],text[12:76][::-1],text[12:76][::-1].replace(b'\x1d',b'')]):
            vals,_ = scalar(source,[ms],'pieces')
            assert vals[0] == replay((indices(source),indices(source[::-1])),s)
            assert vals[0][i][12] >= 64


if __name__ == '__main__':
    validate_deal()
    controls()
    print('piece controls passed',flush=True)
    t0 = time.process_time()
    text = book()
    idx = indices(text),indices(text[::-1])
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
            for p in (0,6):
                ms,s = supports(c,ys[p])
                cases.append((cid,p,ms,s))
        values,elapsed = scalar(text,[x[2] for x in cases],'pieces')
        scalar_cpu += elapsed
        for (cid,p,ms,s),ans in zip(cases,values):
            assert replay(idx,s)==ans
            assert all(i<=j<=k for i,j,k in zip(*ans))
            rows.append(dict(tag=tag,cid=cid,panel=p,n=len(s),
                             longest=[max(a) for a in ans],parts=[pieces(a,64) for a in ans],
                             prefix=[a[0] for a in ans]))
            assert max(scalar_cpu,time.process_time()-t0)<1500
        print(tag,scalar_cpu,time.process_time()-t0,flush=True)
    save('pieces',dict(tiny=64,plants=36,scalar_cpu=scalar_cpu,bitset_cpu=time.process_time()-t0,rows=rows))
