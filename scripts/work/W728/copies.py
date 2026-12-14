"""Necessary cube projections for identical plaintext across shifted glyph windows.
All coordinates here use absolute c and zero-based letter indices in the payload.
"""
from collections import Counter,defaultdict
from itertools import product,combinations,chain
import json
from pathlib import Path
import random
from time import process_time,perf_counter
import independent as v
import packing as p
from offsets import common_limit,independent_limit

SUBSETS=[s for k in range(4,0,-1) for s in combinations(range(4),k)]
GROUPS={'P01-05':(1,5),'P06-08':(6,8),'P09-17':(9,17),'P06-17':(6,17),'P01-18':(1,18)}


def passages(wires):
    atlas=p.w.atlas_pairs()
    assert len(atlas)==18
    meta=json.loads(Path(p.w.ATLAS_PATH).read_text())
    for row in meta['rows']:
        pairs=atlas[row['id']]
        left,right=[[wires[j][c] for (j,c) in side] for side in zip(*pairs)]
        assert all((u==w)==(v0==x) for (u,v0),(w,x) in combinations(zip(left,right),2))
    atlas.update(R4=p.w.RUN4,R13=p.w.RUN13)
    for k in ['R4','R13']:
        assert all(wires[i][c]==wires[j][d] for (i,c),(j,d) in atlas[k])
    return atlas


