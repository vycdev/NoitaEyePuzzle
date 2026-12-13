"""Finite offset distinguishability and affine prefix aliases."""
from trial import MENU, SEEDS, OUT, route, load, ring, fast
from itertools import combinations, cycle
import json,time

def coefficients(key,n):
    # Constant term followed by coefficients of the observed ciphertext.
    result=[]
    prev=[[] for _ in range(5)]
    for t,j in zip(range(n),cycle(route(key))):
        x=[0]*(n+1)
        x[t+1]=1
        z=len(prev[j])
        if z<9:
            x[0]=-ord(SEEDS[j][::key[3]][z])
        elif key[-1]=='C':
            x[prev[j][-9]+1]=-1
        else:
            x=[u-v for u,v in zip(x,result[prev[j][-9]])]
        result.append(bytes(y%83 for y in x))
        prev[j].append(t)
    return result

def basis(key,n):
    constant=ring(bytes(n),key)[0]
    columns=[constant]
    for i in range(n):
        wire=bytearray(n)
        wire[i]=1
        out=ring(wire,key)[0]
        columns.append(bytes((x-y)%83 for x,y in zip(out,constant)))
    return list(map(bytes,zip(*columns)))

def changed(key,n):
    seen=[0]*5
    support=[]
    for t,j in zip(range(n),cycle(route(key))):
        z=seen[j]
        if (z<9 or key[-1]=='P') and z%9==(8 if key[3]==1 else 0):
            support.append(t)
        seen[j]+=1
    return support

def lcp(a,b):
    return next((i for i,(u,v) in enumerate(zip(a,b)) if u!=v),len(a))

def run():
    start=time.perf_counter()
    rows=[bytes(x[1:]) for x in load().values()]
    n=max(map(len,rows))
    aff=[coefficients(key,n) for key in MENU]
    for key,a in zip(MENU,aff):assert a==basis(key,n)
    outputs=[[fast(row,k) for k in MENU] for row in rows]
    pairs=list(combinations(range(80),2))
    match=[lcp(aff[i],aff[j]) for i,j in pairs]
    exact=[min(lcp(r[i],r[j]) for r in outputs) for i,j in pairs]
    assert all(x<=y for x,y in zip(match,exact))
    stats={}
    for i in [*range(8),*range(40,48)]:
        ids=list(range(i,i+40,8))
        times=changed(MENU[i],n)
        for a,b in combinations(ids,2):
            assert [t for t in range(n) if aff[a][t]!=aff[b][t]]==times
            assert all(x[1:]==y[1:] for x,y in zip(aff[a],aff[b]))
            for row,reads in zip(rows,outputs):
                assert [t for t in range(len(row)) if reads[a][t]!=reads[b][t]]==[t for t in times if t<len(row)]
        assert len({outputs[4][j][times[0]] for j in ids})==5
        stats[i]=dict(times=times,count=sum(t<len(r) for t in times for r in rows))
    classes=[[t,len({tuple(a[:t]) for a in aff}),len({tuple(r[j][:t] for r in outputs) for j in range(80)})] for t in range(n+1)]
    changes=[x for i,x in enumerate(classes) if i==0 or classes[i-1][1:]!=x[1:]]
    record=dict(groups=stats,class_changes=changes,extra=sum(x<y for x,y in zip(match,exact)),seconds=time.perf_counter()-start)
    print(record)
    (OUT/'aliases.json').write_text(json.dumps(record)+'\n')
if __name__=='__main__':run()
