"""Audit the post-selected k=3 noun masks against opening and atlas coverage."""
from collections import Counter, defaultdict
from itertools import combinations
import json
import time
from pathlib import Path
from log import OUT, NAMES, L, data, pattern
from noun import WORD


def atlas(d):
    packet=json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())
    marks=defaultdict(set)
    assert len(packet['rows'])==18
    for row in packet['rows']:
        for name,(a,b) in zip(row['bodies'],row['coordinates']):
            p=NAMES.index(name)
            assert pattern(d[p][a:b])==pattern(row['core_signature'])
            for i in range(a,b):
                marks[p,i].add(row['id'])
    assert len(marks)==packet['overlap']['total_unique_endpoint_coverage']==363
    return marks


def masked(v):
    ref=pattern(WORD)
    for k in range(4):
        for sub in combinations(range(1,7+k),6):
            mask=(0,*sub,7+k)
            for p in range(len(v)-mask[-1]):
                if pattern([v[p+i] for i in mask])==ref:
                    yield tuple(p+i for i in mask)


def anchors(v):
    for a in range(len(v)):
        for c in range(a+4,min(a+8,len(v))):
            if v[a]!=v[c]:
                continue
            for b in range(a+2,c-1):
                for d in range(c+1,min(a+9,len(v))):
                    if v[b]!=v[d]:
                        continue
                    for l in range(max(0,d-9),a):
                        for e in range(d+1,min(len(v),l+11)):
                            for n in range(a+1,b):
                                for u in range(b+1,c):
                                    if len({v[x] for x in (l,a,n,b,u,e)})==6:
                                        yield l,a,n,b,u,c,d,e


def audit():
    d=data()
    v=sum([w[1:] for w in d],[])
    where=[(p,i) for p,w in enumerate(d) for i in range(1,len(w))]
    marks=atlas(d)
    ids=sorted(masked(v))
    assert ids==sorted(anchors(v))
    rows=[]
    for z in ids:
        span=where[z[0]:z[-1]+1]
        a,b=span[0],span[-1]
        row=dict(idx=z,start=[NAMES[a[0]],a[1]],end=[NAMES[b[0]],b[1]],
                 seam=a[0]!=b[0],head=any(j<24 for p,j in span),
                 atlas=sorted(set().union(*(marks[x] for x in span))),
                 mask=[i-z[0] for i in z])
        rows.append(row)
    summaries={}
    for gap in (85,118):
        hist=Counter()
        windows=set()
        combos=set()
        sample={}
        for i,j in combinations(range(len(ids)),2):
            x,y=ids[i],ids[j]
            if x[0]<21 or y[-1]+5>=len(v) or y[0]-x[-1]<=gap:
                continue
            if set(v[z] for z in x)&set(v[z] for z in y):
                continue
            a,b=rows[i],rows[j]
            hist['all']+=1
            windows.update([(x[0],x[-1]),(y[0],y[-1])])
            combos.add((x[0],x[-1],y[0],y[-1]))
            if a['mask']==b['mask']:
                hist['same_mask']+=1
            if pattern(v[x[0]:x[-1]+1])==pattern(v[y[0]:y[-1]+1]):
                hist['same_window_pattern']+=1
            if a['seam'] or b['seam']:
                continue
            hist['intact']+=1
            p,u=where[x[0]]
            q,w=where[y[0]]
            r=where[x[-1]][1]
            z=where[y[-1]][1]
            if p==q and u>=22 and z+5<L[q]:
                hist['single_panel']+=1
            if q==p+1 and u>=22 and w>=86 and z+5<L[q] and L[p]-1-r>=gap-85:
                hist['adjacent_relaxed']+=1
                if r==L[p]-1-(gap-85) and w==86:
                    hist['fixed_edges']+=1
            if a['head'] or b['head']:
                continue
            hist['outside_heads']+=1
            if a['atlas'] or b['atlas']:
                continue
            hist['clean']+=1
            sample.setdefault('clean',[i,j])
            if a['mask']==b['mask']:
                hist['clean_same_mask']+=1
        hist['distinct_spans']=len(windows)
        hist['distinct_pairs']=len(combos)
        summaries[gap]=dict(counts=hist,example=sample)
    return dict(rows=rows,summary=summaries)


if __name__=='__main__':
    start=time.monotonic()
    out=audit()
    out['seconds']=time.monotonic()-start
    print(len(out['rows']),out['summary'],out['seconds'])
    (OUT/'masks.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
