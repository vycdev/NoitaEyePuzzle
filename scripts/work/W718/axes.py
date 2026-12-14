"""One-dimensional exact coverage via a streaming cutoff and reachable depths."""

from fractions import Fraction as F
import json

from base import A, P, S, OUT, Budget, save
from audit import SIZES

KEYS = ['free','hold22','hold82']


def segments(blocks):
    summary = {}
    for j,key in enumerate(KEYS):
        for k in SIZES:
            out = []
            for start,end,depths in blocks:
                if depths[j] < k:
                    continue
                if out and out[-1][1]==start:
                    out[-1][1]=end
                else:
                    out.append([start,end])
            total = sum((y-x for x,y in out),F(0))
            summary[key+':'+str(k)] = dict(intervals=[[str(x),str(y)] for x,y in out],
                         length=str(total),decimal=float(total))
    return summary


def build(axis,height):
    entries = []
    inv = pow(A,-1,P)
    x = S
    for _ in range(height):
        q,r = divmod(82*x,P)
        entries.append((q,min(F(1),F(P-r,x if axis=='a' else P))))
        x = x*inv%P
    cuts = sorted({t for q,t in entries}|{F(0),F(1)})
    lookup = {t:i for i,t in enumerate(cuts)}
    return [(v,lookup[t]) for v,t in entries],cuts


def walk(word,start,stop):
    waiting = (0,0,0)
    live = {}
    best = [0,0,0]
    order = list(range(83))
    old = [-1]*83
    for i,(base,cut) in enumerate(word):
        j = base+(cut<=start)
        if start<cut<stop:
            stop = cut
        order.remove(j)
        order.append(j)
        live.pop(old[j],None)
        if waiting:
            live[i] = waiting
        old[j] = i
        z,y,w = order[0],order[1],order[2]
        live.pop(old[z],None)
        if i-4096 in live:
            raise TimeoutError('row limit')
        if not live:
            return stop,tuple(best),i+1
        e,d = old[w],old[y]
        waiting = None
        if e not in live and d not in live:
            continue
        lo,hi = live.get(e,(-1,-1,-1)),live.get(d,(-1,-1,-1))
        a = max(lo[0],hi[0])
        b = lo[1] if z==22 or y==22 else hi[1]
        c = lo[2] if z==82 or y==82 else hi[2]
        row = [a,b,c]
        # At a common predecessor only the greatest depth matters. The
        # shorter suffixes have already been witnessed, regardless of ties.
        for r,v in enumerate(row):
            if v>=0:
                row[r] += 1
                if row[r]>best[r]:
                    best[r]=row[r]
        if best[0]==82 and best[1]==82 and best[2]==82:
            return stop,tuple(best),i+1
        if max(row)>=0:
            waiting = tuple(v if v<82 else -1 for v in row)
            if max(waiting)<0:
                waiting = None
    raise TimeoutError('stream span')


def axis_run(axis,b):
    word,cuts = build(axis,40000)
    start = steps = height = 0
    blocks = []
    # Constant holds are a subset of free holds. A reached depth
    # cap is final for that component, others continue from live states.
    while start < len(cuts)-1:
        end,best,used = walk(word,start,len(cuts)-1)
        assert end>start and best[0]>=max(best[1:])
        blocks.append((cuts[start],cuts[end],best))
        steps += used
        height = max(height,used)
        start = end
        b.check(1)
        if len(blocks)%1000==0:
            print(axis,len(blocks),float(cuts[end]),b.report(),flush=True)
    data = segments(blocks)
    print(axis,len(blocks),steps,height,{k:(len(v['intervals']),v['decimal']) for k,v in data.items()},b.report(),flush=True)
    return dict(blocks=len(blocks),steps=steps,horizon=height,coverage=data)


def run():
    b = Budget()
    ref = json.loads((OUT/'limits.json').read_text())
    assert [h for h in range(83) if (int(ref['masks'][-1],16)>>h)&1]==[22,82]
    out = {axis:axis_run(axis,b) for axis in ['b','a']}
    save('axes',dict(results=out,resources=b.report()))


if __name__ == '__main__':
    run()
