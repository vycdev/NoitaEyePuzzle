"""Small exhaustive decisions, nine-panel controls and descriptive fork statistics."""
from itertools import product
from collections import Counter
import statistics
import time
from model import *

def tiny(A,B):
    r=rng('tiny')
    stats=Counter()
    def check(ev,book,s,k=3):
        n=len(book)
        good=0
        # 120 includes all cut points for m<=6. No pairwise or clock propagation.
        for a in product(range(n),repeat=k):
            good+=old.direct(ev,a,book,s,None)
        codes=[]
        for route in A,B:
            row=route.trial(ev,book,s,k)
            assert row[0]!='cap' and (row[0]=='yes')==bool(good),(ev,book,s,good,row)
            codes.append(row[0])
        stats['tables']+=n**k
        stats['yes' if good else 'no']+=1
        stats['/'.join(codes)]+=1
        return good
    for s in 'RF':
        tri=[(i,1,i) for i in range(3)]+[((i+1)%3,2,i) for i in range(3)]
        assert not check(tri,'AABB',s)
        for i in range(3):
            assert check([e for e in tri if e[0]!=i],'AABB',s)
            assert check([e for e in tri if e[2]!=i],'AABB',s)
        assert not check([(0,1,1),(0,2,1)],'AABB',s)
        assert C.bins(2,0,s)[1]==C.bins(2,1,s)[0]==Fraction(1,2)
        for n in range(2,6):
            for book in old.partitions(n):
                ev=sorted(set((r.randrange(3),r.randrange(n),r.randrange(4)) for i in range(r.randrange(4,17))))
                check(ev,book,s)
        for j in range(14):
            ev=[(r.randrange(3),r.randrange(6),r.randrange(4)) for _ in range(12)]
            check(ev,[r.randrange(3) for h in range(6)],s)
    return stats

def material(arm,lang,i,r):
    idx=i%3
    f=(1,3)[i//3%2]
    s='RF'[i//6%2]
    B=W.decks()[L.NAMED[idx][0]]
    chart=W.CHARTS[(i%3+i//3)%3]
    book=books()[W.LANGS[lang]+'/'+chart+'/'+str(r.randrange(9))]
    if arm=='fixed':
        a,dr=fixed(idx)
    else:
        a=[r.randrange(82) for _ in B]
        dr=r.sample(range(1,W.P),200)
    return idx,B,f,s,book,a,dr

def practice(A,B):
    from literal import verify
    rows=[]
    for arm,lang in product(('fixed','free'),range(2)):
        r=rng('practice/'+arm+'/'+str(lang))
        txt=old.P.kal(lang)
        for i in range(12):
            idx,deck,f,s,book,a,dr=material(arm,lang,i,r)
            ws=[]; roots={}; wraps=0; singles=0
            for j,length in enumerate(old.P.LENS):
                z=r.randrange(len(txt)-200)
                letters=txt[z:z+length-f]
                if j//3!=1:
                    share=(24 if j<3 else 20)-f+1
                    letters=roots.setdefault(j//3,letters[:share])+letters[share:]
                xs=old.encode(deck,f,s,book,a,dr,letters)
                w=[W.C0[j],66,5][:f]+xs
                ws.append(w)
                g=L.prev0(deck,f)
                for x,c in zip(xs,letters):
                    wraps+=int(a[g]+[h for h in deck if h!=g].index(x)>=82)
                    singles+=int(book.count(c)==1)
                    g=x
                fail,decoded=verify(deck,f,s,book,a,dr,w)
                assert fail is None and decoded==letters
            assert wraps
            ev,full=ranks(ws,deck,f)
            assert C.validate(ev,a,book,s,dr)
            x=A.trial(ev,book,s,limit=4)
            y=B.trial(sorted(set(e for seq in full for e in seq),reverse=True),book,s,limit=4)
            row=[arm,lang,i,idx,f,s,book,len(ev),wraps,singles,x,y]
            print(arm,lang,i,book[:9],x,y,flush=True)
            assert x[0]==y[0]=='yes'
            rows.append(row)
    return rows

def forks():
    out=[]
    for arm,lang,k in product(('fixed','free'),range(2),range(1,5)):
        r=rng(f'forks/{arm}/{lang}/{k}')
        txt=old.P.kal(lang); alpha=W.ALPHA[lang]
        hist=Counter()
        for i in range(2000):
            idx,B,f,s,book,a,dr=material(arm,lang,i,r)
            j=r.randrange(len(txt)-64)
            plain=txt[j:j+64]
            edit=list(plain)
            for h in range(20,20+k):
                edit[h]=r.choice(alpha.replace(plain[h],''))
            x=old.encode(B,f,s,book,a,dr,plain)
            y=old.encode(B,f,s,book,a,dr,edit)
            assert x[:20]==y[:20] and x[20]!=y[20]
            u=next((h for h in range(1,41) if x[20+h:24+h]==y[20+h:24+h]),41)
            if u<41: assert x[20+u:]==y[20+u:]
            hist[u]+=1
        row=[arm,lang,k,statistics.median(hist.elements()),sum(hist[h] for h in range(1,5)),hist[41],dict(hist)]
        out.append(row)
        print(row[:6],flush=True)
    return out

if __name__=='__main__':
    t=time.monotonic()
    A,B=Route('turns'),Route('clocks')
    stats=tiny(A,B)
    print(stats,flush=True)
    rows=practice(A,B)
    A.close();B.close()
    save('controls.json',dict(tiny=stats,fields='arm lang i stop frame sampler book events wraps singles turns clocks',route=Route.fields,
                              cases=rows,cpu=[A.cpu,B.cpu],elapsed=time.monotonic()-t))
    t=time.monotonic()
    save('forks.json',dict(fields='arm lang k median le4 censored hist',rows=forks(),elapsed=time.monotonic()-t))
