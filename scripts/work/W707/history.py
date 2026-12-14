"""Memory-length suffix counts and reconciliation of the primary and mask tests."""
import json
from random import Random
from math import prod
from common import OUT,save,DM,P,G,decks,wires,run
from screen import layouts
from masks import bands


def tiny():
    rng=Random(707)
    jobs=[]
    ref=[]
    for p in (89,127,167,251,409,1009):
        for j in range(12):
            while True:
                g=rng.randint(1,p-1)
                a,b=[[rng.randint(1,83) for _ in range(25)] for _ in range(2)]
                b[12:]=a[12:]
                if prod(a)%p!=prod(b)%p: break
            jobs.append([p,g]+a+b)
            row=[0]*26
            for s in range(1,p):
                x=y=s
                last=[0,0]
                for t,(q,z) in enumerate(zip(a,b)):
                    x,y=x*g%p,y*g%p
                    if t>=13:
                        if round(81*x/p)!=round(81*y/p): last[0]=t-12
                        if x%82!=y%82: last[1]=t-12
                    x,y=x*q%p,y*z%p
                for k,v in enumerate(last):
                    for i in range(v,13): row[k*13+i]+=1
            ref.append(row)
    got,_=run('history',jobs)
    assert got==ref
    return len(ref)


def additive(row):
    # Compute admissible bins at each t, including all forbidden
    # state roots. Real cases need at most the last single interval set.
    p,g,f,h,n,*z=row
    dead={0}
    seq=[]
    for i in range(25):
        a=pow(g,i+1,p)
        b,c=[sum(pow(g,i-j+f,p)*z[k+j] for j in range(i))%p for k in (0,25)]
        for k,r in [(0,b),(25,c)]:
            dead.add(-(r+pow(g,f,p)*z[k+i])*pow(a,-1,p)%p)
        if i>=13: seq.append((a,b,c))
    output=[]
    for k in (0,1):
        solo=[]
        for a,b,c in seq:
            support=list(bands(p,(c-b)%p,k))
            total=sum(hi-lo for lo,hi in support)
            total-=sum(any(lo<=(a*s+b)%p<hi for lo,hi in support) for s in dead)
            solo.append(total)
        assert not solo[-2] or not solo[-1]
        output.extend([0]*11+[solo[-1],p-len(dead)])
    return output


def main():
    ctrl=tiny()
    bank=decks()
    data,_=wires()
    rows=layouts(data,bank)
    keys=[key for key,v in rows.items() if v[2]==2]
    raw,seconds=run('history',[[P,G]+rows[key][5:] for key in keys])
    ref=dict(zip(keys,raw))
    for k,v in rows.items():
        if v[2]!=2: ref[k]=additive(v)
    # Store the separate count to permit a later cross-check.
    result=dict(tiny=ctrl,seconds=seconds,counts={k:{'R':v[:13],'mod':v[13:]} for k,v in ref.items()})
    save('history',result)
    print(result,flush=True)
    reconcile(result)


def reconcile(result):
    primary=json.loads((OUT/'census.json').read_text())
    masks=json.loads((OUT/'masks.json').read_text())['streams']
    tests=0
    for name,row in primary.items():
        for d in DM:
            freq=masks[name][d]['masks']
            assert sum(freq.values())==row['legal']
            prefix=[sum(v for m,v in freq.items() if '0' not in m[3:3+j]) for j in range(1,13)]
            assert prefix==row[d]['through_end']==masks[name][d]['prefix']
            suffix=[sum(v for m,v in freq.items() if '0' not in m[3+j:]) for j in range(13)]
            assert suffix==result['counts'][name][d]
            for i,subset in enumerate(('main','joint')):
                histogram=[0]*(13+3*i)
                for word,count in freq.items():
                    histogram[sum(map(int,word[3-3*i:]))]+=count
                assert histogram==masks[name][d][subset]
            tests+=len(prefix)+len(suffix)
    print('reconciled',tests,'prefix/suffix counts')


if __name__=='__main__': main()
