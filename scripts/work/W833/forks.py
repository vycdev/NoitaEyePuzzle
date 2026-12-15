"""Follow-up 5. Conditional exact substitution counts. Practice only."""
from collections import Counter
import numpy as np
from model import *

def print_by_inverse(cell,z):
    B=cell.deck
    pos=[B.index(i) for i in range(83)]
    g=B[0] if cell.h==1 else 5
    moving=cell.rule[0]=='M'
    if moving: pos[B[0]],pos[g]=pos[g],pos[B[0]]
    out=[]
    for t,v in enumerate(z):
        # Invert the decryption lookup explicitly.
        y=clocks(cell.stop)[1-cell.flip][t].index(v)
        r=y+1 if moving else y+(y>=pos[g])
        c=pos.index(r)
        if moving:
            pos[g],pos[c]=r,0
            if cell.rule[1].endswith('U1'):
                pos=[(1+(j-1-r)%82) if j else 0 for j in pos]
        g=c
        out.append(c)
    return out

@lru_cache(None)
def terms(word):
    M,N,b=matrices(word)
    assert math.gcd(det(N),41)==1
    U=np.array(invert(M)).reshape(2,2)
    T=(-U@np.array(N).reshape(2,2))%82
    # Differences are padded to the end of the second pair in all cases.
    second=T@T@U%82
    first=T@second%82
    a,b,c,d,e,f=map(ord,(word*6)[:6])
    def advance(r,s):
        p=(r-a*s)%82
        q=(s-b*p)%82
        return (-(c*p+d*q)%82,-(e*p+f*q)%82)
    # Independent parity orbit in input coordinates. A repeated nonzero
    # pair cannot reach zero. The 41-part must be zero from the outset.
    possible=[]
    for x in product((0,41),repeat=2):
        state=x
        seen=set()
        while state not in seen and state!=(0,0):
            seen.add(state)
            state=advance(*state)
        if state==(0,0): possible.append(x)
    return first,second,possible

def count(word,law,original,k):
    first,second,possible=terms(word)
    X=LAWS[law]
    choices=[[y-x for y in X if y!=x] if i<k else [0] for i,x in enumerate(original)]
    a=np.array(list(product(*choices[:2]))).T
    b=np.array(list(product(*choices[2:]))).T
    def histogram(mat,d):
        x,y=(mat@d)%82
        return np.bincount(82*x+y,minlength=82**2)
    join=int(histogram(first,a)@histogram(-second,b))
    # A difference at the second input must cancel the propagated first
    # input up to one of the zero-reaching parity differences.
    u,v,c,d,e,f=map(ord,(word*6)[:6])
    p=(a[0]-u*a[1])%82
    q=(a[1]-v*p)%82
    x=c*p+d*q
    y=e*p+f*q
    allow=np.zeros((2,82),dtype=bool)
    for i,vals in enumerate(choices[2:]): allow[i,np.array(vals)%82]=True
    direct=sum(int(np.count_nonzero(allow[0,(x+dx)%82] & allow[1,(y+dy)%82]))
               for dx,dy in possible)
    assert direct==join
    return join

def measure(src,lang,k,expect):
    r=rng(f'edits/{lang}/{k}')
    sets=list(product(CELLS,KEYS,'JS'))
    r.shuffle(sets)
    text,alpha,_=src
    accum={}
    observed=Counter()
    for i in range(2000):
        cell,word,mode=sets[i%len(sets)]
        law=lang+mode
        book=chart(law,word)
        j=r.randrange(len(text)-79)
        a=text[j:j+80]
        b=a[:20]+''.join(r.choice(alpha.replace(c,'')) for c in a[20:20+k])+a[20+k:]
        pa,pb=([book[c] for c in row] for row in (a,b))
        za,zb=(forward(p,*matrices(word)) for p in (pa,pb))
        assert literal(za,word)==pa and literal(zb,word)==pb
        ma,mb=(print_by_inverse(cell,z) for z in (za,zb))
        for z,glyphs in ((za,ma),(zb,mb)):
            assert glyphs==wire(cell,cell.deck,z,[cell.deck[74],66,5][:cell.h])[cell.h:]
        diff=''.join('1' if x!=y else '0' for x,y in zip(ma,mb))
        t=diff.index('1')
        h=diff.find('0000',t)
        x=h-t if h>=0 and h-t<=40 else 41
        observed[str(x)]+=1
        gone=(za[26:28]==zb[26:28])
        eventual=next((i for i in range(20+2*((k-1)//2),80,2) if za[i:i+2]==zb[i:i+2]),None)
        assert gone==(eventual is not None)
        if gone:
            assert za[eventual:]==zb[eventual:] and eventual<=20+2*((k-1)//2)+4
        first,second,_=terms(word)
        delta=np.array(pb[20:24])-pa[20:24]
        assert gone==bool(((first@delta[:2]+second@delta[2:])%82==0).all())
        reader='SD' if cell.rule[0]=='SD' else cell.rule[1][-2:]
        if reader=='SD' and h>=0: assert gone
        total=(len(alpha)-1)**k
        exact=count(word,law,pa[20:24],k)
        assert 0<=int(gone)<=exact<=total
        for tag in ('all',mode,reader,reader+'/'+mode,word):
            hist=accum.setdefault(tag,Counter())
            hist.update(dict(n=1,total=total,vanish=exact,observed_vanish=int(gone),
                             vanished_by_last_edit_pair=int(eventual==20+2*((k-1)//2)),
                             return40=int(x<=40),le4=int(x<=4),
                             transient=int(not gone and x<=40),hidden_return=int(gone and x>40)))
    assert dict(observed)==expect['all']['hist']
    print(lang,k,accum['all'],flush=True)
    return accum

if __name__=='__main__':
    start=time.perf_counter()
    prev=json.loads((R/'controls.json').read_bytes())['edits']
    src=S.sources()
    stats={l:{k:measure(src[l],l,k,prev[l][str(k)]) for k in range(1,5)} for l in LANGS}
    save('forks.json',dict(stats=stats,**timed(start)))
