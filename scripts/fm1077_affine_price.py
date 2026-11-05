"""Full-domain affine pricing on historical synthetic packets, no gate credit."""
from fm1077_solver import *
def main():
 clock('affine_full_domain_price_start');rows=[]
 for m in MACHINES:
  prior=ROOT/('results/exact_census_1070_20261105'if m in ['WALL9','WALL82']else'results/exact_census2_1075_20261105');step=1070 if m in ['WALL9','WALL82']else 1075;seal=read(prior/f'{m}_GATE_INPUT_SEAL{step}.json');ct=read(ROOT/seal['cases'][0]['plant']['path'])['ciphertext'];obj,call=solve(m,ct,f'price_affine_{m}',mode='affine');rows.append(dict(machine=m,call=call,nominal_domain=DOMAINS[m]*6806,completed=obj['status']=='COMPLETE',price_seconds=call['seconds']if obj['status']=='COMPLETE'else None,cap_lower_bound_seconds=120 if obj['status']!='COMPLETE'else None,nominal_paid_domain_with_reset_q_multiplicity=True))
 write(R/'AFFINE_PRICE1077.json',dict(machines=rows,synthetic_only=True,new_gate_credit=0));clock('affine_full_domain_price_complete');checkpoint('full-domain affine prices on synthetic packets before fallback plants')
if __name__=='__main__':main()
