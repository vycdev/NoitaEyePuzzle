from run import *

def scan(cases):
    specs=''.join(f'{n} {s} {m} {len(rows)} '+c.pack(rows)+'\n' for n,s,m,rows in cases)
    r=subprocess.run([str(GEN/'small')],input=specs,text=True,stdout=subprocess.PIPE,check=True)
    lines=[list(map(int,x.split())) for x in r.stdout.splitlines()]
    assert len(lines)==len(cases)
    return lines

def check():
    rng=Random(747)
    tiny=[(6,rng.randrange(1,c.P),i%2,[[rng.randrange(6) for _ in range(i%17)] for _ in range(1+i%5)])
          for i in range(250)]
    for (n,s,mode,rows),counts in zip(tiny,scan(tiny)):
        for j,(m,k) in enumerate(itertools.product([2,3],[0,1])):
            expected=sum(all(any(direct([v],group,s,mode) for v in itertools.permutations(pool))
                             for group in ([[row] for row in rows] if k else [rows]))
                         for pool in itertools.combinations(range(n),m))
            assert expected==counts[j]
    packets=inputs()
    cases=[(82,s,m,packets[c.name(d,r)]) for d,r,s,m in menu()]
    results=scan(cases)
    out={}
    for i,stem in enumerate(('eyes','relax')):
        data=json.loads((OUT/(stem+'.json')).read_text())['cells']
        out[stem]={}
        for item,case,row in zip(menu(),cases,results):
            cell=data[tag(*item)]
            assert all(x[2] is False for x in cell['decisions'])
            _,stats,pools,_=next(execute([case+(56,[])],local=i))
            assert [v[:8]+v[-1:] for v in stats]==[v[:8]+v[-1:] for v in cell['detail']]
            assert [stats[j][-1] for j in range(2)]==[row[i],row[2+i]]
            assert len(pools)<=20
            # Exhaust all subfamilies. Bound savings by disjoint union.
            best=0
            stack=[(0,0,0)]
            visits=0
            while stack:
                start,used,saved=stack.pop()
                visits+=1
                best=max(best,saved)
                stack.extend((j+1,used|p,saved+bits(p)-1)
                             for j,p in enumerate(pools[start:],start) if p&used==0)
            assert all(covers(82,a,pools,CAP)[0]==(a==82-best)
                       for a in range(82-best,max(0,82-best-2),-1))
            out[stem][tag(*item)]=dict(minimum=82-best,subfamilies=visits,pairs=row[i],triples=row[2+i])
    out.update(small_cpu=results[-1][-1]/1e6,tiny=len(tiny))
    return out

if __name__=='__main__':
    t=time.monotonic()
    out=check()
    out['seconds']=time.monotonic()-t
    save('audit',out)
    print(out['seconds'],out['small_cpu'])
