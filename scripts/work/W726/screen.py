"""Reproduce the W726 core and comparison tables from the repository root."""
import csv
import time
import sys
from collections import Counter
from inputs726 import OUT, atlas, menu, eye, GROUPS, MODES, traces, dump, heads, w, start, checked
from closure import Trace
from check726 import Replay


def cycle(tr,log,mode,res):
    # Recover a contradictory signed path, without using the potential forest.
    # Return event pairs oriented so the clock terms cancel around the cycle.
    def clock(i):
        return tr.t[i] if mode=='T' else 0
    graph = {}
    for a,b in log[:-1]:
        graph.setdefault(clock(a),[]).append((a,b))
        graph.setdefault(clock(b),[]).append((b,a))
    left,right = log[-1]
    todo = [(clock(right),[(left,right)])]
    seen = set()
    for u,path in todo:
        if u == clock(left):
            assert sum(tr.y[i]-tr.y[j] for i,j in path)%tr.m == res
            return path
        if u not in seen:
            seen.add(u)
            for a,b in graph.get(u,()):
                todo.append((clock(b),path+[(a,b)]))
    raise AssertionError('no certificate')


def run():
    t0 = time.monotonic()
    m = eye()
    at = atlas()
    table = []
    borders = []
    totals = Counter()
    for tag,z,y in traces(m):
        tr = Trace(y,z)
        ref = Replay(y,z)
        for label,which,depths in menu():
            pairs = [p for k in which for p in at[k]]
            p = tr.bind(pairs)
            for mode in MODES:
                first = None
                cert = None
                for d in depths:
                    log = []
                    r,rr,new,edges,ties,nh = tr.solve(p,d,mode,log)
                    bad,n2,v2,q2 = ref.solve(pairs,d,mode)
                    info = tag,mode,label,d
                    assert (bool(r),rr,new)==(bool(bad),n2,v2),info
                    if r:
                        assert first is None
                        path = cycle(tr,log[-1][0],mode,r)
                        assert any(r%p for p in bad)
                        cert = (d,rr,new,r,' '.join(f'{a}-{b}' for a,b in path))
                        totals['conflict'] += 1
                        totals['inverse_necessary'] += int(rr>1)
                        fields = ''.join(str(v) for v in bad)
                    else:
                        assert q2 == ties
                        if first is None:
                            first = (d,edges,ties,edges-ties,nh,new)
                        totals['open'] += 1
                        fields = '-'
                    table.append((*info,r,fields,rr,new,edges,ties,nh))
                if label in GROUPS:
                    borders.append((tag,mode,label,*(first or ('-',)*6),*(cert or ('-',)*5)))
        print(tag,totals,round(time.monotonic()-t0,2),flush=True)
    assert len(table)==21456
    for name,data,header in [
            ('cells',table,'trace k set d residual badFields round inverse edges ties hist'),
            ('borders',borders,'trace k set first edges ties checks hist inverse last round added residual cycle')]:
        path = OUT/(name+'.tsv')
        with path.open('w') as f:
            wr = csv.writer(f,delimiter='\t',lineterminator='\n')
            wr.writerow(header.split())
            wr.writerows(data)
        assert path.stat().st_size < 2**20
    dump('screen.json',dict(totals,seconds=round(time.monotonic()-t0,3)))


def null():
    t0 = time.monotonic()
    m = eye()
    at = atlas()
    out = []
    for i,deck in enumerate(heads()):
        for rule in w.YRULES:
            z = start(rule)
            tag = 'rnd.'+'.'.join(rule)
            if z==1 and deck[0]==66:
                out.extend((i,tag[4:],mode,k,'invalid',-1,-1) for mode in MODES for k in GROUPS)
                continue
            y = checked(deck,rule,m)
            tr = Trace(y,z)
            for k,which in GROUPS.items():
                p = tr.bind([pair for n in which for pair in at[n]])
                for mode in MODES:
                    found = []
                    for d in range(35):
                        r,_,_,edges,ties,_ = tr.solve(p,d,mode)
                        if not r:
                            found.append((d,edges,ties))
                    assert not found or len(found)==35-found[0][0]
                    out.append((i,tag[4:],mode,k,*(found[0] if found else (35,-1,-1))))
        if i%10==0:
            print(i,round(time.monotonic()-t0,3),flush=True)
    with (OUT/'heads.tsv').open('w') as f:
        wr = csv.writer(f,delimiter='\t',lineterminator='\n')
        wr.writerow('head rule k set first edges ties'.split())
        wr.writerows(out)
    dump('heads.json',{'n':len(out),'seconds':round(time.monotonic()-t0,3)})


if __name__=='__main__':
    {'main':run,'heads':null}[sys.argv[1]]()
