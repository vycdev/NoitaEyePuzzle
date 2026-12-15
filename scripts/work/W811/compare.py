"""Fresh packet sets for spelling weights and timing. No decisions here."""
import sys
import time
import json
import numpy as np
from shared import B, F, C, TMP, OUT, gen, rng
from interiors import modified, INTERIOR, RULES, PAIRS
from practice import bit_stats, grid
from main import summaries

SIZES = dict(train=100000,cal=199999,own=2500)
L = 'weights'


def measures(y):
    bitmaps = []
    for p,q,i,j in PAIRS:
        mask = y[:,p,i:j+1]!=y[:,q,i:j+1]
        bitmaps.append(mask.astype(np.int32) @ (1<<np.arange(j-i+1)))
    return np.column_stack((B.count(y),*bitmaps)).astype(np.int32)


def draw(s,m,role,n):
    labels = (L,s.arm,s.lang,m,role)
    g = rng(*labels,'text')
    bg,tg = gen(*labels,'bits'),gen(*labels,'tables')
    s.clear()
    hits = np.zeros(128,np.int64)
    totals = np.zeros(2,np.int64)
    xsum = np.zeros((2,2),np.int64)
    obs,check = [],[]
    for start in range(0,n,500):
        r = min(500,n-start)
        x = s.draws(g,r)
        shape = sum((x[:,p,t]==x[:,1 if p==0 else 8,t]).astype(np.int16)<<d
                    for d,(p,t) in enumerate(INTERIOR))
        hits += np.bincount(shape,minlength=128)
        nwords = np.stack([(x[:,p,17:end+1]==len(s.alpha)-1).sum(1) for p,end in ((0,49),(6,42))],1)
        totals += nwords.sum(0)
        xsum += nwords.T@nwords
        b = bg.integers(2,size=(r,len(s.alpha)),dtype=np.int16)
        h = F['histories'](x,b,m)
        y = F['injections'](tg,x,h)
        audit = 100 if start==0 and role=='own' else 0
        if audit:
            B.audit_ranks(x[:audit],h[:audit],b[:audit],y[:audit],m)
            B.roundtrip(y[:audit],5)
        obs.append(measures(y))
        check.append(bit_stats(x,h,b,m,audit))
    arr = np.vstack(obs)
    path = TMP/f'{s.arm}_{s.lang}{m}_{role}.npy'
    np.save(path,arr)
    return dict(retries=s.stats,n=n,words=totals,word_cross=xsum,interior=hits,
                bit=summaries(np.vstack(check)),receipt=B.receipt(path))


def alternate(s):
    g = rng(L,s.arm,s.lang,'NC50','texts')
    keys = rng(L,s.arm,s.lang,'NC50','keys')
    tg = gen(L,s.arm,s.lang,'zero')
    size = len(s.alpha)
    s.clear()
    nc,zero,bad = [],[],[]
    for block in range(SIZES['own']//100):
        packs = {dn:[] for dn in B.DK}
        letters = []
        while len(letters)<100:
            rows = s.packet(g)
            key = B.nc_key(size,keys,.5)
            if key['slots'][rows[0][0]]==0:
                bad.append(block*100+len(letters)+len(bad))
                continue
            for dn,deck in B.DK.items():
                pack = B.model['encode'](rows,key,deck)
                for i,row in enumerate(pack):
                    row[0] = B.E[i][0]
                C.check_pack(pack)
                if not block:
                    C.nc_replay(rows,key,pack,deck)
                packs[dn].append(pack)
            letters.append(rows)
        x = grid(letters,size-1)
        z = F['injections'](tg,x,np.ones_like(x))
        assert np.array_equal(measures(z),measures(x))
        if not block:
            B.roundtrip(z,5)
        zero.append(measures(z))
        views = []
        for dn,fr,st in B.SPEC.values():
            y,ok = B.C['reader'](B.C['grid'](packs[dn]),(dn,fr,st))
            assert ok.all()
            if not block:
                for a,p in zip(y,packs[dn]):
                    assert np.array_equal(a,B.C['ref_trace'](p,(dn,fr,st)))
            views.append(measures(y))
        assert np.array_equal(views[:3],views[3:])
        nc.append(np.stack(views,axis=1))
    files = {}
    for name,value in [('NC50',np.vstack(nc)),('zero',np.vstack(zero))]:
        path = TMP/f'{s.arm}_{s.lang}_{name}.npy'
        np.save(path,value)
        files[name]=B.receipt(path)
    return dict(retries=s.stats,forbidden=bad,receipts=files)


def run(lang):
    t = time.perf_counter()
    for arm in RULES:
        s = modified(lang,arm)
        support = json.loads((OUT/('interior_'+lang+'.json')).read_text())['laws'][arm]
        assert all(w.suffix[17]==d['mass'] for w,d in zip(s.windows,support['sides']))
        for m in B.DEPTH:
            begin = time.perf_counter()
            data = {role:draw(s,m,role,n) for role,n in SIZES.items()}
            seconds = time.perf_counter()-begin
            B.dump('source_'+arm+'_'+lang+str(m),dict(roles=data,seconds=seconds))
            print(lang,arm,m,round(seconds,2),round(time.perf_counter()-t,2),flush=True)
            if arm==RULES[0] and m==2 and seconds*9>2100:
                raise RuntimeError('check projected budget')
        start = time.perf_counter()
        meta = alternate(s)
        B.dump('alt_'+arm+'_'+lang,dict(**meta,seconds=time.perf_counter()-start))
        print(lang,arm,'alternates done',round(time.perf_counter()-t,2),flush=True)


if __name__=='__main__':
    run(sys.argv[1])
