"""Independent W702 audit. No primary code or shared object imports."""
import csv
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import random
import re
import time
import numpy as np

OUT=Path('results/work/W702')
NAMES='E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
A9=list(combinations(range(9),2))


def digest(x):
    return sha256(x).hexdigest()


def read_eyes():
    panel={name:{} for name in NAMES}
    with open('data/derived/trigrams.csv') as f:
        for r in csv.DictReader(f):
            v=r['message']
            a,b,c=map(int,r['digits_base5'])
            panel[v[0].upper()+v[-1]][int(r['index'])]=(5*a+b)*5+c
    return [[d[i] for i in range(len(d))] for d in panel.values()]


def positions():
    state=234899046
    inv=np.arange(83)
    for i in range(82,-1,-1):
        q,r=divmod(state,127773)
        state=16807*r-2836*q
        if state<=0:
            state+=2147483647
        j=round(i*state/2147483647)
        inv=np.where(inv==i,j,np.where(inv==j,i,inv))
        if i==74:
            partial=inv.copy()
    return inv,partial


def triple_rows(w):
    return [np.array(list(zip(x,x[1:],x[2:])),dtype=np.int32).reshape(-1,3) for x in w]


def brute(w,m):
    total=[]
    t=triple_rows(w)
    for i,j in A9:
        x=t[i][:,None,:]
        y=t[j][None,:,:]
        total.append(int(((x!=y)&(m[x]==m[y])).all(axis=-1).sum()))
    return total


def eligible(w):
    t=triple_rows(w)
    rows=[]
    for p,(i,j) in enumerate(A9):
        x,y=t[i],t[j]
        ix,iy=np.where((x[:,None,:]!=y[None,:,:]).all(axis=-1))
        rows.append(np.column_stack((x[ix],y[iy],np.full(len(ix),p,dtype=np.int32))))
    return np.vstack(rows)


def replay_counts(w,layouts):
    # Index eligible raw comparisons by the unordered pair in the middle.
    r=eligible(w)
    keys=83*np.minimum(r[:,1],r[:,4])+np.maximum(r[:,1],r[:,4])
    by_key=r[keys.argsort()]
    start=np.searchsorted(np.sort(keys),np.arange(83**2+1))
    size=np.diff(start)
    offset=np.arange(size.max())
    a,b=np.triu_indices(83,1)
    results=[]
    for m in layouts:
        wanted=m[a]==m[b]
        k=83*a[wanted]+b[wanted]
        addresses=start[k,None]+offset
        rows=by_key[addresses[offset<size[k,None]]]
        ok=(m[rows[:,0]]==m[rows[:,3]]) & (m[rows[:,2]]==m[rows[:,5]])
        results.append(np.bincount(rows[ok,6],minlength=36))
    return np.array(results,dtype=np.int32)


def layout(a,kind):
    if kind=='mod':
        return np.array(list(range(a))*4)[:83]
    # Group starts at ceil(k * 83 / A).
    return np.searchsorted([(83*i+a-1)//a for i in range(1,a)],np.arange(83),side='right')


def recalibrate(lengths,base):
    rng=random.Random(702)
    cal=json.loads((OUT/'calibration.json').read_text())
    for name,c in cal.items():
        a,kind=name.split('_')
        a=int(a)
        filename='english_pg5186' if a==27 else 'finnish_pg7000'
        alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÅÄÖ' if a==30 else '')+' '
        book=Path(f'data/reference_texts/kalevala_{filename}.txt').read_text().upper()
        text=re.sub(' +',' ',''.join(ch if ch in alpha else ' ' for ch in book))
        slots=layout(a,kind)
        for v in c['packets']:
            k=[rng.randint(0,len(text)-n) for n in lengths]
            names=list(range(a))
            rng.shuffle(names)
            assert k==v['starts'] and names==v['names']
            choices=[np.flatnonzero(slots==j).tolist() for j in names]
            paths=[]
            for b,n in zip(k,lengths):
                prev=-1
                path=[]
                for letter in text[b:b+n]:
                    pool=choices[alpha.index(letter)].copy()
                    if prev in pool:
                        pool.remove(prev)
                    prev=pool[rng.randrange(len(pool))]
                    path.append(prev)
                paths.append(path)
            sham=base[:74]
            rng.shuffle(sham)
            orders=[base]
            for _ in range(999):
                fresh=base[:74]
                rng.shuffle(fresh)
                orders.append(fresh+base[74:])
            maps=slots[np.argsort(orders,axis=1)]
            for tag,d in [('plant',base),('control',sham+base[74:])]:
                w=[[d[s] for s in path] for path in paths]
                assert digest(bytes(sum(w,[])))==v[tag]['wire']
                assert sum(brute(w,slots[np.argsort(base)]))==v[tag]['count']
                values=replay_counts(w,maps)
                assert digest(values.tobytes())==v[tag]['pairs_hash']
                totals=values.sum(1)
                assert int((totals>=totals[0]).sum())/1000==v[tag]['p']
        print('Replayed all calibration heads for',name,flush=True)
    return rng


def size(x):
    nonzero=[edge for edge,n in zip(A9,x) if n]
    for k in range(4,0,-1):
        for edges in combinations(nonzero,k):
            if len(set(sum(edges,())))==2*k:
                return k
    return 0


def main():
    t=time.perf_counter()
    d,d9=positions()
    raw=read_eyes()
    assert [r[0] for r in raw]==np.argsort(d)[74:].tolist()==np.argsort(d9)[74:].tolist()
    w=[r[26:] for r in raw]
    base=np.argsort(d).tolist()
    rng=recalibrate(list(map(len,w)),base)
    s=json.loads((OUT/'eyes.json').read_text())
    assert s['lengths']==list(map(len,w))
    part=[d,d9]
    for _ in range(9999):
        x=base[:74]
        rng.shuffle(x)
        part.append(np.argsort(x+base[74:]))
    part=np.array(part,dtype=np.uint8)
    assert digest(part.tobytes())==s['maps_hash']
    print('Inputs, paired paths and RNG replayed',time.perf_counter()-t,flush=True)
    records={}
    for a in (27,30):
        for kind in ('block','mod'):
            m=layout(a,kind)[part]
            y=replay_counts(w,m)
            for i,b in enumerate(('D','D9')):
                key=f'{b}_{a}_{kind}'
                r=s['settings'][key]
                x=np.concatenate((y[i:i+1],y[2:]))
                assert digest(x.tobytes())==r['hash']
                assert x[0].tolist()==r['pairs']==brute(w,m[i])
                assert len(r['matching'])==size(x[0])
                total=x.sum(1)
                keep=np.column_stack([x[:,[k for k,e in enumerate(A9) if p not in e]].sum(1)
                                      for p in range(9)])
                assert [v['n'] for v in r['delete_one']]==keep[0].tolist()
                records[key]={}
                for label,vec in [('total',total),('drop_panel',keep.min(1)),
                                   ('drop_pair',total-x.max(1))]:
                    p=int((vec>=vec[0]).sum())/len(vec)
                    assert p==r[label]['p']
                    records[key][label]=p
                print(key,x[0].sum(),time.perf_counter()-t,flush=True)
    for key,r in records.items():
        for label,p in r.items():
            ps=[row[label] for row in records.values()]
            adj=min(1,max(z*sum(x>=z for x in ps) for z in ps if z<=p))
            assert adj==s['settings'][key][label]['holm8']
    result=dict(seconds=time.perf_counter()-t,synthetic_packets_replayed=256,synthetic_pair_vectors=256000,
                observed_and_null_pair_vectors=4*len(part),p=records)
    (OUT/'replay.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    main()
