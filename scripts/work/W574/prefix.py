"""Exact prefix probabilities under one pre-acceptance Euler proposal."""
import time,math
from collections import Counter,defaultdict
from itertools import product
from draws import *
import euler_support

CUTS=(12,16,20,24,32,40,48)


def completion(edges,at,end):
    left=defaultdict(list)
    for (x,y),n in edges.items():
        left[x].extend([y]*n)
    path=[at]
    trail=[]
    while path:
        if left[path[-1]]:
            path.append(left[path[-1]].pop())
        else:
            trail.append(path.pop())
    trail.reverse()
    if len(trail)!=sum(edges.values())+1:
        return 0
    assert trail[0]==at and trail[-1]==end and Counter(zip(trail,trail[1:]))==+edges
    return euler_support.trail_count(trail)


def count(row,key,cuts=CUTS,base=24):
    prefix=row[:base+1]
    edges=Counter(zip(row[base:],row[base+1:]))
    adj=defaultdict(list)
    for x,y in edges:
        adj[x].append(y)
    alphabet=Counter()
    intact=Counter()
    def visit():
        t=len(prefix)-1
        if t%2==0:
            if t>base:
                prev,j,z=prefix[-3:]
                u=(audit.CHART[prev].index(j)-17*(t-1))%82
                v=(audit.CHART[j].index(z)-17*t)%82
                if max(audit.matrix([u,v],*key[:2],True))>=29:
                    return
            if t//2 in cuts:
                ways=completion(edges,prefix[-1],row[-1])
                alphabet[t//2]+=ways
                if row[:t+1]==prefix:
                    intact[t//2]+=ways
                if not ways or t//2==max(cuts):
                    return
        prev=prefix[-1]
        for j in adj[prev]:
            if edges[prev,j]:
                edges[prev,j]-=1
                prefix.append(j)
                visit()
                prefix.pop()
                edges[prev,j]+=1
    visit()
    return [intact[k] for k in cuts],[alphabet[k] for k in cuts]


def tiny():
    groups=defaultdict(list)
    for p in product([17,22,35,43,54,71],repeat=5):
        row=[66,*p]
        if all(x!=y for x,y in zip(row,row[1:])):
            groups[row[-1],tuple(sorted(zip(row,row[1:])))].append(row)
    checks=positive=0
    for g in groups.values():
        if len(g)<2:
            continue
        key=[1,1,0]
        intact,letters=count(g[0],key,(0,1,2),0)
        for i in range(3):
            valid=max(running.restore(running.ranks([g[0]])[0][:2*i],(1,1)),default=0)<29
            assert intact[i]==sum(valid and w[:2*i+1]==g[0][:2*i+1] for w in g)
            assert letters[i]==sum(max(running.restore(running.ranks([w])[0][:2*i],(1,1)),
                                          default=0)<29 for w in g)
        checks+=1
        positive+=letters[1]>0
    return checks,positive


def probability(panel,which,z):
    poly=[1]
    for row in panel:
        good=row[which][z]
        bad=row['total']-good
        poly=[u*good+v*bad for u,v in zip([0]+poly,poly+[0])]
    assert sum(poly)==math.prod(row['total'] for row in panel)
    return sum(poly[3:])/sum(poly)


def test(index,c):
    wire,key=c['wire'],c['key']
    panel=[]
    for row in wire:
        intact,letters=count(row,key)
        assert intact==[euler_support.trail_count(row[2*k:]) for k in CUTS]
        assert all(x<=y for x,y in zip(intact,letters))
        assert all(x>=y for x,y in zip(letters,letters[1:]))
        panel.append(dict(total=intact[0],intact=intact,letters=letters))
    probs={lab:[probability(panel,lab,z) for z in range(len(CUTS))] for lab in ['intact','letters']}
    samplers=[samples.EulerSampler(row[24:]) for row in wire]
    rng=rng_for('W574','G',index)
    hits={lab:[0]*len(CUTS) for lab in probs}
    distances=[]
    for _ in range(1024):
        new=[row[:24]+s.draw(rng) for row,s in zip(wire,samplers)]
        distances.append(hamming(new,wire))
        restored=[running.restore(r,key[:2]) for r in running.ranks(new)]
        for z,k in enumerate(CUTS):
            hits['intact'][z]+=sum(x[:2*k+1]==y[:2*k+1] for x,y in zip(new,wire))>=3
            hits['letters'][z]+=sum(max(b[:2*k])<29 for b in restored)>=3
    print(index,probs,hits,min(distances),flush=True)
    return dict(panels=panel,probability=probs,hits=hits,minimum=min(distances),
                rejections=sum(x<199 for x in distances))


if __name__=='__main__':
    start=time.process_time()
    tiny_results=tiny()
    books,_,_=sources()
    rows=[test(i,c) for i,c in enumerate(generate(books,'development',False))]
    write(OUT/'prefix.json',dict(tiny=tiny_results,cuts=CUTS,rows=rows,cpu=time.process_time()-start))
