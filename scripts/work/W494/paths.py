"""Upper certificate on supported reads, using paths of one card at a time."""
from collections import deque
from itertools import product
import json
import time
import trial as t
from audit import OLD


def graph(n,seq,moves):
    # Each bit is the initial slot or last event that this card came from.
    slots=[1<<i for i in range(n)]
    parents=[]
    for i,(j,opts) in enumerate(zip(seq,moves)):
        parents.append(slots.pop(j))
        lo,hi=min(opts),max(opts)
        slots=[(slots[x-1] if x>lo else 0) |
               (slots[x] if x<hi else 0) |
               (1<<(n+i) if x in opts else 0) for x in range(n)]
    return parents


def independent(n,seq,moves):
    # Start each single-card trajectory afresh. Stop on its next visit.
    parents=[0]*len(seq)
    for node in range(n+len(seq)):
        where={node} if node<n else set(moves[node-n])
        for i in range(max(0,node-n+1),len(seq)):
            j=seq[i]
            if j in where:
                parents[i]|=1<<node
                where.remove(j)
            if not where:
                break
            lo,hi=min(moves[i]),max(moves[i])
            new=set()
            for h in where:
                after=h-int(h>j)
                if after>=lo:
                    new.add(after+1)
                if after<hi:
                    new.add(after)
            where=new
    return parents


def bits(mask):
    while mask:
        b=mask&-mask
        yield b.bit_length()-1
        mask-=b


def certify(n,parents,good,paid,extra=0):
    # Charge nonnegative tolls once globally, then bound net visits per card.
    lengths=[0]*(n+len(parents))
    for i in reversed(range(len(parents))):
        length=lengths[n+i]+1-paid[i]
        for src in bits(parents[i]):
            lengths[src]=max(lengths[src],length)
    others=sorted((lengths[v] for v in range(n) if v not in good),reverse=True)
    return sum(paid)+sum(lengths[v] for v in good)+sum(others[:extra])


def upper(n,parents,good,extra=0):
    m=len(parents)
    pool=n+2*m
    source=pool+1
    sink=source+1
    adj=[[] for _ in range(sink+1)]

    def edge(u,v,cap,cost):
        adj[u].append([v,cap,cost,len(adj[v])])
        adj[v].append([u,0,-cost,len(adj[u])-1])

    for v in good:
        edge(source,v,1,0)
    if extra:
        edge(source,pool,extra,0)
        for v in range(n):
            if v not in good:
                edge(pool,v,1,0)
    for i,mask in enumerate(parents):
        # Entry n+m+i and exit n+i. Only one path can claim the event.
        edge(n+m+i,n+i,1,-1)
        edge(n+i,sink,n+1,0)
        for src in bits(mask):
            edge(src,n+m+i,n+1,0)

    def shortest(roots):
        q=deque(roots)
        dist=[10**6]*len(adj)
        prev=[None]*len(adj)
        active=set(roots)
        for u in roots:
            dist[u]=0
        while q:
            u=q.popleft()
            active.remove(u)
            for k,(v,cap,w,_) in enumerate(adj[u]):
                if cap and dist[v]>dist[u]+w:
                    dist[v]=dist[u]+w
                    prev[v]=(u,k)
                    if v not in active:
                        active.add(v)
                        q.append(v)
        return dist,prev

    hits=0
    while True:
        d,prev=shortest([source])
        if d[sink]>=0:
            break
        hits-=d[sink]
        v=sink
        while v!=source:
            u,k=prev[v]
            e=adj[u][k]
            e[1]-=1
            adj[v][e[3]][1]+=1
            v=u
    edge(sink,source,n+1,0)
    edge(source,sink,n+1,0)
    d,_=shortest(range(len(adj)))
    paid=[max(0,1+d[n+i]-d[n+m+i]) for i in range(m)]
    assert certify(n,parents,good,paid,extra)==hits
    reach=(1<<n)-1 if extra else sum(1<<j for j in good)
    blocked=[]
    for i,p in enumerate(parents):
        if reach&p:
            reach|=1<<(n+i)
        else:
            blocked.append(i)
    assert hits<=m-len(blocked)
    return dict(blocked=blocked,paid=paid,deficit=m-hits)


def choices(seq,alphabet):
    if alphabet=='free':
        return [set(range(83)) for _ in seq]
    return [{(j+1+t.ABC.index(c))%83 if c!='*' else 82 for c in alphabet} for j in seq]


def evaluate(seq,moves,k):
    good=set(range(30))
    if k==45:
        good.update(range(68,83))
    p=graph(83,seq,moves)
    assert independent(83,seq,moves)==p
    return upper(83,p,good)


def controls():
    n=4
    good={0,1}
    strict=0
    for s in product(range(n),repeat=4):
        moves=[{(j+1)%n,(j+2)%n} for j in s]
        p=graph(n,s,moves)
        assert independent(n,s,moves)==p
        costs=[]
        for order in product(*moves):
            deck=list(range(n))
            cost=0
            for j,q in zip(s,order):
                v=deck.pop(j)
                cost+=v not in good
                deck.insert(q,v)
            costs.append(cost)
        lb=upper(n,p,good)['deficit']
        assert lb<=min(costs)
        strict+=lb<min(costs)
    print('strict',strict)
    for text in t.verse():
        s=t.inverse(text,'AB+')
        assert evaluate(s,choices(s,t.B),30)['deficit']==0
    return strict


def main():
    start=time.perf_counter()
    strict=controls()
    packet=t.inputs()
    for arm in t.MENU:
        key=t.params(arm)[1]
        for raw in packet:
            s=raw[2:]
            moves=[{82 if arm.endswith('E') else (j+t.ABC.index(key[i%len(key)])+1)%83}
                   for i,j in enumerate(s)]
            text=t.decode(s,arm)
            for k in (30,45):
                exact=sum(c not in t.HEAD and (k==30 or not c.isalpha()) for c in text)
                assert evaluate(s,moves,k)['deficit']==exact
    out={}
    for name,key in [('phrase',t.B),('title',t.A),('union',t.B+OLD+t.A+'*'),
                     ('upper',t.HEAD[:-1]+'*'),('free','free')]:
        out[name]={}
        for k in (30,45):
            rows=[evaluate(s[2:],choices(s[2:],key),k) for s in packet]
            out[name][k]=rows
            deficits=[r['deficit'] for r in rows]
            print(name,k,sum(len(r['blocked']) for r in rows),sum(deficits),deficits)
    elapsed=time.perf_counter()-start
    print(elapsed)
    (t.OUT/'paths.json').write_text(json.dumps(dict(seconds=elapsed,strict=strict,rows=out))+'\n')


if __name__=='__main__':
    main()
