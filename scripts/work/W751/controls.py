"""Finite oracles and supplied-source physical controls for W751."""
from primary import *


def tiny():
    gl = []
    options = list(itertools.product(range(3),repeat=4))
    for a,b,c,d in options:
        if (a*d-b*c)%3:
            gl.append([[a,b],[c,d]])
    assert len(gl)==48
    mats=np.array(options,np.uint8).reshape(-1,2,2)
    kernels=[kernel(y) for y in mats]
    forms=[row_b(y) for y in mats]
    for t in mats:
        legal={tuple(z.flat) for z in (gl @ t)%3}
        for j,y in enumerate(mats):
            target=tuple(y.flat) in legal
            assert (flag_a(t,kernels[j])==2)==target==(flag_b(t,y)==2)
            assert np.array_equal(reduce_a(dependencies(y))[0],reduce_a(kernels[j])[0])
    return len(mats)**2


def matrix(rng,sz):
    while True:
        m=np.array([rng.choices(range(3),k=sz) for _ in range(sz)],np.int16)
        if len(reduce_a(m)[1])==sz:
            return m


def physical(rng,pair,m,cell,dup):
    stop,start,inv=cell
    deck,_=ind.shuffle(83,234899046,dict(D9=9,D=82,D1=83)[stop])
    q,_=ind.shuffle(82,p.STOPS[stop],81)
    if inv:
        q=p.inverse(q)
    mask=np.array([rng.choices(range(3),k=12) for _ in range(30)],np.int16)
    # Force the two spellings into different blocks of the first packet.
    mask[0,:4]=(T4[dup]+30-(m @ pair[0][0])[:4])%3
    mask[1,8:]=(T4[dup]+30-(m @ pair[0][1])[8:])%3
    assert all(not np.array_equal(mask[i:],mask[:-i]) for i in range(1,len(mask)))
    codes=[]
    for panel,x in enumerate(pair):
        z=((x @ m.T+mask)%3).reshape(-1,4)
        vals=(z @ [27,9,3,1]).tolist()
        encoded=[81 if a==dup and rng.randrange(2) else a for a in vals]
        if panel==0:
            assert vals[0]==vals[5]==dup
            encoded[0],encoded[5]=dup,81
        head=[deck[74+panel*6]]+([66,5] if start==3 else [])
        wire=ind.write_slots(deck,head,p.apply(encoded,q))
        slots,err=p.w.y_sd(deck,wire,start)
        assert err is None and p.w.enc_sd(deck,slots,start,head)==wire
        assert p.apply(slots,p.inverse(q))==encoded
        codes.append(encoded)
    return np.array(codes)


def exercise(t,ix,codes,v,target,expected):
    y=difference(codes,v)
    assert np.array_equal(y,diff_b(codes,v))
    guesses=[]
    for route in 'ab':
        test,[(a,b,_)]=grid(route,codes,values=[v])
        pair=probe(route,t,ix,test)
        if route=='b':
            pair=suffix_test(t,pair,test)
        result=test_pairs(route,t,ix,pair,a,b)
        guesses.append(result)
    counts=[0]*4
    accepted=[]
    for i,j in itertools.product(ix,repeat=2):
        u,w=(t[3*o:3*o+360].astype(int).reshape(-1,12) for o in (i,j))
        d=(u-w).T%3
        f,g=0,0
        for n in [20,30]:
            r1,r2,both=[len(reduce_a(mat[:,:n])[1]) for mat in (d,y,np.vstack([d,y]))]
            status=int(both==r2)+int(both==r2==r1)
            if n==20:
                f=status
            elif f==2:
                g=status
        counts[0]+=int(f>0)
        counts[1]+=int(f==2)
        counts[2]+=int(g>0)
        counts[3]+=int(g==2)
        if f==2 and i<j:
            accepted.append((int(i),int(j),g))
        if (i,j)==target:
            assert (f==2,g==2)==expected
    assert guesses[0]==guesses[1]==(counts,accepted), (guesses,counts,accepted)
    return len(ix)**2


def run():
    cpu=time.process_time()
    rng=random.Random(751)
    n=tiny()
    total=Counter()
    for lang,book in enumerate(p.books()):
        starts=indices(book,'a').tolist()
        for h,cell in enumerate(CELLS):
            alpha=keywords(lang,'a')[h%8]
            m=matrix(rng,12)
            dup=rng.randrange(81)
            i,j=rng.sample(starts,2)
            z=encode(book,alpha,'a')
            assert np.array_equal(z,encode(book,alpha,'b'))
            full=z[3*i:3*i+360].reshape(30,12)
            other=z[3*j:3*j+360].reshape(30,12)
            # Deficient: keep all but two whole blocks the same. Also test zero rank.
            for kind in ('full','deficient','zero'):
                second=other.copy() if kind=='full' else full.copy()
                if kind=='deficient':
                    second[[2,15]]=other[[2,15]]
                pair=[full,second]
                candidates=pair+[full]+[z[3*k:3*k+360].reshape(30,12) for k in rng.sample(starts,3)]
                t=np.stack(candidates).flatten()
                ix=np.arange(6)*120
                codes=physical(rng,pair,m,cell,dup)
                y=difference(codes,dup)
                assert np.array_equal(y,(m @ (full.astype(int)-second).T)%3)
                rank=len(reduce_a(y[:,:20])[1])
                assert (rank==12 if kind=='full' else 0<rank<=2 if kind=='deficient' else rank==0)
                total[kind]+=1
                total['pairs']+=exercise(t,ix,codes,dup,(0,120),(True,True))
                # Change one column already spanned by earlier columns. Alter
                # its first code directly in the decoded triple.
                for j in (19,29):
                    if len(reduce_a(y[:,:j])[1])!=len(reduce_a(y[:,:j+1])[1]):
                        continue
                    bad=codes.copy()
                    bad[1,j*3]=(int(codes[1,j*3])%81+1)%81
                    if codes[1,j*3]==81:
                        bad[1,j*3]=(dup+1)%81
                    total['pairs']+=exercise(t,ix,bad,dup,(0,120),(j>=20,False))
                    total['changed'+str(j)]+=1
    assert min(total['changed19'],total['changed29'])>0
    save('controls',dict(tiny=n,plants=total,cpu=time.process_time()-cpu))
    print(n,total,time.process_time()-cpu)


if __name__=='__main__':
    run()
