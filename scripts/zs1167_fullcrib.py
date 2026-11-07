"""Full-size modular-crib witness replay with every supplied key component."""
from zs1167_run import *
def main():
 clock('stage3_fullcrib_control_before');rows=[]
 for model in ('M1','M2'):
  for case in range(2):
   x=read(G/f'answers/control_{model}{case}.json');k=x['key'];sp=dict(ciphertext=x['ciphertext'],model=model,supplied_naming=k['reset'],supplied_bank=k['bank'],supplied_shifts=k['shifts'],crib=[body[:min(24,OPEN[b])] for b,body in enumerate(x['plaintext'])]);o,s,r=control_call(sp,f'fullcrib_{model}{case}')
   if o['status']=='CAPPED':rows.append(dict(model=model,case=case,status='CAPPED',correct=None,seconds=o['seconds']));continue
   assert o['status']=='SAT' and o['plaintext']==x['plaintext'],'FAILED_CONTROL: supplied-key modular crib witness';rows.append(dict(model=model,case=case,status='PASS',correct=1027,exact_reencryption=True,seconds=o['seconds']))
 write(R/'FULL_CRIB_CONTROLS1167.json',dict(status='PASS' if all(r['status']=='PASS' for r in rows) else 'CAPPED',rows=rows,scope='Exercise the final modular crib equations at83sites with each full supplied key; no solver, input or grade changes.'))
 clock('stage3_fullcrib_control_complete');checkpoint('stage3 full-size modular crib witness replay before Eye access')
if __name__=='__main__':main()
