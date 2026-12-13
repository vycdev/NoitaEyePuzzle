"""Alternate high-dose literal decision calculation. No use of held baselines."""
import runpy
tools=runpy.run_path('scripts/work/W619/replay.py')
draws,score,seed,PAIRS,L,OUT=[tools[name] for name in 'draws score seed PAIRS L OUT'.split()]
from literal import dictionary
from random import Random
import sys,time,json

def verify(lang):
    start=time.monotonic()
    outcomes=[]
    rows,vocab,starts=dictionary(lang)
    arm='challenge-'+lang+'-literal'
    calls=0
    for i in range(64):
        order=Random(seed(arm+'-split',i)).sample(list(range(34)),34)
        key=Random(seed(arm+'-key',i)).sample(vocab,len(vocab))
        assert len(set(key))==83
        train=[0]*len(PAIRS)
        held=[0]*200
        panels=set()
        for stage in 'AB':
            if stage=='B':
                selected=[p for val,p in sorted(zip(train,PAIRS))[:34]]
            for j in range(8):
                u=8*i+j
                tag=arm+'-'+stage
                r=Random(seed(tag,u))
                runos=r.sample(order[:17] if stage=='A' else order[17:],9)
                wire=[]
                for k,n in zip(runos,L):
                    if stage=='A': panels.add(k)
                    else: assert k not in panels
                    row=rows[k]
                    valid=[x for x in starts[k,n-1] if key.index(row[x])!=66]
                    a=valid[r.randrange(len(valid))]
                    body=[66]+[key.index(c) for c in row[a:a+n-1]]
                    assert len(body)==n and all(x!=y for x,y in zip(body,body[1:]))
                    wire.extend(body)
                if stage=='A':
                    shuffles=draws(bytes(wire),tag+'-base',u)
                    # Sort by ascending negative excess, then lexicographic signs.
                    means=map(sum,zip(*(score(x) for x in shuffles)))
                    train=[v+m-199*o for v,m,o in zip(train,means,score(wire))]
                else:
                    held[0]+=sum(score(wire,selected))
                    for b,w in enumerate(draws(bytes(wire),tag+'-test',u),1):
                        held[b]+=sum(score(w,selected))
        ge=sum(x>=held[0] for x in held[1:])
        outcomes.append([ge,held[0]])
        calls+=ge<=9
        if (i+1)%16==0: print(lang,i+1,time.monotonic()-start,flush=True)
    ref=json.loads((OUT/('challenge_'+lang+'.json')).read_text())['unique']
    assert len(ref)==64 and all(rec['i']==i and outcomes[i]==rec['shared'][::2] for i,rec in enumerate(ref))
    (OUT/('verified_'+lang+'.json')).write_text(json.dumps(dict(
        cases=len(ref),calls=calls,seconds=time.monotonic()-start))+'\n')
if __name__=='__main__':
    for lang in sys.argv[1:]: verify(lang)
