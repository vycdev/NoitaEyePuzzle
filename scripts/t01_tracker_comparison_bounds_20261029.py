"""Propagate unresolved Boolean outcomes through the frozen statistical tests."""
import itertools
from t01_tracker_followup_20261029 import *
def main():
    clock('Stage4 before exact completion-p bounds')
    p=read('CONFIRMATION_CERTIFIED.json');rows=json.loads((GEN/'confirmation_certified_rows.json').read_text())
    a=[r for r in rows if r['id']=='T01'];b=[r for r in rows if r['id']=='full']
    for r in p['tests']:
        k=r['item'];ah=[joint(x) if k=='joint' else hits(x,k) for x in a];bh=[joint(x) if k=='joint' else hits(x,k) for x in b]
        loc=[(side,i) for side,h in enumerate([ah,bh]) for i,v in enumerate(h) if v is None]
        vals=[];pairvals=[];rates=[];alt='greater' if k=='joint' else 'two-sided'
        assert len(loc)<=10
        for bits in itertools.product([False,True],repeat=len(loc)):
            aa=ah.copy();bb=bh.copy()
            for (side,i),bit in zip(loc,bits):(aa if side==0 else bb)[i]=bit
            rates.append([aa.count(True),bb.count(True)])
            vals.append(float(fisher_exact([[aa.count(True),aa.count(False)],[bb.count(True),bb.count(False)]],alternative=alt).pvalue))
            d=[sum(x and not y for x,y in zip(aa,bb)),sum(not x and y for x,y in zip(aa,bb))]
            pairvals.append(float(binomtest(d[0],sum(d),.5,alternative=alt).pvalue) if sum(d) else 1.)
        r['all_completion_counts']=rates;r['raw_p_bounds']=[min(vals),max(vals)];r['corrected_p_bounds']=[min(1,(1 if k=='joint' else 6)*v) for v in [min(vals),max(vals)]];r['paired_sign_p_bounds']=[min(pairvals),max(pairvals)];r['number_of_completions']=len(vals)
    p['bounds_rule']='Enumerate every Boolean completion of the remaining capped threshold predicates; no new search, input or outcome selection. Exact counts remain unknown. Bounds are numerical scipy Fisher/sign values under each legal completion.'
    put('CONFIRMATION_COMPARISON.json',p);clock('Stage4 completion-p bounds checkpoint')
if __name__=='__main__':main()
