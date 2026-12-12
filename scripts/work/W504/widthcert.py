"""Find a five-doubleton witness. Partial pattern supports are joined on named pairs."""
from tight import *
from itertools import product


def restrictions(rows,masks,w,limit):
    bank=defaultdict(dict)
    for d in range(limit+1):
        for i,s in places(rows,masks,w-d):
            x=rows[i][s:s+w-d]
            if not 2<=len(x)-len(set(x))<=5:
                continue
            for removed in combinations(range(len(x)),3-d):
                y=bytes(v for k,v in enumerate(x) if k not in removed)
                if len(y)-len(set(y))!=2 or max(Counter(y).values())!=2:
                    continue
                eq=[(a,b) for b,v in enumerate(y) for a in range(b) if y[a]==v]
                for omitted in combinations(range(w),d):
                    keep=[k for k in range(w) if k not in omitted]
                    holes=tuple(sorted(omitted+tuple(keep[t] for t in removed)))
                    clean=[k for k in range(w) if k not in holes]
                    fixed=tuple((clean[a],clean[b]) for a,b in eq)
                    bank[i].setdefault((holes,fixed),(s,omitted))
    return bank


def allowed(w,holes,fixed):
    singles=set(range(w))-set(holes)-set(sum(fixed,()))
    return [[(min(h,k),max(h,k)) for k in sorted(singles) if abs(h-k)>1] for h in holes]


def index(bank,w):
    size=(len(bank)+7)//8
    tables=defaultdict(lambda:bytearray(size))
    for j,(holes,fixed) in enumerate(bank):
        for g in [fixed]+allowed(w,holes,fixed):
            for e in g:
                tables[e][j//8]|=1<<(j%8)
    return {e:int.from_bytes(b,'little') for e,b in tables.items()}


def build(rows,m,w,limit):
    banks=restrictions(rows,m,w,limit)
    ids=sorted(banks,key=lambda i:len(banks[i]))
    print(w,limit,[len(banks[i]) for i in ids],flush=True)
    if len(ids)<4:
        return
    tables={i:index(banks[i],w) for i in ids[1:]}
    for j,i in enumerate(ids[:-3]):
        for seed in banks[i]:
            holes,fixed=seed
            if any(b-a==1 for a,b in fixed):
                continue
            supports={p:tables[p].get(fixed[0],0)&tables[p].get(fixed[1],0)
                      for p in ids[j+1:]}
            supports={p:v for p,v in supports.items() if v}
            if len(supports)<3:
                continue
            def extend(groups,pool,chosen):
                if not groups:
                    return pool,chosen
                for edge in groups[0]:
                    if any(k in e for e in chosen for k in edge):
                        continue
                    sub={p:mask&tables[p].get(edge,0) for p,mask in pool.items()}
                    sub={p:v for p,v in sub.items() if v}
                    if len(sub)>=3:
                        ans=extend(groups[1:],sub,chosen+[edge])
                        if ans:
                            return ans
            ans=extend(allowed(w,holes,fixed),supports,list(fixed))
            if ans:
                pool,edges=ans
                patterns={i:seed}
                for p,v in list(pool.items())[:3]:
                    patterns[p]=list(banks[p])[(v&-v).bit_length()-1]
                return verify_cert(rows,m,w,edges,patterns,banks)


def verify_cert(rows,m,w,edges,patterns,banks):
    src=list(range(w))
    for a,b in edges:
        src[b]=a
    shape=code(src)
    assert len(set(shape))==w-5 and no_doubles(shape)
    data=dict(shape=list(shape),legs=[])
    for i,pat in patterns.items():
        s,omitted=banks[i][pat]
        holes=pat[0]
        x=rows[i][s:s+w-len(omitted)]
        assert m[i].isdisjoint(range(s,s+len(x)))
        pairs=list(zip((k for k in range(w) if k not in omitted),x))
        f={shape[k]:v for k,v in pairs if k not in holes}
        assert len(set(f.values()))==len(f)==w-5
        text=bytes(f[v] for v in shape)
        cost=len(omitted)+sum(text[k]!=v for k,v in pairs)
        assert cost<=3
        dp={(0,0):0}
        for a,b in product(range(w+1),range(len(x)+1)):
            if a+b:
                dp[a,b]=min(dp.get((a-1,b),100)+1,dp.get((a,b-1),100)+1,
                            dp.get((a-1,b-1),100)+(text[a-1]!=x[b-1]))
        assert dp[w,len(x)]<=cost
        data['legs'].append(dict(panel=PANELS[i],start=s,omitted=omitted,
            changes=[k for k,v in pairs if text[k]!=v],labels=[f[t] for t in range(w-5)],
            distance=dp[w,len(x)]))
    assert len(patterns)==4
    return data


def main():
    start=time.perf_counter()
    rows,_,m=inputs()
    result={}
    for w in W:
        for limit in range(4):
            data=build(rows,m[1],w,limit)
            if data:
                result[w]=data
                print('found',w,flush=True)
                break
    result['seconds']=time.perf_counter()-start
    print(result['seconds'])
    (OUT/'widthcert.json').write_text(json.dumps(result,indent=1)+'\n')


if __name__=='__main__':
    main()
