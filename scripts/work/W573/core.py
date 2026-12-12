"""Small CSV-only lower proof. Use --verify for a separate list-pile check."""
import csv
import itertools as it
import json
import sys
import time
from pathlib import Path

OUT=Path('results/work/W573/core.json')
NAMES='east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
TABLES=list(it.product(range(4),repeat=4))


def packet():
    rows=[[] for _ in NAMES]
    with open('data/derived/trigrams.csv') as f:
        for record in csv.DictReader(f):
            if int(record['index']):
                row=rows[NAMES.index(record['message'])]
                assert int(record['index'])==len(row)+1
                row.append(int(record['digits_base5'],5))
    assert sum(map(len,rows))==1027 and all(row[0]==66 for row in rows)
    return rows


def intervals(row,table,s):
    # Signed timestamps sorted in increasing order place both ends correctly.
    stamps={}
    result=[]
    for t,g in enumerate(row,1):
        repeat=g in stamps
        if repeat:
            key=stamps[g]
            k=sum(abs(x)>abs(key) and x*key>0 for x in stamps.values())
            l=h=min(k,82-k)
        else:
            f=sum(x<0 for x in stamps.values())
            b=len(stamps)-f
            l,h=min(f,b),min(41,82-max(f,b))
        result.append((h,l))
        q=table[2*s+repeat]
        stamps[g]=t if q>=2 else -t
        s=q%2
    return tuple(result)


def compress(rows,panels,verify):
    if verify:
        sys.path.insert(0,'scripts/work/W573')
        from screen573 import trace
    settings=set()
    for table in TABLES:
        sets=[]
        for p in panels:
            versions=set()
            for s in range(2):
                v=intervals(rows[p],table,s)
                if verify:
                    assert v==tuple((h,l) for l,h,*_ in trace(rows[p],table,s,p,83,True)[1])
                versions.add(v)
            sets.append(versions)
        settings.update(it.product(*sets))
    return settings


def short(rows,panels,bound,verify):
    settings=compress(rows,panels,verify)
    # Try deleting all wide demands first, then the earliest returns.
    keys=sorted((p,t) for p in panels for t in range(len(rows[p])))
    keys.sort(key=lambda x:rows[x[0]][x[1]] in rows[x[0]][:x[1]])
    cuts=[]
    for setting in settings:
        bypanel=dict(zip(panels,setting))
        cuts.append(sorted((bypanel[p][t][0],bypanel[p][t][1],i)
                           for i,(p,t) in enumerate(keys)))
    active=[True]*len(keys)
    def enough(cut):
        h=-1
        count=0
        for hi,lo,i in cut:
            if active[i] and lo>h:
                h=hi
                count+=1
                if count==bound:return True
        return False
    if not all(map(enough,cuts)):
        return None
    for i in range(len(active)):
        active[i]=False
        if not all(map(enough,cuts)):
            active[i]=True
    assert all(map(enough,cuts))
    chosen=[k for k,on in zip(keys,active) if on]
    # Reverse greedy packing on the retained indices, and one deletion per index.
    packed=[]
    for setting in settings:
        parts=dict(zip(panels,setting))
        items=sorted(((parts[p][t][1],parts[p][t][0],i)
                      for i,(p,t) in enumerate(chosen)),reverse=True)
        packed.append(items)
    def minimum(omit):
        least=1000
        for cut in packed:
            count=0
            x=42
            for l,h,i in cut:
                if h<x and i!=omit:
                    x=l
                    count+=1
            least=min(least,count)
        return least
    assert minimum(-1)==bound
    assert all(minimum(i)==bound-1 for i in range(len(chosen)))
    return dict(panels=panels,settings=len(settings),events=sorted(chosen),
                first=sum(rows[p][t] not in rows[p][:t] for p,t in chosen))


if __name__=='__main__':
    rows=packet()
    verify='--verify' in sys.argv
    begin=time.monotonic()
    report={}
    for bound,panels in [(28,[2,4]),(31,[4,5]),(33,[2,4,5,6])]:
        result=short(rows,panels,bound,verify)
        assert result
        print(bound,len(result['events']),result['first'],result['settings'],flush=True)
        report[str(bound)]=result
    if verify:
        assert json.loads(json.dumps(report))==json.loads(OUT.read_text())['cores']
    else:
        OUT.write_text(json.dumps(dict(cores=report,seconds=time.monotonic()-begin))+'\n')
    print(time.monotonic()-begin)
