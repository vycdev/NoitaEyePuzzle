#!/usr/bin/env python3
"""Post-seal comparison, only against the explicitly authorized receipt."""
import json
from pathlib import Path
import study as s
p=Path('results/lf_family_joint_card_20261029/THEORY_CHECKS.json'); old=json.loads(p.read_text()); grid=json.loads((s.OUT/'grid.json').read_text()); refs=s.refs()
def cell(n,law): return next(x['physical'] for x in grid if (x['n'],x['pair'],x['reader'],x['law'],x['guard'])==(n,3,'LF4',law,True))
x=cell(6,'two'); y=old['hidden_action_full_mask_escape']; z=cell(5,'eight')
assert x['numerator']==y['numerator'] and x['denominator']==y['denominator'] and x['nonidentity_mass']==y['final_support_counts']['3'] and x['complete_state_mass']==y['final_support_counts']['0']
old5=next(a for a in old['eight_unequal_input_fixtures'] if a['actions']==[[2,3],[3,4]])
assert z['numerator']==old5['numerator'] and z['denominator']==old5['denominator']
a=max(r['s'] for r in refs if s.Fraction(*r['iid13'])>=s.Fraction(1,20)); b=max(r['s'] for r in refs if s.Fraction(*r['distinct13'])>=s.Fraction(1,20)); m=max(refs,key=lambda r:s.Fraction(*r['mask_ref']))
assert (a,b,m['s'])==(old['iid_uniform_threshold_s_max'],old['distinct_uniform_support_threshold_s_max'],old['iid_fixed_support_full_mask_max']['s'])
s.save('reconciliation.json',{'predecessor_opened':str(p),'opened_after_seal':True,'headline_values_exposed_before_main':True,'two_change_exact_mass_and_support_match':True,'n5_forced_eight_exact_mass_match':True,'reference_thresholds_and_maximum_match':True,'scope':'The predecessor general scope text describes eight unequal ticks; its separately described hidden-action escape is two-change. Both are kept distinct.'})
