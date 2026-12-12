"""W493 primary analysis. Run via python -B scripts/work/W493/main.py controls|eye."""
import hashlib
import itertools as it
import json
import math
from pathlib import Path
import sys
import time

import numpy as np

OUT = Path("results/work/W493")
A = Path("results/eye_passage_context_atlas_20261029/ATLAS.json")
UNITS = ((0,1,2), (3,), (4,), (5,), (6,7,8))
NAMES = "E1 W1 E2 W2 E3 W3 E4 W4 E5".split()


def rng_for(arm, case=0):
    ticket = hashlib.sha256(f"W493|{arm}|{case}".encode()).digest()
    return np.random.default_rng(int.from_bytes(ticket, "big"))


def dump(name, obj):
    data = json.dumps(obj, default=lambda x: x.tolist(), separators=(',', ':'), allow_nan=False)
    assert len(data) < 2**20
    (OUT / (name + ".json")).write_text(data + "\n")


def inputs():
    # W427 uses bare module names including screen, so run this script as __main__.
    sys.path.insert(0, "scripts/work/W427")
    import atlas
    from screen import read_eye
    from corpus import load, NAMES as long_names
    words = read_eye()
    assert tuple(long_names) == tuple(n.replace("E","east").replace("W","west") for n in NAMES)
    assert np.array_equal(np.unique(np.concatenate(words)), np.arange(83))
    for name in long_names:
        record = load()[name]
        rows = record["rows"]
        stream = []
        for upper, lower in zip(rows[::2], rows[1::2]):
            digits = []
            for j in range(max(len(upper),len(lower))):
                if j%3 == 0:
                    digits += [upper[j],upper[j+1],lower[j]]
                elif j%3 == 2:
                    digits += [lower[j],lower[j-1],upper[j]]
            assert len(digits) == len(upper)+len(lower)
            stream += [int(''.join(map(str,digits[k:k+3])),5) for k in range(0,len(digits),3)]
        assert stream == record["values"]
    cover = [np.arange(len(w)) < 24 for w in words]
    rows = json.loads(A.read_text())["rows"]
    assert len(rows) == 18
    for row in rows:
        for name, (s,e) in zip(row["bodies"],row["coordinates"],strict=True):
            i = NAMES.index(name)
            assert 24 <= s < e <= len(words[i])
            cover[i][s:e] = True
            seen = {}
            assert [seen.setdefault(x,len(seen)) for x in words[i][s:e]] == row["core_signature"]
    old, later = atlas.read_masks(words)
    assert all(np.array_equal(a,b) for a,b in zip(old,cover))
    assert atlas.TRIPLES == UNITS
    counts, start = atlas.group_data(words, UNITS)
    _, end = atlas.group_data(words, UNITS, protected=cover)
    x = np.stack([counts[list(g)].sum(axis=0) for g in UNITS])
    opening, full = [np.stack([~np.isin(np.arange(83),f) for _,f in stage])
                     for stage in (start,end)]
    return x, opening, full


def plan(x, opening, full):
    assert (full >= opening).all()
    return [(u,int(c),idx,int(full[u,idx].sum()))
            for u,row in enumerate(x) for c in np.unique(row[~opening[u]])
            for idx in [np.flatnonzero((row==c)&~opening[u])]]


def shuffle_masks(rng, opening, strata, size):
    masks = np.tile(opening,(size,1,1))
    for u,c,idx,n in strata:
        if n == len(idx):
            masks[:,u,idx] = True
        elif n:
            selected = rng.permuted(np.tile(idx,(size,1)),axis=1)[:,:n]
            masks[np.arange(size)[:,None],u,selected] = True
        assert np.all(masks[:,u,idx].sum(axis=1)==n)
    return masks


def sample(rng,x,mask,need):
    norm = (x*x).sum()
    got = []
    used = 0
    free = [np.flatnonzero(~row) for row in mask]
    while len(got)<need:
        n = min(need-len(got),20000-used)
        if not n:
            raise RuntimeError("proposal cap")
        bank = np.tile(x,(n,1,1))
        for u,f in enumerate(free):
            bank[:,u,f] = rng.permuted(bank[:,u,f],axis=1)
        pooled = bank.sum(axis=1)
        sq = (pooled**2).sum(axis=1)
        dots = sum(np.einsum('ij,ij->i',a,b) for a,b in it.combinations(bank.transpose(1,0,2),2))
        assert np.array_equal(sq,norm+2*dots)
        got.extend(sq[(pooled>0).all(axis=1)])
        used += n
    return np.array(got), used


def run(rng,x,opening,full,m,d):
    strata = plan(x,opening,full)
    shams = shuffle_masks(rng,opening,strata,m)
    obs = (x.sum(axis=0)**2).sum()
    assert obs == (x*x).sum()+2*sum(a@b for a,b in it.combinations(x,2))
    refs = np.concatenate(([opening,full],shams))
    banks, uses = zip(*(sample(rng,x,mask,d) for mask in refs))
    banks = np.stack(banks)
    means = banks.mean(axis=1)
    sd = banks.std(axis=1,ddof=1)
    assert sd.min()>0, "undefined z"
    z = (obs-means)/sd
    hits = int((z[2:]<=z[1]+1e-12).sum())
    p = (1+hits)/(1+m)
    ids = [np.packbits(mask).tobytes().hex() for mask in refs]
    distinct = len(set(ids[2:]))
    assert (distinct>=100 if m==399 else len(set(ids[1:]))==100)
    scale = x.shape[1]/x.sum()
    summary = dict(p=p,attenuation=z[0]-z[1],call=bool(z[1]<z[0] and p<=.05),
                   distinct=distinct,zero=int((sd==0).sum()),used=sum(uses),max_used=max(uses),
                   obs=obs*scale-x.sum(),opening_z=z[0],actual_z=z[1],
                   sham_z=np.quantile(z[2:],[0,.025,.5,.975,1]))
    data = dict(summary=summary,profiles=x,strata=strata,mask_hex=ids,proposals=uses,
                mean=scale*means-x.sum(),sd=scale*sd,z=z,tail_hits=(banks>=obs).sum(axis=1))
    return summary,data


def synthetic(arm,i):
    rng = rng_for(arm,i)
    common = rng.permutation(83)[:6]
    x = np.ones((5,83),dtype=int)
    full = np.zeros_like(x,bool)
    for u in range(5):
        high = np.r_[common,rng.permutation(np.setdiff1d(np.arange(83),common))[:14]]
        x[u,high] = 5
        full[u,common if arm=="positive" else rng.permutation(high)[:6]] = True
    return run(rng,x,np.zeros_like(full),full,99,99)[0]


if __name__=="__main__":
    start = time.perf_counter()
    if sys.argv[1]=="controls":
        rows = {}
        for arm in ("positive","negative"):
            rows[arm]=[synthetic(arm,i) for i in range(24)]
            print(arm,sum(r["call"] for r in rows[arm]),[r['p'] for r in rows[arm]])
        dump("controls",rows)
    elif sys.argv[1]=="eye":
        s,data = run(rng_for("eye"),*inputs(),399,499)
        dump("eye",data)
        print(s)
    print(time.perf_counter()-start)
