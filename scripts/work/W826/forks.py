"""Batch 47. Compare SD list removal with a jump over the omitted slot."""
from collections import Counter
from statistics import median
from time import process_time
from model import L, base, sd, prepare, original, ranks, rng, save, DEPTHS


def walk(c,seq,m,a,u,v,b):
    deck = c.B
    pos = deck.index(5) if c.frame==3 else 0
    out = []
    for t,j in enumerate(seq):
        h = sum(b[x]<<i for i,x in enumerate(reversed(seq[max(0,t-m):t])))
        r = (c.d[t]+u*h+v)%c.A if t else a
        y = c.F[r][j]
        pos = y+int(pos<=y)
        out.append(deck[pos])
    return out


def trials(lang,k):
    ids = [cid for cid,setting in enumerate(L.CELLS) if setting[2]==lang]
    book = base.book(lang)
    r = rng('forks',lang,k)
    def draw(n):
        i = r.randrange(len(book)+1-n)
        return L.text_letters(c,book[i:i+n])
    for i in range(2000):
        c = original(ids[i%len(ids)])
        m = DEPTHS[(i//len(ids))%3]
        a,u,v = r.randrange(c.A+1),r.randrange(1,c.A),r.randrange(c.A)
        b = [r.randrange(2) for _ in range(c.A)]
        left = draw(64)
        right = left[:]
        while True:
            edit = draw(k)
            if all(x!=y for x,y in zip(edit,left[20:])): break
        right[20:20+k] = edit
        same = all(b[x]==b[y] for x,y in zip(edit,left[20:]))
        w,ys = [],[]
        for s in (left,right):
            y = ranks(c,s,m,a,u,v,b)
            g = sd.enc_sd(c.B,y,c.frame,[base.C0[0],66,5][:c.frame])[c.frame:]
            assert g == walk(c,s,m,a,u,v,b)
            w.append(g)
            ys.append(y)
        assert ys[0][20+k+m:]==ys[1][20+k+m:]
        if same: assert ys[0][20+k:]==ys[1][20+k:]
        assert w[0][:20]==w[1][:20] and w[0][20]!=w[1][20]
        diff = [int(x!=y) for x,y in zip(w[0][20:],w[1][20:])]
        first = next((t for t in range(41) if sum(diff[t:t+4])==0),40)
        last,run = 0,0
        for t,q in enumerate(diff):
            if q: last,run = t+1,0
            else: run += 1
            if run==4: break
        assert first==(min(last,40) if run==4 else 40)
        yield m,first,same


def stats(trials):
    xs = [x for m,x,s in trials]
    return dict(n=len(xs),median=median(xs),short=sum(x<=4 for x in xs),
                hist=dict(Counter(xs)),same=sum(s for m,x,s in trials),
                same_short=sum(s and x<=4 for m,x,s in trials))


if __name__=='__main__':
    prepare()
    start = process_time()
    rows = []
    for lang in base.LANGS:
        for k in range(1,5):
            data = list(trials(lang,k))
            rows.append(dict(language=lang,k=k,total=stats(data),
                             by_m={m:stats([q for q in data if q[0]==m]) for m in DEPTHS}))
            print(lang,k,rows[-1]['total'],flush=True)
    save('forks',dict(cpu=process_time()-start,rows=rows))
