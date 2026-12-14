"""Finite text integration for a fixed common gather. No target data input."""
import json
import sys
import time
import numpy as np
import benchmark as b
from conditional import BANKS
from means import transitions
from persist import lookup
from symmetry import orbit


def fork(cost,first,second=None):
    """PGF of a branch group given the previous and current parent letters."""
    n=len(cost)
    f,x=first
    A=(~np.eye(n,dtype=bool))*f
    A/=A.sum(axis=1,keepdims=True)
    # Shift each child's distribution by the entry edge for this parent.
    def shift(t):
        values=np.zeros((n,n,t.shape[1]+cost.max()))
        i,j=np.indices((n,n))
        for d in range(int(cost.max())+1):
            values[i[cost==d],j[cost==d],d:d+t.shape[1]]=t[j[cost==d]]
        return values
    X=shift(x)
    if second is None:
        return A@X
    g,y=second
    Y=shift(y)*g[None,:,None]
    denom=1-g[:,None]-g[None,:]
    np.fill_diagonal(denom,1.)
    assert np.min(denom)>0
    K=A/denom
    # For excluded s, first child a: second can use all choices except
    # s and a. Polynomial multiplication via FFT, padded beyond support.
    width=X.shape[-1]+Y.shape[-1]-1
    fft_size=1<<(int(width)-1).bit_length()
    fft=lambda v:np.fft.rfft(v,n=fft_size)
    X,Y=fft(X),fft(Y)
    V=(K@X)*(Y.sum(axis=1,keepdims=True)-Y)-K@(X*Y)
    result=np.fft.irfft(V,n=fft_size)[...,:width]
    assert np.max(np.abs(result.sum(axis=-1)-1))<1e-10
    assert result.min()>-1e-10
    return result


def law(text,V,lens,depths):
    """Exact finite-window sum, subject to floating-point rounding."""
    # The topology is the W680 one. W2 contributes no score, so its
    # conditional distribution needs only E1's letter at its fork.
    n=V.shape[-1]
    a=np.frombuffer(text,'u1').astype(np.int32)
    pairs=(n*a[:-1]+a[1:]).astype(np.intp)
    flat=V.reshape(len(V),-1)
    def line(i,group=None):
        k=depths[i] if i else depths[3]
        count=len(text)-lens[i]+1
        raw=np.zeros(count,dtype=np.int32)
        if i!=3:
            for t in range(k+int(i!=0),lens[i]):
                raw+=flat[t,pairs[t-1:t-1+count]]
        first=a[k:k+count]
        width=int(raw.max())+1
        total=np.bincount(first,minlength=n)
        if group is None:
            v=np.bincount(first*width+raw,minlength=n*width).reshape(n,width)
        else:
            d,child=group
            assert d>k
            loc=pairs[d-1:d-1+count]
            # For each parent window first letter and internal score,
            # group by the pair at its children's branch.
            ix=(first*width+raw)*(n*n)+loc
            hist=np.bincount(ix,minlength=n*width*n*n).reshape(n*width,n*n)
            m=child.shape[-1]
            blocks=(hist@child.reshape(n*n,m)).reshape(n,width,m)
            v=np.zeros((n,width+m-1))
            for z in range(width):
                v[:,z:z+m]+=blocks[:,z,:]
        cond=v/np.maximum(total,1)[:,None]
        # Values with zero probability are never selected. Complete their
        # conditional laws with mass at zero to keep identities explicit.
        cond[total==0,0]=1
        assert np.allclose(cond.sum(axis=1),1,rtol=0,atol=1.e-10)
        return total/count,cond

    def group(j,x,y=None):
        k=depths[j]
        return k,fork(V[k],x,y)
    # E4/W4/E5 first, then E3, W3, W2, finally E1/W1/E2.
    e4=line(6,group(7,line(7),line(8)))
    e3=line(4,group(6,e4))
    w2=line(3,group(4,e3,line(5)))
    left_mass,left=line(0,group(1,line(1),line(2)))
    right=fork(np.zeros((n,n),dtype=int),w2)[0]
    dist=sum(z*np.convolve(u,v) for z,u,v in zip(left_mass,left,right))
    assert abs(dist.sum()-1)<1e-10 and dist.min()>-1e-10
    return dist


