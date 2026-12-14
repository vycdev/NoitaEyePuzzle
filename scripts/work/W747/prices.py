from binary import stream
from run import *

def task(n,s,k,rows,hi,cheap):
    return f'{n} {s} {k} {len(rows)} {hi} {cheap} '+c.pack(rows)+'\n'

def controls():
    rng=Random(747)
    tiny=[]
    stat=Counter()
    for i in range(120):
        n=6
        s=rng.randrange(1,c.P)
        mode=i%2
        rows=[[rng.randrange(n) for _ in range(i%15)] for _ in range(i%4+1)]
        eligible={mask(u) for m in range(2,n+1) for u in itertools.permutations(range(n),m)
                  if direct([u],rows,s,mode)}
        tiny.append((task(n,s,mode,rows,n,i%5),eligible))
    samples=list(plants(rng))
    full=[]
    for i,((n,s,mode,rows,_,book),h) in enumerate(samples):
        group=rng.sample(rows,3+i%2)
        full.append((task(n,s,mode,group,max(map(len,book)),70),set(map(mask,book))))
    for group in (tiny,full):
        for (spec,pools),v in zip(group,stream([s for s,g in group],'price')):
            price,nodes,prunes,us,paid=map(int,v)
            assert prunes>=0 and price==bits(paid) and all(bits(p&~paid)<=1 for p in pools)
            stat['tiny' if group is tiny else 'full']+=1
            stat['pools']+=len(pools)
    return stat

def run():
    t=time.monotonic()
    out=dict(controls=controls(),cells={})
    out['ctl_s']=time.monotonic()-t
    print(out,flush=True)
    data=inputs()
    for m in (4,3,5):
        items=list(menu())
        if m==3 and '--triples' in sys.argv:
            items=items[:int(sys.argv[sys.argv.index('--triples')+1])]
        for item in items:
            d,r,s,k=item
            packet=data[c.name(d,r)]
            cell=out['cells'].setdefault(tag(*item),{})
            sets=list(itertools.combinations(range(9),m))
            if m==5:
                sets=[q for q in sets if all(cell[''.join(map(str,v))][0]>=45 for v in itertools.combinations(q,4))]
                if not sets:continue
            tasks=[task(82,s,k,[packet[i] for i in q],56,30) for q in sets]
            lines=stream(tasks,'price')
            results=[]
            for q,v in zip(sets,lines):
                bound,nodes,prunes,us,paid=map(int,v)
                assert prunes<0 or bound==bits(paid)
                cell[''.join(map(str,q))]=[bound,nodes,prunes,us]
                results.append(bound)
            out['seconds']=time.monotonic()-t
            save('prices',out)
            print(m,tag(*item),max(results),sum(x>=45 for x in results),round(out['seconds'],2),flush=True)
            if time.monotonic()-t>1700:return
if __name__=='__main__':run()
