"""Upper bounds over all K alternatives, even without disjointness or common h."""
from windows import *
from collections import Counter


def close(rows,body):
    # <=10 mismatches requires at least one of the first eleven pairs to agree.
    data=[]
    for n,s in rows:
        possible=set()
        for i in range(1,23,2):
            sub=body[i:i+2]
            j=s.find(sub,i)
            while j>=0 and j-i+len(body)<=len(s):
                possible.add(j-i)
                j=s.find(sub,j+1)
        for pos in possible:
            target=s[pos:pos+len(body)]
            d=sum(x!=y for x,y in zip(body[1:25],target[1:25]))
            if d<=10:
                tail=sum(x!=y for x,y in zip(body[25:],target[25:]))
                if tail:data.append((d,tail,target))
    return data


def path(wire,pair,target,back):
    # Reachable edges relaxed to an arbitrary walk. Only costs up to ten matter.
    transitions=set(zip(wire[24:],wire[25:]))
    edges=[[] for _ in range(83)]
    for x,y in transitions:
        edges[y if back else x].append(x if back else y)
    prev={wire[-1] if back else wire[24]:0}
    steps=list(range(25,len(wire)))
    if back:steps.reverse()
    ranks=running.mix(target[1:],pair)
    for t in steps:
        chart=audit.chart(*pair,t%41)
        new={}
        for x,c in prev.items():
            for y in edges[x]:
                if back:
                    v=chart[(audit.CHART[y].index(x)-17*t)%82]
                    cost=c+(v!=target[t])
                else:
                    d=(ranks[t-1]+17*t)%82
                    cost=c+((d+(d>=x))!=y)
                if cost<new.get(y,11):new[y]=cost
        prev=new
        if not prev:return 11
    return prev.get(wire[24] if back else wire[-1],11)


def bound(allrows):
    # Up to one panel has >10 prefix errors, contributing <= m-44 above 4*errors.
    # cost >= d. To be conservative use 4*tail - 4*d (prefix errors do not
    # affect the endpoint-fixed tail), and m - 4*cost.
    free=[max([0]+[min(m-4*cost,4*(tail-d)) for d,tail,cost in candidates
                 if cost<=10]) for m,candidates in allrows]
    return 80+sum(free)+max([0]+[m-44-free[i] for i,(m,_) in enumerate(allrows)])


def main():
    start=time.process_time()
    books=sources()[0]
    rows=[(n,r) for name,band in bands(books) for n,r in band.items()]
    result=[]
    for i,c in enumerate(generate(books,'development',False)):
        by_panel=[close(rows,bytes(row)) for row in c['plain']]
        short=bound([(n-26,[(d,s,d) for d,s,_ in panel]) for n,panel in zip(LENGTHS,by_panel)])
        stats=[]
        for p,pair in enumerate(KEYS):
            wire=emit(c['plain'],(*pair,c['key'][2]))
            if not samples.full(wire):continue
            info=[]
            for row,options in zip(wire,by_panel):
                entries=[]
                for d,s,target in options:
                    e=path(row,pair,target,False)
                    assert e==path(row,pair,target,True)
                    entries.append((d,s,d+e))
                info.append((len(row)-26,entries))
            stats.append([p,bound(info)])
        row=dict(counts=list(map(len,by_panel)),short=short,stats=stats)
        print(i,row['counts'],short,Counter(x[1] for x in stats),flush=True)
        result.append(row)
    write(OUT/'near.json',dict(cpu=time.process_time()-start,results=result))


if __name__=='__main__':main()
