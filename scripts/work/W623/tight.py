"""Adjacency charging versus direct edge-walk maximization."""
from near import *


def exact(row,pair,target,budget):
    # Work backward from fixed end. States are observed vertices with
    # a path to the endpoint, indexed by exact number of suffix errors.
    edges=[[] for _ in range(83)]
    for x,y in set(zip(row[24:],row[25:])):
        edges[y].append(x)
    states={(row[-1],0):0}
    for t in range(len(row)-1,24,-1):
        chart=audit.chart(*pair,t%41)
        new={}
        for (y,c),value in states.items():
            for x in edges[y]:
                cost=c+(chart[(y-(y>x)-17*t)%82]!=target[t])
                if cost>budget:continue
                key=x,cost
                new[key]=max(new.get(key,-1),value+(y!=row[t]))
        states=new
        if not states:break
    return {c:v for (x,c),v in states.items() if x==row[24]}


def combine(a,b):
    return [max(a[j]+b[k-j] for j in range(k+1)) for k in range(21)]


def main():
    start=time.process_time()
    books=sources()[0]
    rows=[(n,r) for name,band in bands(books) for n,r in band.items()]
    result=[]
    for i,c in enumerate(generate(books,'development',False)):
        by_panel=[close(rows,bytes(row)) for row in c['plain']]
        stats=[]
        for p,pair in enumerate(KEYS):
            wire=emit(c['plain'],(*pair,c['key'][2]))
            if not samples.full(wire):continue
            relax=[0]*21
            audit_dp=[0]*21
            for row,options,src in zip(wire,by_panel,c['plain']):
                z=[v-(v>u) for u,v in zip(row[24:],row[25:])]
                extra=sum(u==v for u,v in zip(z,z[1:]))
                high=len(row)-26
                upper=[0]*11+[high]*10
                measured=upper[:]
                for d,s,target in [(0,0,bytes(src))]+options:
                    floor=d+path(row,pair,target,False)
                    check=exact(row,pair,target,10-d)
                    assert min([d+v for v in check]+[11])==min(floor,11)
                    for e in range(floor,11):
                        r=e-d+s
                        want=min(high,4*r,2*r+extra)
                        observed=max([v for k,v in check.items() if d+k<=e]+[0])
                        assert observed<=want
                        upper[e]=max(upper[e],want)
                        measured[e]=max(measured[e],observed)
                relax=combine(relax,upper)
                audit_dp=combine(audit_dp,measured)
            stats.append([p,relax[-1],audit_dp[-1]])
        print(i,[max(r[k] for r in stats) for k in (1,2)],flush=True)
        result.append(stats)
    write(OUT/'tight.json',dict(cpu=time.process_time()-start,results=result))


if __name__=='__main__':main()
