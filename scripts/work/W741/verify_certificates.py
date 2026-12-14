"""Read-only replay of saved window choices, not a search for witnesses.

Use the independently enumerated support list, order permutations as in
certify.py, then check only the indicated failure with the forward solver.
"""
from perturb import inputs
from stops import *
from itertools import permutations


def verify():
    receipt=json.loads((OUT/'certificates.json').read_text())
    windows,supports,_=inputs()
    W=slices(eyes())
    lengths=json.loads((OUT/'stops.json').read_text())
    start=time.monotonic()
    process=time.process_time()
    seen=set()
    lines=[];totals=[];counts=[]
    for text,record in receipt['stops'].items():
        k=int(text)
        B=load.deck(k)[0]
        sizes=lengths['rows'][k-9][1]
        conflicts={i:tuple(w[:L]) for i,((_,_,w),L) in enumerate(zip(W,sizes)) if L>0}
        assert list(conflicts.values())==windows[k-9]
        codes=iter(record['windows'])
        test=[];total=0
        # The certificate order is first cardinality, then lexicographic
        # support, then lexicographic fixed-point-free relabeling.
        ip=[B.index(i) for i in range(83)]
        for key in sorted(supports[k-9][-1],key=lambda t:(len(t),t)):
            for perm in permutations(key):
                if any(x==y for x,y in zip(key,perm)):continue
                idx=ord(next(codes))-33
                row=conflicts[idx]
                inv=ip[:]
                for x,y in zip(key,perm):inv[y]=ip[x]
                q=tuple(inv[c] for c in row)
                assert any(c in key for c in row)
                if q not in seen:
                    test.append(q)
                    seen.add(q)
                total+=1
        assert next(codes,None) is None
        totals.append(total)
        lines.append(' '.join(map(str,[len(test)]+[v for q in test for v in [len(q)]+list(q)])))
        counts.append(len(test))
    trials,t=run('verify_certificates',lines)
    assert len(trials)==74 and all(r[0]==n and r[1]<=CAP for r,n in zip(trials,counts))
    assert sum(totals)==155776
    print(dict(cases=sum(totals),unique=len(seen),maxnodes=max(r[1] for r in trials),
               nodes=sum(r[1] for r in trials),wall=time.monotonic()-start,
               cpu=time.process_time()-process+t['cpu']))


if __name__=='__main__':verify()
