"""Common-deck necessary conditions on exact source triples. Counts only."""
from collections import defaultdict, Counter
from itertools import product,combinations
import json
import numpy as np
import random
from time import perf_counter
import independent as v
import packing as p
import offsets as off


def endpoint(m,s,start):
    for j in range(0,len(s),4):
        t=start+3*(j//4)
        yield 0,m[t],-1 if t==1 else m[t-1],s[j]
        if j+3<len(s):
            yield 1,m[t+2],m[t+1],s[j+3]


def direct(ms,ss,start):
    entries=[q for m,s in zip(ms,ss) for q in endpoint(m,s,start)]
    buckets=defaultdict(set)
    supports=[defaultdict(set),defaultdict(set)]
    pre={}
    for phase,g,h,c in entries:
        buckets[phase,g].add(c)
        if len(buckets[phase,g])>2:
            return 0
        supports[phase][c].add(g)
        pre.setdefault((phase,g,h),c)
    for phase in supports:
        z=list(map(len,phase.values()))
        if max(z)>8 or sum(k>6 for k in z)>1:
            return 0
    if any(pre[i,g,h]!=c for i,g,h,c in entries):
        return 1
    # When a phase is nonconstant at g its two letters label the two slots
    # bijectively. Shared predecessors fix the relative orientation.
    relation={}
    for (phase,g,h),c in pre.items():
        if phase==0 and (1,g,h) in pre and len(buckets[0,g])==len(buckets[1,g])==2:
            sign=(c==min(buckets[0,g]))^(pre[1,g,h]==min(buckets[1,g]))
            if relation.setdefault(g,sign)!=sign:
                return 2
    pairs=defaultdict(set)
    for m,s in zip(ms,ss):
        for j in range(0,len(s)-3,4):
            for i in range(3):
                pairs[i,s[j+i:j+i+2]].add(m[start+3*(j//4)+i])
    combined=set()
    for values in pairs.values():
        if len(values)>2:
            combined.update(values)
    return 3 if len(combined)>4 else 4


def replay(ms,ss,start):
    bycard=[[],[]]
    unequal=False
    bad_split=False
    for phase in range(2):
        cards=defaultdict(list)
        counts=defaultdict(set)
        for m,s in zip(ms,ss):
            body=m[start:]
            for u,ch in enumerate(s[3*phase::4]):
                t=3*u+2*phase
                g=body[t]
                h=m[start+t-1] if start+t>1 else -1
                cards[g].append((h,ch))
                counts[ch].add(g)
        for entries in cards.values():
            if len(set(c for h,c in entries))>2:
                return 0
        if sum(max(0,len(S)-6) for S in counts.values())>2 or sum(len(S)>=7 for S in counts.values())>1:
            return 0
        bycard[phase]=cards
    for g in set(bycard[0])|set(bycard[1]):
        graph=defaultdict(list)
        for table in bycard:
            observations=table[g]
            for (prev,a),(other,b) in combinations(observations,2):
                if prev==other and a!=b:
                    unequal=True
                if len({c for h,c in observations})==2:
                    graph[prev].append((other,a!=b))
                    graph[other].append((prev,a!=b))
        binary={}
        for h in graph:
            if h in binary:
                continue
            binary[h]=0
            stack=[h]
            while stack:
                r=stack.pop()
                for s,t in graph[r]:
                    want=binary[r]^int(t)
                    if s in binary:
                        bad_split |= binary[s]!=want
                    else:
                        binary[s]=want
                        stack.append(s)
    if unequal: return 1
    if bad_split: return 2
    forced=0
    for i in range(3):
        lookup=defaultdict(int)
        for m,s in zip(ms,ss):
            blocks=zip(*[iter(s)]*4)
            for block,g in zip(blocks,m[start+i::3]):
                lookup[block[i],block[i+1]]|=1<<g
        for mask in lookup.values():
            if mask.bit_count()>2:
                forced|=mask
    return 3 if forced.bit_count()>4 else 4


def pooled(ms,ss,start):
    result=direct(ms,ss,start)
    assert result==replay(ms,ss,start)
    return result


def joins(text,ids,lengths,ms,start,g):
    head=4*(g-start+1)//3
    fail=[off.independent_limit(x,y,start) for x,y in combinations(ms,2)]
    # Sort and intersect by the complete prefix. Exclude forbidden common extensions.
    bins={}
    for i,positions in enumerate(ids):
        for a in positions:
            k=text[a:a+head]
            if i==0:
                bins.setdefault(k,[[],[],[]])
            if k in bins:
                bins[k][i].append(a)
    attempts=0
    progress=Counter()
    for key,options in bins.items():
        if not all(options):
            continue
        for idx in product(*options):
            attempts+=1
            if attempts>5000000:
                raise RuntimeError("UNKNOWN triple cap")
            pieces=[text[i:i+l] for i,l in zip(idx,lengths)]
            for (s,t),f in zip(combinations(pieces,2),fail):
                if f is None: continue
                need=(4*f+2)//3
                if min(len(s),len(t))>=need and s[:need]==t[:need]:
                    break
            else:
                progress[pooled(ms,pieces,start)]+=1
    return dict(raw=attempts,stages=[sum(progress[i] for i in range(lo,5)) for lo in range(5)])


def controls(wires):
    rng=random.Random(p.SEED)
    plants=0
    for (lang,text),start in product(enumerate(p.books()),[1,3]):
        for j in range(81):
            d=rng.sample(range(83),83)
            q=rng.sample(range(82),82)
            if j%2:
                other=q.index(q[j]-1 if q[j] else 1)
                q[81],q[other]=q[other],q[81]
            names=rng.sample(p.ALPHA[lang],27)
            base=rng.randrange(len(text)-800)
            ss,ms=[],[]
            for i,m in enumerate(wires[:3]):
                offset=base+i*200
                src=text[offset:offset+4*(len(m)-start)//3]
                if i:
                    src=ss[0][:36]+src[36:]
                ss.append(src)
                ranks=[names.index(c) for c in src]
                cycle=rng.choices([0,1],k=150)
                y=p.apply(p.pack(ranks,j%2,cycle,j),q)
                ms.append(v.write_slots(d,m[:start],y))
            for m in ms:
                assert m[start:start+27]==ms[0][start:start+27] or any(
                    a in (q[j],q[81]) for a in v.read_slots(d,start,m)[:27])
            assert pooled(ms,ss,start)==4
            plants+=1
    # Counterexamples: same context conflict, forced opposite orientation
    # in the last phase, and five glyphs forced at one middle pair.
    ex=[
        ([[1,2,3,4],[1,2,3,4]],['ABCD','XBCD'],1),
        ([[1,2,3+i,15] for i in range(5)],['ABCD']*5,3)]
    for ms,ss,expect in ex:
        hit=pooled(ms,ss,1)
        if expect is not None:
            assert hit==expect
    # Three predecessors of g in both phases. Left split 1|23, right split 12|3.
    # The second first-letter slot must be g with predecessor h. Realize
    # first and fourth observations in separate panels to isolate the test.
    ms=[[1,9,10,h,7,8,6] for h in (2,3,4)]+[[1,9,h,7] for h in (2,3,4)]
    ss=['AAAA'+c+'AAA' for c in 'ABB']+['AAA'+c for c in 'CCD']
    assert pooled(ms,ss,1)==2
    return dict(plants=plants,negative=3)


def run(wires):
    ref=json.loads((p.OUT/'offsets.json').read_text())
    out={}
    for name,s in zip(['EN','FI'],p.books()):
        text=''.join(chr(65+p.ALPHA[['EN','FI'].index(name)].index(c)) for c in s)
        jobs=[off.task(m,start,None) for start in [1,3] for m in wires]
        result,sec=off.run_both(text,jobs)
        out[name]=dict(cpu=sec)
        for start in [1,3]:
            stored=ref[name][str(start)+'any']
            idx=[np.flatnonzero(r==0).tolist() for r in result[:9]]
            assert list(map(len,idx))==stored['zeros']
            result=result[9:]
            for i,g in [(0,24),(6,20)]:
                row=joins(text,idx[i:i+3],stored['lengths'][i:i+3],wires[i:i+3],start,g)
                old=stored['triple'+str(i)]
                assert row['raw']==old['before'] and row['stages'][0]==old['passing']
                out[name][str(start)+'/'+str(i)]=row
                print(name,start,i,row,flush=True)
    return out


if __name__=='__main__':
    t=perf_counter()
    wires=p.inputs()[0]
    out=dict(controls=controls(wires))
    print(out,flush=True)
    out.update(run(wires))
    out['seconds']=round(perf_counter()-t,3)
    p.save('pooled.json',out)
