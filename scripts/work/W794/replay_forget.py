"""Regenerate the original draws and verify rare events by a second route."""
import json
import sys
import time
import numpy as np
from base import (A, C, DK, E, X, W, LEN, SPEC, READ, NEXT, NCLK, DEPTH, OUT, rng, gen, dump,
                  CP, CQ, CC, slow)
from fresh import samples,injections

# Explicit list of observed same-clock rank mismatches, independent of stored masks.
P,Q,T = np.array([(0,1,c) for c in range(25,50)]+[(6,8,c) for c in range(21,43)]).T
WINDOW = [(0,[29,37]),(6,[25,29,35,38,39,40,42])]
EXTRA = [[],[(6,[39])],WINDOW,[(6,[25,38])],[(6,[39])],WINDOW]
DIFF = np.array([[not any(p==i and c in seq for i,seq in (
              (0,[29,30,31,32,*range(37,50)]),(6,[25,26,27,29,30,31,35,38,39,40,42])))
                 or any(p==i and c in seq for i,seq in ext)
                 for p,c in zip(P,T)] for ext in EXTRA])
RMAX = np.array([1,1,0,0,1,0])
KMAX = np.array([56,69,46,51,69,40])


def deadlines(x,h,order):
    """Last permitted segment determined by the first or second forced pair."""
    ex = C['equal'](x)
    i,j = np.nonzero(ex[:,NEXT]&ex[:,NEXT+1])
    offsets = np.bincount(i,minlength=len(x))
    when = np.full((len(x),int(offsets.max())+2),NCLK,np.int16)
    z = NEXT[j]
    a,b,c = X.OP[z],X.OQ[z],X.OC[z]
    one = np.where(h[i,a,c]==h[i,b,c],0,order[i,c])
    two = np.where(h[i,a,c+1]==h[i,b,c+1],0,order[i,c+1])
    col = np.arange(len(i))-(np.cumsum(offsets)-offsets)[i]
    when[i,col] = np.maximum(one,two)
    return np.partition(when,1,axis=1)[:,:2]


def arbitrary(x,h,stop):
    """Join the two required relations in reverse order using minimum labels."""
    result = np.zeros((6,3),int)
    for j in [0,1,2,3]:
        keep = stop[:,RMAX[j]]>0
        if not keep.any():
            continue
        a = x[keep]+h[keep]*32
        for p,q in ((6,8),(0,1)):
            t = T[(P==p)&~DIFF[j]]
            u,v = a[:,p,t],a[:,q,t]
            old = a[:,:,t]
            a[:,:,t] = np.where(old==np.maximum(u,v)[:,None,:],np.minimum(u,v)[:,None,:],old)
        ok = ((a[:,P,T]!=a[:,Q,T])==DIFF[j]).all(1)
        vals = C['count'](C['equal'](a[ok]))
        for jj in np.flatnonzero((DIFF==DIFF[j]).all(1)):
            hits = vals[:,1]<=RMAX[jj]
            result[jj] = keep.sum(),hits.sum(),(hits&(vals[:,0]<=KMAX[jj])).sum()
    return result


def physical(z,j):
    dn,fr,st = SPEC[READ[j]]
    b = DK[dn]
    enc = W.enc_sd if fr=='c1' else W.enc_machine
    arg = 1 if fr=='c1' else fr
    pack = [enc(b,row[1:n].tolist(),arg,r[:1]) for row,n,r in zip(z,LEN,E)]
    assert np.array_equal(C['ref_trace'](pack,SPEC[READ[j]]),z)


def switches(x,y,order,stop):
    result = np.zeros((len(x),6),bool)
    # Decide if all required equalities could hold before the forced-pair
    # deadline, without yet considering any inequalities at edited sites.
    dc = y[:,CP,CC]!=y[:,CQ,CC]
    still_on = order[:,CC]>=stop[:,[1]]
    remaining = dc&still_on
    wider = (stop[:,1]>0)&(remaining.sum(1)<=2)
    u1 = DIFF[2].copy()
    covered = np.array([u1[(P==p)&(T==c)].item() for p,c in zip(CP,CC)])
    candidates = wider | ((stop[:,0]>0)&(~remaining|covered).all(1)&(~covered|dc).all(1))
    # For U1 all nine target mismatches must be present in the active table.
    # All other readers need M<=2. Scan actual full states on this superset.
    for i in np.flatnonzero(candidates):
        off = order[i,None,:]<=np.arange(stop[i,1])[:,None]
        diff = np.where(off[:,T],x[i,P,T]!=x[i,Q,T],y[i,P,T]!=y[i,Q,T])
        feasible = (diff[:,None,:]==DIFF).all(2)
        for k in np.flatnonzero(feasible.any(1)):
            z = np.where(off[k],x[i],y[i])
            r = slow(z)[1]
            for j in np.flatnonzero(feasible[k]&(r<=RMAX)&~result[i]):
                physical(z,j)
                result[i,j]=True
            if (result[i]|~feasible[k:].any(0)).all():
                break
    return result,wider


def verify(lang,m):
    t = time.perf_counter()
    labels = ('drop','study',lang,m)
    g = rng(*labels,'tx')
    bg,tg,sg = [gen(*labels,k) for k in ('bits','tables','order')]
    ref = json.loads((OUT/f'forget_{lang}{m}.json').read_text())
    stats = [0,0]
    totals = np.zeros((6,3),int)
    flags = np.zeros(6,int)
    union = np.zeros(2,int)
    for i in range(0,ref['n'],500):
        x = samples(g,lang,500,stats)
        bits = bg.integers(2,size=(len(x),A[lang]),dtype=np.int16)
        h = C['hist'](x,'Hb'+str(m),1,bits,A[lang])
        y = injections(tg,x,h)
        order = np.tile(np.arange(NCLK,dtype=np.int16),(len(x),1))
        order[:,1:]=sg.permuted(order[:,1:],axis=1)
        stop = deadlines(x,h,order)
        totals += arbitrary(x,h,stop)
        ok,wide = switches(x,y,order,stop)
        flags += ok.sum(0)
        union += [ok.any(1).sum(),wide.sum()]
    assert stats==ref['stats']
    assert totals.tolist()==ref['minima'],(totals,ref['minima'])
    assert flags.tolist()==ref['dropout'],(flags,ref['dropout'])
    assert union.tolist()==ref['any_and_wider'],(union,ref['any_and_wider'])
    print(lang,m,flags,union,round(time.perf_counter()-t,2),flush=True)
    return dict(n=ref['n'],minima=totals,physical=flags,union=union,seconds=time.perf_counter()-t)


if __name__ == '__main__':
    lang = sys.argv[1]
    dump('replay_'+lang,{m:verify(lang,m) for m in DEPTH})