def tiny():
    text=bytes(range(4))*2+bytes([0,1])
    lens=[6]*9
    depths=[0,4,4,1,2,2,3,4,4]
    t,x,y=np.indices((6,4,4))
    V=(t+2*x+3*y+x*y)%4
    pmf=law(text,V,lens,depths)
    brute=np.zeros_like(pmf)
    leaves=0
    def visit(lines,prob,score):
        nonlocal leaves
        i=len(lines)
        if i==9:
            brute[score]+=prob
            leaves+=1
            return
        k=depths[i]
        p,_,sibs=b.COPY[i]
        choices=[]
        for j in range(len(text)-lens[i]+1):
            w=text[j:j+lens[i]]
            if all(w[k]!=lines[s][k] for s in sibs):
                choices.append((lines[p][:k] if k else b'')+w[k:])
        for w in choices:
            more=0 if i==3 else sum(V[t,w[t-1],w[t]] for t in range(max(k,1),len(w)))
            visit(lines+[w],prob/len(choices),score+more)
    visit([],1.,0)
    err=float(np.abs(pmf-brute).max())
    assert err<1e-10
    return dict(max_error=err,tuples=leaves)


def seeded(n):
    # Independent synthesis of the key schedule already checked in C.
    draw=b.replay.draws(234899046)
    mix=lambda q:bytes(b.replay.shuffle(draw,q))
    assert mix(b.ID)==b.D
    read=mix(b.ID)[:n]
    mix(list(range(n)))  # consume n-1 steps for the dummy class shuffle
    img=mix(b.complement(read))[:n]
    order=mix(b.complement(img))
    d=dict(zip(read+b.complement(read),img+order))
    q=bytes(d[i] for i in b.ID)
    return read,q


def value(slots,weight,M):
    V=np.zeros_like(M,dtype=weight.dtype)
    V[1:]=weight[slots[:-1,:,None],slots[1:,None,:]]
    return float(np.einsum('tij,tij->',V,M)),V


def order(deck):
    mat=b.W[np.ix_(list(deck),list(deck))]
    np.fill_diagonal(mat,0)
    return mat


def quantify(text,slots,mat,M):
    mean,V=value(slots,mat,M)
    dist=law(text,V,b.LENS,[k for _,k,_ in b.COPY])
    error=float(abs(mean-np.dot(dist,np.arange(len(dist)))))
    assert error<1e-7
    cdf=np.cumsum(dist)
    q=np.searchsorted(cdf,[.025,.5,.975])
    # Reject an endpoint too close to accumulated floating-point error.
    assert min(np.min(abs(cdf-p)) for p in [.025,.5,.975])>1.e-10
    return dict(mean=mean,quantiles=q.tolist(),mean_error=error)


def main(li):
    start=time.monotonic()
    report={'tiny':tiny()}
    n=len(b.ALPH[li])
    text=b.read_books()[li]
    M=transitions(text,n,b.LENS,b.COPY,b.CUT)[0]
    d=order(b.D)
    avg=orbit(d,range(74))
    read,q=seeded(n)
    stream=json.loads((b.OUT/'stream.json').read_text())
    key=stream['keys']['shared_1_'+b.LANG[li]]
    assert b.digest(read+q*n)==key['bank_sha256']
    sites=lookup(q,read).T
    for name,mat in [('D',d),('D9',order(b.D9))]:
        report[name]=quantify(text,sites,mat,M)
        print(name,report[name],flush=True)

    def inputs(r):
        rng=b.rng_for(3,2,li,r)
        read,rows=b.generate(rng,2,n)
        sham=np.frombuffer(b.D,'u1').copy()
        rng.shuffle(sham[:74])
        return lookup(rows[0],read).T,[d,order(sham)]
    effects=[]
    for r in range(BANKS):
        sites,mats=inputs(r)
        effects.append([value(sites,m-avg,M)[0] for m in mats])
    assert abs(np.mean(np.array(effects)[:,0])-json.loads((b.OUT/'means.json').read_text())[
        'cells'][b.LANG[li]]['actual']['mean'])<1e-9
    report['stress']={}
    for arm,name in enumerate(('D','sham')):
        endpoints=[]
        errors=[]
        inside=0
        for r in sorted(range(BANKS),key=lambda j:(effects[j][arm],j))[:10]:
            if time.monotonic()-start>=600:
                break
            sites,mats=inputs(r)
            res=quantify(text,sites,mats[arm],M)
            lo,_,hi=res['quantiles']
            endpoints.append(lo)
            inside+=int(lo<=78<=hi)
            errors.append(res['mean_error'])
        report['stress'][name]=dict(completed=len(endpoints),unknown=10-len(endpoints),
                    inside=inside,lower_range=[min(endpoints),max(endpoints)] if endpoints else None,
                    max_mean_error=max(errors) if errors else None)
        print(report['stress'][name],time.monotonic()-start,flush=True)
    report['seconds']=round(time.monotonic()-start,3)
    b.dump('distribution_'+b.LANG[li]+'.json',report)


if __name__=='__main__':
    main(b.LANG.index(sys.argv[1]))
