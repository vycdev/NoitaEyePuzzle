"""Recount the repeated E support directly, including seam ablations."""
import csv,itertools
from collections import Counter
from trial import *


def first(w,mode):
    rows = [Counter() for _ in range(7)]
    for i,x in enumerate(w):
        if mode in ('first','complete') and i>=100 or mode=='tail' and i<100:
            continue
        t = i if mode=='carry' else (i%100)+(mode=='head')
        rows[t%7][x]+=1
    return rows


def second(mode):
    rows = {}
    with open('data/derived/trigrams.csv') as f:
        for r in csv.DictReader(f):
            v=int(r['digits_base5'],5)
            i=int(r['index'])
            if i>=2:
                rows.setdefault(r['message'],[]).append(v)
    out=[]
    for w in rows.values():
        parts=[w[:100],w[100:]]
        if mode=='carry': parts=[w]
        if mode in ('first','complete'):parts=parts[:1]
        if mode=='tail':parts=parts[1:]
        if mode=='head':parts=[[None]+b for b in parts]
        out.append([Counter(x for b in parts for x in b[t::7] if x is not None) for t in range(7)])
    return out


def evaluate(t):
    q = [sum(x,Counter()) for x in zip(*t)]
    e=q[0]+q[6]
    groups=[e]+q[1:6]
    costs=[]
    for k in (30,45):
        cost=sum(sum(sorted(c.values(),reverse=True)[k:]) for c in groups)
        assert cost==sum(max(0,sum(x>=h for x in c.values())-k)
                         for c in groups for h in range(1,max(c.values(),default=0)+1))
        costs.append(cost)
    return [len(q[0]),len(q[6]),len(e),max(map(len,groups))]+costs


def main():
    start=time.perf_counter()
    wires=load()[2]
    result={}
    for mode in ('payload','first','complete','tail','carry','head'):
        data=[first(w,mode) for w in wires]
        assert data==second(mode)
        if mode=='complete':data=data[1:]
        if mode=='tail':data=[x for x in data if any(x)]
        record={}
        for size in (2,3,len(data)):
            rows=[evaluate(t) for t in itertools.combinations(data,size)]
            record[size]=dict(min=list(map(min,zip(*rows))),support=Counter(r[2] for r in rows),
                              clean45=sum(r[5]==0 for r in rows))
        result[mode]=record
        print(mode,[r['min'] for r in record.values()],record[3]['clean45'])
    result['seconds']=time.perf_counter()-start
    (OUT/'repeated.json').write_text(json.dumps(result,indent=1)+'\n')


if __name__=='__main__':
    main()
