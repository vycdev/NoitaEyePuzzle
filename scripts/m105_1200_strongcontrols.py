"""Strengthen the original supplied-key check: hide every plaintext character."""
from m105_1200_models import *
from m105_1200_engine import call
def main():
 clock('supplied_key_hidden_plaintext_controls');controls=read(R/'CONTROLS1200.json')
 for row in controls['rows']:
  if row['status']!='PASS':continue
  name=row['name'];original=read(G/f'inputs/fullkey_{name}.json');pt=original['crib'];cfg=original['config'];spec={k:v for k,v in original.items()if k!='crib'}
  out=call(spec,30,'fullkey_hidden_'+name);answer=dict(plaintext=pt,ciphertext=spec['ct'],key=spec['supplied'],sigma=spec['sigma']);g=grade(out,cfg,answer);assert g['correct']==1027 and g['gate_success']
  row['initial_fullkey_with_plaintext_supplied']=row['fullkey'];row['fullkey']=g|dict(plaintext_supplied=False,all1027_hidden=True,output_seal=pin(G/f'outputs/fullkey_hidden_{name}.seal.json'))
  assert 'crib'not in spec
 dump('CONTROLS1200',controls);print('4 key-only decodes1027/1027 with no plaintext supplied PASS',flush=True)
if __name__=='__main__':main()
