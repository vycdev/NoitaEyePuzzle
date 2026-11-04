import sys;sys.dont_write_bytecode=True
from lg1013_run import *
def main():
 clock('baseline_v3_controls_begin');summaries=[];rows=[]
 for i in range(12):
  p=packet995(G/f'inputs/control_base_tiny{i}.in');got,s=solve(f'control_cp_tiny{i}',p,4);summaries.append(s)
  old=[json.loads(x)for x in(G/f'outputs/control_base_tiny{i}.jsonl').read_text().splitlines()][:-1]
  signature=lambda rr:{(tuple(x['keyword']),tuple(x['q']))for x in rr if x['type']=='witness'}
  assert signature(got)==signature(old)and s['status']in['EMPTY','EXHAUSTIVE']
  rows.append(dict(case=i,complete_keys=len(got),same_set=True))
 for i in range(4):
  p=packet995(G/f'inputs/control_whole_a1_p{i}.in');got,s=solve(f'control_cp_whole{i}',p,4);summaries.append(s);ans=read(G/f'answers/control{i}.json')
  assert any(verify(w,p)==ans['text']for w in got)
 seal('BASELINE_CONTROLS_OUTPUT_SEAL1013.json',summaries)
 write(R/'BASELINE_CONTROLS1013.json',dict(baseline='995 V3 CP-SAT lazy exact constraints with task-owned IO and1004 A30 chart',status='PASS',reduced=rows,full_text=4))
 clock('baseline_v3_controls_complete')
if __name__=='__main__':main()
