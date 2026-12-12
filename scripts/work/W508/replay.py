"""Independent W508 audit, exact reversal and conditional legal-join reference."""
import bisect
import csv
import hashlib
import itertools
import json
import math
import random
import time
from collections import Counter
from pathlib import Path

OUT=Path('results/work/W508')
names='E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
directions=['F','R','FR','RF']
eps=1e-12


def read(stem):
    return json.loads((OUT/(stem+'.json')).read_text())


def randomizer(label,index):
    return random.Random(int(hashlib.sha256(
        ('W508|%s|%d'%(label,index)).encode()).hexdigest(),16))


def physical():
    messages=json.loads(Path('data/derived/messages.json').read_text())['messages']
    atlas=json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())
    cuts={k:[] for k in names}
    for reg in atlas['rows']:
        for side in range(2):
            cuts[reg['bodies'][side]].append(reg['coordinates'][side])
    with open('data/derived/trigrams.csv') as f:
        csv_rows={(r['message'],int(r['index'])):r for r in csv.DictReader(f)}
    whole=[]
    usable={}
    triples=[]
    for p,k in enumerate(names):
        long=('east' if k[0]=='E' else 'west')+k[1]
        m=messages[long]
        values=[]
        for j in range(len(m['rows'])//2):
            # In staggered x2 order, consecutive triples are disjoint triangles.
            eyes=sorted((2*c+r,v) for r,row in enumerate(m['rows'][2*j:2*j+2])
                        for c,v in enumerate(row))
            assert [x for x,v in eyes]==list(range(len(eyes)))
            width,rem=divmod(len(eyes),3)
            assert rem==0
            indices=[[],[],[]]
            for i in range(width):
                left,mid,right=[v for _,v in eyes[3*i:3*i+3]]
                val=(right if i%2 else left)*25+(left if i%2 else right)*5+mid
                rec=csv_rows.pop((long,len(values)))
                assert int(rec['value'])==val and int(rec['row_pair'])==j
                t=len(values)-1
                values.append(val)
                if t>=24 and not any(l<=t<r for l,r in cuts[k]):
                    # classify by distances from physical ends
                    u=int(6*i+3<2*width)
                    v=int(6*(width-i)-3<2*width)
                    indices[1+v-u].append((p,t))
                    usable[p,t]=val
            if all(len(h)>=3 for h in indices):
                assert sum(map(len,indices))==width
                triples.append((p,j,indices))
        assert values==m['values']
        whole.append(values[1:])
    assert not csv_rows
    return whole,usable,triples


def simulate(arm,n,usable,triples):
    gen=randomizer(arm,n)
    deck=gen.sample(list(range(83)),k=83)
    targets=[]
    for p,j,parts in triples:
        first=[0,2,2*(j%2),2-2*(j%2)][n%4] if arm=='positive' else gen.choice([0,1,2])
        targets.extend(gen.sample(parts[first],(1+len(parts[first]))//2))
    ans={}
    for loc in sorted(usable):
        p,t=loc
        while True:
            i=gen.randrange(21 if loc in targets else 517)
            y=deck[i if i<21 else 21+(i-21)%62]
            if ans.get((p,t-1))!=y:
                ans[loc]=y
                break
    return ans


def local(x,triples):
    # Directly exclude the panel. Compute mean via log of integer product.
    records=[]
    for p,j,parts in triples:
        other=[y for (q,_),y in x.items() if q!=p]
        bits=[math.log2(83+len(other))-math.log2(math.prod(
                1+other.count(x[idx]) for idx in part))/len(part) for part in parts]
        records.append((p,j,bits))
    return records


def aggregate(records,mask):
    groups={}
    for i,(p,j,bits) in enumerate(records):
        ordered=bits[::-1] if (mask>>i)&1 else bits
        delta=ordered[0]-ordered[2]
        groups.setdefault(p,[]).append((delta,delta*(-1)**j,ordered[1],
                                        (ordered[0]+ordered[2])/2))
    panels=[[sum(v)/len(v) for v in zip(*parts)] for parts in groups.values()]
    d,e,m,c=[sum(v)/len(v) for v in zip(*panels)]
    out=[]
    for idx,val in enumerate([d,-d,e,-e]):
        pos=sum(r[idx//2]*(-1)**idx>eps for r in panels)
        out.append((val,val/2>abs(c-m)+eps,pos))
    return out


def winner(train):
    best=0
    for i in range(1,4):
        if train[i][0]>train[best][0]+eps:
            best=i
    return best


def parts(records):
    a=[v for v in records if v[0]<5]
    b=records[len(a):]
    return [[aggregate(block,i) for i in range(1<<len(block))] for block in (a,b)]


def verify(records,arm,n,expected):
    train,held=parts(records)
    selected=[winner(v) for v in train]
    win=selected[0]
    obs=held[0][win][0]
    r=randomizer(arm+'-flip',n)
    tail=0
    wins=Counter()
    for _ in range(1999):
        j,i=divmod(r.getrandbits(len(records)),len(train))
        d=selected[i]
        wins[d]+=1
        tail+=held[j][d][0]>=obs-eps
    assert directions[win]==expected['win'] and tail==expected['tail']
    assert [train[0][win][1],held[0][win][1]]==expected['falling']
    assert held[0][win][2]==expected['positive']
    assert all(abs(z[win][0]-v)<eps for z,v in zip((train[0],held[0]),expected['delta']))
    assert (train[0][win][1] and held[0][win][1] and held[0][win][2]>=3 and tail<100)==expected['call']
    if arm=='eye':
        assert [wins[i] for i in range(4)]==expected['null_wins']


def legal(whole,triples,mask):
    packet=[v.copy() for v in whole]
    for i,(p,j,g) in enumerate(triples):
        if mask>>i&1:
            a,b=g[0][0][1],g[-1][-1][1]+1
            packet[p][a:b]=packet[p][a:b][::-1]
    return all(x!=y for v in packet for x,y in zip(v,v[1:]))


def exact(whole,triples,records,restrict):
    train,held=parts(records)
    obs=held[0][winner(train[0])][0]
    dist=[]
    for j,h in enumerate(held):
        for i,t in enumerate(train):
            if restrict and not legal(whole,triples,j*len(train)+i):
                continue
            d=winner(t)
            diff,fall,pos=h[d]
            dist.append((diff,t[d][1],fall,pos,d))
    vals=sorted(v[0] for v in dist)
    n=len(vals)
    tail=lambda v:n-bisect.bisect_left(vals,v-eps)
    # Independent factorization via panel edge constraints only.
    allowed=[]
    for p,v in enumerate(whole):
        good=set()
        block=[(i,g) for i,(q,j,g) in enumerate(triples) if p==q]
        subset=sum(1<<i for i,g in block)
        for flips in itertools.product((0,1),repeat=len(block)):
            changed={}
            code=0
            for (i,g),flip in zip(block,flips):
                if flip:
                    a,b=g[0][0][1],g[-1][-1][1]
                    changed[a],changed[b]=v[b],v[a]
                    code+=1<<i
            edges={g[0][0][1]-1 for i,g in block}|{g[-1][-1][1] for i,g in block}
            if not restrict or all(changed.get(i,v[i])!=changed.get(i+1,v[i+1])
                                   for i in edges if i+1<len(v)):
                good.add(code)
        allowed.append((subset,good))
    freq=Counter(winner(t) for i,t in enumerate(train)
                 if all(i&mask in good for mask,good in allowed[:5]))
    kept=[h for j,h in enumerate(held)
          if all((j*len(train))&mask in good for mask,good in allowed[5:])]
    assert n==sum(freq.values())*len(kept)
    assert tail(obs)==sum(c*sum(h[d][0]>=obs-eps for h in kept) for d,c in freq.items())
    return dict(n=n,tail=tail(obs),p=tail(obs)/n,panel_sizes=[len(g) for _,g in allowed],
                train_wins=[freq[i] for i in range(4)],held_size=len(kept),
                significant=sum(tail(v)*20<=n for v in vals),
                full=sum(a and b and pos>=3 and tail(v)*20<=n for v,a,b,pos,d in dist),
                held_range=[min(vals),max(vals)])


if __name__=='__main__':
    start=time.perf_counter()
    whole,x,triples=physical()
    base=read('screen')
    assert base['retained']==[[p,j] for p,j,g in triples]
    for arm in ('positive','random'):
        for i,expected in enumerate(read(arm)):
            verify(local(simulate(arm,i,x,triples),triples),arm,i,expected)
    rec=local(x,triples)
    verify(rec,'eye',0,base['eye'])
    for (_,_,bits),v in zip(rec,base['eye']['options']):
        assert all(abs(a-b)<eps for a,b in zip(bits,v[0]))
        assert all(abs(a-b)<eps for a,b in zip(bits[::-1],v[1]))
    report={k:exact(whole,triples,rec,b) for k,b in [('all',False),('legal',True)]}
    report['omit']={names[p]:aggregate([r for r in rec if r[0]>=5 and r[0]!=p],0)[1]
                    for p in (5,6,8)}
    print(report)
    report['rows']=[[names[p],j,c-a] for p,j,(a,b,c) in rec]
    (OUT/'exact.json').write_text(json.dumps(report,indent=1)+'\n')
    print(time.perf_counter()-start)
