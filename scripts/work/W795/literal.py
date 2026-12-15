"""W795 literal arm, rank selection vs physical forward lists, including frames."""
from model import *
import time

def verify(B,f,s,book,a,dr,w):
    g=B[0] if f==1 else w[2]
    rebuilt=w[:f]
    result=[]
    fail=None
    for t,x in enumerate(w[f:]):
        if g==x:
            assert t==0
            fail=[t,g,x,-1,-1,-1,-1]
            break
        y=B.index(x)-int(B.index(g)<B.index(x))
        b=(a[g]+y)%82
        c=book[b]
        pool=[j for j,z in enumerate(book) if z==c]
        o=sum(0<(b-j)%82<=y for j in pool)
        q=L.ORD[s](len(pool),dr[t])
        # Fresh stable deletion and rotated book, exact fraction at the same clock.
        d=list(B); d.remove(g)
        rotated=book[a[g]:]+book[:a[g]]
        r=d.index(x)
        l=rotated[r]
        choices=[j for j,bch in enumerate(rotated) if bch==l]
        u=Fraction(dr[t],W.P)
        pick=int(u*len(choices) if s=='F' else u*(len(choices)-1)+Fraction(1,2))
        assert (r,l,choices.index(r),len(choices),pick)==(y,c,o,len(pool),q)
        if q!=o:
            assert d[choices[pick]]!=x
            fail=[t,g,x,y,len(pool),o,q]
            break
        rebuilt.append(d[choices[pick]])
        result.append(c)
        g=x
    assert rebuilt==w[:f+len(result)]
    if fail is None: assert rebuilt==w
    return fail,''.join(result)

def scan():
    t=time.monotonic()
    out=[]
    for name,ws,D in packets():
        hist=Counter(); details=[]; hits=0; deleted=0
        for i,f,s in C.SETTINGS:
            B=D[L.NAMED[i][0]]
            a,dr=fixed(i)
            for label,book in books().items():
                row=[]
                for j,w in enumerate(ws):
                    fail,txt=verify(B,f,s,book,a,dr,w)
                    if fail is None:
                        print('READ',name,i,f,s,label,W.PANELS[j],repr(txt),flush=True)
                        hits+=1
                    elif fail[3]<0: deleted+=1
                    row.append(fail)
                    hist[len(txt)]+=1
                if name=='eye': details.append([i,f,s,label,row])
        print(name,hist,hits,deleted,flush=True)
        out.append(dict(packet=name,hist=dict(hist),complete=hits,deleted=deleted,first=details))
    save('literal.json',dict(fields='stop frame sampler book nine_first_failures',conflict='t g x y m observed required',
         keys=W.KEYWORDS,books=books(),turns=[fixed(i)[0] for i in range(3)],rows=out,elapsed=time.monotonic()-t))
if __name__=='__main__': scan()
