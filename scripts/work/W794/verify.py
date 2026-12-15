"""Standalone independent replay from CSV and the compact count receipts."""
import csv
from collections import Counter, deque
from itertools import combinations
import json
from pathlib import Path
import time
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
TMP = ROOT/'generated/work_W794'
OUT = ROOT/'results/work/W794'


def data(name):
    return json.loads((OUT/(name+'.json')).read_text())


def read(rows,d,s):
    res = []
    for row in rows:
        rec = [-1]
        last = d[0]
        tail = deque(d[1:])
        for symbol in row[1:]:
            if s=='SD':
                rank = d.index(symbol) - int(d.index(last)<d.index(symbol))
            else:
                rank = tail.index(symbol)
                tail[rank] = last
                if s=='U1':
                    tail.rotate(-(rank+1))
            assert 0<=rank<=81
            rec.append(rank)
            last = symbol
        res.append(rec)
    return res


def rebuild():
    raw = {}
    with open(ROOT/'data/derived/trigrams.csv') as f:
        for x in csv.DictReader(f):
            v = 0
            for b in x['digits_base5']:
                v = 5*v+int(b)
            raw.setdefault(x['message'],{})[int(x['index'])] = v
    order = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']
    rows = [[raw[name][i] for i in range(len(raw[name]))] for name in order]
    d = list(range(83))
    for k,i in enumerate(range(82,0,-1),1):
        p = 2147483647
        r = 234899046*pow(16807,k,p)%p
        z = (2*r*i+p)//(2*p)
        d[z],d[i] = d[i],d[z]
        if i==74:
            d9 = d[:]
    assert d[74:] == d9[74:] == [row[0] for row in rows]
    eyes = data('eyes')
    counts = []
    for name in eyes['readers']:
        dn,style = name.split('.')
        a = read(rows,d9 if dn=='D9' else d,style)
        mismatch = []
        for i,j,span in ((0,1,range(25,50)),(6,8,range(21,43))):
            selected = [k for k in span if rows[i][k]==rows[j][k]]
            mismatch.extend(k for k in selected if a[i][k]!=a[j][k])
        assert sorted(mismatch)==sorted(sum(eyes['details'][name]['wrong'],[]))
        other = 0
        hits = set()
        for i,j in combinations(range(9),2):
            for t in range(1,min(len(a[i]),len(a[j]))):
                if rows[i][1:t+1]==rows[j][1:t+1]:
                    continue
                if (i,j)==(0,1) and 25<=t<=55 or i>=6 and 21<=t<=42:
                    continue
                other += 1
                if a[i][t]==a[j][t]:
                    hits.add((i,j,t))
        assert other==3514
        adj = sum((i,j,c-1) in hits for i,j,c in hits)
        counts.append([len(mismatch),adj,len(hits)])
    assert counts==eyes['counts']
    return np.array(counts)


def replay(x):
    ctl = data('control_decisions')['cells']
    alt = data('alternate')['counts']
    eyes = data('eyes')
    out = {}
    for key,info in ctl.items():
        def score(m,r):
            u = sum(n for i,j,n in info['train'] if i<=m)
            v = sum(n for i,j,n in info['train'] if j<=r)
            return u*v
        freq = Counter()
        for m,r,n in info['cal']:
            freq[score(m,r)]+=n
        assert sum(freq.values())==9999
        def p(m,r):
            t = score(m,r)
            return 1+sum(v for k,v in freq.items() if k<=t)
        vals = [p(m,r) for m,r,_ in x.tolist()]
        assert vals == eyes['decisions'][key]['p_num']
        nc = np.array(alt['NC50'+key[:2]])
        flags = []
        for j in range(6):
            cells = Counter(map(tuple,nc[:,j,:2].tolist()))
            flags.append(sum(v for (m,r),v in cells.items() if p(m,r)<=100))
        own = sum(v for m,r,v in info['own'] if p(m,r)<=100)
        assert info['flags']['NC50']['flags']==flags
        assert info['flags']['own']['flags']==[own]*6
        out[key] = [vals,own,flags]
    return out


def large(x):
    data2 = data('precision')['cells']
    details = data('placement')['eye']
    checks = 0
    for key,info in data2.items():
        m = key[-1]
        def load(role):
            return np.load(TMP/f'large-{key}-{role}.npy')[:,[0,1,3]]
        tr,ca,own = (load(r) for r in ('train','cal','own'))
        vals = np.column_stack((x[:,:2],np.array(details[m]['cost_first'])[:,:,0].sum(1)))
        bounds = [np.sort(tr[:,j]) for j in (0,1,2)]
        def marginal(a,j):
            return (np.searchsorted(bounds[j],a[:,j],side='right') if j<2
                    else len(tr)-np.searchsorted(bounds[j],a[:,j],side='left'))
        def prod(a,z,add):
            result = (marginal(a,0)+add)*(marginal(a,1)+add)
            if z:
                result *= marginal(a,2)+add
                result[a[:,2]>=99]=-1
            return result
        for tag,item in info.items():
            z,add = ('Z' in tag),int(tag[-1])
            ref = prod(ca,z,add)
            tests = prod(vals,z,add)
            p = [int(1+(ref<=q).sum()) if q>=0 else 0 for q in tests]
            assert p==item['p_num']
            limit = np.partition(ref,4999)[4999]
            assert int((prod(own,z,add)<limit).sum()) == item['control']['own']['rejected']
            checks+=len(p)
    return checks


if __name__ == '__main__':
    t = time.perf_counter()
    x = rebuild()
    out = dict(counts=x.tolist(),fixed=replay(x),fresh_ranks_checked=large(x))
    out['seconds']=time.perf_counter()-t
    (OUT/'verified.json').write_text(json.dumps(out)+'\n')
    print(out)
