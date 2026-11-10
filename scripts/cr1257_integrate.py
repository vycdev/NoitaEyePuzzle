"""Attach checked constructive witnesses to the already proved price bounds."""
from cr1257_sat import *
import cr1257_exact as ex

def run():
 clock('constructive_integration_before');eye_data=read(R/'EYE_FINAL.json')
 for tag in ('S3','U'):
  path=G/f'eye_final_{tag}_comm_True.json';fit=read(path);b=read(G/f'padded_extension_{tag}_True.json');assert b['status']=='FEASIBLE';fs=ex.canonical(fit['maps']);assert ex.extends(b['permutations'],fs,83)and ex.commuting(b['permutations']);assert fit['cost']==fit['lower']
  backup=G/f'eye_final_{tag}_comm_True_before_constructive.json'
  if not backup.exists():write(backup,fit)
  fit.update(status='EXACT',upper=fit['cost'],constructive_witness_pin=pin(G/f'padded_extension_{tag}_True.json',False));fit['extensions']['b']=dict(status='FEASIBLE',method=b['method'],permutations=b['permutations'],components=b['components'])
  joint=read(G/f'joint_cyclic_{tag}_True.json')
  if joint['status']=='FEASIBLE':fit['extensions']['c']=joint
  elif b.get('c',{}).get('status')=='FEASIBLE':fit['extensions']['c']=b['c']
  else:fit['extensions']['c']=b.get('c',fit['extensions']['c']);fit['extensions']['c']['additional_component_cycle_construction']='CAPPED; no global rejection'
  write(path,fit)
 for row in eye_data['rows']:
  fit=read(G/f"eye_final_{row['tag']}_comm_{row['drops_allowed']}.json");row['c_comm']=compact(fit);row['delta_lower']=fit['lower']-row['c_close'];row['delta_upper']=fit['upper']-row['c_close']if fit['upper']is not None else None
 write(R/'EYE_FINAL.json',eye_data);clock('constructive_integration_complete')
if __name__=='__main__':run()
