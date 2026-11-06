"""Explicit supplied-key second-encoding confirmations for the R0 replays."""
from fs1124_harness import *
from fs1124_catalogue import steps

def main():
 clock('stage1_R0_independent_supplement_before');control=read(R/'CONTROLS1124.json');assert control['status']=='PASS';rows=[]
 for row in control['R0_replays']:
  p=read(ROOT/row['artifact']['path']);m=row['model'];D=p.get('D',list(steps(m)));sup=dict(q=p['q'],X=[p['naming'].index(g) for g in range(83)],D=D)
  obj=run_child('z3',f'R0_replay{row["i"]}_fixed_Z3',30,model=m,rung='R0',ct=p['ciphertext'],supplied=sup)
  rows.append(dict(i=row['i'],model=m,status=obj['status'],seconds=obj['outer_seconds'],result=pin(G/f'outputs/R0_replay{row["i"]}_fixed_Z3.result.json')));write(R/'R0_INDEPENDENT1124.json',dict(status='RUNNING',rows=rows))
  assert obj['status']=='SAT'
 write(R/'R0_INDEPENDENT1124.json',dict(status='PASS',rows=rows,scope='Known legal key fixed in the independent forward Z3 encoding for every nonempty R0replay; no new census or grading.'))
 clock('stage1_R0_independent_supplement_complete');checkpoint('confirm every R0 replay supplied key in independent forward Z3')
if __name__=='__main__':main()
