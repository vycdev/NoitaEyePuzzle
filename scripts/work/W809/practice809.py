"""Bilingual full controls. No practice answers written."""
from domain import C, L, W, old, rng, originals, save, tape, turns, verify, trace
from collections import Counter
import itertools
import statistics
import time

def material(r,arm,lang,j):
    i,f,s=C.SETTINGS[j%12]
    B=old.P.D[L.NAMED[i][0]]
    if arm=='literal':
        key=W.KEYWORDS[(j//12)%8]
        w=W.keyvec(key)
        book=originals()[W.LANGS[lang]+'/'+W.CHARTS[(j//96)%3]]
    else:
        w=[r.randrange(82) for _ in range(2+(j//12)%7)]
        if len(w)>2 and j%2==0:
            w[-1]=w[0]
        book=''.join((old.weighted_book if j%3 else old.P.singles_book)(lang,r))
    return i,B,f,s,w,book

def cases(arm,lang):
    r=rng(arm+'/packets/'+str(lang))
    text=old.P.kal(lang)
    for k in range(12):
        j=k+12*(k%8+8*(k%3)) if arm=='literal' else k+12*(k%7)
        i,B,f,s,w,book=material(r,arm,lang,j)
        turn=turns(B,w)
        dr=tape(i)
        ws=[]; plain=[]
        for h,size in enumerate(old.P.LENS):
            start=r.randrange(len(text)-size+f+1)
            p=text[start:start+size-f]
            if h in (1,2,7,8):
                share=(24 if h<3 else 20)-f+1
                p=plain[h-h%3][:share]+p[share:]
            plain.append(p)
            ws.append([W.C0[h],66,5][:f]+old.encode(B,f,s,book,turn,dr,p))
        assert verify(ws,B,f,s,i,w,book)==[(None,p) for p in plain]
        ev=trace(ws,B,f)
        assert C.validate([(B[x],y,t) for x,y,t in ev],turn,book,s,dr)
        yield ev,i,f,s,w,book

def practice(test):
    rows=[]
    for arm,lang in itertools.product(('literal','free'),range(2)):
        for ev,i,f,s,w,book in cases(arm,lang):
            dr=tape(i)
            wrapped=single=slot82=empty=0
            counts=Counter(book)
            for x,y,t in ev:
                a=(x+w[x%len(w)])%82
                wrapped+=a+y>=82
                empty+=y==0
                slot82+=x==82
                single+=counts[book[(a+y)%82]]==1
            assert wrapped
            res=test(ev,dr,s,w,book)
            rows.append(dict(arm=arm,lang=lang,stop=i,frame=f,s=s,length=len(w),
                    repeated=len(w)>len(set(w)),visits=len(ev),wraps=wrapped,
                    singles=single,slot82=slot82,empty=empty,**res))
    return rows

def forks():
    start=time.monotonic()
    stats=[]
    for arm,lang,k in itertools.product(('literal','free'),range(2),range(1,5)):
        r=rng(f'{arm}/forks/{lang}/{k}')
        text=old.P.kal(lang); alpha=W.ALPHA[lang]
        hist=Counter()
        for j in range(2000):
            i,B,f,s,w,book=material(r,arm,lang,j)
            config=B,f,s,book,turns(B,w),tape(i)
            o=r.randrange(len(text)-63)
            p=text[o:o+64]
            q=p[:20]+''.join(r.choice(alpha.replace(x,'')) for x in p[20:20+k])+p[20+k:]
            u,v=[old.encode(*config,z) for z in (p,q)]
            assert u[:20]==v[:20] and u[20]!=v[20]
            x4=next((x for x in range(1,41) if u[20+x:24+x]==v[20+x:24+x]),41)
            assert x4==41 or u[20+x4:]==v[20+x4:]
            # Independent physical replay for each of the 12 base configurations.
            if j<12:
                ws=[[0,66,5][:f]+body for body in (u,v)]
                assert verify(ws,B,f,s,i,w,book)==[(None,p),(None,q)]
            hist[x4]+=1
        stats.append(dict(arm=arm,lang=lang,k=k,hist=hist,median=statistics.median(hist.elements()),
                     small=sum(hist[j] for j in range(1,5))))
        print(arm,lang,k,stats[-1]['median'],stats[-1]['small'],flush=True)
    save('forks',dict(rows=stats,elapsed=time.monotonic()-start))

if __name__=='__main__':
    forks()
