"""Finite common digit oracle, full-size signals, conflicts and direct small-bank joins."""
from itertools import product
from shared import *
import recur as A
import forward as B

def tiny(m,lengths):
    # All observations, alphabet subsets and taps. Enumerate every common running key.
    # Grouping by distinct panels is unnecessary for the direct oracle.
    L=max(lengths)
    alphas={bits:[i for i in range(m) if bits>>i&1] for bits in range(1,1<<m)}
    masks=np.array(list(alphas),dtype='i4')
    charts=[A.masks(X,m) for X in alphas.values()]
    allrows=[list(product(range(m),repeat=n)) for n in lengths]
    keys=np.array(list(product(range(m),repeat=L)),dtype='i4')
    n=len(keys)
    checks=0
    coeffs=list(product(range(m),repeat=2))
    # Cache B's answers in groups of coefficients for each tiny input.
    def packet(rows):
        return [rows[0],rows[2],[],[],[],[],rows[1]]
    cases=list(product(*allrows))
    # B needs E4 through the shorter clock. E3 need not be reference here.
    expected=np.array([B.test(packet(rows),coeffs,alphas,m) for rows in cases])
    for c,(a,b) in enumerate(coeffs):
        full=[]
        for bank in allrows:
            y=np.asarray(bank,dtype='i4')[:,None,:]
            letters=np.zeros((len(bank),n,L+2),dtype='i4')
            bit=np.zeros((len(bank),n,L),dtype='i4')
            for t in range(y.shape[-1]):
                letters[:,:,t+2]=(y[:,:,t]-keys[:,t]-a*letters[:,:,t+1]-b*letters[:,:,t])%m
                bit[:,:,t]=1<<letters[:,:,t+2]
            full.append(np.bitwise_or.accumulate(bit,axis=2))
        for i,ids in enumerate(product(*(range(len(bank)) for bank in allrows))):
            choices=[d[j] for d,j in zip(full,ids)]
            rows=cases[i]
            for s in (0,1):
                keep=rows if s==0 else (rows[0][:lengths[1]],rows[1])
                count=L if s==0 else lengths[1]
                obs=np.bitwise_or.reduce(choices[:3-s],axis=0)[:,:count]
                direct=((obs[...,None]&~masks)==0).any(axis=0).sum(axis=0)
                assert np.array_equal(direct,A.first(keep,0,a,b,charts,m)), (m,a,b,rows,s)
                assert np.array_equal(direct,expected[i,c,s]),(m,a,b,rows,s)
                checks+=len(charts)
    return dict(m=m,lengths=lengths,keys=n,settings=len(coeffs),alphabets=len(alphas),
                observations=len(cases),scope_comparisons=checks)

def signals():
    rng=random.Random(733)
    src=sources()
    totals=dict(cases=0,joins=0,positive64=0,equal64=0,clash=0,mutation=0,duplicate=0)
    for name,B0 in deals().items():
        for rule in w21.YRULES:
            for law,X in LAWS.items():
                text,alpha,starts=src[law[:2]]
                key=KEYS[totals['cases']//4%8]
                idx=rng.sample(starts.tolist(),24)
                x=encode(src[law[:2]],law,key,idx)
                dup=x[1].copy()
                dup[-1]=X[(X.index(dup[-1])+1)%len(X)]
                x=np.vstack((x,x[0],x[1],dup))
                c=totals['cases']
                a,b=[(2,41),(41,0),(0,40),(80,6),(81,1),(3,7)][(c//4+c%4)%6]
                j=1 if (c//4+c%4)%3 else 0
                rows=[x[i].tolist() for i in range(9)]
                rows[6]=x[j].tolist()
                rows[2]=rows[2][:35]
                rows[4]+=x[12,:5].tolist()
                d=[rng.randrange(82) for _ in range(69)]
                Y=plant(rows,a,b,d)
                h=w21.start_of(*rule)
                msgs=[wire(B0,rule,y,[B0[74+i],66,5][:h]) for i,y in enumerate(Y)]
                assert Y==traced(B0,rule,msgs)
                charts={law:X}
                ia,ib=A.Index(x),B.Index(x)
                for mode in ('clean','third','last'):
                    ys=[y[:] for y in Y]
                    if mode=='third':
                        ys[1][11]=(ys[1][11]-rows[1][11]+81)%82
                    if mode=='last':
                        ys[0][-1]=(ys[0][-1]+1)%82
                    f=A.test(ys,[(a,b)],charts)
                    assert np.array_equal(f,B.test(ys,[(a,b)],charts))
                    if mode=='clean':
                        assert f.ravel().tolist()==[69,64]
                    sums=[feed(row,a,b) for row in x.tolist()]
                    direct=[[(u,v) for u,fu in enumerate(sums) for v,fv in enumerate(sums)
                        if all((fu[t]-fv[t]-ys[0][t]+ys[6][t])%82==0 for t in range(n))]
                        for n in TIERS]
                    assert direct==ia.join(ys,a,b)==ib.join(ys,a,b)
                    assert (0,j) in direct[1]
                    for n in TIERS:
                        ok=A.pinned(ys,X,a,b,x[0],x[j],n)
                        assert ok==B.pinned(ys,X,a,b,x[0],x[j],n)==(mode=='clean' or (mode=='last' and n<64))
                    if mode=='clean':
                        assert (0,j) in direct[2] and (24,24+j) in direct[2]
                        totals['positive64']+=1
                        totals['duplicate']+=1
                        totals['equal64']+=int(j==0)
                        if j:
                            assert (0,26) in direct[1] and (0,26) not in direct[2]
                    if mode=='third':
                        assert (0,j) in direct[2]
                        totals['clash']+=1
                    if mode=='last':
                        assert (0,j) not in direct[2]
                        totals['mutation']+=1
                    totals['joins']+=1
                totals['cases']+=1
    return totals

if __name__=='__main__':
    start=limit()
    info=signals()
    print(info,flush=True)
    save('controls',dict(seed=733,signals=info,tiny=[tiny(3,(3,3,2)),tiny(4,(3,2,1))]),start)
