"""Ordered optional synthetic scaling after the required M1 puzzle stages."""
from mg1189_post import *

def main():
 clock('scaling_before');state=read(G/'outputs/death_state.json');rows=state['rows'];cap=state['cap'];probe=state['probe'];f=read(R/'FREEZE1189.json')
 wanted=['iid3','iid4','iid5','opening3','opening4','opening5'];unrun=[]
 for label in wanted:
  if(dt.datetime.now(dt.timezone.utc)-START).total_seconds()+cap+30>12000:
   unrun.append(dict(label=label,status='UNRUN_TIME_LIMIT',required_cap=cap));continue
  x=next(x for x in f['controls']if x['label']==label);ct=read(ROOT/x['input']['path'])['ct']
  rows.append(death_call(label,ct,cap,'scale_death_'+label));summarize_death(rows,probe,cap)
 write(G/'outputs/death_state.json',dict(rows=rows,probe=probe,cap=cap));write(R/'SCALING_CONTROLS1189.json',dict(additional=[x for x in rows if x['label']in wanted],unrun=unrun,cap=cap))
 checkpoint('scaling remaining six frozen first-death controls')
 pilots=[]
 pp=read(OLD/'PILOT_INPUT_SEAL1186.json')['packets']['3']
 for r in (4,5):
  if(dt.datetime.now(dt.timezone.utc)-START).total_seconds()+1230>12000:
   pilots.append(dict(r=r,status='UNRUN_TIME_LIMIT',reason='Cannot admit both fixed600s calls before closeout reserve.'));continue
  outputs=[];answers=[]
  for i,p in enumerate(pp):
   old=read(ROOT/p['answer']['path']);cfg=config(r);key,sigma=draw(old['seed'],cfg);ct=encode(cfg,key,sigma,old['plaintext']);assert replay(cfg,key,sigma,old['plaintext'])==ct
   a=dict(config=cfg,key=key,sigma=sigma,plaintext=old['plaintext'],ciphertext=ct,seed=old['seed']);answers.append(a)
   write(G/f'answers/exposed_r{r}_{i}.json',a)
   outputs.append(call(dict(config=cfg,ct=ct),600,f'exposed_r{r}_{i}'))
  write(R/f'EXPOSED_R{r}_SEAL1189.json',dict(outputs=outputs,both_before_grading=True,exposed_source_texts=True,no_gate_credit=True))
  pilots.append(dict(r=r,grades=[grade(o,a)for o,a in zip(outputs,answers)],outputs=outputs))
  write(R/'SCALING_PILOTS1189.json',dict(rows=pilots,no_gate_credit=True));checkpoint(f'scaling exposed R r{r} pilots')
 write(R/'SCALING_PILOTS1189.json',dict(rows=pilots,no_gate_credit=True))
 if(R/'MENU1189.json').exists()and not read(R/'MENU1189.json')['complete']:
  from mg1189_menu import continue_run
  continue_run()
 clock('scaling_complete');checkpoint('scaling complete capped and unrun scopes')

if __name__=='__main__':main()
