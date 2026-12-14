"""Upper bounds on plaintext triples over every stable deletion order."""
from collections import Counter
import itertools as it
import random
import subprocess
from time import perf_counter

import numpy as np
from frequency import sample, copy_packet
import packing as p


def groups(wires,start):
    first = start + 3*((25-start+2)//3)
    triples = [tuple(m[c:c+3]) for m in wires for c in range(first,len(m)-2,3)]
    return [t[:2] for t in triples], [t[1:] for t in triples]


def frequencies(packet,start):
    shift = 4*((25-start+2)//3)
    result = []
    for j in [0,1]:
        freq = Counter(s[i+j:i+j+3] for s in packet for i in range(shift,len(s)-3,4))
        result.append(sum(n-2 for n in freq.values() if n>2))
    return result


def verify_freq(packet,start):
    # Independent use of the second occurrence, with no counting by histogram.
    x = [0,0]
    for j in range(2):
        once,two = set(),set()
        for s in packet:
            for t,letters in enumerate(zip(*[iter(s)]*4)):
                if start+3*t < 25:
                    continue
                q = letters[j:j+3]
                if q in two:
                    x[j]+=1
                elif q in once:
                    two.add(q)
                else:
                    once.add(q)
    return x


def graph(edges,n):
    adj = np.zeros((n,n),dtype=np.int16)
    a,b = zip(*edges)
    adj[a,b]=1
    assert not adj.trace()
    same_a = adj.T @ adj
    np.fill_diagonal(same_a,0)
    return adj,adj@adj.T,same_a,len(edges)-int(adj.sum())


def charge(g,I,J):
    adj,out,inside,repeats = g
    a,b = I
    c,d = J
    same_out = out[a,b]+out[c,d]
    same_in = inside[a,c]+inside[a,d]+inside[b,c]+inside[b,d]
    u = set(I+J)
    both = max(0,min(8,sum(int(adj[x,y]) for x in u for y in u))-2)
    return int(repeats+same_out+same_in+both)


def maximum(phases,n):
    gs = [graph(edges,n) for edges in phases]
    pairs = list(it.combinations(range(n),2))
    L,R = np.array(pairs).T
    best, evaluated = 0,0
    # Vectorize against the second pair. Correct induced edge counts for overlaps.
    for i,(a,b) in enumerate(pairs[:-1]):
        c,d = L[i+1:],R[i+1:]
        total=0
        for adj,out,incoming,repeats in gs:
            score = repeats+out[a,b]+out[c,d]
            score += incoming[a,c]+incoming[a,d]+incoming[b,c]+incoming[b,d]
            ec = adj[a,b]+adj[b,a]+(adj[c,d]+adj[d,c])*((c!=a)&(c!=b)&(d!=a)&(d!=b))
            for z in [c,d]:
                ec += ((z!=a)&(z!=b))*(adj[a,z]+adj[b,z]+adj[z,a]+adj[z,b])
            total += score + np.clip(ec-2,0,6)
        best=max(best,int(total.max()))
        evaluated+=len(total)
    # Serialize both phase edge lists to independent C++.
    args = [n]
    for edges in phases:
        args.append(len(edges))
        args.extend(it.chain.from_iterable(edges))
    assert subprocess.check_output([p.TEMP/'edge_audit'],input=' '.join(map(str,args)),
                                   text=True).split() == [str(evaluated),str(best)]
    return dict(bound=best,checks=evaluated,edges=len(phases[0]),raw_repeats=[g[-1] for g in gs])


def tiny():
    # For every physical pair of slots and every possible preceding glyph
    # enumerate all emissions. Test also the maximum distinct-edge collection.
    checks = 0
    for n in range(3,8):
        deck = list(range(n))
        def emit(s,x):
            return [a for a in deck if a!=x][s]
        for s,t in it.combinations(range(n-1),2):
            end = ((s,s+1),(t,t+1))
            E = {}
            for i,j in it.product(range(n-1),repeat=2):
                block = E.setdefault((s if i==t else i,s if j==t else j),set())
                for x in deck:
                    a = emit(i,x)
                    block.add((a,emit(j,a)))
            for block in E.values():
                for size in range(1,len(block)+1):
                    for subset in it.combinations(block,size):
                        assert size-2<=charge(graph(subset,n),*end)
                        checks+=1
            if n<=5:
                # All subsets of the simple digraph, including different code pairs.
                # Select one legal assignment for each edge here.
                choices = {e:key for key,S in E.items() for e in S}
                if len(choices)<=12:
                    for mask in range(1,1<<len(choices)):
                        edges = [e for j,e in enumerate(choices) if (mask>>j)&1]
                        x = sum(max(0,z-2) for z in Counter(choices[e] for e in edges).values())
                        assert x<=charge(graph(edges,n),*end)
                        checks+=1
    return checks


def controls(wires):
    rng = random.Random(p.SEED)
    plants=0
    for lang,text in enumerate(p.books()):
        for start in [1,3]:
            lengths = [4*(len(m)-start)//3 for m in wires]
            for v in range(81):
                packet = copy_packet(sample(rng,text,lengths),start)
                if v%4==0:
                    packet = [s[:4]*(len(s)//4)+s[:len(s)%4] for s in packet]
                deck = rng.sample(range(83),83)
                q = rng.sample(range(82),82)
                if v%2==0:
                    pos = q[v]+1 if q[v]<81 else 80
                    other = q.index(pos)
                    q[81],q[other] = q[other],q[81]
                names = rng.sample(p.ALPHA[lang],27)
                plant = []
                for s,m in zip(packet,wires):
                    ranks = [names.index(c) for c in s]
                    codes = p.pack(ranks,v%2,rng.choices([0,1],k=150),v)
                    plant.append(p.w.enc_sd(deck,p.apply(codes,q),start,m[:start]))
                I,J = [tuple(deck[q[u]:q[u]+2]) for u in (v,81)]
                f = frequencies(packet,start)
                assert f==verify_freq(packet,start)
                for x,edges in zip(f,groups(plant,start)):
                    assert x<=charge(graph(edges,83),I,J)
                plants+=1
    for n in [5,8,24]:
        pairs = list(it.permutations(range(n),2))
        phases = [rng.choices(pairs,k=3*n) for _ in range(2)]
        maximum(phases,n)
    return dict(tiny=tiny(),plants=plants)


def run(wires):
    rng = random.Random(p.SEED)
    out={}
    for start in [1,3]:
        result = maximum(groups(wires,start),83)
        lengths = [4*(len(m)-start)//3 for m in wires]
        print(start,result,flush=True)
        for lang,text in zip(['EN','FI'],p.books()):
            a = []
            for i in range(9999):
                packet = sample(rng,text,lengths)
                x = frequencies(packet,start)
                assert x==verify_freq(copy_packet(packet,start),start)
                a.append(x)
            z = np.array(a)
            total = z.sum(axis=1)
            need = np.maximum(0,(total-result['bound']+1)//2)
            result[lang] = dict(pass_count=int((need==0).sum()),edits=np.percentile(need,[0,50,100]).tolist(),
                                phases=np.median(z,axis=0).tolist(),
                                totals=np.percentile(total,[0,1,50,99,100]).tolist(),
                                hist=np.bincount(total).tolist())
            print(lang,{k:v for k,v in result[lang].items() if k!='hist'},flush=True)
        out[start]=result
    return out


if __name__=='__main__':
    t = perf_counter()
    wires = p.inputs()[0]
    out = controls(wires)
    print(out,flush=True)
    out.update(run(wires))
    out['seconds']=round(perf_counter()-t,3)
    print(out['seconds'])
    p.save('edges.json',out)
