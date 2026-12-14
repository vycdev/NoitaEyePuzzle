from blocks import *
from excess import best

def run():
    t=time.monotonic()
    out=dict(controls=controls(True),batches=[])
    out['ctl_s']=time.monotonic()-t
    print(out,flush=True)
    data=inputs()
    prev=json.loads((OUT/'blocks.json').read_text())
    assert prev['cells']==36*3486 and all(not row['counts'] for row in prev['union'].values())
    assert all(v[1]==0 for g in prev['batches'] for v in g['cells'].values())
    pooled={k:set() for k in data}
    by_h={k:[set() for _ in range(84)] for k in data}
    calls=0
    for arm,a,b in [(0,i,min(i+5,83)) for i in range(1,84,6)]+[(-1,i,min(i+3,82)) for i in range(1,83,4)]:
        specs=[task(82,s,k,data[c.name(d,r)],3,4 if arm==0 else 56,a,b,arm) for d,r,s,k in menu()]
        lines=iter(bulk(specs))
        stats={}
        for item in menu():
            d,r,s,k=item
            tr=c.name(d,r)
            rows=[]
            for h in range(a,b+1):
                x=list(map(int,next(lines)))
                assert x[0]==h and x[1]+x[2]==(h if arm==0 else 83-h)
                calls+=x[1]+x[2]
                for pool in x[8:]:
                    assert bits(pool)<=7
                    ranks=[i for i in range(82) if pool&1<<i]
                    assert any(check(order,s,k,h,j,data[tr])
                               for j in (range(1,h+1) if arm==0 else range(h+1,84))
                               for order in itertools.permutations(ranks))
                    pooled[tr].add(pool)
                    by_h[tr][h].add(pool)
                rows.append(x[:8]+[len(x)-8])
            sums=list(map(sum,zip(*rows)))
            stats[tag(*item)]=sums[1:4]+[max(x[4] for x in rows)]+sums[5:]
        assert not list(lines)
        out['batches'].append(dict(arm=arm,first=a,last=b,cells=stats))
        if (arm==0 and b==83) or (arm<0 and b==82):
            summary={}
            for tr,pools in pooled.items():
                ub,j=best([(p,()) for p in sorted(pools)],CAP)
                fixed=max(sum(bits(p)-2 for p in group) for group in by_h[tr])
                summary[tr]=dict(sizes=Counter(map(bits,pools)),excess=ub,nodes=j,fixed_bound=fixed)
            out['inside' if arm==0 else 'all']=summary
            print(summary,flush=True)
        out.update(seconds=time.monotonic()-t,cpu=cpu(),cells=calls)
        print(arm,a,b,calls,round(cpu(),2),sum(map(len,pooled.values())),flush=True)
        save('private_clocks',out)
        if cpu()>1650:break
if __name__=='__main__':run()
