"""Follow-up 11. Selection on glyphs of SD. No actual glyph values are targeted."""
import sys
import time
import numpy as np
from base import A, DK, W, LANG, DEPTH, EDITS, CP, CQ, CC, rng, gen, dump, count, audit_ranks
from fresh import samples,histories,injections
from condition import ORDER,options,enforce,OBS
from aware import raw

FULL = {1:(0,25,50),8:(6,21,43)}
SHORT = {1:(0,25,33),8:(6,21,28)}
EDIT = {q:{c+i for a,b,c,k in EDITS if b==q for i in range(k)} for q in FULL}


def constrain(y,prior,fresh,same,pair,short):
    p,l,r = (SHORT if short else FULL)[pair]
    # Walk original SD in slot coordinates. The two panels have identical
    # histories up to the first edit. Apply the desired visible relation.
    a = y[:,p]
    b = y[:,pair]
    z = np.zeros(len(y),np.int16)
    for c in range(1,l):
        z = a[:,c]+(a[:,c]>=z)
    prev = z
    ok = np.ones(len(y),bool)
    t = []
    goals = []
    for c in range(l,r):
        z = a[:,c]+(a[:,c]>=z)
        if c in EDIT[pair]:
            prev = b[:,c]+(b[:,c]>=prev)
            ok &= z!=prev
        else:
            t.append(c)
            ok &= z!=prev
            goals.append(z-(prev<z))
            prev = z
    v = np.stack(goals,axis=1)
    # A repeated query is deterministic. A fresh query is uniform over
    # the ranks not yet assigned to a distinct letter of this history.
    avail = same[:,:,t]&fresh[:,prior][:,:,t]
    needed = fresh[:,pair,t]
    available = ~((y[:,prior][:,:,t]==v[:,None,:])&avail).any(1)
    ok &= np.where(needed,available,b[:,t]==v).all(1)
    den = np.where(needed,82-avail.sum(1),1)
    b[:,t] = v
    return ok,1./den.astype(float).prod(1)


def guided(g,x,h,b,w,short=False):
    y = g.integers(82,size=x.shape,dtype=np.int16)
    fresh = np.ones_like(y,bool)
    for i,j in enumerate(ORDER[1:],1):
        if not len(y):
            break
        prev = ORDER[:i]
        same = (h[:,prev]==h[:,j:j+1])
        dup = same & (x[:,prev]==x[:,j:j+1])
        fresh[:,j] = ~dup.any(1)
        for k,r in enumerate(prev):
            np.copyto(y[:,j],y[:,r],where=dup[:,k])
        bad = ((y[:,prev]==y[:,j:j+1]) & same & ~dup).any(1)
        u,c = np.where(bad)
        while len(u):
            y[u,j,c] = g.integers(82,size=len(u),dtype=np.int16)
            bad = ((y[u[:,None],prev,c[:,None]]==y[u,j,c,None]) &
                   same[u,:,c] & ~dup[u,:,c]).any(1)
            u,c = u[bad],c[bad]
        if j in FULL:
            good,pr = constrain(y,prev,fresh,same,j,short)
            x,h,b,y,fresh,w = x[good],h[good],b[good],y[good],fresh[good],(w*pr)[good]
    y[x<0] = -1
    return x,h,b,y,w


def check(y,short):
    for j,(p,l,r) in (SHORT if short else FULL).items():
        B = DK['D']
        for yy in y:
            u,v = [W.enc_sd(B,yy[i,1:r].tolist(),1,[B[74+i]]) for i in (p,j)]
            assert all((u[c]!=v[c])==(c in EDIT[j]) for c in range(l,r))


def direct(y):
    g = np.zeros((len(y),4),np.int16)
    ok = np.ones(len(y),bool)
    for c in range(1,33):
        ranks = y[:,[0,1,6,8],c]
        g = ranks+(ranks>=g)
        if c>=25:
            ok &= (g[:,0]!=g[:,1])==(c<=28)
        if 21<=c<28:
            ok &= (g[:,2]!=g[:,3])==(c<=24)
    return ok


