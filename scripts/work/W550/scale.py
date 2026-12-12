"""Fixed-null stack-depth sensitivity. Packed polynomial coefficients are exact integers."""
from double import *

def series_mul(x,length,bits):
    # x * (1+z+...+z**(length-1)) evaluated at z=2**bits.
    if length==1: return x
    y=series_mul(x,length//2,bits)
    y+=y<<((length//2)*bits)
    if length%2:y+=x<<((length-1)*bits)
    return y

def joint(groups):
    ways=math.prod(math.prod(range(1,2*q,2)) for q in groups)
    # Every partial history extends to at least one full history, so a lane
    # wider than the final number of matchings can never propagate a carry.
    bits=ways.bit_length()+1
    states={(0,0):1}
    for q in sorted(groups,reverse=True):
        for t in range(2*q):
            nxt=defaultdict(int)
            for (h,o),x in states.items():
                if t+h<2*q: nxt[h+1,o]+=x
                if h: nxt[h-1,o+h-1]+=series_mul(x,h,bits)
            states=nxt
        assert all(h==0 for h,o in states)
    hist={}
    mask=(1<<bits)-1
    for (_,o),x in states.items():
        for n in range(o+1):
            if x&mask: hist[3*n+2*(o-n),o-n+2*sum(groups)]=x&mask
            x>>=bits
        assert not x
    assert sum(hist.values())==ways
    return hist

def modify(s,q,k,r):
    a=list(s[1:4*q:2])
    if not q: return tuple(s)
    assert len(set(a))==q
    if k==0:
        r.shuffle(a)
    else:
        vals=list(dict.fromkeys(a))
        a=[]
        for i in range(0,q,k):
            b=vals[i:i+k]
            a.extend(b+b[::-1])
    out=list(s)
    out[1:4*q:2]=a
    assert Counter(zip(s,s[1:]))==Counter(zip(out,out[1:]))
    return tuple(out)

def pair(seqs):
    nc=[quad(s) for s in seqs]
    assert nc==[sweep(s) for s in seqs]
    return tuple(map(sum,zip(*nc)))

def main():
    start=time.monotonic()
    x,_,runs=load()
    groups=[3*((b-a-1)//12) for _,a,b in runs]
    h=joint(groups)
    total=sum(h.values())
    Q=sum(groups)
    rows=[]
    for k in range(1,25):
        K=sum(q//k*math.comb(k,2)+math.comb(q%k,2) for q in groups)
        u,v=3*K,2*Q
        top=sum(t for (a,b),t in h.items() if a*v>=b*u)
        rows.append(dict(k=k,nc=(u,v),S=score(u,v),ge=top,p=top/total))
    old=json.loads((OUT/'power.json').read_text())
    assert rows[2]['ge']==old['D']['numerator'] and total==old['D']['denominator']
    assert rows[-1]['ge']==1
    out=dict(denominator=total,bins=len(h),rows=rows,exact_seconds=time.monotonic()-start)
    print(out['exact_seconds'],[(z['k'],z['p']) for z in rows],flush=True)
    records=[]
    for i in range(24):
        y=plant(x,runs,'pos','J'+str(i))
        base=[tuple(y[p][a:b]) for p,a,b in runs]
        r=rng('J.neg',i)
        obs=[]
        for k in range(25):
            paths=[modify(s,q,k,r) for s,q in zip(base,groups)]
            assert all(t[0]==s[0] and t[-1]==s[-1] for s,t in zip(base,paths))
            counts=pair(paths)
            if k: assert counts==rows[k-1]['nc']
            obs.append(score(*counts))
        gen=fastN(y,runs)
        samplers=list(map(EulerSampler,base))
        refs=[]
        for kind in ['N','D']:
            vals=[]
            for j in range(199):
                r=rng(f'J.{i}.{kind}',j)
                w=gen(r) if kind=='N' else [tuple(o.draw(r)) for o in samplers]
                vals.append(score(*pair(w)))
            refs.append(vals)
        calls=[]
        for t in obs:
            z=[infer(t,v) for v in refs]
            calls.append([decision(z)]+[v['p'] for v in z])
        records.append(dict(negative=obs[0],calls=calls))
    calls=[sum(r['calls'][k][0] for r in records) for k in range(25)]
    out.update(negative_calls=calls[0],records=records,seconds=time.monotonic()-start)
    for row,t in zip(rows,calls[1:]): row['calls']=t
    print(calls,out['seconds'])
    (OUT/'scale.json').write_text(json.dumps(out,indent=1)+'\n')
if __name__=='__main__': main()
