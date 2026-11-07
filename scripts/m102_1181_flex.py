"""Frozen flexibility pilot; exact SAT certs count, caps do not become deaths."""
from m102_1181_decode import *

def main():
 clock('stage2_A3_start');a2=read(R/'A2_1181.json');good={x['name'] for x in a2 if x['verdict']=='PASS'};rows=[]
 for name in [*PORT,*FINITE]:
  if name not in good:continue
  cases=[]
  for mode in ('iid','opening'):
   for i in range(8):
    seed=1181600000+1000*DESIGNS.index(name)+(100 if mode=='opening' else 0)+i;ct=random_packet(seed,mode=='opening');spec=G/f'inputs/flex_{name}_{mode}_{i}.json';out=G/f'outputs/flex_{name}_{mode}_{i}.json';write(spec,dict(name=name,ct=ct,seconds=10,first_death=True))
    cr=child('scripts/m102_1181_decode.py',[spec,out],16,f'flex_{name}_{mode}_{i}');rr=read(out) if out.exists() else dict(status='CAPPED',reason=cr['reason']);case=dict(seed=seed,mode=mode,**{k:v for k,v in rr.items() if k not in ('key','plaintext','boundary_witness')},input=pin(spec),output=pin(out) if out.exists() else None);cases.append(case)
    write(R/f'A3_{name}_1181.json',dict(name=name,cases=cases,status='IN_PROGRESS'))
  iid=[x.get('first_death_cell') or x.get('first_death_lower_bound') for x in cases if x['mode']=='iid'];exact=all(x is not None for x in iid);median=sum(sorted(iid)[3:5])/2 if exact else None;passed=exact and median>=255
  row=dict(name=name,cases=cases,iid_median=median,median_is_lower_bound=any(x.get('first_death_lower_bound') for x in cases if x['mode']=='iid'),verdict='PASS' if passed else 'RIGID' if exact else 'UNKNOWN_CAPPED',A3_admitted=passed);rows.append(row);write(R/f'A3_{name}_1181.json',row);write(R/'A3_1181.json',rows)
 clock('stage2_A3_complete')
if __name__=='__main__':main()
