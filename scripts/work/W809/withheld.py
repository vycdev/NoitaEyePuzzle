"""Fresh unsealed practice checks with both the grouping and digits withheld."""
from domain import C,W,L,rng,old,tape,trace,save,turns,verify
from decide import valid,Route
from practice809 import material
from collections import Counter
import itertools,time

def tiny(p):
    r=rng('catalog')
    stats=Counter()
    for j in range(120):
        n=4+j%3
        dr=tape(j%3);s='RF'[j%2]
        ev=[(r.randrange(n+1),r.randrange(n),r.randrange(7)) for _ in range(r.randint(1,20))]
        l=2+(j//3)%2
        books=list(old.partitions(n))
        A=r.randint(1,n)
        truth=False
        for w in itertools.product(range(n),repeat=l):
            for b in books:
                if len(set(b))==A:
                    truth |= valid(ev,dr,s,w,b)
                    stats['products']+=1
        z=p.run(ev,dr,s,l,A,n=n)
        assert z['status']==('YES' if truth else 'NO')
        stats[z['status']]+=1
    return stats

def packets():
    r=rng('withheld')
    for lang in (0,1):
        alpha=W.ALPHA[lang];text=old.P.kal(lang)
        for j in range(24):
            l=2+j%7
            i,B,f,s,_,base=material(r,'free',lang,j)
            A=37 if j>=12 else len(alpha)
            book=list(base)
            for k in range(A-len(alpha)):
                idx=r.choice([v for v,c in enumerate(book) if book.count(c)>=3])
                book[idx]=str(k)
            r.shuffle(book)
            book=''.join(book)
            assert len(set(book))==A
            w=[r.randrange(82) for _ in range(l)]
            if j%2 and l>=3:w[-1]=w[0]
            p=turns(B,w)
            ws=[];texts=[]
            for h,size in enumerate(old.P.LENS):
                o=r.randrange(len(text)-size)
                letters=text[o:o+size-f]
                texts.append(letters)
                ws.append([W.C0[h],66,5][:f]+old.encode(B,f,s,book,p,tape(i),letters))
            assert verify(ws,B,f,s,i,w,book)==[(None,c) for c in texts]
            ev=trace(ws,B,f)
            assert valid(ev,tape(i),s,w,book)
            a=r.choice(ws)
            k=r.randrange(f+1,len(a)-1)
            a[k]=r.choice([v for v in B if v not in a[k-1:k+2]])
            yield lang,i,f,s,l,A,ev,trace(ws,B,f)

def main():
    start=time.monotonic()
    p=Route(0);q=Route(1,'catalog')
    stats=tiny(q)
    print(stats,flush=True)
    rows=[]
    for lang,i,f,s,l,A,pos,change in packets():
        for edit,ev in enumerate((pos,change)):
            pair=[]
            for x in (p,q):
                z=x.run(ev,tape(i),s,l,A,limit=.25)
                if z['status']!='CAP':
                    if not edit:assert z['status']=='YES'
                    if pair and pair[0]['status']!='CAP':assert pair[0]['status']==z['status']
                pair.append(z)
            rows.append([lang,i,f,s,l,A,edit,pair])
        print(len(rows)//2,A,l,[[v['status'] for v in u[-1]] for u in rows[-2:]],flush=True)
    p.close();q.close()
    save('withheld',dict(tiny=stats,rows=rows,elapsed=time.monotonic()-start,cpu=[p.cpu,q.cpu]))

if __name__=='__main__':main()
