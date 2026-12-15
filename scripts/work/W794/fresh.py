"""Follow-up 2. Independent packet sampler and whole-clock injection rejection."""
import sys
import time
import numpy as np
from base import (TMP, dump, L, LEN, NCLK, A, LANG, DEPTH, rng, gen, packet, validate,
                  audit_ranks, roundtrip, count, EP, EQ, EC, C)
from placement import cost, masks

SIZES = dict(train=200000,cal=499999,own=5000)
# 0 means no earlier parent. All other lengths count body letters.
TREE = [(-1,0),(0,24),(0,24),(0,2),(3,5),(3,5),(4,9),(6,20),(6,20)]
SPLICE = {1:(0,49,[(25,4),(33,4)]),8:(6,42,[(21,4),(28,1),(32,3),(36,2),(41,1)])}
FIRST = [[(i,L.SPRE[i,j]) for i in range(j)] for j in range(9)]
FIRST[1].append((0,49))
BOOKS = {lang:bytes(L.TEXT[lang][0]) for lang in LANG}


def source(g,lang,stats):
    """Substitute linked prefixes directly, independently of W780's component code."""
    book = BOOKS[lang]
    n = len(book)
    draw = g.randrange
    for _ in range(200):
        rows = []
        for j,(p,s) in enumerate(TREE):
            width = LEN[j]-1
            family = SPLICE.get(j)
            prefix = rows[p][:s] if j else b''
            for _ in range(50):
                if family:
                    q,end,edits = family
                    ref = rows[q]
                    sub = bytearray(ref[:end])
                    for c,w in edits:
                        while True:
                            r = draw(n-w)
                            if book[r]!=ref[c-1] and book[r+w-1]!=ref[c+w-2]:
                                break
                        sub[c-1:c+w-1] = book[r:r+w]
                    prefix = bytes(sub)
                r = draw(n-width-1)
                row = prefix+book[r+len(prefix):r+width]
                if all(row[d] != rows[i][d] for i,d in FIRST[j]):
                    rows.append(row)
                    break
                stats[0]+=1
            else:
                break
        else:
            return rows
        stats[1]+=1
    raise RuntimeError('W780 redraw cap')


def samples(g,lang,size,stats):
    buf = b''.join(b''.join(source(g,lang,stats)) for _ in range(size))
    x = np.full((size,9,NCLK),-1,np.int16)
    x[:,PANEL,CLOCK] = np.frombuffer(buf,np.uint8).reshape(size,-1)
    validate(x)
    return x


PANEL,CLOCK = np.array([(j,t) for j,n in enumerate(LEN) for t in range(1,n)]).T


def histories(x,b,m):
    v = b[np.arange(len(x))[:,None,None],x]
    h = np.ones_like(x)
    h[:,:,0] = 0
    for k in range(1,m+1):
        h[:,:,k+1:] += v[:,:,1:-k] << (k-1)
    for k in range(1,m+1):
        h[:,:,k+1:] += 1 << (k-1)
    return h


def injections(g,x,h):
    """One variate per first occurrence. Reject the entire clock on an injection clash."""
    n = len(x)
    # index of first panel having this history and letter
    first = np.empty(x.shape,np.int16)
    first[:,0] = 0
    for j in range(1,9):
        slot = first[:,j]
        slot.fill(j)
        for k in range(j-1,-1,-1):
            np.copyto(slot,k,where=(x[:,j]==x[:,k]) & (h[:,j]==h[:,k]))
    # first is independent of every draw. Rejecting a clock conditions all
    # its distinct inputs on legal assignments, uniformly within each table.
    y = g.integers(82,size=x.shape,dtype=np.int16)
    clash = np.zeros((n,NCLK),bool)
    for j in range(1,9):
        for k in range(j):
            clash |= (h[:,j]==h[:,k]) & (x[:,j]!=x[:,k]) & (y[:,j]==y[:,k]) & (first[:,j]==j) & (first[:,k]==k)
    i,c = np.where(clash)
    while len(i):
        z = g.integers(82,size=(len(i),9),dtype=np.int16)
        y[i,:,c] = z
        hh,ff = h[i,:,c],first[i,:,c]
        bad = np.zeros(len(i),bool)
        for j in range(1,9):
            for k in range(j):
                bad |= (hh[:,j]==hh[:,k]) & (ff[:,j]==j) & (ff[:,k]==k) & (z[:,j]==z[:,k])
        i,c = i[bad],c[bad]
    y = np.take_along_axis(y,first,axis=1)
    y[x<0] = -1
    return y


def one(x,b,m,tg,verify):
    h = histories(x,b,m)
    y = injections(tg,x,h)
    if verify:
        audit_ranks(x[:100],h[:100],b[:100],y[:100],m)
        roundtrip(y[:100])
        assert (h == C['hist'](x,'Hb'+str(m),1,b,b.shape[1])).all()
    rank_masks = masks(y)
    z = cost(rank_masks,m,verify)
    assert (z[...,1] == -1).all()
    matches = b[np.arange(len(x))[:,None],x[:,EP,EC]] == b[np.arange(len(x))[:,None],x[:,EQ,EC]]
    forced = C['count'](C['equal'](x)&C['equal'](h))
    # Keep both masks for independent replay. They fit in signed 32 bits.
    return np.column_stack((count(y),z[...,0].sum(1),matches.sum(1),forced,rank_masks)).astype(np.int32)


def check_source(lang):
    a,b = [0,0],[0,0]
    g1,g2 = rng('replicate',lang),rng('replicate',lang)
    for i in range(1000):
        tx = packet(g1,lang,a)
        assert [bytes(t) for t in tx] == source(g2,lang,b)
    assert a==b
    return a


def run(lang,m,role,n):
    t = time.perf_counter()
    g = rng('large',lang,m,role,'letters')
    bg = gen('large',lang,m,role,'bits')
    tg = gen('large',lang,m,role,'tables')
    stats = [0,0]
    a = np.empty((n,9),np.int32)
    for lo in range(0,n,500):
        size = min(n-lo,500)
        x = samples(g,lang,size,stats)
        b = bg.integers(2,size=(size,A[lang]),dtype=np.int16)
        a[lo:lo+size] = one(x,b,m,tg,lo==0)
        if (lo+size) % 50000==0 or lo+size==n:
            print(lang,m,role,lo+size,round(time.perf_counter()-t,3),flush=True)
    np.save(TMP/f'large-{lang}{m}-{role}.npy',a)
    return dict(n=n,redraws=stats,seconds=time.perf_counter()-t)


if __name__ == '__main__':
    lang = sys.argv[1]
    assert lang in LANG
    t = time.perf_counter()
    result = dict(replayed=check_source(lang),cells={})
    for m in DEPTH:
        result['cells'][m] = {k:run(lang,m,k,n) for k,n in SIZES.items()}
    result['seconds'] = time.perf_counter()-t
    dump('large_'+lang,result)
