"""A necessary event-capacity condition independent of distinct initial slots."""
from collections import Counter,deque
from common import C,GEN,OUT,P,S,I,H,bind,BOOKS,book,panels,random,time,write,indep,decks,digest,json
from counts import capacities

def positions(deck,w,prev):
    # All selected subsequences, physically rewinding after each branch.
    p=[prev]+list(w)
    def walk(t,seen,r):
        while t<len(w):
            label,k=indep.emit(q,p[t])
            if label==w[t]:
                mask=seen|(1<<t)
                while len(reach)<=r+1: reach.append(0)
                reach[r+1]|=mask
                walk(t+1,mask,r+1)
            q.rotate(k)
            t+=1
    rows=[]
    for b in range(83):
        for d in range(1,83):
            q=deque(deck[(b+i*d)%83] for i in range(83))
            reach=[0]
            walk(0,0,0)
            rows.append(reach)
    return rows

def dp(deck,w,p):
    # For each number of matched visits and consumed tape cards, a union
    # over histories; histories in the same state have identical futures.
    rows=[]
    for b in range(83):
        for d in range(1,83):
            prev=p
            live={(0,b):0}
            for t,y in enumerate(w):
                nexts=live.copy()
                for (n,j),mask in live.items():
                    k=(j+d)%83 if deck[j]==prev else j
                    if deck[k]==y:
                        item=n+1,(k+d)%83
                        nexts[item]=nexts.get(item,0)|mask|(1<<t)
                live=nexts
                prev=y
            v=[0]*(1+max(n for n,_ in live))
            for (n,j),mask in live.items(): v[n]|=mask
            rows.append(v)
    return rows

def domains(l,r):
    a,b=max(map(len,l)),max(map(len,r))
    u=[0]*(a*b)
    v=[0]*(a*b)
    support=[0]*(a*b)
    for left,right in zip(l,r):
        for i,x in enumerate(left):
            for j,y in enumerate(right):
                u[i*b+j]|=x
                v[i*b+j]|=y
                support[i*b+j]=1
    return a,b,u,v,bytes(support)

def prepare(d,w,p):
    both=[]
    for x in w:
        seq=positions(d,x,p)
        assert seq==dp(d,x,p)
        assert bytes(len(s)-1 for s in seq)==capacities(d,x,p)
        both.append(seq)
    return domains(*both)

def closure(v):
    u={0}
    for mask in sorted(set(v),key=lambda x:-bin(x).count('1')):
        u|={a|mask for a in u}
        if len(u)>200000: raise RuntimeError('union limit')
    return sorted(u,key=lambda x:bin(x).count('1'))

def main():
    start=time.monotonic()
    report={}
    ws,_=panels()
    for name,d in decks().items():
        for f,both in ws.items():
            tag=f'{name}-c{f}'
            a,b,u,v,s=prepare(d,both,5 if f==3 else -1)
            sizes=[len(closure(t)) for t in (u,v)]
            print(tag,a,b,sizes,[[bin(row[i]).count('1') for i in indices]
                for row,indices in [(u,range(0,a*b,b)),(v,range(b))]],flush=True)
            report[tag]=dict(a=a,b=b,u=u,v=v,support=list(s),unions=sizes)
    write('event_bounds.json',dict(eye=report,seconds=time.monotonic()-start))

if __name__=='__main__':
    main()
