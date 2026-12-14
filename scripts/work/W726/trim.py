"""Follow-up 3. Two existing trim conventions and a full uniform-trim profile."""
import csv
import json
from pathlib import Path
import time
from inputs726 import w, OUT, atlas, GROUPS, MODES, eye, traces, dump
from closure import Trace
from check726 import Replay
from extend import boundary, surplus

TIES = Path('results/schedprice_2027_20261128/TIES.json')


def trimmed(at,k):
    return {i:a[k:-k] if i<=18 and k else a for i,a in at.items()}


def union(at,name='H'):
    return set(e for i in GROUPS[name] for e in at[i])


def repair(at):
    ties = json.loads(TIES.read_text())
    def expand(w):
        a,c,b,u,n = w
        return [((a,c+j+1),(b,u+j+1)) for j in range(n)]
    by_coords = {tuple(p):i for i,p in at.items()}
    revised = {}
    for orig,short in zip(ties['original_windows'],ties['trim_windows'],strict=True):
        i = by_coords[tuple(expand(orig))]
        revised[i] = expand(short)
        assert revised[i] and set(revised[i])<=set(at[i][4:-4])
    revised.update({i:at[i] for i in (19,20)})
    assert set(revised)==set(at)
    assert union(revised)=={((i,t+1),(j,u+1)) for (i,t),(j,u) in ties['trim_edges']}
    assert [len(union(a)) for a in [at,trimmed(at,4),revised]]==[365,269,246]
    return revised


def run():
    t0 = time.monotonic()
    at = atlas()
    fix = repair(at)
    jobs = []
    for k,data in [(str(k),trimmed(at,k)) for k in range(1,13)]+[('repair',fix)]:
        for name in GROUPS:
            jobs.append((k,name,sorted(union(data,name))))
    for i in range(1,19):
        jobs.append((f'drop{i}','HR',sorted(union(fix|{i:[]},'HR'))))
    out = []
    for tag,z,y in traces(eye()):
        tr = Trace(y,z)
        ref = Replay(y,z)
        for k,name,pairs in jobs:
            p = tr.bind(pairs)
            for mode in MODES:
                first = boundary(tr.nclock,lambda d:tr.solve(p,d,mode)[0])
                geom = boundary(tr.nclock,lambda d:surplus(tr,p,d,mode))
                assert first<=tr.nclock
                r = 0
                for d in (first-1,first):
                    if d<0:
                        continue
                    a,i,v,e,t,h = tr.solve(p,d,mode)
                    bad,ii,vv,tt = ref.solve(pairs,d,mode)
                    assert bool(a)==bool(bad)==(d<first)
                    assert (i,v)==(ii,vv) and (a or t==tt)
                    r = a or r
                out.append((k,tag,mode,name,len(pairs),first,geom,e,t,h,v,r))
        print(tag,round(time.monotonic()-t0,2),flush=True)
    with (OUT/'trim.tsv').open('w') as f:
        wr = csv.writer(f,delimiter='\t',lineterminator='\n')
        wr.writerow('trim trace k set pairs first forest edges ties hist inverse prevResidual'.split())
        wr.writerows(out)
    dump('trim.json',{'n':len(out),'seconds':round(time.monotonic()-t0,3)})


if __name__=='__main__':
    run()
