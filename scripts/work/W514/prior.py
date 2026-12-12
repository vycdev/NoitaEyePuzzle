"""A simultaneous source-law statement with no deck key."""
from design import *
from plants import lengths,w,trie,generate
import math,subprocess
from scipy.stats import binom
from scipy.special import betaln
from scipy.optimize import brentq

N=120000
runes=w.book_runes('XLVIII')
spec=[]
for p,width in enumerate(lengths):
    d=max([depths[q,p] for q in range(p)]+[0])
    siblings=[q for q in range(p) if depths[q,p]==d]
    spec.append((width,d,siblings))

def source(p,text):
    rng=Random(w.seed(p,0))
    words=[]
    for width,d,sibs in spec:
        # The shorter prefix checks are inherited from the longest
        # parent. Only sibling fork letters remain to be tested.
        for _ in range(10000):
            start=rng.randrange(len(text)-width+1)
            if all(text[start+d]!=words[q][d] for q in sibs):
                prefix=words[sibs[0]][:d] if sibs else b''
                words.append(prefix+text[start+d:start+25])
                break
        else:return b'\xff'*225
    return b''.join(words)

def simulate():
    texts=[r[1].encode() for r in runes]
    for i in range(480):
        assert source(511000+i,texts[i//10])==get(511000+i)[0].tobytes()
    seen=Counter()
    rng=Random(514514)
    draws=[]
    for i in range(N):
        p=5140000+i
        j=rng.randrange(24,48)
        sample=source(p,texts[j])
        if not seen[j]:
            _,key=generate(p-48200,*runes[j],lengths,trie,depths)
            assert sample==''.join(word[:25] for word in key['words']).encode()
        seen[j]+=1
        draws.append(sample)
    assert len(seen)==24
    return np.frombuffer(b''.join(draws),np.uint8).reshape(N,225),[seen[j] for j in range(24,48)]

def logtail(n,k,p):
    # First term plus the remaining tail by the binomial mass recurrence.
    first=-math.log(n+1)-betaln(k+1,n-k+1)+k*math.log(p)+(n-k)*math.log1p(-p)
    r=total=1.
    for j in range(k,n):
        r*=(n-j)/(j+1)*p/(1-p)
        total+=r
        if r<1e-20:break
    return first+math.log(total)

def run():
    start=perf_counter()
    x,freq=simulate()
    ok=x[:,0]!=255
    n=int(ok.sum())
    counts=sum((part[:,a]==part[:,b]).sum(0) for part in np.array_split(x[ok],120))
    assert np.array_equal(counts,[(x[ok,i]==x[ok,j]).sum() for i,j in pairs])
    vote=counts>n//2
    losses=np.minimum(counts,n-counts)
    cutoff=N*8//100
    small=np.flatnonzero(losses<cutoff)
    print('eligible',len(small), 'min',losses.min(),'max',losses.max(),perf_counter()-start,flush=True)
    spec=np.array([a[small],b[small],vote[small]],np.uint8).T
    m=len(small)
    raw=subprocess.check_output([TMP/'intersections'],input=np.array([N,m],np.int32).tobytes()+spec.tobytes()+x.tobytes())
    hist=np.frombuffer(raw,np.uint32).reshape(m,m)
    assert np.array_equal(np.diag(hist),losses[small])
    both=hist+np.tril(hist,-1).T
    # Second implementation, packed bit intersections. Validate all cells.
    masks=[]
    for i,j,v in spec:
        z=((x[:,i]==x[:,j])!=v)&ok
        masks.append(int.from_bytes(np.packbits(z),'little'))
    for i,mask in enumerate(masks):
        alt=[(mask&other).bit_count() for other in masks[:i+1]]
        assert np.array_equal(alt,hist[i,:i+1])
    np.fill_diagonal(both,0)
    charges=2*losses[small]-np.partition(both,-8,axis=1)[:,-8:].sum(1,dtype=np.int64)
    chosen=np.argsort(charges,kind='stable')[:9]
    floor=min(cutoff,int(charges[chosen].sum())//2)
    menu=math.comb(len(pairs),9)*512
    alpha=.01
    if floor>N*.05:
        logp=logtail(N,floor,.05)+math.log(menu)
        lower=brentq(lambda p:logtail(N,floor,p)+math.log(menu/alpha),.001,floor/N)
        assert abs(binom.logsf(floor-1,N,lower)+math.log(menu/alpha))<1e-6
    else:logp,lower=0,0
    receipt=dict(N=N,caps=N-n,per_rune=freq,counts=counts.tolist(),eligible=m,menu=menu,
        floor=floor,log10_adjusted=min(0,logp/math.log(10)),loss_lower=lower,
        lowest_nine=[[int(small[i]),int(charges[i])] for i in chosen],seconds=perf_counter()-start)
    t.save(OUT/'prior.json',receipt)
    print({k:v for k,v in receipt.items() if k!='counts'})
if __name__=='__main__':run()
