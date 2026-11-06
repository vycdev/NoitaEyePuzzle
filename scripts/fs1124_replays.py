"""Finish required 1117/1121 replays within the stage1 deadline."""
from fs1124_controls import *
def main():
 clock('stage1_replays_before');path=R/'CONTROLS1124.json';report=read(path);assert report['status']=='PARTIAL_PASS'
 try:
  probe=run_child('sleep_probe','watchdog_probe',.1);assert probe['hard_killed'] and probe['outer_seconds']<11.5
  report['watchdog_probe']=probe;write(path,report)
  # The revised second encoding is checked with the known legal reduced keys.
  reduced=[]
  for row in report['reduced']:
   p=read(ROOT/row['artifact']['path']);sup=dict(q=p['q'],X=[p['naming'].index(g) for g in range(p['n'])],D=p['D'])
   ind=run_child('z3',f'reduced{row["i"]}_fixed_z3',15,model=p['model'],rung=p['rung'],ct=p['ciphertext'],n=p['n'],A=p['A'],switch=p['switch'],supplied=sup)
   assert ind['status']=='SAT';reduced.append(pin(G/f'outputs/reduced{row["i"]}_fixed_z3.result.json'))
  report['reduced_fixed_Z3']=reduced;write(path,report)
  prior=read(ROOT/'results/widen_1121_20261106/CONTROLS1121.json')['replays']
  for i,row in enumerate(prior):
   clock('stage1_R0_replay_before',i=i);p=read(ROOT/row['artifact']['path']);ct=p['ciphertext']
   o=run_child('cp',f'R0_replay{i}',180,model=row['model'],rung='R0',ct=ct,method='nogood')
   # The allowed hybrid is also tested on R0 to quantify build/search costs.
   if o['status']!='COMPLETE':o=run_child('hybrid',f'R0_hybrid_replay{i}',120,model=row['model'],rung='R0',ct=ct)
   assert o['status']=='COMPLETE' and o['accepted_keys']==row['expected'],(i,o['status'],o.get('accepted_keys'))
   report['R0_replays'].append(dict(i=i,model=row['model'],expected=row['expected'],actual=o['accepted_keys'],seconds=o['outer_seconds'],method=o['method'],all_keys=o['all_keys'],artifact=row['artifact']));write(path,report)
  pp=read(ROOT/'results/widen_1121_20261106/PILOT_ROUND0_1121.json')['cases'];pw=read(ROOT/'results/widen_1121_20261106/POWER_ROUND0_1121.json')['rows']
  for m in ['BITREVERSE','GRAY']:
   for i in range(2):
    row=next(r for r in pp if r['model']==m and r['family']=='ADD' and r['i']==i);want=next(r for r in pw if r['model']==m and r['family']=='ADD' and r['i']==i);res=[]
    for kind in ['plant','null']:
     clock('stage1_R1_16_before',model=m,i=i,kind=kind);ct=read(ROOT/row[kind]['path'])['ciphertext']
     if m=='BITREVERSE' and i==0 and kind=='plant':
      symbolic=run_child('cp','R1_16_symbolic_development',60,model=m,rung='R1_16',ct=ct,method='nogood');report['R1_symbolic_probe']=dict(status=symbolic['status'],seconds=symbolic['outer_seconds'],keys=symbolic.get('accepted_keys',0));write(path,report)
     o=run_child('hybrid',f'R1_{m}_{i}_{kind}',180,model=m,rung='R1_16',ct=ct,score=kind=='plant')
     assert o['status']=='COMPLETE' and o['accepted_keys']==want[kind+'_keys'],(m,i,kind,o['status'],o.get('accepted_keys'),want[kind+'_keys'])
     if kind=='null':
      ind=run_child('literal',f'R1_{m}_{i}_null_independent',180,model=m,rung='R1_16',ct=ct);assert ind['status']=='UNSAT',ind['status']
      correct=None
     else:
      ans=read(ROOT/row['answer']['path']);assert keys(o).get((ans['q'],tuple(ans['naming']),tuple(ans['D'])))==ans['plaintext'];w=o['selected'];correct=sum(x==y for x,y in zip(sum(w['text'],[]),sum(ans['plaintext'],[])));assert correct==want['correct'] and correct>=math.ceil(.98*sum(L))
      sup=dict(q=ans['q'],X=[ans['naming'].index(g) for g in range(83)],D=ans['D']);ind=run_child('z3',f'R1_{m}_{i}_plant_independent',30,model=m,rung='R1_16',ct=ct,supplied=sup);assert ind['status']=='SAT'
     res.append(dict(kind=kind,status=o['status'],keys=o['accepted_keys'],expected=want[kind+'_keys'],seconds=o['outer_seconds'],correct=correct,all_keys=o['all_keys'],independent_status=ind['status'],independent_seconds=ind['outer_seconds']))
    report['R1_at16_replays'].append(dict(model=m,i=i,calls=res));write(path,report)
  report['status']='PASS';write(path,report);clock('stage1_complete');checkpoint('stage1 repaired receipts hard watchdog explicit nogoods and fresh controls')
 except BaseException as e:
  report.update(status='FAILED_CONTROL',error=repr(e));write(path,report);raise
if __name__=='__main__':main()
