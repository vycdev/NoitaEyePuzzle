"""Fresh reader-matched controls for placement-aware score."""
import time
import numpy as np
from base import rng,gen,TMP,A,DK,LANG,E,C,model,nc_key,dump,packet,roundtrip,count
from controls import check_pack, nc_replay
from fresh import injections
from placement import masks


def alternate(lang):
    t = time.perf_counter()
    g = rng('new-nc',lang,'text')
    keys = rng('new-nc',lang,'keys')
    tg = gen('new-zero',lang)
    stats = [0,0]
    bad,all_nc,all_zero = [],[],[]
    for block in range(50):
        packets = {dn:[] for dn in DK}
        raw = []
        while len(raw)<100:
            tx = packet(g,lang,stats)
            key = nc_key(A[lang],keys,.5)
            invalid = key['slots'][tx[0][0]] == 0
            for dn,B in DK.items():
                pack = model['encode'](tx,key,B)
                for j,row in enumerate(pack):
                    row[0] = E[j][0]
                assert all((row[1]==B[0])==invalid for row in pack)
                if not invalid:
                    if block == 0:
                        check_pack(pack)
                        nc_replay(tx,key,pack,B)
                    packets[dn].append(pack)
            if invalid:
                bad.append(block*100+len(raw)+len(bad))
            else:
                raw.append([[-1]+row for row in tx])
        views = []
        for dn in ('D','D9'):
            v = C['grid'](packets[dn])
            for fr in ('c1','F3U0','F3U1'):
                y,ok = C['reader'](v,(dn,fr,1))
                assert ok.all()
                if not block:
                    for yy,pack in zip(y,packets[dn]):
                        assert np.array_equal(yy,C['ref_trace'](pack,(dn,fr,1)))
                views.append(np.column_stack((count(y),masks(y))))
        assert np.array_equal(views[:3],views[3:])
        all_nc.append(np.stack(views,axis=1))
        x = C['grid'](raw)
        y = injections(tg,x,np.ones_like(x))
        assert np.array_equal(count(y),count(x)) and np.array_equal(masks(y),masks(x))
        if not block:
            roundtrip(y,5)
        all_zero.append(np.repeat(np.column_stack((count(y),masks(y)))[:,None,:],6,1))
    print(lang,len(bad),time.perf_counter()-t,flush=True)
    return np.concatenate(all_nc),np.concatenate(all_zero),dict(
        forbidden=bad,redraws=stats,seconds=time.perf_counter()-t)


if __name__ == '__main__':
    data,meta = {},{}
    for lang in LANG:
        data['NC50'+lang],data['zero'+lang],meta[lang]=alternate(lang)
    np.savez_compressed(TMP/'more.npz',**data)
    dump('more',meta)
