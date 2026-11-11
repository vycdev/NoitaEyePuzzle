"""Use the spare worker after the three TRUE controls pass, during prefix comparison.

This changes scheduling only. Inputs, fixed work, solver and grade rule remain
frozen. The full pilot waits for the completed prefix comparison and warm table.
"""
from tc1309_run import *

def main():
 # The TRUE outputs are all sealed before their answer-based control grade.
 for name in ('SEAL_positive1_repeat1','SEAL_positive2_positive3'):
  for pp in read(R/(name+'.json'))['outputs']:assert pin(ROOT/pp['path'])==pp
 rr=grade(['positive1','positive2','positive3']);passes=sum(r['success']for r in rr)
 dump('STAGE1_TRUE_CONTROL',dict(status='PASS'if passes>=2 else'FAIL_STOP',passes=passes,seeds=3,rows=rr,prefix_comparison='Independent fixed-work call still in progress; full Stage1 checkpoint follows its completion.'))
 print('TRUE_CONTROL',passes,'/3',flush=True)
 if passes<2:return
 dump('SCHEDULING',dict(utc=utc(),source=pin(Path(__file__)),rule='After all3TRUE outputs sealed and graded passing, run one warm-only worker alongside the independent prefix-only comparison. Switch to two warm workers only after STAGE1.json exists and prefix controller has been reaped. Full pilot still waits for both completed stages.',algorithm_or_input_changes=False,workers_max=2))
 clock('stage2a_before_after_TRUE_control')
 tags=[f'{lang}_{int(frac*100)}_{arm}_{seed}'for lang in ('fi','en')for frac in (.25,.1,0)for arm in ('NONE','TRUE','SHUFFLED')for seed in (1309001,1309002)]
 done=[];rows=[]
 while len(done)<len(tags):
  full_stage1=(R/'STAGE1.json').exists()
  if full_stage1:assert read(R/'STAGE1.json')['status']=='PASS'
  pair=tags[len(done):len(done)+(2 if full_stage1 else 1)]
  if LIMIT-clock('warm_pair_budget',solver=True)<320:
   dump('TIME_LIMIT',dict(utc=utc(),unrun=tags[len(done):],mode='warm',blocker='12600-second awake cap leaves insufficient time for a fixed-work warm pair and closeout.'));break
  batch(pair,'warm');rows+=grade(pair);done+=pair
  dump('STAGE2A_PROGRESS',dict(done=len(done),total=len(tags),rows=rows))
  print('WARM',len(done),'/',len(tags),flush=True)
 dump('STAGE2A',dict(status='COMPLETE'if len(rows)==36 else'TIME_LIMIT',rows=rows,overlap_scheduling=True,zero_prefix_note=read(R/'WORK.json')['zero_known_rule']))
 clock('stage2a_checkpoint',calls=len(rows))

if __name__=='__main__':main()
