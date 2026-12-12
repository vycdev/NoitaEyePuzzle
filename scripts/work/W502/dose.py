"""Plant independently of the atlas. Reuse run.test without changing thresholds."""
from run import *

def starts(r,n,k):
    # Deleting each pair's second cell gives k distinct positions.
    return [a+i for i,a in enumerate(sorted(r.sample(range(24,n-k),k)))]

def plant(r,lead,d,shared):
    def pairs():
        labels=r.sample(BASE,8)
        return list(zip(labels[::2],labels[1::2]))
    common=pairs() if shared else None
    rows=[]
    positions=[]
    for j,n in enumerate(LENS):
        targets=common or pairs()
        cuts=starts(r,n,4*d)
        copies=targets*d
        r.shuffle(copies)
        fixed={0:lead}
        for i,(a,b) in zip(cuts,copies):
            fixed[i]=a
            fixed[i+1]=b
        row=bytearray()
        for i in range(n):
            if i in fixed:
                row.append(fixed[i])
            else:
                v=r.randrange(83)
                while v in (row[-1],fixed.get(i+1)):
                    v=r.randrange(83)
                row.append(v)
        assert len(fixed)==1+8*d and no_doubles(row)
        assert Counter(tuple(row[i:i+2]) for i in cuts)==Counter(targets*d)
        rows.append(bytes(row))
        positions.append([[i,targets.index(w)] for i,w in zip(cuts,copies)])
    return rows,positions,common

def visibility(positions):
    return [[sum(i in EDGES[j] and t==a for i,t in cuts) for a in range(4)]
            for j,cuts in enumerate(positions)]

def measure(vis):
    supports=[[sum(row[a]>0 for row in side) for a in range(4)]
              for side in [vis[:6],vis[6:]]]
    return [sum(x>=2 and y>=2 for x,y in zip(*supports))>=3,
            not any(x>=2 and y for x,y in zip(*supports)),
            not any(x+y>=4 for x,y in zip(*supports))]

def main():
    chart,_=load()
    for arm in ['pre1','pre2','pre3','pre4','local4']:
        records=[]
        start=time.monotonic()
        for i in range(24):
            rows,pos,common=plant(rng(arm,i),chart.index(66),int(arm[-1]),arm!='local4')
            rec=test(rows,arm+'.'+str(i))
            vis=visibility(pos)
            learned=[a for a in rec['trace'] if tuple(a[:2]) in (common or [])]
            records.append(dict(rec,vis=vis,positions=pos,pairs=common,
                                true_learned=len(learned),true_savings=sum(sum(a[8:]) for a in learned),
                                true_d=sum(sum(v>0 for v in a[8:])>=2 for a in learned)))
        summary=dict(calls=sum(l['call'] for l in records),seconds=time.monotonic()-start)
        if arm!='local4':
            summary['events']=list(map(sum,zip(*(measure(l['vis']) for l in records))))
        print(arm,summary,flush=True)
        save(arm+'.json',dict(summary,records=records))

if __name__=='__main__': main()
