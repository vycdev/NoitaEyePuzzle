"""Common-support lower bounds for the unknown final word."""
import time
import json
import trial as t
import paths
from support import measures,trace


def backwards(s,moves):
    cost=[0]*83
    for j,dests in reversed(list(zip(s,moves))):
        new=[]
        for p in range(83):
            if p==j:
                new.append(1+min(cost[d] for d in dests))
            else:
                x=p-(p>j)
                new.append(min(cost[x+(d<=x)] for d in (min(dests),max(dests))))
        cost=new
    return cost


def forward(s,length):
    # Union of actual permutations, propagated at fixed cost before next visit.
    steps=[5,9,22,28,12,20,20,28,13,28,20,20,28,20,9,5,4,28,13,9,20,28]
    edges=[]
    for i,j in enumerate(s):
        phase=i%(22+length)
        links=[set() for _ in range(83)]
        for q in (range(83) if phase>=22 else [(j+steps[phase])%83]):
            d=list(range(83))
            d.insert(q,d.pop(j))
            for dst,src in enumerate(d):
                links[src].add(dst)
        edges.append(links)
    result=[]
    for start in range(83):
        here={start:0}
        for j,links in zip(s,edges):
            nxt={}
            for p,c in here.items():
                v=c+(j==p)
                for q in links[p]:
                    if v<nxt.get(q,1000):
                        nxt[q]=v
            here=nxt
        result.append(min(here.values()))
    return result


def profits(parents,tolls):
    dp=[0]*(83+len(parents))
    for i in reversed(range(len(parents))):
        for v in paths.bits(parents[i]):
            dp[v]=max(dp[v],dp[83+i]+1-tolls[i])
    return dp[:83]


def add(rows):
    return list(map(sum,zip(*rows)))


def main():
    start=time.perf_counter()
    packet=t.inputs()
    prefix=t.B[:-5]
    audit=json.loads((t.OUT/'audit.json').read_text())
    deck=list(dict.fromkeys(t.A+t.ABC))
    fixed=[]
    for i,row in enumerate(packet):
        s=row[2:25]
        h=trace(s,t.B)
        for verb in ('TULEE','TEKEE'):
            text=audit[verb]['readings']['AB+'][i][:23]
            assert h==[text.count(c) for c in deck]
        assert h==forward(s,5)
        fixed.append(h)
    out=dict(prefix=measures(add(fixed)),prefix_counts=add(fixed),variable=[])
    print(out['prefix'])
    var=json.loads((t.OUT/'variable.json').read_text())
    for length,detail in enumerate(var['result']):
        costs=[]
        rewards=[[],[],[]]
        totals=[0]*3
        for row,panels in zip(packet,detail['panels']):
            s=row[2:]
            moves=[]
            for i,j in enumerate(s):
                k=i%(22+length)
                moves.append([(j+1+t.ABC.index(prefix[k]))%83] if k<22 else range(83))
            h=backwards(s,moves)
            assert h==forward(s,length)
            costs.append(h)
            graph=paths.graph(83,s,moves)
            for k,entry in enumerate(panels):
                toll=entry['paid']
                totals[k]+=sum(toll)
                rewards[k].append(profits(graph,toll))
        floor=measures(add(costs))
        shared=[]
        for vals,toll in zip(rewards,totals):
            r=add(vals)
            allowed=sum(r[:30])+sum(r[68:])+sum(sorted(r[30:68],reverse=True)[:11])
            shared.append(1018-toll-allowed)
        best=[max(x,y) for x,y in zip(floor[4:],detail['bounds'])]
        best[2]=max(best[2],*shared)
        print(length,floor,shared,best,flush=True)
        out['variable'].append(dict(minima=add(costs),measures=floor,toll_bounds=shared,best=best))
    out['seconds']=time.perf_counter()-start
    print(out['seconds'])
    (t.OUT/'common.json').write_text(json.dumps(out)+'\n')


if __name__=='__main__':
    main()
