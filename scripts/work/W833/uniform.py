"""Follow-up 7. Exact edit propagation over all invertible pair keys."""
from collections import Counter
import statistics
from model import *
sys.path.insert(0,str(HERE))  # Prefer W833 over similarly named W733 modules.
from forks import print_by_inverse
from controls import fork

def classify(p,u,v):
    a,b=u[0]%p,u[1]%p
    c,d=v[0]%p,v[1]%p
    if not (a or b): return 'zero' if not (c or d) else 'last'
    if not (c or d): return 'first'
    return 'independent' if (a*d-b*c)%p else 'proportional'

def proof(p,u,v):
    # Cumulative counts at the last changed pair and one and two later.
    kind=classify(p,u,v)
    if kind=='zero': return [p**4]*3
    if kind=='last': return [0,p*p,2*p*p-p]
    n1=2*p*p-p+(p*p if kind=='proportional' else 0)
    return [p*p,n1,n1+(0 if kind=='first' else p*p-p)]

def exhaustive(p,pairs):
    counts=np.zeros((len(pairs),3),dtype='i8')
    for s in range(0,p**4,65536):
        idx=np.arange(s,min(s+65536,p**4),dtype='i4')
        a,b,c,d=idx//p**3,idx//p**2%p,idx//p%p,idx%p
        for i,((r,h),(k,l)) in enumerate(pairs):
            x=(a*r+b*h+k)%p
            y=(c*r+d*h+l)%p
            for n in range(3):
                counts[i,n]+=np.count_nonzero((x==0)&(y==0))
                if n<2: x,y=(a*x+b*y)%p,(c*x+d*y)%p
    for i,(u,v) in enumerate(pairs):
        assert counts[i].tolist()==proof(p,u,v)
    return counts

def fields():
    bank={}
    for p in (2,3,5,41):
        pairs=[((0,0),(0,0)),((0,0),(1,0)),((1,0),(0,0)),((1,0),(1,0)),((1,0),(0,1))]
        if p<41:
            pairs+=list(product(list(product(range(p),repeat=2)),repeat=2))
        else:
            r=rng('basis')
            for _ in range(2):
                while True:
                    a,b,c,d=[r.randrange(p) for _ in range(4)]
                    if (a*d-b*c)%p: break
                j=r.randrange(1,p)
                pairs+=[((a,b),(j*a%p,j*b%p)),((a,b),(c,d)),((0,0),(c,d))]
        counts=exhaustive(p,pairs)
        bank[p]=dict(checks=len(pairs),cum={classify(p,u,v):c.tolist()
                         for (u,v),c in zip(pairs,counts,strict=True)})
    return bank

def sample(src,lang,k):
    text,alpha,_=src
    r=rng(f'edits/{lang}/{k}')
    m=rng(f'uniform/{lang}/{k}')
    menu=list(product(CELLS,KEYS,'JS'))
    r.shuffle(menu)
    counts=Counter()
    for i in range(2000):
        cell,word,mode=menu[i%len(menu)]
        mapping=chart(lang+mode,word)
        j=r.randrange(len(text)-79)
        a=text[j:j+80]
        b=a[:20]+''.join(r.choice(alpha.replace(c,'')) for c in a[20:20+k])+a[20+k:]
        pa,pb=([mapping[c] for c in row] for row in (a,b))
        delta=[y-x for x,y in zip(pa[20:24],pb[20:24])]
        u,v=(delta[:2],delta[2:]) if k>2 else ([0,0],delta[:2])
        for h,(n2,n41) in enumerate(zip(proof(2,u,v),proof(41,u,v))):
            counts[f'cum{h}']+=n2*n41
        counts['denom']+=82**4
        counts['fields_'+classify(2,u,v)+'_'+classify(41,u,v)]+=1
        def rand(n): return tuple(m.randrange(82) for _ in range(n))
        while True:
            M=rand(4)
            if math.gcd(det(M),82)==1: break
        N,offset=rand(4),rand(2)
        za,zb=(forward(p,M,N,offset) for p in (pa,pb))
        U=np.array(invert(M)).reshape(2,2)
        H=(-np.array(N).reshape(2,2)@U)%82
        w=(H@u+v)%82
        end=22 if k>2 else 20
        first=None
        for t in range(end,end+8,2):
            assert (U@w%82).tolist()==[(zb[j]-za[j])%82 for j in (t,t+1)]
            if not np.any(w) and first is None: first=(t-end)//2
            w=H@w%82
        assert first!=3
        assert (first is not None)==(za[end+4:]==zb[end+4:])
        ga,gb=(print_by_inverse(cell,z) for z in (za,zb))
        for glyphs,z in ((ga,za),(gb,zb)):
            assert glyphs==wire(cell,cell.deck,z,[cell.deck[74],66,5][:cell.h])[cell.h:]
        x=fork(ga,gb)
        if x<=40 and cell.rule[0]=='SD': assert first is not None
        counts['n']+=1
        counts['observed'+str(first)]+=1
        counts['le4']+=int(x<=4)
        counts['returned']+=int(x<=40)
        counts['hidden']+=int(first is not None and x>40)
        counts['transient']+=int(first is None and x<=40)
    return dict(counts)

if __name__=='__main__':
    start=time.perf_counter()
    verified=fields()
    src=S.sources()
    stats={l:{k:sample(src[l],l,k) for k in range(1,5)} for l in LANGS}
    save('uniform.json',dict(fields=verified,stats=stats,**timed(start)))
