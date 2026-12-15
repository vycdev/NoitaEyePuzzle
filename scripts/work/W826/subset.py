"""Compress the first-split and width bounds. One mask bit per panel."""
from collections import Counter
import json
from time import process_time
from model import I, OUT, eyes, prepare, cells, split, save, base
from widths import unbounded

NONE = 255
ALL = 511


def obstruction(c,ys):
    """First failed split only. A surviving restriction gets no credit."""
    ok,events = eyes.split_check_table(c,ys)
    assert not ok
    event = events[-1]
    t = event['t']
    panel = [base.PANELS.index(p) for p in event['panels']]
    bad = [NONE]*512
    for s in range(1,512):
        ranks = {ys[i][t] for i in panel if s>>i&1}
        if not any(ranks.issubset(c.F[r]) for r in range(c.A+(t==0))):
            bad[s] = t+c.frame
    return bad


def combine(vectors):
    # For one vector, deleting the earliest failure yields the largest
    # subfamily that could need a later clock. Record this chain only.
    bound = [0]*512
    for vector in vectors:
        m = ALL
        for i in sorted(range(9),key=vector.__getitem__):
            bound[m] = max(bound[m],vector[i])
            m ^= 1<<i
    # Any subset can require at least as many observations as a superset.
    for s in range(ALL,0,-1):
        for i in range(9):
            if s>>i&1:
                k = s^(1<<i)
                bound[k] = max(bound[k],bound[s])
    return bound


def widths(c,ys):
    vectors = set()
    for u in range(c.A):
        for v in range(c.A):
            stop = []
            for seq in ys:
                K = unbounded(c,seq,u,v,0)
                table = [unbounded(c,seq,u,v,m) for m in range(1,K)]+[K]
                assert max(table)<len(seq)
                stop.append(table)
            for i in range(max(map(len,stop))):
                vectors.add(tuple(c.frame+(row[i] if i<len(row) else row[-1]) for row in stop))
    return combine(vectors)


def score(tag,w,decks):
    saved = json.loads((OUT/(tag+'.json')).read_text())
    reference = json.loads((OUT/('width_eyes.json' if tag=='eyes' else 'width_R0.json')).read_text())
    single = {row['id']:row['max_t'] for row in reference['records'][tag]['cells']}
    bound = [0]*512
    parts = []
    for c in cells(decks):
        ys,rec = split(c,w,tag=='eyes')
        assert rec==saved['splits'][c.cid]
        if ys is None:
            assert all(p[c.frame]==c.B[0] for p in w)
            cuts = [c.frame]*512
        elif rec['status']=='split':
            cuts = obstruction(c,ys)
        else:
            cuts = widths(c,ys)
            assert all(cuts[1<<i]==t+c.frame for i,t in enumerate(single[c.cid]))
        assert cuts[ALL]!=NONE
        bound = list(map(max,bound,cuts))
        parts.append(cuts)
    best = min((bin(m).count('1'),t,m) for m,t in enumerate(bound) if m and t!=NONE)
    n,t,m = best
    assert all(bound[s]>=bound[s|1<<i] for s in range(1,512) for i in range(9))
    return dict(n=n,end=t,mask=m,all_end=bound[ALL],panels=[p for i,p in enumerate(base.PANELS) if m>>i&1],
                menu=bound[1:],per_cell=[q[m] for q in parts],valid=sum(x<NONE for x in bound[1:]))


if __name__=='__main__':
    prepare(True)
    examples = [[(i*j+3*j)%17+1 for i in range(9)] for j in range(1,16)]
    assert combine(examples)[1:]==[max(min(q[j] for j in range(9) if s>>j&1) for q in examples)
                                   for s in range(1,512)]
    out = {}
    for tag,w,decks in I.packets():
        tic = process_time()
        out[tag] = r = score(tag,w,decks)
        r['cpu'] = process_time()-tic
        print(tag,r['panels'],r['end'],r['all_end'],r['valid'],r['cpu'],flush=True)
    save('subset',out)