def trial(lang,m,g,tg,bg,size,verify,short=False,focus=False):
    x = samples(g,lang,size,[0,0])
    if short:
        b = bg.integers(2,size=(size,A[lang]),dtype=np.int16)
        h = histories(x,b,m)
        hit = direct(injections(tg,x,h))
        w = np.ones(size)
    else:
        proposal = np.ones(size)
        codes,targets = [],[]
        for rules,patterns,p in options(m,'D9.SD' if focus else 'D.SD'):
            j = bg.choice(len(p),size,p=p)
            proposal *= p[j]
            codes.append(rules[j])
            targets.append(patterns[j])
        b,w = enforce(bg,x,A[lang],np.hstack(codes))
        h = histories(x,b,m)
        same = (h[:,CP,CC]!=h[:,CQ,CC])==np.hstack(targets)
        keep = (w>0)&same.all(1)
        x,b,h,w = x[keep],b[keep],h[keep],w[keep]/proposal[keep]
    x,h,b,y,w = guided(tg,x,h,b,w,short)
    if verify and len(w):
        check(y,short)
        audit_ranks(x[:10],h[:10],b[:10],y[:10],m)
    if short:
        assert direct(y).all()
        return np.array([hit.sum(),w.sum(),w@w])
    if not len(w):
        return np.zeros(6 if focus else 15)
    assert raw(y,False).all()
    vals = count(y)
    dif = y[:,CP,CC]!=y[:,CQ,CC]
    a = vals[:,0]==0
    d = (dif==OBS['D9.SD']).all(1)
    if focus:
        selected = w[d]
        rare = w[d&(vals[:,1]==0)]
        return np.array([selected.sum(),selected@selected,len(selected),
                         rare.sum(),rare@rare,len(rare)])
    low = vals[:,1]<=1
    outcomes = np.array([a,d,a&low,d&(vals[:,1]==0),low,a&low&(vals[:,2]<=56)])
    return np.r_[w.sum(), w@w,len(w),outcomes@w,outcomes.sum(1)]


def run(lang,m,n,role):
    t = time.perf_counter()
    labels = ('visible',role,lang,m)
    g = rng(*labels,'source')
    bg,tg = gen(*labels,'bits'),gen(*labels,'tables')
    vals = np.array([trial(lang,m,g,tg,bg,500,i<20,role=='short') for i in range(n//500)])
    sec = time.perf_counter()-t
    if role=='short':
        paired = vals[:,0]-vals[:,1]
        z = paired.mean()/paired.std(ddof=1)*np.sqrt(len(paired))
        assert abs(z)<5
        print(lang,m,role,n,sec,z,flush=True)
        return dict(n=n,seconds=sec,observed=vals.sum(0),standardized=z)
    v = vals.reshape(20,-1,15).sum(1)
    a = v.sum(0)
    z = a[3:9]/a[0]
    se = (v[:,3:9]-v[:,[0]]*z).std(0,ddof=1)*np.sqrt(len(v))/a[0]
    print(lang,m,role,n,round(sec,2),round(a[0]**2/a[1]),a[9:],flush=True)
    return dict(n=n,seconds=sec,positive=int(a[2]),eff=a[0]**2/a[1],mass=a[0]/n,
                mass_se=v[:,0].std(ddof=1)*np.sqrt(len(v))/n,
                conditional=z,se=se,contributing=a[9:].astype(int),batches=v)


if __name__ == '__main__':
    role = sys.argv[1]
    if role in ('short','pilot'):
        n = 100000 if role=='short' else 10000
        dump('visible_'+role,{l+str(m):run(l,m,n,role) for l in LANG for m in DEPTH})
    else:
        for m in DEPTH:
            dump('visible_'+role+str(m),run(role,m,int(sys.argv[2]),'study'))
