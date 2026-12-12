"""Nonzero step convention, crossed controls and arbitrary linear clipping."""
from collections import Counter
from itertools import permutations, product
import json
from time import perf_counter
from screen import (OUT, LENGTHS, START, TAG, legal, read, encode, load, rng,
                    rotations, scan, replay)


def shifted(x,d):
    if not d:
        return x[1:]
    return bytes((v-u-1)%83 for u,v in zip(x,x[1:]))


def wire(t,d):
    return encode(bytes(c+d for c in t),d)


def rows(w,audit=False):
    for d,p,m,edges in scan(w,audit):
        translated=[[bytes(c-d for c in tag) for tag in side] for side in edges]
        if audit:
            a,b=[shifted(x,d) for x in w[2*p-2:2*p]]
            assert translated==[[x[-k:]+y[:5-k] for k in range(1,5)] for x,y in ((a,b),(b,a))]
            assert all(a[u-1:u+7]==b[v-1:v+7] for u,v in m)
        yield d,p,m,translated


def counts(table,word):
    out=[[0,0],[0,0]]
    for d,_,m,edges in table:
        if m:
            for o,side in enumerate(edges):
                out[o][d]+=word in side
    return out


def evaluate(w,arm,case,n):
    table=list(rows(w,True))
    f,b=counts(table,TAG)
    cut=rng(arm+'-cuts',case)
    tags=rng(arm+'-tags',case)
    options=list(map(rotations,w))
    hist=[Counter(),Counter()]
    for _ in range(n):
        packet=[cut.choice(choices) for choices in options]
        hist[0][max(counts(rows(packet),TAG)[0])]+=1
        hist[1][max(counts(table,bytes(tags.sample(range(83),5)))[0])]+=1
    p=[(1+sum(v for k,v in h.items() if k>=max(f)))/(1+n) for h in hist]
    return dict(f=f,b=b,hist=hist,p=p,call=max(f)>max(b) and min(p)<=.0125 and max(p)<=.05/3,
                motif=[(d,i) for d,i,m,_ in table if m],
                seam=[(d,i) for d,i,_,e in table if TAG in e[0]])


def plant(arm,case):
    rand=rng('alternative-'+arm,case)
    d=case%2
    pair=(case//2)%4
    k=1+(case//8+pair)%4
    i=pair*2
    md=1-d if arm=='cross' else d
    s,t=[rand.choice(START[p]) for p in (i,i+1)]
    motif=bytes(rand.sample(range(1,83),8))
    def make(n,side):
        while True:
            x=bytearray([66])
            for _ in range(n-1):
                c=rand.randrange(82)
                x.append(c+(c>=x[-1]))
            if side in (0,1):
                if arm!='motif':
                    val=bytearray(shifted(x,d))
                    if side:
                        val[:5-k]=TAG[k:]
                    else:
                        val[-k:]=TAG[:k]
                    x=bytearray(wire(val,d))
                if arm!='seam':
                    j=(s,t)[side]
                    x[j:j+8]=encode(motif,md,x[j-1])[1:]
            if legal(x):
                return bytes(x)
    w=[make(n,p-i) for p,n in enumerate(LENGTHS[:8])]
    # Independently draw a fresh right wire if the two predecessors coincide.
    while arm!='seam' and w[i][s-1]==w[i+1][t-1]:
        w[i+1]=make(LENGTHS[i+1],1)
    assert all(legal(x) and x[0]==66 and wire(shifted(x,d),d)==x for x in w)
    if arm!='seam':
        assert (s,t) in replay(w,i,md)[0] and (s,t) not in replay(w,i,1-md)[0]
    if arm!='motif':
        assert shifted(w[i],d)[-k:]+shifted(w[i+1],d)[:5-k]==TAG
    row=evaluate(w,'alternative-'+arm,case,199)
    row.update(pair=pair+1,k=k,d=d,starts=[s,t])
    return row


def fragments(x,d,k,reset):
    left,right=[],[]
    def decode(t):
        return shifted(t,1) if d==2 else read(t,d)
    for end in range(k+1,len(x)+1):
        if decode(x[end-k-1:end])==TAG[:k]:
            left.append(end)
    for j in range(1,len(x)-4+k):
        if reset and x[j]==66:
            continue
        part=bytes([66 if reset else x[j-1]])+x[j:j+5-k]
        if decode(part)==TAG[k:]:
            right.append(j)
    def inverse(word,prev):
        if not d:
            return word
        out=[]
        for c in word:
            prev=(prev+c+(d==2))%83
            if prev==(out[-1] if out else init):
                return None
            out.append(prev)
        return bytes(out)
    # Search wire fragments under every possible incoming value.
    a,b=[],[]
    for init in range(83):
        u=inverse(TAG[:k],init)
        v=inverse(TAG[k:],init)
        if u:
            a.extend(j+k for j in range(1,len(x)-k+1) if x[j-1]==init and x.startswith(u,j))
        if v:
            b.extend(j for j in range(1,len(x)-4+k)
                     if (66 if reset else x[j-1])==init and x[j]!=init and x.startswith(v,j))
    assert sorted(a)==left and sorted(b)==right
    return left,right


def trim(w):
    result=[]
    for reset,d,k in product([True,False],range(3),range(1,5)):
        sets=[fragments(x,d,k,reset) for x in w]
        hits=[(i,j,s,t) for i,j in permutations(range(9),2)
              for s,t in product(sets[i][0],sets[j][1])]
        n=sum((len(a)-k)*sum(not reset or b[t]!=66 for t in range(1,len(b)-4+k))
              for a,b in permutations(w,2))
        result.append(dict(reset=reset,reader=d,k=k,total=n,hits=hits,
                           left=sum(len(a) for a,b in sets),right=sum(len(b) for a,b in sets)))
    return result


if __name__=='__main__':
    start=perf_counter()
    controls={}
    for arm in ['both','motif','seam','cross']:
        group=[plant(arm,j) for j in range(24)]
        print(arm,sum(r['call'] for r in group),sum(bool(r['motif']) for r in group),
              sum(bool(r['seam']) for r in group),flush=True)
        controls[arm]=group
    w=load(True)
    eye=evaluate(w[:8],'alternative-eye',0,999)
    print(eye)
    clips=trim(w)
    for row in clips:
        print(row)
    obj=dict(controls=controls,eye=eye,clips=clips,seconds=perf_counter()-start)
    print(obj['seconds'])
    (OUT/'alternative.json').write_text(json.dumps(obj,indent=1)+'\n')
