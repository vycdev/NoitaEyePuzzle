from binary import stream
from run import *

def task(n,k,lo,hi,rows,queries=()):
    return f'{n} {k} {lo} {hi} {len(rows)} {len(queries)} '+c.pack(rows)+' '+c.pack(queries)+'\n'

def direct_degree(rows,group,k):
    edge=set()
    for row in rows:
        seq=[x for x in row if x in group]
        edge.update(zip(seq,seq[1:]))
    if k==3 and any(x==y for x,y in edge):return False
    return all(sum(x==z and x!=y for x,y in edge)<=k and sum(y==z and x!=y for x,y in edge)<=k
               for z in group)

def controls():
    rng=Random(747)
    tiny=[]
    stat=Counter()
    for i in range(160):
        k=2+i%2
        n=8
        lo=3+i%3
        hi=6+i%3
        rows=[[rng.randrange(n) for _ in range(i%27)] for j in range(1+i%4)]
        expected={mask(u) for m in range(lo,hi+1) for u in itertools.combinations(range(n),m)
                  if direct_degree(rows,u,k)}
        tiny.append((task(n,k,lo,hi,rows),expected))
    for (spec,expected),v in zip(tiny,stream([s for s,e in tiny],'degree')):
        assert sorted(expected)==sorted(map(int,v[6:]))
        stat['tiny']+=1
        stat['yes']+=len(expected)
        stat['no']+=int(v[4])-len(expected)
    full=[]
    for alphabet,text in ctl.books():
        a=len(alphabet)
        for k in (2,3):
            for m in range(5,84-a):
                perm=rng.sample(range(82),82)
                group=perm[:m]
                book=[group]+[perm[m+j::a-1] for j in range(a-1)]
                steps=rng.sample(range(1,m),k)+([0] if k==2 else [])
                rows=[]
                for n in c.LENS:
                    off=rng.randrange(len(text)-n)
                    u=0
                    row=[]
                    for x in text[off:off+n]:
                        j=alphabet.index(x)
                        if j==0:
                            u=(u+rng.choice(steps))%m
                            row.append(group[u])
                        else:row.append(book[j][0])
                    rows.append(row)
                assert direct_degree(rows,group,k)
                full.append(task(82,k,5,56,rows,[group]))
                stat['events']+=sum(map(len,rows))
    assert all(v[0]=='0' for v in stream(full,'degree'))
    stat['books']=len(full)
    return stat

def run():
    t=time.monotonic()
    out=dict(controls=controls(),cells={})
    out['ctl_s']=time.monotonic()-t
    print(out,flush=True)
    for k in [2,3]:
        for tag0,rows in inputs().items():
            v=stream([task(82,k,5,56,rows)],'degree')[0]
            if v[0]=='CAP':rec=dict(cap=True,nodes=int(v[1]),us=int(v[2]))
            else:
                nodes,prev,nxt,empty,volume,us,*pools=map(int,v)
                assert volume==sum(math.comb(82,m) for m in range(5,57))
                assert all(direct_degree(rows,{y for y in range(82) if (p>>y)&1},k) for p in pools)
                rec=dict(cap=False,nodes=nodes,prev=prev,later=nxt,empty=empty,volume=volume,us=us,
                         counts=Counter(map(bits,pools)),savings_bound=sum(bits(p)-1 for p in pools))
            print(tag0,k,rec,flush=True)
            out['cells'][tag0+('H' if k==2 else 'J')]=rec
            out['seconds']=time.monotonic()-t
            save('degree',out)
if __name__=='__main__':run()
