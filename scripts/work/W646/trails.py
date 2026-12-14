from draws import *
from collections import Counter
import resource,subprocess,time

def paths(wire,a,b,k):
    raw=''.join(' '.join(map(str,[a,b,k,len(row),*row]))+'\n' for row in wire)
    lines=subprocess.check_output([BULK/'trails'],text=True,input=raw).splitlines()
    assert len(lines)==9
    result=[]
    for line,old in zip(lines,wire):
        it=iter(map(int,line.split()))
        nodes=next(it)
        chart={}
        for _ in range(next(it)):
            cost,d=next(it),next(it)
            row=[next(it) for _ in old]
            assert old[:25]==row[:25] and old[-1]==row[-1]
            assert Counter(zip(old,old[1:]))==Counter(zip(row,row[1:]))
            assert hamming([row],[old])==d
            text=audit.invert([row],[a,b,0])
            assert sum(x>=29 for x in text[0])==cost
            assert emit(text,[a,b,0])==[row]
            chart[cost]=(d,row)
        assert next(it,None) is None
        result.append((nodes,chart))
    return result

def combine(parts,relax):
    bycost={0:(0,[])}
    bydist={0:0}
    for chart in parts:
        new={}
        alt={}
        for c,(d,row) in chart.items():
            for old,(prior,rows) in bycost.items():
                if old+c not in new or new[old+c][0]<prior+d:
                    new[old+c]=(prior+d,rows+[row])
            for pre,cost in bydist.items():
                alt[pre+d]=min(alt.get(pre+d,1028),cost+c)
        bycost,bydist=new,alt
    best=min((c for c,(d,_) in bycost.items() if d>=199),default=1028)
    assert best==min((c for d,c in bydist.items() if d>=199),default=1028)
    return best,bycost.get(best),max((d for d,_ in bycost.values()),default=-1)

def run(c,counts,replay):
    wire=c['wire']
    fixed=[b[:25] for b in wire]
    prefixes={}
    for pair in running.PAIRS:
        rows=audit.invert(fixed,(*pair,0))
        prefixes[pair]=[sum(x>=29 for x in row) for row in rows]
    order=sorted(prefixes,key=lambda p:sum(prefixes[p]))
    lower=1028
    best=1028
    attempts=[]
    witness=None
    # Initial upper bound: mix original and the two sampled routes per panel.
    a,b=c['key'][:2]
    base=[]
    for j,w in enumerate(wire):
        options={0:(0,w)}
        for twin in c['twins']:
            r=twin['wire'][j]
            cost=sum(v>=29 for v in audit.invert([r],(a,b,0))[0])
            d=hamming([w],[r])
            if d>options.get(cost,(-1,None))[0]:options[cost]=(d,r)
        base.append(options)
    best,(d,rows),_=combine(base,False)
    assert samples.check_null(wire,rows)==d
    witness=dict(a=a,b=b,wire=rows,d=d)
    for a,b in order:
        floor=sum(prefixes[a,b])
        if floor>=best:break
        lo=floor
        for k in [0,1,2,4,8,16,32]:
            data=paths(wire,a,b,k)
            top,offer,dist=combine([v for _,v in data],False)
            if top<best:
                best=top
                d,rows=offer
                assert samples.check_null(wire,rows)==d
                witness=dict(a=a,b=b,wire=rows,d=d)
            relaxed=[]
            for j,(nodes,values) in enumerate(data):
                bound=max(prefixes[a,b][j],0 if nodes>20000000 else k+1)
                z=dict(values)
                z[bound]=(len(wire[j])-26,None)
                relaxed.append(z)
            local=combine(relaxed,True)[0]
            lo=max(lo,local)
            attempts.append(dict(a=a,b=b,K=k,upper=top,lower=lo,nodes=[n for n,_ in data],
                           max_distance=dist,frontiers=[{str(c):d for c,(d,_) in z.items()} for _,z in data]))
            print(a,b,k,lo,best,max(n for n,_ in data),flush=True)
            if lo>=best:break
        lower=min(lower,lo)
    if witness:
        out=running.solve(witness['wire'],running.tables_for(counts))
        audit.verify(witness['wire'],out,replay)
        witness['out']=out
    print(c['key'],lower,best,len(attempts),flush=True)
    return dict(lower=lower,upper=best,prefixes=[sum(prefixes[p]) for p in running.PAIRS],
                attempts=attempts,witness=witness)

if __name__=='__main__':
    start=time.monotonic()
    books,counts,replay=sources()
    results=[run(c,counts,replay) for c in generate(books,'development',False)]
    write(OUT/'trails.json',dict(wall=time.monotonic()-start,
          cpu=resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime,rows=results))
