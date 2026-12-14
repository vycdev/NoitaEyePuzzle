"""One substitution from any accepted endpoint, and error correction from originals."""
from collections import Counter,defaultdict
from itertools import product
from time import process_time as cpu
from unittest.mock import patch
import trial,maps,rivals
from inputs import save,out
from multiple import grids,applied,cells,facts,digest
from reverse640 import dist
from screen640 import compare,data
from solve import timed,menu,replay,backslot
from transport import fits,tables

def correction(p,words):
    cs=cells(p)
    base=bytes(p['crib'][i][j] for i,j in cs)
    near=[w for w in words if dist(base,w)<=2]
    # Two equal-length strings within distance one share a puncture.
    holes=defaultdict(set)
    for w in words:
        for j in range(len(cs)):
            holes[j,w[:j]+w[j+1:]].add(w)
    hist=Counter()
    for j,c in enumerate(cs):
        for t in menu(p,27,30)[c]:
            q=base[:j]+bytes([t])+base[j+1:]
            candidates=set()
            for h in range(len(cs)):
                candidates.update(holes[h,q[:h]+q[h+1:]])
            assert candidates=={w for w in near if dist(q,w)<=1}
            assert base in candidates
            ranks={words[w] for w in candidates}
            hist[len(candidates),len(ranks)]+=1
    return [[*k,v] for k,v in sorted(hist.items())]

def pair5(p,r,words):
    cs=cells(p)
    base=bytes(p['crib'][i][j] for i,j in cs)
    pre=set(t for row in p['crib'] for t in row[:30])
    edges=set()
    for i in range(len(cs)):
        holes=defaultdict(list)
        for w in words:
            holes[w[:i]+w[i+1:]].append(w)
        for bucket in holes.values():
            for a,b in product(bucket,repeat=2):
                if words[a]!=words[b] and b[i] in pre.union(a): edges.add((a,b,i))
    brute=set()
    for a,b in product([w for w in words if words[w]==1],[w for w in words if words[w]==2]):
        if dist(a,b)!=1: continue
        j=next(i for i in range(len(cs)) if a[i]!=b[i])
        if b[j] in pre.union(a): brute.add((a,b,j))
        if a[j] in pre.union(b): brute.add((b,a,j))
    assert edges==brute
    hist=Counter((words[a],*cs[i],a[i],b[i],dist(a,base)) for a,b,i in edges)
    a,b,index=min((e for e in edges if words[e[0]]==1),key=lambda e:(dist(e[0],base),e))
    first,second=[applied(p,cs,w) for w in (a,b)]
    examples=[]
    for q in (first,second):
        hits={}
        for j,m in enumerate(r['offers'],1):
            x,y,_=compare(q,m,h=None)
            if x: hits[j]=[x[None],y[None]]
        assert list(hits)==[len(examples)+1]
        examples.append(hits)
    # A prefix with forced readers and incompatible origins excludes any shared deck.
    m1,m2=r['offers'][:2]
    short=[r[:30] for r in p['crib']]
    wire=[r[:30] for r in p['glyphs']]
    prefix=[list(fits(short,wire,m,tables(short,m))) for m in (m1,m2)]
    assert len(prefix[0])==len(prefix[1])==1
    (s1,d1),(s2,d2)=prefix[0][0],prefix[1][0]
    assert s1==s2 and d1!=d2
    clashes=[[x,d1[x],d2[x]] for x in sorted(d1.keys()&d2.keys()) if d1[x]!=d2[x]]
    assert clashes
    # Seek a common bank even if the decks must differ.
    banks=[]
    for q,m in [(first,m1),(second,m2)]:
        keys=list(fits(q['crib'],q['glyphs'],m,tables(q['crib'],m)))
        banks.append({tuple(sorted(s.items())):d for s,d in keys})
    shared=banks[0].keys()&banks[1].keys()
    pair=[]
    if shared:
        from solve import complete
        for pool,m,q in zip(banks,[m1,m2],[first,second]):
            k=min(shared)
            w=complete(83,27,m,dict(k),{g:x for x,g in pool[k].items()})
            replay(q,m,w)
            pair.append(w)
    slots=[]
    for q,m,key in zip([first,second],[m1,m2],pair):
        slots.append({c:d[key['sites'][t]] for c,t,d,g in facts(q,m)})
    traces=[]
    if pair:
        i,j=cs[index]
        for q,m,key in zip([first,second],[m1,m2],pair):
            row=q['crib'][i]
            x=key['sites'][row[j]]
            steps=[x]
            for t in row[:j][::-1]:
                x=((m[x] if t==26 else x)+1)%83
                steps.append(x)
            traces.append(steps)
    diff=[] if not pair else [[*c,slots[0][c],slots[1][c]] for c in slots[0] if slots[0][c]!=slots[1][c]]
    return dict(counts=[[*k,v] for k,v in sorted(hist.items())],prefix_clashes=clashes,
                edits=[[(*c,t,u) for c,t,u in zip(cs,base,w) if t!=u] for w in (a,b)],
                selected=examples,common_banks=len(shared),keys=pair,differences=diff,traces=traces)

def main():
    start=cpu()
    multi=trial.read(out/'multiple.json')
    rows=[]
    for i,(p,r) in enumerate(data(),1):
        lookup={}
        for j,m in enumerate(r['offers'],1):
            (words,_),_=timed(grids,p,m)
            assert digest(words)==multi['rows'][i-1]['runs'][j-1]['digest']
            assert not lookup.keys()&words
            lookup.update(dict.fromkeys(words,j))
        if i==5:
            report=pair5(p,r,lookup)
            print(report['counts'],report['edits'],report['common_banks'],report['prefix_clashes'],flush=True)
        rows.append(correction(p,lookup))
        print(i,rows[-1],cpu()-start,flush=True)
    assert cpu()-start<120
    save('correction.json',dict(cpu=cpu()-start,rows=rows,pair5=report))

if __name__=='__main__':
    with patch.object(maps,'components',rivals.faster()): main()
