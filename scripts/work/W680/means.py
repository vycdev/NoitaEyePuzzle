"""Finite-source expectations of fixed shared_1 effects. No per-key output."""
import json
import time
import numpy as np
import benchmark as b
from conditional import BANKS
from symmetry import orbit


def transitions(text,n,lengths,copy,cuts):
    """Marginal adjacent plaintext pair tables, summed at each clock."""
    # The second child at a fork must avoid the first child's draw too.
    # After the first free character, every suffix comes from its own window.
    size=len(text)
    a=np.frombuffer(text,'u1').astype(np.int32)
    pairs=(n*a[:-1]+a[1:]).astype(np.intp)
    eye=np.eye(n,dtype=bool)
    avoid_two=~(eye[:,None,:]|eye[None,:,:])
    out=np.zeros((3,max(lengths),n,n))
    weights=[]
    kernels={}
    def joint(i,k):
        p=weights[i]
        m=np.bincount(pairs[k-1:k-1+len(p)],weights=p,minlength=n*n)
        return m.reshape(n,n)

    for i,(par,k,sibs) in enumerate(copy):
        starts=size-lengths[i]+1
        if not k:
            w=np.full(starts,1/starts)
        else:
            assert copy[par][1]<k
            at=a[k:k+starts]
            counts=np.bincount(at,minlength=n).astype(float)
            assert (counts>0).sum()>=3
            # A sibling copying the parent's branch letter adds no exclusion.
            others=[j for j in sibs[1:] if copy[j][1]==k]
            if not others:
                prob=counts*(~eye)
                kernel=prob/prob.sum(axis=1,keepdims=True)
            else:
                j,=others
                assert copy[j][0]==par
                prob=counts*avoid_two
                kernel=(kernels[j][:,:,None]*prob/prob.sum(axis=2,keepdims=True)).sum(axis=1)
            kernels[i]=kernel
            boundary=joint(par,k)@kernel
            w=(boundary.sum(axis=0)[at]/counts[at])
        assert abs(w.sum()-1)<1e-10
        weights.append(w)
        if i not in cuts:
            continue
        assert cuts[i]>=k
        for t in range(cuts[i],lengths[i]):
            M=boundary if k==t else joint(i,t)
            assert abs(M.sum()-1)<1e-9
            out[0,t]+=M
            out[1,t]+=np.outer(M.sum(axis=1),M.sum(axis=0))
            out[2,t]+=1/(n*n)
    return out


def finite():
    # Exhaust all redraw-legal tuples including a three-way fork and a
    # later fork from a previously conditioned child.
    text=bytes([0,2,1,2,0,1,1,2,1,0,0,2])
    lengths=[5,4,6,5]
    copy=[(0,0,[]),(0,1,[0]),(0,1,[0,1]),(1,3,[1])]
    cuts={0:1,1:1,2:1,3:3}
    expected=transitions(text,3,lengths,copy,cuts)
    brute=np.zeros_like(expected[0])
    count=0
    mass=0.
    def visit(prefix,weight):
        nonlocal count,mass
        i=len(prefix)
        if i==len(copy):
            count+=1
            mass+=weight
            for j,line in enumerate(prefix):
                for t in range(cuts[j],lengths[j]):
                    brute[t,line[t-1],line[t]]+=weight
            return
        p,k,sibs=copy[i]
        starts=[s for s in range(len(text)-lengths[i]+1)
                if all(text[s+k]!=prefix[j][k] for j in sibs)]
        assert starts
        for s in starts:
            line=(prefix[p][:k] if k else b'')+text[s+k:s+lengths[i]]
            visit(prefix+[line],weight/len(starts))
    visit([],1.)
    assert abs(mass-1.)<1e-11
    err=float(np.abs(brute-expected[0]).max())
    assert err<1e-11
    return dict(tuples=count,error=err)


def stats(v):
    return dict(mean=float(v.mean()),sd=float(v.std()),central95=np.quantile(
        v,[.025,.975],method='inverted_cdf').tolist())


def analyze(li,book):
    n=len(b.ALPH[li])
    M=transitions(book,n,b.LENS,b.COPY,b.CUT)
    assert np.allclose(M.sum(axis=(1,2,3)),817)
    matrix=b.W[np.ix_(list(b.D),list(b.D))]
    np.fill_diagonal(matrix,0)
    weight=matrix-orbit(matrix,range(74))
    effects=[]
    for r in range(BANKS):
        rng=b.rng_for(3,2,li,r)
        read,rows=b.generate(rng,2,n)
        q=np.frombuffer(rows[0],'u1')
        sites=np.empty((max(b.LENS),n),dtype='u1')
        sites[0]=list(read)
        for t in range(1,len(sites)):
            sites[t]=q[sites[t-1]]
        sub=weight[sites[:-1,:,None],sites[1:,None,:]]
        assert (sites[:-1,:,None]!=sites[1:,None,:]).all()
        effects.append(np.einsum('tij,xtij->x',sub,M[:,1:]))
    actual,marginal,uniform=np.array(effects).T
    sampled=json.loads((b.OUT/f'conditional_shared_1_{b.LANG[li]}.json').read_text())['D']
    result=dict(window_counts=[len(book)-l+1 for l in b.LENS],actual=stats(actual),
                sampled_mean=sampled['mean_delta'],sampled_range=sampled['bank_deltas'])
    for name,v in [('independent',marginal),('uniform',uniform)]:
        rms=float(np.sqrt(np.mean((v-actual)**2)))
        result[name]=dict(**stats(v),rmse=rms,ratio=float(rms/actual.std()))
    return result


def main():
    start=time.monotonic()
    report={'tiny':finite(),'cells':{}}
    for li,book in enumerate(b.read_books()):
        c=analyze(li,book)
        report['cells'][b.LANG[li]]=c
        print(b.LANG[li],c,flush=True)
    report['sufficient']=all(c['independent']['ratio']<.5 for c in report['cells'].values())
    report['seconds']=round(time.monotonic()-start,3)
    b.dump('means.json',report)


if __name__=='__main__':
    main()
