"""Follow-up 9. Replay the two aggregate hits in the short-copy arm."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations,permutations
import json
import time
from base import CELLS,L,OUT,alignment,model,physical,save
from detector import detect,summary
from joint import joint,patterns
from placement import LOCS,menu
from short import make,variant,validate
from unrestricted import compile_scan,all_tests


def common(texts,org,p,t):
    origins={**org,p:t}
    spans=[]
    for trio in combinations(sorted(origins),3):
        def equal(j):
            positions=[origins[x]+j for x in trio]
            return all(1<=c<L.LENS[x] for x,c in zip(trio,positions)) and len(
                {texts[x][c-1] for x,c in zip(trio,positions)})==1
        assert all(equal(j) for j in range(15,43))
        lo=15
        while equal(lo-1):
            lo-=1
        hi=43
        while equal(hi):
            hi+=1
        spans.append([trio,lo,hi,hi-lo])
    return spans


def search(cell):
    label=cell[0]+str(cell[1])
    target=tuple(json.loads((OUT/'main.json').read_text())['observed']['score'])
    examined=0
    hits=[]
    for i in range(300):
        tx,org,p,t,key=make(*cell,i,'agreement')
        texts=variant(tx,org,p,t,'short',*cell,i,'agreement')
        ct=model.encode(texts,key)
        h,g,j=detect(ct)
        peak=summary(j,alignment(org))
        if peak['alignments']<4 or peak['score']<target:
            continue
        examined+=1
        strong=all_tests(ct,False)[1]
        left={k[:5] for k in j}
        if left!={alignment(dict(z)) for z in strong} or any(any(v[:3]) for v in strong.values()):
            continue
        assert all_tests(ct,True)[1]==strong
        assert physical(texts,key)==ct and detect(ct,True)==(h,g,j)
        validate(tx,texts,org,p,t,'short')
        survive=set()
        for loc in strong:
            name=alignment(dict(loc))
            if name not in survive and any(joint(ct,loc,cut)=='pass' for cut in patterns(ct,loc)):
                survive.add(name)
        record=dict(index=i,origins=list(org.items()),fourth=(p,t),peak=peak,
                    triangles=sorted(left),joint=sorted(survive),actual_runs=common(texts,org,p,t))
        hits.append(record)
        print(label,record,flush=True)
    count=json.loads((OUT/'agreement.json').read_text())['cells'][label]['short']['ge_and_all_three']
    assert len(hits)==count
    return cell,examined,hits


def masks(texts,i,j):
    out={}
    for p,a in LOCS[i]:
        links={}
        for q,b in LOCS[j]:
            if p==q or a==b:
                continue
            x,y=texts[p],texts[q]
            shared=sum(1<<t for t in range(8,43) if x[a+t-1]==y[b+t-1])
            wing=range(43,51) if j==1 else range(8) if i==0 else ()
            links[q,b]=shared,sum(x[a+t-1]!=y[b+t-1] for t in wing)
        out[p,a]=links
    return out


def direct(texts,loc,limit=100):
    (p,a),(q,b),(r,c)=loc
    x,y,z=texts[p],texts[q],texts[r]
    total=sum(x[a+i]!=z[c+i] for i in range(-1,7))
    total+=sum(x[a+i]!=y[b+i] for i in range(42,50))
    for j in range(7,42):
        u,v,w=x[a+j],y[b+j],z[c+j]
        total+=int(u!=v)+int(w!=u and w!=v)
        if total>limit:
            break
    return total


def certify(arg):
    cell,record=arg
    i=record['index']
    tx,org,p,t,key=make(*cell,i,'agreement')
    texts=variant(tx,org,p,t,'short',*cell,i,'agreement')
    winner=record['peak']['winner']
    ab,ac,bc=[masks(texts,*pair) for pair in ((0,1),(0,2),(1,2))]
    hist=Counter()
    best=[100,100]
    examples=[[],[]]
    for x,ys in ab.items():
        for y,(u,w) in ys.items():
            for z,(v,f) in ac[x].items():
                item=bc[y].get(z)
                if item is None:
                    continue
                # A nonconstant central column costs one, with a second
                # charge when none of the three letters agree.
                value=w+f+70-bin(u&v).count('1')-bin(u|v|item[0]).count('1')
                hist[value]+=1
                loc=x,y,z
                for m in (0,1):
                    if value>best[m] or (m and alignment(dict(loc))!=winner):
                        continue
                    if value<best[m]:
                        best[m]=value
                        examples[m]=[]
                    examples[m].append(loc)
    assert sum(hist.values())==menu()
    # Independent ordered-panel enumeration. Stop a placement as soon
    # as its running cost exceeds the best cost it could challenge.
    direct_hits=[[],[]]
    n=0
    for p,q,r in permutations(range(9),3):
        for a in range(50,L.LENS[p]-50):
            for b in range(42,L.LENS[q]-50):
                if a==b:
                    continue
                for c in range(50,L.LENS[r]-42):
                    if c in (a,b):
                        continue
                    n+=1
                    loc=((p,a),(q,b),(r,c))
                    named=alignment(dict(loc))==winner
                    cost=direct(texts,loc,best[named])
                    for m in (0,1):
                        if m and not named:
                            continue
                        assert cost>=best[m]
                        if cost==best[m]:
                            direct_hits[m].append(loc)
    assert n==menu() and all(set(x)==set(y) for x,y in zip(examples,direct_hits))
    for loc in examples[0]+examples[1]:
        count=0
        for j in range(51):
            letters=[texts[p][a+j-1] for k,(p,a) in enumerate(loc)
                     if (k!=1 or j>=8) and (k!=2 or j<43)]
            count+=len(letters)-max(Counter(letters).values())
        assert count==direct(texts,loc)
    record.update(cell=cell,best=best,at_minimum=list(map(len,examples)),
                  examples=[locs[0] for locs in examples],hist=sorted(hist.items()))
    print(cell,i,best,flush=True)
    return record


if __name__=='__main__':
    t=time.monotonic()
    compile_scan()
    with ProcessPoolExecutor(max_workers=2) as pool:
        counts=list(pool.map(search,CELLS))
        hits=[(c,v) for c,n,z in counts for v in z]
        assert len(hits)==2
        records=list(pool.map(certify,hits))
    save('examples',dict(seconds=round(time.monotonic()-t,3),records=records,
                         eligible=[n for c,n,z in counts],menu=menu()))
