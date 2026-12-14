"""Fresh rejection-sampled packets conditional on joint split eligibility."""
from functools import lru_cache
import time
from shared import IDS, L, base, book, cell, rng, save, traces, validate_deal
from screen import Source, run_cell
from frontier import last

# One representative per outgoing edge of every branch in the prefix tree.
BRANCH = [(1,(0,)),(3,(0,3)),(6,(3,4,5)),(10,(4,6)),(21,(6,7,8)),(25,(0,1,2))]


@lru_cache(None)
def options():
    result = []
    for cid in IDS:
        c = cell(cid)
        ok = [sum(1<<r for r in range(31) if c.D[r][v]>=0) for v in range(82)]
        result.append((c.frame,base.STARTS[c.start][0],ok))
    return result


def eligible(raw,decks,p):
    pos = {}
    for name,b in decks.items():
        rank = [None]*83
        for i,g in enumerate(b):
            rank[g]=i
        if rank[p[raw[0][1]]]==0:
            return False
        pos[name]=rank
    for f,name,ok in options():
        idx = pos[name]
        for c,panels in BRANCH:
            if c<f:
                continue
            possible = (1 << (30+(c==f)))-1
            for i in panels:
                prev = idx[p[raw[i][c-1]]] if c>1 else 0
                cur = idx[p[raw[i][c]]]
                possible &= ok[cur-(cur>prev)]
            if not possible:
                return False
    return True


def accepted(raw,mode):
    r = rng('conditional',mode)
    seen = 0
    for k in range(1,100001):
        p = list(range(83))
        decks = base.decks()
        if mode=='R':
            r.shuffle(p)
        else:
            slots = r.sample(range(74),74)
            decks = {n:tuple(b[j] for j in slots)+b[74:] for n,b in decks.items()}
        ok = eligible(raw,decks,p)
        if ok or k<=20:
            w = [[x[0]]+[p[g] for g in x[1:]] for x in raw]
            check = True
            for cid in IDS:
                obs,ev = traces(cell(cid,decks),w)
                if obs is None or any(n==0 for _,_,n in ev):
                    check = False
                    break
            assert ok==check
        if ok:
            yield mode+str(seen),k,w,decks
            seen += 1
            if seen==8:
                return
    raise RuntimeError('UNKNOWN: rejection sampling cap')


def main():
    start = time.process_time()
    validate_deal()
    raw = L.eye_wires()
    src = Source(book())
    timer = [0.,0.]
    rows = []
    for mode in 'RH':
        for name,draw,w,decks in accepted(raw,mode):
            for cid in IDS:
                c = cell(cid,decks)
                ys,ev = traces(c,w)
                assert ys is not None and all(e[-1] for e in ev)
                pair = [ys[p][:64] for p in (0,6)]
                wires = [w[0],w[6]]
                main = run_cell(c,src,pair,wires,timer)
                frontier = last(c,src,pair,wires,main['prefixAW'])
                rows.append(dict(mode=name,draw=draw,cid=cid,events=ev,
                                 main=main,frontier=frontier))
                assert time.process_time()-start<1500
            print(name,draw,time.process_time()-start,flush=True)
    save('conditional',dict(rows=rows,scans=timer,cpu=time.process_time()-start))


if __name__=='__main__':
    main()
