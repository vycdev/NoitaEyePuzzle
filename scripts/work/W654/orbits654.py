"""One-deletion joins over every acceptable continuation on the fixed wires."""
from collections import defaultdict, Counter
from itertools import permutations
from hashlib import sha256
from math import perm
import json
from common654 import data, cpu, allmoves, solve, save, digest, OUT
from global654 import solve_one, grid
from distance654 import tail, normalize
from audit654 import literal
from screen654 import compare

def remove(w,i): return w[:i]+w[i+1:]

def project(words,i,old):
    return [(normalize(remove(w,j),old),j%6,w) for w in words for j in range(6*i,6*i+6)]

def shape(word,old):
    # Independent equivalence by old literals and unlabeled occurrence sets.
    occ=defaultdict(int)
    for j,x in enumerate(word):
        if x not in old: occ[x]|=1<<j
    return word.translate(bytes([x if x in old else 255 for x in range(256)])),tuple(sorted(occ.values()))

def outside(words,i,old):
    a=defaultdict(list)
    for w in words: a[shape(w[:6*i]+w[6*i+6:],old)].append(w)
    return a

def other(groups,i,old):
    a=defaultdict(set)
    for words in groups:
        for w in words:
            for j in range(6*i,6*i+6):
                a[shape(remove(w,j),old)].add((j%6,w))
    return a

def names(short,old): return perm(27-len(old),len(set(short)-old))

def literal_best(w,old,base):
    missing=bytes(sorted(set(w)-old))
    unused=sorted(set(range(27))-old)
    unexpected=set(base)-old
    if not unexpected: return sum(x!=y for x,y in zip(w,base)),w
    # Match the most cells of the given originals using a partial injection.
    best=None
    for assignment in permutations(unused,len(missing)):
        word=w.translate(bytes.maketrans(missing,bytes(assignment)))
        item=(sum(x!=y for x,y in zip(word,base)),word)
        if best is None or item<best: best=item
    return best

def analyze(i,p,moves,inputs,old,owners):
    timings=defaultdict(float)
    def run(j,f,*args):
        v,t=solve.timed(f,*args,limit=30)
        timings[j]+=t
        return v
    joined=defaultdict(lambda:defaultdict(set))
    outer=defaultdict(dict)
    for j,words in inputs.items():
        for short,g,w in run(j,project,words,i,old):
            joined[short][j].add((g,w))
        for sig,group in run(j,outside,words,i,old).items(): outer[sig][j]=group
    compare_by_shape=defaultdict(dict)
    for j in inputs:
        groups=[d[j] for d in outer.values() if j in d and len(d)>1]
        for sig,choices in run(j,other,groups,i,old).items():
            compare_by_shape[sig][j]=choices
    check={k:d for k,d in compare_by_shape.items() if len(d)>1}
    cross={s:d for s,d in joined.items() if len(d)>1}
    assert len(cross)==len(check) and all(check[shape(s,old)]==d for s,d in cross.items())
    counts=Counter()
    counts['allObs']=sum(names(w,old) for w in joined)
    counts['orbits']=len(joined)
    examples={}
    joint=[]
    base=tail(p)
    for short,d in sorted(cross.items()):
        multiplicity=names(short,old)
        counts['crossOrbits']+=1
        counts['crossObs']+=multiplicity
        by_gap=defaultdict(set)
        for j,events in d.items():
            for g,w in events: by_gap[g].add(j)
        joint.append([short.hex(),sorted((g,sorted(js)) for g,js in by_gap.items())])
        if any(len(js)>1 for js in by_gap.values()): counts['knownAmbObs']+=multiplicity
        if any(len(js)==1 for js in by_gap.values()): counts['locationOnlyObs']+=multiplicity
        for j,events in d.items():
            for g,w in events:
                if len(owners[w])!=1: continue
                tag='locationOnly' if len(by_gap[g])==1 else 'knownAmb'
                counts[tag+'Events']+=names(w,old)
                d0,literal_word=literal_best(w,old,base)
                item=[d0,j,i,30+g,list(literal_word)]
                if tag not in examples or item<examples[tag]: examples[tag]=item
    return counts,joint,examples,timings

def replay(p,moves,item):
    d0,j,i,g,word=item
    q=grid(p,bytes(word))
    known=[]
    unknown=[]
    clean=[]
    witnesses={}
    original=q['crib'][i]
    short=original[:g]+original[g+1:]
    for rank,m in moves.items():
        c,a,_=compare(q,m,27,30)
        if c: clean.append(rank)
        for (z,l,b,t),key in sorted(a.items()):
            if z!=i: continue
            from common654 import damaged,replace,restore
            if tuple(damaged(original,30))[l]!=tuple(short): continue
            if b==g: known.append(rank)
            unknown.append(rank)
            new=restore(short,b,t)
            literal(replace(q,i,new),m,key)
            if rank not in witnesses or (rank==j and new==original):
                witnesses[rank]=[b,t,key]
    assert clean==[j] and len(set(unknown))>1
    return dict(prep=d0,source=j,panel=i,gap=g,word=word,clean=clean,known=sorted(set(known)),
                unknown=sorted(set(unknown)),witnesses=witnesses)

def run():
    start=cpu()
    prior=json.loads((OUT/'global.json').read_text())['grids']
    rows={}
    for pair,(p,r) in enumerate(data(),1):
        active=[row for row in prior[pair-1]['runs'] if row[1]]
        if len(active)<2: continue
        allm,_=allmoves(pair,r)
        inputs={}
        owners=defaultdict(set)
        moves={j:allm[j-1] for j,*_ in active}
        old={x for row in p['crib'] for x in row[:30]}
        for j,n,number,dig,_ in active:
            words,b,t=solve_one(p,moves[j])
            assert len(words)==n and dig==sha256(b''.join(sorted(words))).hexdigest()
            inputs[j]=words
            for w in words: owners[w].add(j)
        counts=Counter()
        timings=Counter()
        counts['texts']=sum(names(w,old) for w in owners)
        counts['cleanAmb']=sum(names(w,old) for w in owners if len(owners[w])>1)
        examples={}
        reports=[]
        for i in range(9):
            c,joint,ex,times=analyze(i,p,moves,inputs,old,owners)
            counts.update(c)
            timings.update(times)
            reports.append([i,c,digest(joint)])
            for tag,item in ex.items(): examples[tag]=min(examples.get(tag,item),item)
        assert max(timings.values())<30
        print(pair,counts,timings,cpu()-start,flush=True)
        checks={tag:replay(p,moves,item) for tag,item in examples.items()}
        for tag,w in checks.items(): assert (tag=='locationOnly')==(len(w['known'])==1)
        rows[pair]=dict(counts=counts,timings=timings,reports=reports,examples=checks)
        save('orbits.json',dict(cpu=cpu()-start,rows=rows))
if __name__=='__main__': run()
