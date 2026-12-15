"""Generate alternate models on the same nine texts, plus descriptive checks."""
import time
from base import (np, rng, gen, packet, LANG, C, A, TMP, ranks, count, slow, dump, X, E, DK, L,
                  SPEC, model, nc_key, roundtrip, W)


def inspect(packs, decks=DK, extra=5, details=False):
    """Use the same reader and exclusion code on every packet."""
    v = C['grid'](packs)
    assert not ((v[:,:,2:] == v[:,:,1:-1]) & (v[:,:,2:] >= 0)).any()
    res, detail, alias = [], {}, None
    for name,spec in SPEC.items():
        dn,fr,st = spec
        b = decks[dn]
        y,ok = C['reader'](v,spec,decks)
        assert np.array_equal(ok,(v[:,:,1] != b[0]).all(1))
        a = count(y)
        a[~ok] = -1
        res.append(a)
        if fr.endswith('U0'):
            em = C['equal'](y)
            cp = y[:,0] == y[:,1]
            cq = y[:,6] == y[:,8]
            if alias is not None:
                valid = ok & alias[0]
                for aa,bb in zip((em,cp,cq),alias[1:]):
                    assert np.array_equal(aa[valid],bb[valid])
            alias = (ok,em,cp,cq)
        bad = np.where(~ok)[0].tolist()
        for i in bad:
            assert packs[i][0][1] == b[0] and W.y_machine(b,packs[i][0],'F3U0') == ([],0)
        for i in np.flatnonzero(ok)[:extra]:
            check = C['ref_trace'](packs[i],spec,decks)
            assert np.array_equal(check,y[i])
            assert slow(check) == a[i].tolist()
        if details and ok[0]:
            _,wrong,pairs = slow(y[0],True)
            detail[name] = dict(wrong=wrong,adjacent=pairs)
    return np.stack(res,axis=1), detail


def check_pack(pack):
    assert [row[0] for row in pack] == [row[0] for row in E]
    assert L.shared_prefix(pack) == L.SPRE


def other_controls():
    out = {}
    for family,n in [('N3',99),('N772',99),('labels',8),('decks',8)]:
        g = rng(family)
        batches = []
        if family in ('N3','N772'):
            maker = L.n3_packet if family=='N3' else X.n3_packet
            packs = [maker(g) for _ in range(n)]
            for pack in packs:
                for j,row in enumerate(pack):
                    row[0] = E[j][0]
                check_pack(pack)
            arr = inspect(packs,extra=n)[0]
        else:
            for i in range(n):
                pack = X.relabelled(g,E) if family=='labels' else E
                check_pack(pack)
                decks = DK if family=='labels' else {k:X.random_deck(g,b) for k,b in DK.items()}
                assert all(decks[k][74:] == DK[k][74:] for k in DK)
                batches.append(inspect([pack],decks)[0])
            arr = np.concatenate(batches)
            for k in (1,4):
                valid = arr[:,k,0]>=0
                assert len(np.unique(arr[valid,k],axis=0)) == 1
        out[family] = arr
    return out


def nc_replay(tx,key,pack,B):
    """Scatter the old deck into new positions instead of gathering."""
    U = [np.argsort(u(range(83))).tolist() for u in key['U']]
    for t,row in zip(tx,pack):
        b = B[:]
        for c,x in enumerate(t,1):
            assert row[c] == b[key['slots'][x]]
            z = [None]*83
            for card,dst in zip(b,U[x]):
                z[dst] = card
            b = z


def controls(lang):
    g = rng('NC50',lang,'text')
    keys = rng('NC50',lang,'keys')
    stats = [0,0]
    bad, packets, letters = [], {dn:[] for dn in DK}, []
    while len(letters)<500:
        tx = packet(g,lang,stats)
        key = nc_key(A[lang],keys,.5)
        invalid = key['slots'][tx[0][0]] == 0
        for dn,B in DK.items():
            pack = model['encode'](tx,key,B)
            for j,row in enumerate(pack):
                row[0] = E[j][0]
            check_pack(pack)
            assert all((row[1] == B[0]) == invalid for row in pack)
            if invalid:
                assert (inspect([pack],{k:B for k in DK})[0] == -1).all()
            else:
                if len(letters)<100:
                    nc_replay(tx,key,pack,B)
                packets[dn].append(pack)
        if invalid:
            bad.append(len(letters)+len(bad))
        else:
            letters.append([[-1]+row for row in tx])
    # Each D9 trace comes from D9, and each D trace from D.
    result = []
    for dn,packs in packets.items():
        result.append((dn,inspect(packs,{k:DK[dn] for k in DK},extra=100)[0]))
    nc = np.stack([dict(result)[dn][:,j] for j,(dn,_,_) in enumerate(SPEC.values())],axis=1)
    assert (nc == nc[:,[0,1,2,0,1,2]]).all() and (nc>=0).all()
    x = C['grid'](letters)
    y = ranks(gen('zero',lang),x,np.ones_like(x))
    roundtrip(y,5)
    zero = count(y)
    assert (zero == count(x)).all() and (zero[:,0] == 0).all()
    return nc, np.repeat(zero[:,None,:],6,1), dict(redraws=stats,forbidden=bad)


if __name__ == '__main__':
    t = time.perf_counter()
    meta, arrays = {},{}
    for lang in LANG:
        arrays['NC50'+lang],arrays['zero'+lang],meta[lang] = controls(lang)
        print(lang,meta[lang],time.perf_counter()-t,flush=True)
    arrays.update(other_controls())
    np.savez_compressed(TMP/'other.npz',**arrays)
    dump('alternate',dict(meta=meta,seconds=time.perf_counter()-t,counts=arrays))
