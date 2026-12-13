"""First-use invariant and alphabets that attain the maximum ambiguity."""
from draws import *
from collections import defaultdict
import time


def discover(row):
    seen=[]
    left=list(range(82))
    for t,z in enumerate(row,1):
        if z>=len(seen):
            seen.append((t,left.pop(z-len(seen))))
    return seen


def partition(d):
    cl=defaultdict(list)
    for k,v in d.items():
        cl[v].append(k)
    return sorted(cl.values())


def analyze(w):
    rows=running.ranks(w)
    first=[discover(b) for b in rows]
    labels={v for panel in first for _,v in panel}
    dec={}
    for a,b in running.PAIRS:
        text=[running.restore(r,(a,b)) for r in rows]
        for body,f in zip(text,first):
            assert [(t,(x+a)%82) for t,x in enumerate(body,1) if x not in body[:t-1]]==f
        assert audit.forward([[0]+body for body in text],(a,b,0))==w
        dec[a,b]=b''.join(map(bytes,text))
    report=dict(count=len(labels),low=min(labels),high=max(labels),classes=partition(dec))
    for n in (26,29):
        allowed=[a for a in range(1,9) if all((v-a)%82<n for v in labels)]
        keys=[k for k in dec if max(dec[k])<n]
        assert keys==[(a,b) for a in allowed for b in range(1,9)]
        # First use pins the only possible shift between two solutions.
        norm=partition({(a,b):bytes(x+a for x in dec[a,b]) for a,b in keys})
        predicted=partition({(a,b):(b-a)%9 for a,b in keys})
        for group in predicted:
            assert any(set(group)<=set(actual) for actual in norm)
        report[str(n)]=dict(a=allowed,legal=len(keys),mod_shift=norm,exact=norm==predicted)
    return report


def main():
    start=time.process_time()
    cases=generate(sources()[0],'development',False)
    walk=[[(66+i)%83 for i in range(n)] for n in LENGTHS]
    # Repeat rank 8 and inject rank 22 at the last tick of panel 2.
    ranks=[[8]+[0]*(n-2) for n in LENGTHS]
    ranks[1][-1]=22
    maximal=[[66] for _ in LENGTHS]
    for r,w in zip(ranks,maximal):
        for t,z in enumerate(r,1):
            w.append(audit.CHART[w[-1]][(z+17*t)%82])
    packet_shape(maximal)
    out={}
    for name,w in [('walk',walk),('maximal',maximal)]+[
            (f'{i}-{j}',v['wire']) for i,c in enumerate(cases) for j,v in enumerate([c]+c['twins'])]:
        r=out[name]=analyze(w)
        print(name,r['count'],r['low'],r['high'],len(r['classes']),
              [(r[n]['a'],len(r[n]['mod_shift']),r[n]['exact']) for n in ['26','29']])
    assert len(out['maximal']['classes'])==8 and out['maximal']['26']['legal']==64
    write(OUT/'support.json',dict(data=out,cpu=time.process_time()-start))


if __name__=='__main__':
    main()
