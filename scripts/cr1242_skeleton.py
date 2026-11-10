"""Independent isomorph census using previous/next occurrence distances.

No earlier skeleton/finder is imported. Fixed-length partition fingerprints
index seed matches; next-occurrence distances extend to the left, previous-
occurrence distances extend right. This avoids fitting a glyph map.
"""
from cr1242_io import *
from cr1242_stage0 import dump
import collections, itertools, math, random

MIN_LENGTH=25

def distances(a):
    prev=[];last={}
    for i,x in enumerate(a): prev.append(i-last.get(x,-10000));last[x]=i
    nxt=[10000]*len(a);last={}
    for i in range(len(a)-1,-1,-1):
        x=a[i];nxt[i]=last.get(x,10000)-i;last[x]=i
    return prev,nxt

def signature(a):
    p,_=distances(a)
    return tuple(d if d<=i else 0 for i,d in enumerate(p))

def information(a):
    # Probability of this exact partition under uniform no-double glyphs.
    seen={a[0]};v=0.
    for x in a[1:]:
        v+=math.log2(82)- (math.log2(83-len(seen)) if x not in seen else 0)
        seen.add(x)
    return v

def census(ct):
    ds=[distances(a) for a in ct];index=collections.defaultdict(list)
    for b,a in enumerate(ct):
        p=ds[b][0]
        for s in range(len(a)-MIN_LENGTH+1):
            sig=tuple(d if d<=i else 0 for i,d in enumerate(p[s:s+MIN_LENGTH]))
            index[sig].append((b,s))
    hits=set()
    for bucket in index.values():
        for (b,s),(c,t) in itertools.combinations(bucket,2):
            if b==c and s==t: continue
            n=MIN_LENGTH
            while s+n<len(ct[b]) and t+n<len(ct[c]):
                d,e=ds[b][0][s+n],ds[c][0][t+n]
                if not(d==e or min(d,e)>n): break
                n+=1
            # Every seed is extended in both directions; set removes aliases.
            while s>0 and t>0:
                d,e=ds[b][1][s-1],ds[c][1][t-1]
                if not(d==e or min(d,e)>n): break
                s-=1;t-=1;n+=1
            hits.add((b,s,c,t,n))
    rows=[]
    for b,s,c,t,n in sorted(hits):
        a=ct[b][s:s+n];z=ct[c][t:t+n]
        assert signature(a)==signature(z)
        rows.append(dict(left=[b,s],right=[c,t],length=n,bits=information(a),
                         literal=a==z,entry_equal=a[0]==z[0],distinct=len(set(a))))
    return rows

def load_raw(label):
    a=json.loads(read(f'generated/cr1242/raw_{label}.json','authorized raw ciphertext, structural use only'))
    # Never inspect other fields in the historical container.
    for k in ['ct','ciphertext']:
        if k in a: return a[k]
    raise ValueError('no raw ciphertext field')

def nulls(ct):
    # Fixed 49-cell opening/mask block retained; exact suffix histograms and
    # reset-aware no-double condition. No conditioning on the selected score.
    rng=random.Random(1242000000001)
    out=[]
    for k in range(20):
        packet=[]
        for a in ct:
            tail=a[49:]
            for attempt in range(100000):
                rng.shuffle(tail);v=a[:49]+tail
                if all(x!=y for x,y in zip(v,v[1:])): break
            else: raise RuntimeError('null sampler exhausted')
            packet.append(v)
        out.append(packet)
    return out

if __name__=='__main__':
    checkpoint('stage1_start')
    freeze=json.loads(read(OUT/'SKELETON_PREFREEZE1242.json','own pushed pre-Eye finder protocol'))
    ct=load_raw('Eye')
    # Null calibration is completed before any Eye isomorph is enumerated.
    nn=nulls(ct);nr=[census(a) for a in nn]
    # A window touching only the protected first49 is inherited calibration,
    # not a null false window. Selected core windows must start at/after49.
    def eligible(w): return min(w['left'][1],w['right'][1])>=49 and w['left'][0]!=w['right'][0]
    thresholds=list(range(0,101))
    counts=[[sum(eligible(w) and w['bits']>=v for w in r) for r in nr] for v in thresholds]
    threshold=next(v for v,c in zip(thresholds,counts) if sum(c)<=20)
    dump('NULL_CALIBRATION1242.json',dict(utc=utc(),seed=1242000000001,count=20,length_threshold=MIN_LENGTH,
         frozen_selection='smallest integral information threshold 0..100 with mean <=1 false window, before Eye scan',
         information_threshold_bits=threshold,counts=counts[threshold],mean=sum(counts[threshold])/20,
         all_threshold_counts=[dict(bits=v,counts=c) for v,c in zip(thresholds,counts)],
         matching='per-body length, first49, suffix histogram, no adjacent repeats; no isomorph-score rejection',
         qualification='isomorph-free means no planted copied suffix; accidental isomorphs are counted, never rejected'))
    results={}
    for label in ['Eye']+[f'parent{i}' for i in range(8)]:
        a=ct if label=='Eye' else load_raw(label)
        allrows=census(a)
        selected=[w for w in allrows if eligible(w) and w['bits']>=threshold]
        results[label]=dict(all_maximal_spans=allrows,selected_core_windows=selected)
    dump('SKELETON_CENSUS1242.json',dict(utc=utc(),minimum_length=MIN_LENGTH,information_threshold_bits=threshold,packets=results))
    (ROOT/'generated/cr1242/nulls.json').write_text(json.dumps(nn))
    print('threshold',threshold,'null mean',sum(counts[threshold])/20)
    for k,v in results.items(): print(k,'all',len(v['all_maximal_spans']),'selected',len(v['selected_core_windows']))
    print(json.dumps(results['Eye']['selected_core_windows'],indent=2))
    checkpoint('stage1_census_sealed')
