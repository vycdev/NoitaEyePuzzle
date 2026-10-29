"""Post-seal comparison only; never changes frozen study outputs."""
import importlib.util,json,math,datetime
from pathlib import Path
import study350 as s
O=s.O;old=O.parent/'lf4_fresh_source_generalization_20261029';assert (O/'TABLE_SEAL.json').exists() and (O/'REBUILD.json').exists()
s.DATA.update(str((old/name).resolve()) for name in ('floors.py','counts.py','PILOT.json'))
def module(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
# These exact completed counter definitions were declared before pilot.
floors=module('completed_floor',old/'floors.py');counts=module('completed_counts',old/'counts.py')
# Detailed completed-study tables are opened only after fresh tables are sealed.
old_pilot=json.loads((old/'PILOT.json').read_text());new_pilot=json.loads((O/'PILOT.json').read_text());checks=0;failure=None
try:
 for family in s.FAMILIES:
  for line in (s.G/('pilot_'+family+'_closed.jsonl')).read_text().splitlines():
   row=json.loads(line)['row'];S=row['S'];H=row['H'];ours=row['measurement'];oldf=floors.evaluate(S,H);oldr=counts.check(S);r=ours['returns']
   for key in list(s.floors350.LIMIT)+['triangle_failures','hits','joint']:assert ours['structure'][key]==oldf[key],(family,key)
   for a,b in [('hits','lag_counts'),('opportunities','opportunities'),('S2','S2'),('E8','E8'),('histogram','run_histogram'),('d24_opportunities','eligibility'),('d24_masks','templates'),('Lmax','Lmax'),('N4','N4'),('N8','N8')]:assert s.canon(r[a])==s.canon(oldr[b]),(family,a)
   for a,b in zip(r['marginals155'],oldr['marginals155']):assert a==b or isinstance(a,(int,float)) and isinstance(b,(int,float)) and abs(a-b)<1e-12,(family,'155')
   checks+=1
except Exception as e:failure=repr(e)
comparison={}
for fam in s.FAMILIES:
 oldrow=old_pilot['families'][fam];newrow=new_pilot['families'][fam]
 comparison[fam]={'completed341_signs':oldrow['signs'],'completed341_power_n32':oldrow['power_n32'],'fresh350_signs':newrow['signs'],'fresh350_power_n32':newrow['power_n32']}
receipt={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'after_table_seal':s.filehash(O/'TABLE_SEAL.json'),'counter_records_checked':checks,'counter_comparison_passed':failure is None,'failure':failure,'scope':'post-seal comparison; no regrading','pilot_comparison':comparison}
s.dump(O/'POSTSEAL_COMPARISON.json',receipt)
if failure:raise SystemExit('post-seal comparison failure: '+failure)
print(json.dumps({'counter_records_checked':checks,'counter_comparison_passed':True,'comparison':comparison},indent=2))
