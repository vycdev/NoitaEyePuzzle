"""Resolve construction caps on fresh fixed-law pairs; retain original scores."""
from m102_1181_common import *
from m102_1181_models import PORT,DESIGNS,random_packet

def main():
 clock('stage2_port_source_completion_freeze');
 from m102_1181_physical import pin_tables
 pin_tables();write(R/'DEPENDENCIES1181.json',dict(files=[pin(p) for p in ['scripts/sd1151_common.py','scripts/m97_1149_models.py','scripts/m101_1175_decoder.py','scripts/rt1065_screen.py','scripts/rt1065_native.cpp','scripts/m61_core751.cpp','scripts/cc1071_rule.py','results/copy_cores_1071_20261105/CERTRULE1071.json','scripts/fs1076_readability.py','scripts/m74g_1014_v3.py','scripts/rt1065_controls.py','scripts/cm1164_inputs.py','scripts/m101_1175_eye.py']],scope='Read-only public definitions, no Eye payload or historical answer.'));old=read(R/'A2_1181.json');write(R/'PORT_SOURCE_FREEZE1181.json',dict(before_generation=True,code=pin('scripts/m102_1181_port_source.py'),reason='Initial arbitrary-bank copy pilots had source-construction caps, not negative copy scores. A chronological physical constraint builder is implemented before complete fresh8pair repeats.',plants={n:list(range(1181118000+100*j,1181118008+100*j)) for j,n in enumerate(PORT)},nulls={n:list(range(1181158000+100*j,1181158008+100*j)) for j,n in enumerate(PORT)},same_score_rule='At least6/8 positive S_core>0 and strictly above same-key/source commuting-chart matched null',cap_seconds=15,copy_score_never_selects_source=True))
 checkpoint('stage2 froze fresh port copy pairs after source caps')
 final=[x for x in old if x['name'] not in PORT]
 for name in PORT:
  out=G/f'outputs/a2port_{name}.json';row=child('scripts/m102_1181_port_source.py',['pairs',name,out],150,'a2port_'+name);rr=read(out) if out.exists() else dict(name=name,verdict='CAP',passing=0,reason=row['reason']);final.append(rr)
 write(R/'A2_FINAL1181.json',final)
 flex=read(R/'A3_1181.json')
 for name in PORT:
  if next(x for x in final if x['name']==name)['verdict']!='PASS':
   flex.append(dict(name=name,verdict='NOT_REACHED_A2',A3_admitted=False,iid_median=None,cases=[]));continue
  cases=[]
  for mode in ('iid','opening'):
   for i in range(8):
    seed=1181600000+1000*DESIGNS.index(name)+(100 if mode=='opening' else 0)+i;ct=random_packet(seed,mode=='opening');spec=G/f'inputs/flex_{name}_{mode}_{i}.json';out=G/f'outputs/flex_{name}_{mode}_{i}.json';write(spec,dict(name=name,ct=ct,seconds=10,first_death=True));cr=child('scripts/m102_1181_decode.py',[spec,out],16,f'flex_{name}_{mode}_{i}');rr=read(out) if out.exists() else dict(status='CAPPED',reason=cr['reason']);cases.append(dict(seed=seed,mode=mode,**{k:v for k,v in rr.items() if k not in ('key','plaintext','boundary_witness')},input=pin(spec),output=pin(out) if out.exists() else None))
  iid=[x.get('first_death_cell') or x.get('first_death_lower_bound') for x in cases if x['mode']=='iid'];exact=all(x is not None for x in iid);median=sum(sorted(iid)[3:5])/2 if exact else None;passed=exact and median>=255;row=dict(name=name,cases=cases,iid_median=median,median_is_lower_bound=any(x.get('first_death_lower_bound') for x in cases if x['mode']=='iid'),verdict='PASS' if passed else 'RIGID' if exact else 'UNKNOWN_CAPPED',A3_admitted=passed);flex.append(row);write(R/f'A3_{name}_1181.json',row)
 write(R/'A3_FINAL1181.json',flex);clock('stage2_port_source_completion_done');checkpoint('stage2 final copy and flexibility results with port witnesses')
if __name__=='__main__':main()
