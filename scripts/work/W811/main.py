"""Primary simulations, pre-target controls, and separate decision."""
from collections import Counter
import json
import sys
import time
import numpy as np
from practice import Source, grid, bit_stats
from shared import B, F, T, C, OUT, rng, gen

ARMS = ('word','span')
SIZES = dict(train=10000,cal=9999,own=500)


def extra():
    out = {}
    for family in ('labels','decks'):
        g = rng('primary',family)
        vals = []
        for i in range(8):
            pack = B.X.relabelled(g,B.E) if family=='labels' else B.E
            decks = B.DK if family=='labels' else {k:B.X.random_deck(g,b) for k,b in B.DK.items()}
            assert all(decks[k][74:]==B.DK[k][74:] for k in decks)
            C.check_pack(pack)
            vals.append(C.inspect([pack],decks)[0][0])
        out[family] = np.array(vals)
    return out


def alternate(s,label,n=500,require_space=True):
    g = rng(label,s.arm,s.lang,'NC50','texts')
    keys = rng(label,s.arm,s.lang,'NC50','keys')
    size = len(s.alpha)
    s.clear()
    packs = {dn:[] for dn in B.DK}
    letters,bad = [],[]
    while len(letters)<n:
        rows = s.packet(g)
        key = B.nc_key(size,keys,.5)
        invalid = key['slots'][rows[0][0]]==0
        for dn,deck in B.DK.items():
            pack = B.model['encode'](rows,key,deck)
            for i,row in enumerate(pack):
                row[0] = B.E[i][0]
            C.check_pack(pack)
            assert all((row[1]==deck[0])==invalid for row in pack)
            if invalid:
                assert (C.inspect([pack],{k:deck for k in B.DK})[0]==-1).all()
            else:
                if len(letters)<100:
                    C.nc_replay(rows,key,pack,deck)
                packs[dn].append(pack)
        if invalid:
            bad.append(len(letters)+len(bad))
        else:
            letters.append(rows)
    x = grid(letters,size-1 if require_space else None)
    z = B.ranks(gen(label,s.arm,s.lang,'zero'),x,np.ones_like(x))
    B.roundtrip(z[:100],5)
    zero = B.count(z)
    assert np.array_equal(zero,B.count(x)) and (zero[:,0]==0).all()
    result = {dn:C.inspect(p,{k:B.DK[dn] for k in B.DK},extra=100)[0] for dn,p in packs.items()}
    nc = np.stack([result[dn][:,j] for j,(dn,_,_) in enumerate(B.SPEC.values())],axis=1)
    assert (nc==nc[:,[0,1,2,0,1,2]]).all() and (nc>=0).all()
    return dict(nc=nc,zero=np.repeat(zero[:,None,:],6,1)),dict(forbidden=bad,retries=s.stats)


def simulate(s,m,role,n,label='primary'):
    seeds = (label,s.arm,s.lang,m,role)
    g = rng(*seeds,'text')
    bg,tg = gen(*seeds,'bits'),gen(*seeds,'tables')
    s.clear()
    parts,info = [],[]
    for start in range(0,n,500):
        r = min(500,n-start)
        x = s.draws(g,r,record=(s.arm=='word'))
        b = bg.integers(2,size=(r,len(s.alpha)),dtype=np.int16)
        h = F['histories'](x,b,m)
        y = B.ranks(tg,x,h)
        audit = 100 if start==0 and role=='own' else 0
        if audit:
            B.audit_ranks(x[:audit],h[:audit],b[:audit],y[:audit],m)
            assert np.array_equal(h,B.C['hist'](x,'Hb'+str(m),1,b,len(s.alpha)))
            B.roundtrip(y,5)
        parts.append(B.count(y))
        info.append(bit_stats(x,h,b,m,audit))
    return np.vstack(parts), np.vstack(info), s.stats


def histogram(a):
    return [[u,v,n] for (u,v),n in sorted(Counter(map(tuple,a[:,:2].tolist())).items())]


def summaries(info):
    q = np.exp2(-info[:,:2].astype(float))
    diff = info[:,2:4]-q
    return dict(n=len(q),component_counts=[np.bincount(j) for j in info[:,:2].T],
                prob=q.mean(0),se=q.std(0,ddof=1)/np.sqrt(len(q)),draws=info[:,2:].sum(0),
                check_z=diff.sum(0)/np.sqrt((q*(1-q)).sum(0)))


def controls(lang):
    start = time.perf_counter()
    alt = extra()
    for arm in ARMS:
        t = time.perf_counter()
        s = Source(lang,arm)
        packets,meta = alternate(s,'primary')
        data = dict(meta=meta,cells={},alt={**packets,**alt})
        for m in B.DEPTH:
            scores,checks,redraws = {},[],{}
            for role,n in SIZES.items():
                scores[role],z,redraws[role] = simulate(s,m,role,n)
                checks.append(z)
            train,cal,own = scores.values()
            mar,ref = T.model(train,cal)
            rec = {}
            for name,x in dict(own=np.repeat(own[:,None,:],6,axis=1),**packets,**alt).items():
                p = T.evaluate(x,mar,ref)
                assert np.array_equal(p,T.by_frequency(x,train,cal))
                rec[name]=T.summarize(p)
                if name in alt:
                    rec[name]['p_num']=p
            power = (rec['own']['flags']<=10)&(rec['nc']['flags']>=400)
            data['cells'][m]=dict(hist={k:histogram(a) for k,a in scores.items()},bits=summaries(np.vstack(checks)),
                medians=np.median(train,axis=0),controls=rec,power=power,retries=redraws)
            print(lang,arm,m,'own/nc',rec['own']['flags'][0],rec['nc']['flags'],
                  'bits',data['cells'][m]['bits']['prob'],'sec',round(time.perf_counter()-t,2),flush=True)
        if arm=='word':
            data['usage']=s.usage()
        data['seconds']=time.perf_counter()-t
        B.dump(arm+'_'+lang,data)
    print(lang,'total',time.perf_counter()-start,flush=True)


def restore(hist):
    return np.array([[u,v] for u,v,n in hist for i in range(n)],np.int64)


def target():
    t = time.perf_counter()
    ctrl = {arm+lang:json.loads((OUT/(arm+'_'+lang+'.json')).read_text()) for lang in B.LANG for arm in ARMS}
    vals,more = C.inspect([B.E],details=True)
    x = vals[0]
    assert (x>=0).all()
    out = dict(readers=B.READ,eye=x,details=more,cells={})
    print(B.READ,x)
    for name,value in ctrl.items():
        for alt in ('labels','decks'):
            a = np.array(value['alt'][alt])
            for j in (1,4):
                assert (a[a[:,j,0]>=0,j]==x[j]).all()
        for m,row in value['cells'].items():
            train,cal,own = [restore(row['hist'][k]) for k in SIZES]
            mar,ref = T.model(train,cal)
            p = T.evaluate(x,mar,ref)
            assert np.array_equal(p,T.by_frequency(x,train,cal))
            tests = T.tails(x,mar)
            out['cells'][name+m]=dict(numerator=p,counts=tests,passed=(p<=100)&row['power'],
                                     rectangle=(cal[:,None,:]<=x[None,:,:2]).all(-1).sum(0))
            print(name,m,p,'qualified',out['cells'][name+m]['passed'])
    out['nothing']=all(v['passed'].all() for k,v in out['cells'].items() if k.startswith('word'))
    out['seconds']=time.perf_counter()-t
    B.dump('eyes',out)


if __name__=='__main__':
    if sys.argv[1]=='target':
        target()
    else:
        controls(sys.argv[1])