def choices(pairs,start):
    (i,c),(j,d)=pairs[0]
    assert all(e==((i,c+t),(j,d+t)) for t,e in enumerate(pairs))
    sh=4*(d-c)
    for delta in sorted({sh//3,-((-sh)//3)}):
        a,b=4*(c-start),4*(d-start)
        first=(max(a,b-3*delta)+2)//3
        last=(min(a,b-3*delta)+4*len(pairs))//3
        assert first<last
        yield (i,j,first,first+delta,last-first)


def edges(rows,params):
    i,j,a,b,n=params
    def vertex(k,u):
        return 4*rows[k][u//4]+u%4
    return [(vertex(i,3*a+t),vertex(j,3*b+t)) for t in range(3*n)]


def explicit(rows,pairs,start):
    # Enumerate all letter offsets giving residual shift at most two trits.
    def tokens(which):
        out=defaultdict(list)
        for e in pairs:
            k,c=e[which]
            for t in range(4):
                digit=4*(c-start)+t
                out[digit//3].append((rows[k][c-start],t))
        return {k:z for k,z in out.items() if len(z)==3}
    L,R=tokens(0),tokens(1)
    for delta in range(-200,201):
        if abs(3*delta-4*(pairs[0][1][1]-pairs[0][0][1]))>2:
            continue
        result=[]
        for a,x in L.items():
            if a+delta in R:result.extend(zip(x,R[a+delta]))
        yield result


def union_test(equal):
    parent=list(range(328))
    def root(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]]
            x=parent[x]
        return x
    for a,b in equal:
        x,y=root(a),root(b)
        if x!=y:parent[y]=x
    rows=[tuple(root(t+j) for j in range(4)) for t in range(0,328,4)]
    possible=set(range(82))
    for s in SUBSETS:
        groups=defaultdict(list)
        for i,row in enumerate(rows):
            groups[tuple(row[j] for j in s)].append(i)
        cap=3**(4-len(s))
        for group in groups.values():
            if len(group)>cap:
                if len(group)>cap+1:return False
                possible.intersection_update(group)
                if not possible:return False
    return True


def graph_test(equal):
    adj=defaultdict(set)
    for x,y in equal:
        adj[x].add(y);adj[y].add(x)
    reach={}
    for i in range(82):
        for j in range(4):
            seed=(i,j)
            if seed in reach:continue
            block={seed}
            queue=[seed]
            for z in queue:
                for t in adj[z]:
                    if t not in block:
                        block.add(t);queue.append(t)
            masks=[0]*4
            for k,q in block:masks[q]|=1<<k
            for k,q in block:reach[k,q]=masks[q]
    # Enumerate possible removed rows in parallel as bits. Count for each
    # row how many other rows are forced equal on the selected coordinates.
    keep=(1<<82)-1
    for size in (4,3,2,1):
        for subset in combinations(range(4),size):
            for i in range(82):
                same=(1<<82)-1
                for j in subset:same &= reach[i,j]
                excess=same.bit_count()-3**(4-size)
                if excess>1:return False
                if excess>0:
                    keep&=same
                    if not keep:return False
    return bool(keep)


def universal(wires,pairs,start):
    (i,c),(j,d)=pairs[0]
    if (c-d)%3:return None
    # Discard partial glyphs and allow unrelated entering cards. A change
    # from unequal preceding cards may be ordinary, even at the first event.
    _,_,a,b,n=next(choices(pairs,start))
    skip=(3*a+3)//4-(c-start)
    length=3*(a+n)//4-(c-start)-skip
    assert (3*b+3)//4-(d-start)==skip
    x=wires[i][c+skip-1:c+skip+length]
    y=wires[j][d+skip-1:d+skip+length]
    # At t=1 a pair of different entering bars can yield an ordinary
    # unequal output. The swap restriction starts only with two covered pairs.
    states={frozenset()}
    stop=None
    for t in range(1,len(x)):
        if x[t]==y[t]:continue
        z=frozenset((x[t],y[t]))
        if x[t-1]==y[t-1]:
            options=[z]
        elif t==1 or (x[t],y[t])==(y[t-1],x[t-1]):
            continue
        else:
            options=[z,frozenset((x[t-1],y[t-1]))]
        states={s|a for s in states for a in options if len(s|a)<=4}
        if not states and stop is None:stop=t
    # Rebuild from physical windows, computing the first failing prefix.
    xx=wires[i][start+(3*a+3)//4-1:start+3*(a+n)//4]
    yy=wires[j][start+(3*b+3)//4-1:start+3*(b+n)//4]
    assert xx==x and yy==y
    def possible(labels,bound):
        if len(labels)>4:return False
        for h in range(1,bound+1):
            A,B=xx[h],yy[h]
            if A==B or {A,B}<=labels:continue
            u,v0=xx[h-1],yy[h-1]
            if u==v0:return possible(labels|{A,B},bound)
            if h==1 or (u==B and v0==A) or {u,v0}<=labels:continue
            return possible(labels|{A,B},bound) or possible(labels|{u,v0},bound)
        return True
    assert stop==next((h for h in range(1,len(xx)) if not possible(set(),h)),None)
    if x[0]==y[0]:
        assert common_limit(x,y,1)==independent_limit(x,y,1)==stop
    return dict(complete=length,first_reject=stop)


def evaluate(rows,atlas,start):
    options={}
    answer={}
    for k,z in atlas.items():
        a=[edges(rows,entry) for entry in choices(z,start)]
        b=list(explicit(rows,z,start))
        assert [[(divmod(x,4),divmod(y,4)) for x,y in e] for e in a]==b
        options[k]=list(zip(a,b))
    times=[0.,0.]
    def check(keys):
        # A failed subfamily remains impossible after adding equations.
        # Enumerate all rounding tuples, caching contradictions by inclusion.
        rejected=[]
        passes=0
        total=0
        for indices in product(*(range(len(options[k])) for k in keys)):
            total+=1
            if any(all(indices[i]==h for i,h in marks) for marks in rejected):continue
            for ix in [0,1]:
                t=process_time()
                groups=[options[k][j][ix] for k,j in zip(keys,indices)]
                hit=(union_test if ix==0 else graph_test)(chain.from_iterable(groups))
                times[ix]+=process_time()-t
                if ix==0: first=hit
                else: assert hit==first
            if first:
                passes+=1
            else:
                # Find a small witness by dropping whole pairs. Reverify each
                # final witness by both routes before using it for pruning.
                chosen=list(enumerate(indices))
                for item in list(chosen):
                    t=process_time()
                    trial=[(i,j) for i,j in chosen if (i,j)!=item]
                    if trial and not union_test(chain.from_iterable(options[keys[i]][j][0] for i,j in trial)):
                        chosen=trial
                    times[0]+=process_time()-t
                t=process_time()
                assert not graph_test(chain.from_iterable(options[keys[i]][j][1] for i,j in chosen))
                times[1]+=process_time()-t
                rejected.append(chosen)
            assert max(times)<70
        return [passes,total]
    for k in atlas:answer[k]=check([k])
    for name,(a,b) in GROUPS.items():
        answer[name]=check([f'P{i:02}' for i in range(a,b+1)])
    answer['cpu']=times
    return answer


def plants(wires,atlas):
    rng=random.Random(p.SEED)
    total=0
    for lang,text in enumerate(p.books()):
        for start in [1,3]:
            for z in atlas.values():
                for params in choices(z,start):
                    i,j,a,b,n=params
                    assert i!=j
                    names=rng.sample(p.ALPHA[lang],27)
                    q=rng.sample(range(82),82)
                    d=rng.sample(range(83),83)
                    dup=rng.randrange(81)
                    s=rng.randrange(len(text)-500)
                    first=text[s:s+4*(len(wires[i])-start)//3]
                    second=text[s+210:s+210+4*(len(wires[j])-start)//3]
                    second=second[:b]+first[a:a+n]+second[b+n:]
                    rows=[None]*9
                    ms=[None]*9
                    for k,u in [(i,first),(j,second)]:
                        codes=p.pack([names.index(c) for c in u],lang,rng.choices([0,1],k=160),dup)
                        wire=p.w.enc_sd(d,p.apply(codes,q),start,wires[k][:start])
                        ms[k]=wire
                        rows[k]=v.read_slots(d,start,wire)
                    eq=edges(rows,params)
                    assert union_test(eq)
                    assert graph_test((divmod(r,4),divmod(t,4)) for r,t in eq)
                    trial=universal(ms,z,start)
                    assert not trial or trial['first_reject'] is None
                    total+=1
    # Hand-made constraints incompatible only after merging, including
    # overfull projections and two independent size-two duplicate pairs.
    checks=0
    for width in range(1,5):
        cap=3**(4-width)
        for n in (cap,cap+1,cap+2):
            e=[(j,4*i+j) for i in range(1,n) for j in range(width)]
            assert union_test(e)==graph_test((divmod(a,4),divmod(b,4)) for a,b in e)==(n<=cap+1)
            checks+=1
    e=[(i,i+4) for i in range(4)]+[(i,i+4) for i in range(8,12)]
    assert not union_test(e) and not graph_test((divmod(a,4),divmod(b,4)) for a,b in e)
    return dict(plants=total,checks=checks+1)


if __name__=='__main__':
    t=perf_counter()
    wires,decks,_=p.inputs()
    atlas=passages(wires)
    out=dict(controls=plants(wires,atlas),inputs=p.manifest([p.w.ATLAS_PATH]))
    for start in [1,3]:
        out[str(start)+'any']={k:universal(wires,z,start) for k,z in atlas.items()}
        for name in ['D9','D']:
            rows=p.ranks(decks[name],start,wires)
            ans=evaluate(rows,atlas,start)
            print(start,name,ans,flush=True)
            out[str(start)+name]=ans
    out['seconds']=round(perf_counter()-t,3)
    print(out['controls'],out['seconds'])
    p.save('copies.json',out)
