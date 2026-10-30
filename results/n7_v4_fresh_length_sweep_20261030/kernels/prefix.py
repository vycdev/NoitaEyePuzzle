"""Exact rational TC prior aggregation of the C++ integer coefficients."""
import collections
import itertools
import json
import math
from fractions import Fraction as F
from common import ROOT, canon, clock, save
from regression import metrics
from confidence import exact_pilot
C=F(7836693,500000000)

def coefficient(n,state):
    f=3;g=n-3;k=state//100;nf=state%100//10;ng=state%10;nx=k-nf-ng
    # Gauge r=(0,1,2),F={0,1,2}. S has k images crossing each way.
    # Conditioned on k crossed sites, k! undo matchings lead to distinct
    # uniform within-class shuffles. Original crossing matching is uniform.
    ws=F(math.factorial(k),math.factorial(f)*math.factorial(g)*math.perm(max(f,g),k))*C**k*(1-C)**(min(f,g)-k)
    wf=F(2,n*(f-1))*(1-C);wg=F(2,n*(g-1))*(1-C)
    wx=C*F(1,n)*(F(1,f)+F(1,g));z=1-f*wx
    return ws*F(1,g)**(3-k)*(wf/z)**nf*(wg/z)**ng*(wx/z)**nx/F(54)

def aggregate(n):
    path=ROOT/f'generated/prefix_N{n}_0.tsv'
    counts={};qj=collections.defaultdict(F);mj=collections.defaultdict(F)
    coeff={};integer_total=0
    for line in path.read_text().splitlines():
        state,p,q,c=map(int,line.split());counts[state,p,q]=c;integer_total+=c
        if state not in coeff:coeff[state]=coefficient(n,state)
        w=coeff[state]*c
        qt=tuple((q>>(3*i))&7 for i in range(7))
        # Only cross-root pairs can return at clock2; the three right children
        # are distinct, so this one index exactly represents the whole mask.
        mask=next((i-3 for i in range(4,7) if qt[3]==qt[i]),0)
        qj[p,qt]+=w;mj[p,(mask,)]+=w
    assert sum(qj.values())==sum(mj.values())==1
    second=ROOT/f'generated/prefix_N{n}_1.tsv'
    if second.exists():
        assert second.read_bytes()==path.read_bytes()
    rows={}
    for mode,joint in [('Q',qj),('M',mj)]:
        name=f'TC_N{n}_prefix3_{mode}'
        rows[mode]=dict(metrics=metrics(joint),confidence=exact_pilot(name,joint))
        save(f'generated/{name}.json',[[p,o,str(c)] for (p,o),c in sorted(joint.items())])
    result=dict(N=n,alphabet=3,body_prefix=3,observed_characters=27,
                full_source_tree_retained_in_generation=True,
                model='unchanged142/157 TC sampler' if n==7 else 'explicit N5 f=3 extension',
                coefficient_types={str(s):str(v) for s,v in sorted(coeff.items())},
                integer_coefficient_cells=len(counts),integer_case_count=integer_total,
                normalized_rational_mass='1/1',independent_physical_table_equal=second.exists(),
                observations=rows)
    save(f'TC_PREFIX_N{n}.json',result)
    return result

if __name__=='__main__':
    clock('TC_prefix_aggregation_before')
    results={n:aggregate(n) for n in (5,7)}
    assert all(v['confidence']['PASS'] for r in results.values() for v in r['observations'].values())
    # Binding pilot includes actual TC N7, not only the auxiliary binary prior.
    other=json.loads((ROOT/'BINARY_CONFIDENCE.json').read_text())
    assert all(v['PASS'] for v in other.values())
    save('PILOT_DECISION.json',dict(status='PASS',MI_endpoint_tolerance_bits=.05,
         Bayes_endpoint_tolerance=.005,actual_TC_N7_prefix_validated=True,
         permits='Main certified intervals only; no assertion of large-support precision.',
         checkpoint=clock('stage2_pilot_checkpoint')))
    print(json.dumps({n:{m:v['metrics'] for m,v in r['observations'].items()} for n,r in results.items()}))
