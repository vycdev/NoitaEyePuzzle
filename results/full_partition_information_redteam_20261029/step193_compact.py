import json, fractions
from pathlib import Path
D=Path(__file__).parent; H=Path('/Users/vycdev/code/NoitaEyePuzzle-lane5/results/full_partition_information_bound_20261029')
a=json.loads((D/'FIRST.json').read_text()); b=json.loads((H/'SUMMARY.json').read_text()); aux=json.loads((H/'AUXILIARY.json').read_text()); bounds=json.loads((H/'BOUNDS_AND_COLLISIONS.json').read_text()); val=json.loads((H/'VALIDATION.json').read_text()); p=json.loads((D/'PILOT.json').read_text())
assert aux['factorized_keys']==p['n4_keys'] and aux['distinct_site_paths_verified']==p['paths'] and aux['joint_denominator']==p['cases'] and aux['status']=='PASS'
assert bounds['restricted_partition_count']==a['capacity'] and bounds['realized_partition_support']==a['capacity'] and val['joint_cells_exactly_equal']==a['cells'] and val['joint_mass_numerator']==a['total'] and val['status']=='PASS'
errs=[]
for z in 'QMRZ':
 x=a['obs'][z]; y=b['observations'][z]; assert x['support']==y['support']; errs.append(abs(x['H']-y['entropy_bits']))
 assert fractions.Fraction(x['collision_num'],a['total']**2)==fractions.Fraction(y['collision_probability']['numerator'],y['collision_probability']['denominator'])
 for k,n in [('F','actions'),('E','encoder'),('P','plaintext')]:
  xx=x[k]; yy=y['targets'][n]; errs.extend([abs(xx['MI']-yy['mutual_information_bits']),abs(xx['conditional']-yy['conditional_entropy_bits'])]); assert fractions.Fraction(xx['bayes_num'],a['total'])==fractions.Fraction(yy['bayes_success']['numerator'],yy['bayes_success']['denominator'])
assert max(errs)<1e-10
(D/'COMPACT_COMPARISON.json').write_text(json.dumps({'primary_numeric_compact_fields':'pass','max_absolute_entropy_error':max(errs),'N4_auxiliary_counts':'pass','capacity_and_validation_counts':'pass','scope':'Values derivable from the census checked; timing, prose, and producer-only diagnostics not independently replicated.'},indent=2)+'\n')
