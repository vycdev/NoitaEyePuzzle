from __future__ import annotations
import hashlib, importlib.util, json, time
from fractions import Fraction as Q
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
GROUP=ROOT/'scripts/hold_length_group_bound.py'; OLD=ROOT/'scripts/hold_occupant_bound.py'
CORE=ROOT/'scripts/hold_priced_bound_v3.py'; PHYS=ROOT/'results/hold_length_group_physical_v1/check.py'
GROUP_SHA='3e8fc4e0eb6ada9699f8dfbea0670f39257cde3a948acb77fc4f47f903684b29'
OLD_SHA='beb119a63e88dc66e9840f1e0de443a3a3295cb0997bb04b92c8a3c7dda817d0'
CORE_SHA='73b321e26061e254dc4aaf98d202527c696b8f29efa602c75a696bfba7b53dc9'
PHYS_SHA='600934f555d5feb3995436f63e353cc5d01efa9700487b05f14e678cd77356c0'
NORM_SHA='139767b09eb7d75feeda505eebaedb87478c2bba052834acd669d3df5a0cfadf'
def load(path,name,expected):
 raw=path.read_bytes()
 if hashlib.sha256(raw).hexdigest()!=expected: raise ValueError('dependency hash mismatch '+str(path))
 spec=importlib.util.spec_from_file_location(name,path);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod
def checkpoint(name,value): Path(__file__).with_name(name).write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')
def main():
 begun=time.monotonic(); gm=load(GROUP,'group_bound',GROUP_SHA); old=load(OLD,'occupant',OLD_SHA); core=load(CORE,'priced',CORE_SHA)
 phys=load(PHYS,'physical',PHYS_SHA); norm=phys.load(ROOT/'scripts/hold_normalized_screen.py',NORM_SHA,'normalizer')
 data=phys.plant(2026100534,[7,7,17,17,17,17],norm.normalize)
 checkpoint('plant.json',{'seed':data['seed'],'partition':[7,7,17,17,17,17],'support':len(data['normalized_support']),'events':data['recurrence_checks']})
 times={int(x):set(ts) for x,ts in data['normalized']['time_sets'].items()}
 prep=core.prepare(times,8,gm); checkpoint('prepared.json',{'labels':len(times),'designated':prep['heavy'],'fillers':prep['u'],'elapsed_seconds':time.monotonic()-begun})
 base,_=old.partition_bound(prep['individual'],8); grouped,path=gm.length_partition(prep['groups'],8)
 # One fixed heterogeneous price rule, chosen before seeing this plant: -1/2
 # exactly for even numeric filler labels.
 prices=[Q(-1,2) if label%2==0 else Q(0) for label in prep['light']]
 value,raw=core.evaluate_prepared(prep,prices,scale=1000000)
 if value>27: raise AssertionError(('bound exceeds known support',value))
 checkpoint('price.json',{'policy':'even_label_minus_half','bound':value,'scaled_lower_value':str(raw),'scale':1000000,'base':base,'unpriced_grouped':grouped,'path':path,'elapsed_seconds':time.monotonic()-begun})
 support=set(data['normalized_support']); cycles_by_length={}
 for cycle in data['normalized_cycles']: cycles_by_length.setdefault(len(cycle),[]).append(cycle)
 checks=[]
 for length,cycles in sorted(cycles_by_length.items()):
  members={x for cycle in cycles for x in cycle}
  mask=sum(1<<i for i,label in enumerate(prep['heavy']) if label in members)
  observed=len(members&support); floor=prep['groups'][length][len(cycles)][mask]
  if floor is None or floor>observed: raise AssertionError(('true group floor invalid',length,floor,observed))
  checks.append({'length':length,'copies':len(cycles),'floor':floor,'observed_support':observed})
 elapsed=time.monotonic()-begun
 if elapsed>60: raise TimeoutError(f'60s cap exceeded: {elapsed}')
 result={'status':'PASS_SYNTHETIC','seed':2026100613,'plant_seed':data['seed'],'partition':[7,7,17,17,17,17],
   'support':len(support),'events':data['recurrence_checks'],'labels':len(times),'base':base,'unpriced_grouped':grouped,
   'priced_bound':value,'scaled_lower_value':str(raw),'scale':1000000,'price_policy':'even_label_minus_half',
   'group_path':path,'true_group_checks':checks,'elapsed_seconds':elapsed}
 Path(__file__).with_name('result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':main()
