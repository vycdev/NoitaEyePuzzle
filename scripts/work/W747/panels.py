from blocks import task,bulk
from run import *
from fractions import Fraction

def indices(p):
    while p:
        yield (p&-p).bit_length()-1
        p&=p-1

def price(n,pools,cut):
    if not pools:return 0
    size=max(map(bits,pools))
    scale=math.lcm(*range(1,size+1))
    w=[0]*n
    touching=[[] for _ in range(n)]
    groups=[list(indices(p)) for p in pools]
    for g in groups:
        for i in g:
            w[i]=max(w[i],scale-scale//len(g))
            touching[i].append(g)
    if sum(w)>=cut*scale:
        for i in sorted(range(n),key=lambda j:len(touching[j])):
            w[i]=max([0]+[(len(g)-1)*scale-sum(w[j] for j in g if j!=i) for g in touching[i]])
    assert min(w)>=0
    for p in pools:
        assert sum(w[i] for i in range(n) if p&1<<i)>=(bits(p)-1)*scale
    bound=sum(w)//scale
    assert sum(Fraction(x,scale) for x in w)<bound+1
    return bound

def controls():
    rng=Random(747)
    tiny=Counter()
    for i in range(500):
        n=rng.randrange(4,11)
        pools=set(rng.randrange(1,1<<n) for j in range(1+i%20))
        pools={p for p in pools if bits(p)>1}
        best={0:0}
        for u in pools:
            for v,b in list(best.items()):
                if not u&v:best[u|v]=max(best.get(u|v,0),b+bits(u)-1)
        assert price(n,pools,rng.randint(1,n))>=max(best.values())
        tiny['systems']+=1
        tiny['families']+=len(best)
    supplied=[]
    for i,(case,counts) in enumerate(plants(rng)):
        n,s,k,rows,upper,book=case
        sub=rng.sample(rows,3+i%2)
        supplied.append(task(n,s,k,sub,2,56,1,0,1,[[1,1,len(p),*p] for p in book]))
        tiny['missing']+=82-len(set(itertools.chain(*sub)))
    assert all(v[0]=='Q' for v in bulk(supplied))
    tiny['books']=len(supplied)
    return tiny

def main():
    before=time.monotonic()
    out=dict(controls=controls(),cells={})
    out['ctl_s']=time.monotonic()-before
    print(out,flush=True)
    data=inputs()
    items=list(menu())
    if '--saved' in sys.argv:items=items[:4]
    for item in items:
        d,r,s,k=item
        packet=data[c.name(d,r)]
        result={}
        total=0
        for num in (4,3,5):
            subs=list(itertools.combinations(range(9),num))
            if num==5:subs=[q for q in subs if all(result[''.join(map(str,v))][0]>=45 for v in itertools.combinations(q,4))]
            group={}
            for chunk in range(0,len(subs),8):
                sub=subs[chunk:chunk+8]
                rows=[[packet[i] for i in q] for q in sub]
                specs=[task(82,s,k,x,2,56,1,1,1) for x in rows]
                lines=bulk(specs)
                assert len(lines)==len(sub)
                for q,v,x in zip(sub,lines,rows):
                    h,done,cap,nodes,peak,checked,full,us,*pools=map(int,v)
                    assert done+cap==1 and h==1
                    total+=us
                    bound=82 if cap else price(82,pools,45)
                    if q==subs[0] and not cap:
                        _,stats,other,_=list(execute([(82,s,k,x,56,[])]))[0]
                        assert len(stats[-1])==11 and sorted(pools)==sorted(other)
                    label=''.join(map(str,q))
                    group[label]=[bound,nodes,len(pools)]
            result.update(group)
        out['cells'][tag(*item)]=dict(subsets=result,us=total)
        out.update(seconds=time.monotonic()-before)
        save('panels',out)
        print(tag(*item),[(n,len([q for q in result if len(q)==n]),max([v[0] for q,v in result.items() if len(q)==n],default=0)) for n in (4,3,5)],round(total/1e6,3),flush=True)
        if sum(v['us'] for v in out['cells'].values())>1650e6:break
if __name__=='__main__':main()
