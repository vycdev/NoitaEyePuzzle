"""Near-copy lower bounds from fully contained, equally phased slot comparisons."""
from collections import defaultdict, Counter
from itertools import combinations,product,chain
import bisect
import random
from time import perf_counter,process_time

import copies as c
import packing as p
import independent as v

INTEGER=['P01','P06','P07','P09','P10']


def compile_rules(ms,rows,points,start):
    # Return (comparison line, inclusive L/R, list of exceptional pairs).
    (i,c0),(j,c1)=points[0]
    assert (c1-c0)%3==0
    _,_,a,b,n=next(c.choices(points,start))
    line=(i,j,b-a)
    begin=(3*a+3)//4
    first_other=(3*b+3)//4
    result=[]
    prev=None
    for t in range(begin,3*(a+n)//4):
        u=first_other+t-begin
        l,r=4*t//3,(4*t+3)//3
        assert l>=a and r<a+n
        if rows is not None:
            x,y=rows[i][t],rows[j][u]
            if x!=y:result.append((line,l,r,(tuple(sorted((x,y))),)))
            continue
        x,y=ms[i][start+t],ms[j][start+u]
        pair=tuple(sorted((x,y)))
        if x!=y:
            if ms[i][start+t-1]==ms[j][start+u-1]:
                result.append((line,l,r,(pair,)))
            elif prev and (x,y)!=prev[::-1]:
                result.append((line,4*(t-1)//3,r,tuple(sorted([tuple(sorted(prev)),pair]))))
        prev=(x,y)
    return set(result)


def reconstruct(ms,d,points,start):
    # Traverse all required letter pairs, bin their trits by glyph, discard
    # incompletely specified glyphs before making the clauses.
    (i,c0),(j,c1)=points[0]
    gap=4*(c1-c0)//3
    line=(i,j,gap)
    spans=defaultdict(list)
    for x in range(4*(len(ms[i])-start)//3):
        for k in range(3):
            u=start+(3*x+k)//4
            w=start+(3*(x+gap)+k)//4
            if ((i,u),(j,w)) in points:
                outer=(start+3*x//4,start+(3*x+2)//4)
                if c0<=outer[0] and outer[1]<c0+len(points):
                    spans[u,w].append(x)
    full={key:vals for key,vals in spans.items() if len(vals)==4}
    clauses=set()
    for (u,w),vals in full.items():
        lhs,rhs=ms[i],ms[j]
        if d is not None:
            a=[x for x in d if x!=lhs[u-1]].index(lhs[u])
            b=[x for x in d if x!=rhs[w-1]].index(rhs[w])
            if a!=b:clauses.add((line,min(vals),max(vals),(tuple(sorted([a,b])),)))
        elif lhs[u]!=rhs[w]:
            here=tuple(sorted([lhs[u],rhs[w]]))
            old=tuple(sorted([lhs[u-1],rhs[w-1]]))
            if old[0]==old[1]:clauses.add((line,min(vals),max(vals),(here,)))
            elif (u-1,w-1) in full and not (lhs[u]==rhs[w-1] and rhs[w]==lhs[u-1]):
                clauses.add((line,min(full[u-1,w-1]),max(vals),tuple(sorted([here,old]))))
    return clauses


def effective(clauses,cap):
    # A label outside every fully covered exception can be dropped.
    edges=set(e for *_,exceptions in clauses for e in exceptions)
    available={frozenset()}
    for edge in edges:
        available.update([S.union(edge) for S in available if len(S.union(edge))<=cap])
    return available


def all_active(clauses,cap):
    neighbors=defaultdict(int)
    for *_,exceptions in clauses:
        for i,j in exceptions:
            neighbors[i]|=1<<j
            neighbors[j]|=1<<i
    yield frozenset()
    for n in range(2,cap+1):
        for s in combinations(neighbors,n):
            bits=sum(1<<j for j in s)
            if all(neighbors[j]&bits for j in s):
                yield frozenset(s)


def stab(clauses,exc):
    end={}
    count=0
    for key,left,right,edges in clauses:
        if left<=end.get(key,-1) or any(x in exc and y in exc for x,y in edges):
            continue
        count+=1
        end[key]=right
    return count


def select(clauses,exc):
    # Dual packing of disjoint intervals, solved per ordered comparison line.
    groups=defaultdict(list)
    for key,l,r,options in clauses:
        if all(not exc.issuperset(e) for e in options):
            groups[key].append((l,r))
    total=0
    for spans in groups.values():
        spans.sort()
        opt=[0]*(len(spans)+1)
        for k in range(len(spans)-1,-1,-1):
            l,r=spans[k]
            j=bisect.bisect_left(spans,(r+1,))
            opt[k]=max(opt[k+1],1+opt[j])
        total+=opt[0]
    return total


def minimize(clauses,cap,full=True):
    ordered=sorted(clauses,key=lambda item:item[2])
    sets=effective(clauses,cap)
    if full:assert sets==set(all_active(clauses,cap))
    best=10**9
    for s in sets:
        n=stab(ordered,s)
        assert n==select(clauses,s)
        best=min(best,n)
    return dict(bound=best,clauses=len(clauses),exception_sets=len(sets))


def subsets(keys,atlas,rows,start,second):
    now=process_time()
    table=[]
    for k in keys:
        choices=atlas[k]
        if second:
            table.append(list(c.explicit(rows,choices,start)))
        else:
            table.append([c.edges(rows,a) for a in c.choices(choices,start)])
    if second:table=table[::-1]
    histogram=Counter()
    profiles=set()
    def visit(i,selection,bits):
        if i==len(keys):
            histogram[len(selection)]+=1
            profiles.add(bits)
            return
        visit(i+1,selection,bits)
        for rules in table[i]:
            extended=selection+[rules]
            f=c.graph_test if second else c.union_test
            if f(chain.from_iterable(extended)):
                visit(i+1,extended,bits|(1<<(len(keys)-1-i if second else i)))
        assert process_time()-now<300
    visit(0,[],0)
    return dict(alignments=[histogram[j] for j in range(len(keys)+1)],
                subsets=[sum(m.bit_count()==j for m in profiles) for j in range(len(keys)+1)])


def controls(wires,atlas):
    rng=random.Random(p.SEED)
    tiny=plants=0
    for size in range(1,9):
        for _ in range(60):
            clauses=[]
            for j in range(12):
                l=rng.randrange(size)
                clauses.append((0,l,rng.randrange(l,size),()))
            optimum=min(m.bit_count() for m in range(1<<size) if
                        all(any(m>>i&1 for i in range(l,r+1)) for _,l,r,_ in clauses))
            assert stab(sorted(clauses,key=lambda c:c[2]),set())==select(clauses,set())==optimum
            tiny+=1
    for (lang,book),key,start,edits in product(enumerate(p.books()),INTEGER,[1,3],[0,1,3,7,16]):
        points=atlas[key]
        i,j,a,b,n=next(c.choices(points,start))
        d=rng.sample(range(83),83)
        names=rng.sample(p.ALPHA[lang],27)
        q=rng.sample(range(82),82)
        dup=rng.randrange(81)
        h=rng.randrange(len(book)-400)
        left=book[h:h+4*(len(wires[i])-start)//3]
        right=list(book[h+200:h+200+4*(len(wires[j])-start)//3])
        right[b:b+n]=left[a:a+n]
        for k in rng.sample(range(b,b+n),edits):
            right[k]=names[(names.index(right[k])+1)%27]
        ms=[None]*9
        rows=[None]*9
        for z,s in [(i,left),(j,right)]:
            x=[names.index(u) for u in s]
            y=p.apply(p.pack(x,lang,rng.choices(range(2),k=170),dup),q)
            ms[z]=p.w.enc_sd(d,y,start,wires[z][:start])
            rows[z]=v.read_slots(d,start,ms[z])
        for deck,r,cap in [(d,rows,2),(None,None,4)]:
            eq=compile_rules(ms,r,points,start)
            assert eq==reconstruct(ms,deck,points,start)
            assert minimize(eq,cap,False)['bound']<=edits
        plants+=1
    return dict(tiny=tiny,plants=plants)


if __name__=='__main__':
    t=perf_counter()
    ms,decks,_=p.inputs()
    atlas=c.passages(ms)
    out=dict(controls=controls(ms,atlas))
    print(out,flush=True)
    for start in [1,3]:
        ranges=set()
        for k in INTEGER:
            i,j,a,b,n=next(c.choices(atlas[k],start))
            ranges.update((i,j,a+h,b+h) for h in range(n))
        out[str(start)+'comparisons']=len(ranges)
        for name in ['D9','D','any']:
            t0=process_time()
            d=decks.get(name)
            rows=p.ranks(d,start,ms) if d else None
            cap=2 if d else 4
            joint=set()
            result={}
            for k in INTEGER:
                eq=compile_rules(ms,rows,atlas[k],start)
                assert eq==reconstruct(ms,d,atlas[k],start)
                joint.update(eq)
                result[k]=minimize(eq,cap)
            result['joint']=minimize(joint,cap)
            assert process_time()-t0<300
            if rows:
                for tag,group in [('early',range(2,6)),('late',[8]+list(range(11,19)))]:
                    keys=[f'P{i:02}' for i in group]
                    proof=subsets(keys,atlas,rows,start,False)
                    assert proof==subsets(keys,atlas,rows,start,True)
                    result[tag]=proof
            out[str(start)+name]=result
            print(start,name,result,flush=True)
    out['seconds']=round(perf_counter()-t,3)
    p.save('nearcopy.json',out)
