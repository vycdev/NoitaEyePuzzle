"""Model-independent necessary conditions for fixed 4:3 packing.
Three phases isolate first letters, middle pairs and fourth letters respectively.
"""
from collections import Counter
import itertools
import random
from time import perf_counter

import numpy as np
import independent as verify
import packing as p

N = 1999
NBINS = (27,81,27)
SLOPES = (3,1,3)
SLICES = (slice(27),slice(27,108),slice(108,None))


def source_features(packet):
    # Three disjoint inputs per 4-letter group. Exclude all partial groups.
    arrays = [np.fromiter(map(ord,s[:len(s)//4*4]),dtype=np.int32).reshape(-1,4) for s in packet]
    a,b,c,d = np.vstack(arrays).T
    return np.concatenate([np.cumsum(np.sort(np.bincount(x, minlength=n))[-n:][::-1])
                           for x,n in zip((a,256*b+c,d),NBINS)]).astype(np.int16)


def independent_features(packet):
    counts = [Counter() for _ in NBINS]
    for s in packet:
        for i in range(0,len(s)-3,4):
            for counter,token in zip(counts,(s[i],s[i+1:i+3],s[i+3])):
                counter[token] += 1
    return [c for h,n in zip(counts,NBINS)
            for c in itertools.accumulate(sorted(list(h.values())+[0]*n,reverse=True)[:n])]


def limits(rows, both):
    columns = np.vstack([np.asarray(r[:len(r)//3*3]).reshape(-1,3) for r in rows]).T
    bounds = []
    for col,n,slope in zip(columns,NBINS,SLOPES):
        cum = np.cumsum(np.sort(np.bincount(col,minlength=83))[::-1])
        q = (np.arange(1,n+1)*slope+1)*(1+int(both))
        bounds.extend(cum[np.minimum(q,len(cum))-1])
    return np.array(bounds,dtype=np.int16)


def independent_limits(wires, start, deck):
    result = []
    cols = [Counter() for _ in NBINS]
    for w in wires:
        r = w[start:] if deck is None else verify.read_slots(deck,start,w)
        for t in range(0,len(r)-2,3):
            for j in range(3):
                cols[j][r[t+j]] += 1
    for j,col in enumerate(cols):
        for k in range(1,82 if j==1 else 28):
            cap = (1+k if j==1 else 1+3*k) * (2 if deck is None else 1)
            result.append(sum(cnt for _,cnt in col.most_common(cap)))
    return result


def distance(features, bound):
    delta = features - bound
    return np.maximum(0,np.stack([delta[:,s].max(axis=1) for s in SLICES],axis=1))


def independent_distance(counts,bounds):
    return [max([0]+[x-y for x,y in zip(counts[s],bounds[s])]) for s in SLICES]


def sample(rng, text, lengths):
    result = []
    for n in lengths:
        i = rng.randrange(len(text)-n+1)
        result.append(text[i:i+n])
    return result


def copy_packet(packet,start):
    result = packet.copy()
    for i,g in [(0,24),(6,20)]:
        n = (4*(g-start+1)+2)//3
        for j in [i+1,i+2]:
            result[j] = packet[i][:n]+packet[j][n:]
    return result


def shuffled(wires):
    rng = random.Random(p.SEED)
    for i in range(199):
        alt = []
        for m in wires:
            tail = m[25:]
            while True:
                rng.shuffle(tail)
                if all(a != b for a,b in zip([m[24]]+tail,tail)):
                    alt.append(m[:25]+tail)
                    break
        yield alt


def stats(a):
    a = np.sort(a)
    return dict(min=int(a[0]),median=float(np.median(a)),max=int(a[-1]),
                zero=int((a==0).sum()),mean=round(float(np.mean(a)),4))


def check_plants(wires):
    rng = random.Random(p.SEED)
    tests = flips = 0
    for text,start,copied in itertools.product(p.books(),[1,3],[False,True]):
        lengths = [4*(len(m)-start)//3 for m in wires]
        abc = p.ALPHA[0 if 'Q' in text else 1]
        assert set(text) <= set(abc)
        for v in range(81):
            packet = sample(rng,text,lengths)
            if copied:
                packet = copy_packet(packet,start)
            deck = rng.sample(range(83),83)
            q = rng.sample(range(82),82)
            names = rng.sample(abc,len(abc))
            schedule = rng.choices([0,1],k=150)
            plant = []
            for s,m in zip(packet,wires):
                ranks = [names.index(c) for c in s]
                codes = p.pack(ranks,v%2,schedule,v)
                assert verify.convert(codes,v%2,v)==ranks
                plant.append(p.w.enc_sd(deck,p.apply(codes,q),start,m[:start]))
            if copied:
                for i,g in [(0,24),(6,20)]:
                    assert all(plant[i][start:g+1]==plant[j][start:g+1] for j in (i+1,i+2))
            raw = [m[start:] for m in plant]
            y = p.ranks(deck,start,plant)
            f = source_features(packet)
            assert np.all(f<=limits(y,False)) and np.all(f<=limits(raw,True))
            tests += 1
            changed = list(packet[0])
            k = rng.randint(1,len(changed))
            for i in rng.sample(range(len(changed)),k):
                changed[i] = names[(names.index(changed[i])+1)%27]
            trial = source_features([''.join(changed)]+packet[1:])
            assert distance(trial[None,:],limits(y,False)).sum()<=k
            flips += k
    return tests,flips


def tiny():
    # Binary length-2 ranks broken into first and last bits of adjacent letters
    # (one letter plus a bit is 3 bits). Exhaust all duplicate values and subsets
    # of 4 letters, 16 pairs, and physical deletions from the corresponding deck.
    tests = 0
    for count,slope in [(4,2),(16,1)]:
        for dup in range(8 if count==4 else 4):
            wire = list(range(8 if count==4 else 4))+[dup]
            for mask in range(1<<count):
                if count==4:
                    slots = [j for j,x in enumerate(wire) if mask>>(x//2)&1]
                else:
                    possible = {((i//4)%2)*2+(i%4)//2 for i in range(16) if mask>>i&1}
                    slots = [j for j,x in enumerate(wire) if x in possible]
                physical = {j+(i<=j) for j in slots for i in range(len(wire)+1)}
                cap = slope*mask.bit_count()+1
                assert len(slots)<=cap and len(physical)<=2*cap
                tests += 1
    return tests


def run(wires,decks):
    rng = random.Random(p.SEED)
    samples = {}
    out = {}
    for start in [1,3]:
        lengths = [4*(len(m)-start)//3 for m in wires]
        lim = {}
        for k,d in [('D9',decks['D9']),('D',decks['D']),('any',None)]:
            rows = p.ranks(d,start,wires) if d else [m[start:] for m in wires]
            lim[k] = limits(rows,d is None)
            assert lim[k].tolist()==independent_limits(wires,start,d)
        res = dict(bounds={k:a.tolist() for k,a in lim.items()},sources={})
        for lang,text in zip(['EN','FI'],p.books()):
            data = [sample(rng,text,lengths) for _ in range(N)]
            for copied in [False,True]:
                tag = lang+('_copy' if copied else '_ind')
                rows = [copy_packet(s,start) if copied else s for s in data]
                f = np.stack([source_features(s) for s in rows])
                alt = [independent_features(s) for s in rows]
                assert alt==f.tolist()
                samples[start,tag]=f
                summary = {}
                ds = []
                for k,lim0 in lim.items():
                    a = distance(f,lim0)
                    assert [independent_distance(g,lim0.tolist()) for g in alt]==a.tolist()
                    ds.append(a.sum(axis=1))
                    summary[k] = dict(total=stats(ds[-1]),phases=[stats(col) for col in a.T])
                summary['either']=stats(np.minimum(ds[0],ds[1]))
                res['sources'][tag] = summary
                print(start,tag,summary['either'],summary['any']['total'],flush=True)
        out[start]=res
    null = {k:[] for k in samples}
    for other in shuffled(wires):
        for start in [1,3]:
            ls = [limits(p.ranks(decks[k],start,other),False) for k in ['D9','D']]
            for key,f in samples.items():
                if key[0]!=start:
                    continue
                a,b = [distance(f,l).sum(axis=1) for l in ls]
                null[key].append(float(np.median(np.minimum(a,b))))
    for (start,tag),a in null.items():
        out[start]['sources'][tag]['context_medians'] = a
    return out


if __name__ == '__main__':
    t = perf_counter()
    wires,decks,_ = p.inputs()
    out = dict(tiny=tiny(),plants=check_plants(wires))
    print(out,flush=True)
    out.update(run(wires,decks))
    out['seconds']=round(perf_counter()-t,3)
    print(out['seconds'])
    p.save('frequency.json',out)
