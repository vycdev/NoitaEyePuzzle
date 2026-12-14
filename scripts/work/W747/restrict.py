from rings import inspect,physical
from degree import task as degree_task
from binary import stream
from clique import *

def reduced(n,rows,m,forbid):
    return f'{n} {m} {len(rows)} {len(forbid)} '+c.pack(rows)+' '+' '.join(map(str,forbid))+'\n'

def qualify():
    rng=Random(747)
    stats=Counter()
    for i in range(45):
        n=10
        m=i%3+2
        length=1+(i//3)%4
        rows=[[rng.randrange(n) for _ in range(length)] for _ in range(4)]
        ban=rng.sample(range(n),1+i%3)
        allowed=set(range(n))-set(ban)
        opt=0
        for tape in itertools.product(range(m),repeat=length):
            sizes={0}
            for u in itertools.combinations(allowed,m):
                if any(brute(rows,p,tape) for p in itertools.permutations(u)):
                    sizes.update({v|mask(u) for v in sizes if v&mask(u)==0})
            opt=max(opt,max(map(bits,sizes))//m)
        rec=invoke(reduced(n,rows,m,ban),1)
        assert rec[0]=='OK' and int(rec[4])==max(1,opt)
        stats['cases']+=1
        stats['tapes']+=m**length
    return stats

def large(tr,rows):
    known=json.loads((OUT/'rings.json').read_text())['cells']
    hits=set()
    for k,suf in [(2,'H'),(3,'J')]:
        ref=known[tr+suf]
        assert not ref['capped']
        if not ref['bounds'][1]:continue
        row=stream([degree_task(82,k,5,56,rows)],'degree')[0]
        now=set()
        for u in map(int,row[6:]):
            members=[i for i in range(82) if u&1<<i]
            a=inspect(rows,members,k)
            assert a==physical(rows,members,k)
            if a[1]:now.add(u)
        assert {str(i):j for i,j in Counter(map(bits,now)).items()}==ref['sizes'][1]
        hits.update(now)
    return sorted(hits)

def run():
    t=time.monotonic()
    out=dict(controls=qualify(),cells={})
    out['ctl_s']=time.monotonic()-t
    print(out,flush=True)
    data=inputs()
    for tr in sorted(data,key=lambda x:(x.startswith('D9-SD'),x)):
        rows=data[tr]
        pools=large(tr,rows)
        small=json.loads((OUT/'clique.json').read_text())[tr]
        assert all(small[str(m)][0]=='OK' for m in [2,3,4])
        coarse=[int(small[str(m)][4]) for m in [2,3,4]]
        detail=[]
        for h in range(1,len(pools)+1):
            for groups in itertools.combinations(pools,h):
                free=0
                for u in groups:free|=u
                if bits(free)!=sum(map(bits,groups)):continue
                ban=[i for i in range(82) if free&1<<i]
                extra=len(ban)-h
                limits=coarse[:]
                records=[]
                def ub():
                    return extra+sum((j+1)*v for j,v in enumerate(limits))
                for m in [2,3,4]:
                    if ub()<=44:break
                    b=max(1,limits[m-2]-math.ceil((ub()-44)/(m-1)))
                    r=invoke(reduced(82,rows,m,ban),b)
                    records.append(r)
                    if r[0]=='OK':
                        limits[m-2]=min(limits[m-2],int(r[4]))
                detail.append(dict(extra=extra,bounds=limits,total=ub(),reports=records))
        out['cells'][tr]=dict(large=len(pools),details=detail,
                             upper=max([sum((j+1)*v for j,v in enumerate(coarse))]+[d['total'] for d in detail]))
        print(tr,len(pools),[(v['extra'],v['bounds'],v['total']) for v in detail],flush=True)
        out['seconds']=time.monotonic()-t
        save('restrict',out)
if __name__=='__main__':run()
