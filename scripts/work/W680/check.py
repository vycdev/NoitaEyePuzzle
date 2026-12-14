"""Simulation-quantile confidence bound, finite boundary tests and receipt audit."""
from collections import defaultdict
import math
import csv
import json
import time
import numpy as np
from scipy.stats import binom, binomtest

import benchmark as b
import conditional


def load(name):
    return json.loads((b.OUT/(name+'.json')).read_text())


def bounds():
    # r one-based. Exact comparison: P{Bin(1024,1/40)<r} <= 1/320.
    n=1024
    numerator=0
    for j in range(n):
        term=math.comb(n,j)*39**(n-j)
        if 320*(numerator+term)>40**n:
            r=j
            break
        numerator+=term
    assert binom.cdf(r-1,n,.025)<=.05/16<binom.cdf(r,n,.025)
    values=defaultdict(list)
    with (b.OUT/'pairs.csv').open() as f:
        for record in csv.DictReader(f):
            for field in ('D','control'):
                values['_'.join([record['mechanism'],record['language'],field])].append(int(record[field]))
    assert len(values)==16 and all(len(v)==n for v in values.values())
    result={k:sorted(v)[r-1] for k,v in values.items()}
    return dict(order_rank=r,simultaneous_coverage_at_least=1-16*numerator/40**n,
                bounds=result,minimum=min(result.values()))


def audit_secondary(cells):
    p={}
    for key,c in cells.items():
        a=c['negative']
        n=a+c['positive']
        assert n+c['ties'] in (1024,8192)
        p[key]=float(binom.sf(a-1,n,.5)) if n else 1.
        assert math.isclose(p[key],c['sign_p'],rel_tol=1e-10)
    # Descending count of untested hypotheses in the step-down family.
    adj={}
    for name in p:
        adj[name]=min(1.,max(v*sum(y>=v for y in p.values()) for v in p.values() if v<=p[name]))
    for key,c in cells.items():
        assert math.isclose(adj[key],c['holm'],rel_tol=1e-10)
        low,high=c['D']['central95']
        below=c['control']['central95'][0]>78
        assert below==c['target_below'] and (low<=78<=high)==c['target_inside']
        assert c['meets_cell']==(adj[key]<=.01 and c['delta']['median']<0
                                 and below and low<=78<=high)
    return sum(int(c['meets_cell']) for c in cells.values())


def boundary():
    # Construct lower/upper endpoint ties and sign-test ties independently.
    n=1024
    checks=0
    for m in [0,1,25,26,27,512,998,999,1000,1024]:
        for a,b0 in [(77,78),(77,79),(78,79),(78,78)]:
            x=np.array([a]*m+[b0]*(n-m))
            for k in [0,25,26,512,1024]:
                y=np.array([78]*k+[80]*(n-k))
                c=b.summary(list(zip(x.tolist(),y.tolist())))
                verdict=(c['target_inside'] and c['target_below'] and c['delta']['median']<0
                         and c['sign_p']<=.01/8)
                got=conditional.test(x,y)
                assert [bool(x) for x in got[:4]]==[verdict,c['target_inside'],
                            c['target_below'],c['sign_p']<=.01/8]
                assert got[-1]==c['D']['central95'][0]
                checks+=1
    return checks


def audit_b():
    adjusted=load('conditional')['holm']
    p={}
    for key in adjusted:
        c=load('conditional_'+key)
        a,d=c['D_only'],c['sham_only']
        y=a+d
        p[key]=binomtest(a,y,alternative='greater').pvalue if y else 1.
        assert abs(c['exact']-p[key])<1e-12
        for arm,count in [('D',a+c['both']),('sham',d+c['both'])]:
            v=c[arm]
            assert count==v['passes'] and count<=min(v['inside'],v['control_below'],v['sign'])
            assert math.isclose(binom.cdf(count,512,v['simultaneous_upper']),.05/16,rel_tol=1e-10)
    for k in adjusted:
        a=min(1.,max(v*sum(y>=v for y in p.values()) for v in p.values() if v<=p[k]))
        assert math.isclose(a,adjusted[k])
    return len(p)


def main():
    start=time.monotonic()
    report={'population_quantile':bounds(),'boundary_arrays':boundary(),'B_cells':audit_b()}
    for name in ['primary','stream','plant']:
        c=load(name)
        cells=c['paired'] if name=='primary' else c['cells']
        report[name+'_cells_passing']=audit_secondary(cells)
    report['seconds']=round(time.monotonic()-start,3)
    print(report)
    b.dump('checks.json',report)


if __name__=='__main__':
    main()
