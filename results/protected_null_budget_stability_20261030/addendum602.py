from common602 import *
import copy
import numpy as np
import reduce602 as R
from study602 import analyze,table
def run(tag='addendum'):
    clock('before_control_addendum');e=load(D/'EXPECTED_ADDENDUM.json');z=R.lag([[0,1,2],[3,4,5]])
    assert all(z[k]==v for k,v in e['undefined_lag'].items())
    originals=rows(G/'controls_final/originals.jsonl');nulls=rows(G/'controls_final/nulls.jsonl')
    for z in nulls:z.update(status='FAIL',S=None,H=None,attempts=[],failed_body=0,failed_attempts=100000)
    measured=R.make_rows(originals,nulls);a=analyze(measured,602900101);text=table(a)
    ex=e['all_FAIL_reporting'];assert sum(r['status']=='FAIL' for r in measured)==ex['failures']
    assert a['primary']['status']==ex['primary_status'] and R.verdict(a['primary'],a['primary']['margins'])==ex['verdict']
    x,_,m,langs,_,_=R.contrast_matrix(measured);assert R.power(x,m,langs)['status']==ex['power']
    for key,q in a['horizons'].items():
        if not key.endswith(':0'):assert q['failures']==ex['per_cell_failures'] and q['parent_any_failure']==ex['parent_any_failure']
    d=G/tag;d.mkdir(exist_ok=False);save(d/'rows.json',measured);save(d/'summary.json',a);(d/'table.md').write_text(text)
    assert analyze(load(d/'rows.json'),602900101)==load(d/'summary.json') and table(load(d/'summary.json'))==text
    v=np.array([[-3,3],[-1,1],[1,-1],[3,-3.]])
    draws=v[R.indices(np.random.default_rng(602900102),['en','fi','en','fi'],2000)].mean(axis=1)
    assert np.all(draws.sum(axis=1)==e['cluster_fixture']['opposite_columns_sum'])
    save(D/'CONTROL_ADDENDUM.json',dict(status='PASS',undefined_lag=True,all_FAIL_report_rebuild=True,whole_parent_opposite_column_pairing=True,expectations=pin(D/'EXPECTED_ADDENDUM.json')))
    clock('checkpoint_control_addendum')
if __name__=='__main__':
    import sys
    run(sys.argv[1] if len(sys.argv)>1 else 'addendum')
