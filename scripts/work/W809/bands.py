"""W809 noisy ordinals. Integer sixteenths for epsilon."""
from domain import C,W,L,rng,old,packets,tape,trace,save,GEN,OUT,turns
from extend import Reader
from practice809 import material
from collections import Counter
import itertools,time,sys,json
from fractions import Fraction
from functools import lru_cache

@lru_cache(None)
def possible(m,o,s,e):
    # Direct intersection with the two half-open ordinal bins.
    lo=max(0,Fraction(s,W.P)-Fraction(e,16))
    hi=min(1,Fraction(s,W.P)+Fraction(e,16))
    for rule in 'RF':
        l,h=C.bins(m,o,rule)
        if max(lo,l)<=hi and max(lo,l)<h:return True
    return False

def valid(ev,dr,e,w,book):
    n=len(book)
    for x,y,t in ev:
        a=(x+w[x%len(w)])%n
        rotated=book[a:]+book[:a]
        ch=rotated[y]
        if not possible(book.count(ch),rotated[:y].count(ch),dr[t],e):return False
    return True

def cases():
    r=rng('noisy/packets')
    for lang in range(2):
        text=old.P.kal(lang)
        for j in range(24):
            eps=(j//3)%4
            i,B,f,s,_,book=material(r,'free',lang,j)
            l=5+(j+j//4)%4
            w=[0]+[r.randrange(82) for _ in range(l-1)]
            turn=turns(B,w)
            dr=tape(i)
            ws=[]
            for h,size in enumerate(old.P.LENS):
                o=r.randrange(len(text)-size)
                letters=text[o:o+size-f]
                wire=[W.C0[h],66,5][:f]
                g=B[0] if f==1 else 5
                for t,c in enumerate(letters):
                    # Draw the largest and smallest allowed deviations as well as interior ones.
                    delta=r.choice([-1,1,0,r.uniform(-1,1)])
                    state=max(1,min(W.P-1,dr[t]+int(delta*eps*W.P/16)))
                    assert 16*abs(state-dr[t])<=eps*W.P
                    a=turn[g];b=book[a:]+book[:a]
                    loc=[k for k,ch in enumerate(b) if ch==c]
                    q=L.ORD[r.choice('RF')](len(loc),state)
                    g=[x for x in B if x!=g][loc[q]]
                    wire.append(g)
                ws.append(wire)
            ev=trace(ws,B,f)
            assert valid(ev,dr,eps,w,book)
            yield ev,dr,eps,w,book

def checks(p):
    r=rng('noisy/tiny')
    stats=Counter()
    for j in range(96):
        n=4+j%3
        dr=tape(j%3);eps=j//3%4
        ev=[(r.randrange(n+1),r.randrange(n),r.randrange(7)) for _ in range(r.randint(2,20))]
        l=2+(j//12)%2
        books=list(old.partitions(n))
        A=r.randint(1,n)
        truth=False
        for w in itertools.product(range(n),repeat=l):
            for b in books:
                if len(set(b))==A:
                    truth |= valid(ev,dr,eps,w,b)
                    stats['products']+=1
        z=p.trial(ev,dr,'',l,(A,A),n=n,eps=eps)
        if truth:assert z['status']=='OPEN'
        stats[str(truth)+'/'+z['status']]+=1
    for ev,dr,eps,w,book in cases():
        A=len(set(book))
        assert p.trial(ev,dr,'',len(w),(A,A),w=w,eps=eps)['status']=='OPEN'
        stats['supplied']+=1
    return stats

def main(route):
    p=Reader(route,'bands')
    start=time.monotonic()
    stats=checks(p)
    print(route,stats,p.cpu,flush=True)
    records=[]
    for name,ws,D in packets():
        tag='eye' if name=='eye' else 'control'
        rows=[];hist=Counter()
        for e in range(4):
            for i,f in itertools.product(range(3),(1,3)):
                ev=trace(ws,D[L.NAMED[i][0]],f)
                if ev is None:continue
                for l in range(5,9):
                    if p.cpu[tag]>(216 if tag=='eye' else 95):continue
                    z=p.trial(ev,tape(i),'',l,cap=(3 if tag=='eye' else .06),tag=tag,eps=e)
                    hist[z['status']]+=1
                    if tag!='eye':z.pop('levels')
                    rows.append([e,i,f,l,z])
            if tag=='eye':print(e,hist,p.cpu,flush=True)
        print(name,hist,p.cpu,flush=True)
        records.append([name,rows])
        save(f'bands{route}',dict(packets=records,practice=stats,elapsed=time.monotonic()-start,cpu=p.cpu))
    p.close()

if __name__=='__main__':main(int(sys.argv[1]))
