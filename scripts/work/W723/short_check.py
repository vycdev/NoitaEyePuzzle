"""Verify the finite suffix obstruction with direct threshold tests."""
from collections import Counter
import subprocess
import time
from boundary import GEN,save,H,P,G,S
from verify import ph


def readers():
    states=[S*pow(G,-d,P)%P for d in range(H+1)]
    tape=[0]
    for d in range(1,H+1):
        for j in range(1,min(82,d)+1):
            if 2*(83-j)*states[d-j]<P:
                tape.append(83-j)
                break
        else:
            tape.append(0)
    return tape


def verify(c,sets,cut,tape):
    assert (1<<tape[c]) in sets[c]
    rows=[]
    # Absolute test: infer every way a proposal can end at this
    # distance, without using the reverse edges from short.cpp.
    largest=max(sets)
    if cut is not None:
        # The cap means no exclusion claim. Check a concrete reachable
        # suffix, and replay the direct small-frontier coverage below.
        horizon=min(cut-1,1456)
    else:
        horizon=H
    transitions=0
    for d in sorted(sets):
        if d>horizon:
            break
        for f in sets[d]:
            accepted=[]
            rejected=[]
            for h in range(1,c+1):
                u=d+h
                if u>horizon:
                    break
                x=tape[u]
                if f&(1<<x):
                    continue
                required=[]
                if x and h==83-x:
                    rejected.append(u)
                    required.append(f)
                if h==c:
                    accepted.append([u,x])
                    required.append(f|(1<<x) if x else f)
                for target in required:
                    assert u in sets and any((m&target)==m for m in sets[u])
                    transitions+=1
            if cut is None:
                rows.append(dict(d=d,reader=tape[d],F=[i for i in range(1,83) if f&(1<<i)],
                                 accept_or_zero=accepted,abort=rejected))
    f=sets[largest][0]
    absent={i for i in range(1,83) if f&(1<<i)}
    seed=S*pow(G,-largest,P)%P
    initial=set(range(1,83))-absent
    seen=initial.copy()
    # Full shuffles to infer readers, only advancing to abort on duplicates.
    x=seed
    remaining=largest
    trace=[]
    while remaining>0:
        swaps,y=ph.swap_tape(x,c)
        v=ph.apply(swaps).index(0)
        if v in seen:
            step=next(k+1 for k,(_,j) in enumerate(swaps) if j==0)
            x=x*pow(G,step,P)%P
            label='abort'
        else:
            x=y
            step=c
            if v:
                seen.add(v)
            label='keep' if v else 'zero'
        trace.append([label,v,step])
        remaining-=step
    assert x==S and remaining==0 and trace[-1][0]=='keep' and len(seen)==82
    support=sorted({v for _,v,_ in trace if v})
    return dict(cost=c,cap=cut,checked_horizon=horizon,transitions=transitions,
                final_distance=largest,full_certificate=rows,witness_missing=sorted(absent),
                witness_trace=trace,distinct=support)


def main():
    before=time.perf_counter()
    path=GEN/'frontier.txt'
    with path.open('w') as stream:
        subprocess.run([GEN/'short'],input=str(S*pow(G,-H,P)%P)+'\n',text=True,stdout=stream,check=True)
    tape=readers()
    results={}
    counts=Counter()
    small={82:{},83:{}}
    caps={}
    last={}
    for line in path.open():
        if line.startswith('cap'):
            _,c,d,k=line.split()
            caps[int(c)]=int(d)
            continue
        c,d,hi,lo=map(int,line.split())
        v=hi<<64|lo
        counts[c]+=1
        if d<=1456:
            small[c].setdefault(d,[]).append(v)
        last[c]=(d,v)
    for c in (82,83):
        entries=small[c]
        if c in caps:
            d,v=last[c]
            entries.setdefault(d,[v])
        elif last[c][0]>1456:
            for line in path.open():
                if line.startswith(str(c)+' '):
                    _,d,hi,lo=map(int,line.split())
                    if d>1456:
                        entries.setdefault(d,[]).append(hi<<64|lo)
        r=verify(c,entries,caps.get(c),tape)
        print(c,len(r['distinct']),r['transitions'],r['cap'],r['final_distance'],r['full_certificate'])
        results[c]=r
    save('suffix',dict(results=results,states=counts,seconds=time.perf_counter()-before))


if __name__=='__main__':
    main()
