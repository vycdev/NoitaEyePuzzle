"""Verify every dual row and column of the mixed path bound."""
import itertools, time
from trial import OUT,load
from windows import BANKS
from check import U,dual

def reduced(rows,q,bank):
    n=max(map(len,rows))
    assert all(min(cell)==0 and len(cell)==83 for row in q for cell in row)
    table=[]
    for t in range(n):
        live=[i for i,row in enumerate(rows) if t<len(row)]
        a={i:[U*int(y not in bank)-q[i][t][y] for y in range(83)] for i in live}
        start=min(sum(a[i][(rows[i][t]-s)%83] for i in live) for s in range(83))
        cost=[None]*(2*n)
        cost[n+t]=start
        for u in range(t):
            c=sum(a[i][(rows[i][t]-rows[i][u])%83] for i in live)
            p=sum(min(x+q[i][u][(rows[i][t]-y)%83] for y,x in enumerate(a[i])) for i in live)
            cost[u]=min(c,p)
        table.append(cost)
    return table

def tiny(bank):
    rows=[[4,57,79,6],[59,20,19,80],[72,4,0,9]]
    q=[[[((i+1)*7+x*(t+1))%83*120 for x in range(83)] for t in range(4)] for i in range(3)]
    for row in q:
        for cell in row:
            m=min(cell)
            for x in range(83):cell[x]-=m
    w=reduced(rows,q,bank)
    # Exhaust all 4-clock mixed chronological covers and every initial value
    # per independent chain, minimizing rank exceptions additively.
    tested=0
    for pred in itertools.product(*(range(-1,t) for t in range(4))):
        ids=[t for t in pred if t!=-1]
        if len(set(ids))!=len(ids):continue
        for pattern in itertools.product('CP',repeat=len(ids)):
            f=dict(zip(ids,pattern))
            exact=0
            for t,u in enumerate(pred):
                if u>=0:continue
                best=100
                for s in range(83):
                    count=0
                    for row in rows:
                        j=t
                        x=s
                        while True:
                            p=(row[j]-x)%83
                            count+=p not in bank
                            if j not in f:break
                            x=p if f[j]=='P' else row[j]
                            j=pred.index(j)
                    best=min(best,count)
                exact+=best
            assert sum(w[t][u if u!=-1 else t+4] for t,u in enumerate(pred))<=U*exact
            tested+=1
    return tested

def run():
    start=time.perf_counter()
    rows=[v[1:] for v in load().values()]
    n=max(map(len,rows))
    for bank in BANKS:
        stream=iter((OUT/f'free{len(bank)}.txt').read_text().splitlines())
        score,*v=map(int,next(stream).split()[2:])
        q=[[list(map(int,next(stream).split())) for c in r] for r in rows]
        assert next(stream,None) is None
        w=reduced(rows,q,bank)
        dual(w,score,v[:n],v[n:])
        print(len(bank),score,(score+U-1)//U,tiny(bank),time.perf_counter()-start)
if __name__=='__main__':run()
