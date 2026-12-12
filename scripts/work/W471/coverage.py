"""Compare pair-count and union evidence, including pair deletion."""
from widths import *
from bisect import bisect_left


def clip(hits,cs):
    longest={}
    for i,s,j,t,n in hits:
        if i==j:
            continue
        shift=max(0,cs[i,j]-min(s,t))
        if n-shift>=24:
            key=i,s+shift,j,t+shift
            longest[key]=max(longest.get(key,0),n-shift)
    return sorted((*k,n) for k,n in longest.items())


def curve(hits):
    group=defaultdict(list)
    for h in hits:
        group[h[-1]].append(h)
    acc={}
    bypair=defaultdict(set)
    out=[]
    kept=[]
    for w in range(34,23,-1):
        fresh=(h for h in hits if h[-1]>=34) if w==34 else group[w]
        changed=False
        for h in fresh:
            i,s,j,t,n=h
            kept.append(h)
            changed=True
            mask=((1<<n)-1)
            acc[i,j]=acc.get((i,j),0)|(mask<<(256*i+s))|(mask<<(256*j+t))
            bypair[i,j].update(legs(h))
        if changed or not out:
            union=twice=0
            for mask in acc.values():
                twice|=union&mask
                union|=mask
            total=bin(union).count("1")
            lost=max((bin(x&~twice).count("1") for x in acc.values()),default=0)
            check=len(set().union(*bypair.values()))
            deleted=min((len(set().union(*(v for k,v in bypair.items() if k!=key)))
                         for key in bypair),default=0)
            assert (total,total-lost)==(check,deleted)
            values=score(kept)+[total,total-lost]
        out.append(values)
    return out[::-1]


def measure_both(rows,rep):
    raw,hits=rep.check(rows,24)
    assert clip(raw,cuts(rows))==hits
    body,_=rep.check([x[24:] for x in rows],24)
    late=[(i,s+24,j,t+24,n) for i,s,j,t,n in body if i!=j]
    assert clip(raw,{k:24 for k in cuts(rows)})==late
    return curve(hits),curve(late)


def test(mat):
    num=len(mat)
    best=[[num]*num for _ in range(2)]
    result=[]
    for width,group in enumerate(zip(*mat),24):
        r=[]
        for vals in zip(*group):
            ordered=sorted(vals)
            z=ranks(vals)
            assert z==[num-bisect_left(ordered,v) for v in vals]
            r.append(z)
        for k in range(2):
            best[k]=[min(s,max(x,y)) for s,x,y in zip(best[k],r[2*k],r[2*k+1])]
        result.append(dict(width=width,eye=group[0],p=[v[0]/num for v in r],
                           ge=[v[0]-1 for v in r],means=[statistics.mean(c[1:]) for c in zip(*group)]))
    fixed=[max(result[6]["p"][k:k+2]) for k in [0,2]]
    scan=[sum(x<=b[0] for x in b)/num for b in best]
    return dict(curve=result,p=fixed+scan,best=[b[0] for b in best])


def main():
    start=time.monotonic()
    rows=load_corpus()
    rep=Replay()
    eye=measure_both(rows,rep)
    print("eye",eye,flush=True)
    euler=EulerReference(rows,[set(range(24)) for row in rows])
    verify=ProtectionReplay(rows,{})
    cs=cuts(rows)
    result={}
    p=[]
    for arm in ["tree","trail"]:
        mat=[eye]
        case=0
        while len(mat)<10000:
            k=case
            case+=1
            if arm=="tree":
                packet=draw(rows,arm,k)
                if cuts(packet)!=cs:
                    continue
            else:
                packet=euler.draw(rng(arm,k))
                verify.verify(packet)
                assert cuts(packet)==cs
            mat.append(measure_both(packet,rep))
            if len(mat)%1000==0:
                print(arm,len(mat)-1,time.monotonic()-start,flush=True)
        for name,group in zip(["pair","late"],zip(*mat)):
            stats=test(group)
            stats["attempts"]=case
            result[arm+"_"+name]=stats
            p.extend(stats["p"])
            print(arm,name,stats["p"],flush=True)
    rep.close()
    adj=[0]*len(p)
    last=0
    for j,i in enumerate(sorted(range(len(p)),key=p.__getitem__)):
        last=max(last,min(1,(len(p)-j)*p[i]))
        adj[i]=last
    result.update(seconds=time.monotonic()-start,holm=adj)
    print(result["seconds"],adj)
    (OUT/"coverage.json").write_text(json.dumps(result)+"\n")


if __name__=="__main__":
    main()
