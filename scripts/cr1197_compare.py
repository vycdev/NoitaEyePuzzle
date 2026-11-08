"""Compare only after EYE_COLUMN1197 was committed."""
import json,subprocess
from cr1197_common import *

def main():
    seal=subprocess.check_output(['git','log','-1','--format=%H','--','results/colred_1197_20261108/EYE_COLUMN1197.json'],text=True).strip()
    e=json.loads((OUT/'EYE_COLUMN1197.json').read_text())
    old=json.loads((ROOT/'results/coldecay_1186_20261108/EYE_PROFILE1186.json').read_text())['statistic']
    print('prior schema',list(old))
    # Public display names only; ordering and the ordered pair orientation stay fixed.
    def label(s):return s.replace('east','E').replace('west','W')
    checks={}
    checks['K']=e['K']==old['K'];checks['denominator']=e['denominator']==old['n']
    checks['Kd']=e['Kd']==old['bins_K'];checks['distance_denominators']=e['distance_denominators']==old['bins_n']
    checks['column_K']=e['column_K']==old['per_cell_K'];checks['column_denominators']=e['column_denominators']==old['per_cell_n']
    checks['side']=e['side']=={'same':old['side']['same_side'],'cross':old['side']['cross_side']}
    checks['subtree']=e['subtree']==old['subtree']
    checks['pairs']={label(k):v for k,v in e['pairs'].items()}==old['body_pair']
    card=json.loads((ROOT/'results/colbeam_1183_20261107/COLUMNCARD1183.json').read_text())
    ce=json.loads((ROOT/'results/colbeam_1183_20261107/COLUMN_EYE1183.json').read_text())
    print('1183 Eye schema',list(ce))
    checks['1183_denominator']=card['pair_cells']==e['denominator']
    checks['1183_K']=ce['K']==e['K']
    checks['1183_column_K']=ce['per_cell_K']==e['column_K']
    checks['1183_column_denominators']=ce['per_cell_n']==e['column_denominators']
    dump('AGREEMENT1197',dict(utc=utc(),seal_commit=seal,checks=checks,verdict='AGREES' if all(checks.values()) else 'DIFFERS',
                            comparisons_opened_after_seal=True,prior_profile=pin(ROOT/'results/coldecay_1186_20261108/EYE_PROFILE1186.json')))
    assert all(checks.values()),checks
if __name__=='__main__':main()
