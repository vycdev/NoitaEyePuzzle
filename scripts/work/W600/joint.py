"""Follow-up B. G absolute plus conditional ranks for each score and shuffle law."""
from functools import lru_cache
import hashlib
import time
import prose as p


def build(tables):
    pooled,pos,neg = [t['FI'] for t in tables]
    @lru_cache(maxsize=400000)
    def edge(history,head):
        a,b = 0,0
        for q in p.j.base.quads(p.j.base.ranks(history+head)):
            a += round(10**9*p.j.running.term(q,29,pooled))
            b += round(10**9*(p.j.running.term(q,29,pos)-p.j.running.term(q,29,neg)))
        return a,b

    def score(packet):
        u,v = 0,0
        for words in packet:
            h = ''
            for w in words:
                a,b = edge(h,w[:3])
                u += a
                v += b
                h = w[-3:] if len(w)>=3 else (h+w)[-3:]
        return u,v
    return score


def trial(i,v,score,tables):
    rng = p.seed('joint',i)
    _,cuts = p.draw(v,rng)
    packets = [[w for w,a,b in cuts],p.j.permute(cuts,rng),p.pairs(cuts,rng)]
    means = [p.g.scores(z,'FI',tables)[2] for z in packets]
    vals = list(map(score,packets))
    alt = [(words,a,b) for words,(_,a,b) in zip(packets[1],cuts)]
    refs = [[score(f(c,rng)) for _ in range(199)]
            for f,c in [(p.j.permute,cuts),(p.pairs,cuts),(p.pairs,alt)]]
    result = []
    for k,target in enumerate(vals):
        ranks = [1+sum(y[u]>=target[u] for y in group)
                 for group in (refs[0],refs[2 if k==1 else 1]) for u in (0,1)]
        result.append([means[k],*ranks])
    return [result,hashlib.sha256(str([vals,*refs]).encode()).hexdigest()]


def calls(rows):
    return [[sum((r[a][k]>=p.CUT if k==0 else r[a][k]<=10) for r,_ in rows)
             for a in range(3)] for k in range(5)]


if __name__=='__main__':
    t = time.monotonic()
    v = p.source()
    _,tables = p.train()
    score = build(tables)
    rows = []
    for part in range(8):
        chunk = [trial(i,v,score,tables) for i in range(256*part,256*(part+1))]
        rows.extend(chunk)
        p.save('joint'+str(part),chunk)
        print(part,time.monotonic()-t,flush=True)
    p.save('joint',dict(calls=calls(rows),seconds=time.monotonic()-t))
    print(calls(rows))
