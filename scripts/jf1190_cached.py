"""Exposed cache-only development replay, no fresh gate credit."""
from jf1190_stage2 import *
from jf1190_harness import child
import shutil

def main():
 clock('cached_engine_start');oldbin=G/'jf1190_solver_v1';shutil.copy2(G/'jf1190_solver',oldbin);oldpin=pin(oldbin)
 m=child(['clang++','-std=c++17','-O3','-DNDEBUG','scripts/jf1190_solver.cpp','-o',G/'jf1190_solver'],90,'cached_build',native=True);assert m['reason']=='EXIT';write(R/'CACHE_ENGINE1190.json',dict(original_binary=oldpin,cached_binary=pin(G/'jf1190_solver'),source=pin(ROOT/'scripts/jf1190_solver.cpp'),change='Cache exact source-bank unions by phase/body; direct lookup for a known current letter and for context indices. Same domains, inner DFS branches and model. Frontier first probes254cells to address the declared255-cell flexibility threshold, then bisects exactly; final order frozen before fresh/actual tests. Optional explicit-alternative leaf filter disabled in ordinary calls.',scope='All earlier results immutable; new replay is exposed development only.'))
 # Exhaustive production solution sets and exact boundaries under both selections.
 subprocess.run([PY,'scripts/jf1190_selected_controls.py'],check=True)
 # Recheck both full supplied-key puzzles with the final executable.
 for name in read(R/'SELECTION1190.json')['selected']:
  x=read(G/f'inputs/control_full_{name}.json');o=call(x,60,f'cached_control_full_{name}');check(o,x['config'],x['ct']);assert o['status']=='SAT'and sum(map(len,o['plaintext']))==1027
 dev=read(R/'DEVELOPMENT1190.json');name=read(R/'SELECTION1190.json')['selected'][0];pp=read(R/'DEV_INPUT_SEAL1190.json')['packets'][name];aa=[read(ROOT/p['answer']['path'])for p in pp];new=[]
 for rung in('R','C12'):
  outs=batch([(spec(a,rung),300,f'cached_dev_{name}_{rung}_{i}')for i,a in enumerate(aa)],f'CACHED_SEAL_{rung}1190.json');gs=[grade(o,a)for o,a in zip(outs,aa)];row=dict(name=name,rung=rung,version='cached exposed replay',grades=gs,powered=any(g['gate_success']for g in gs));dev['rows'].append(row);new.append(row);write(R/'DEVELOPMENT1190.json',dev)
  if rung=='C12':
   for i,(o,a,g)in enumerate(zip(outs,aa,gs)):
    if o['status']=='SAT'and g['correct']<1007:
     ident=read(R/'IDENTIFIABILITY1190.json');ident['alternatives'].append(dict(name=name,status='UNIDENTIFIABLE',plant=i,differences=1027-g['correct'],C12_preserved=True,legal_full_reencryption=True,alternative_key=o['output']));write(R/'IDENTIFIABILITY1190.json',ident)
  if rung=='R'and row['powered']:break
 # Final-engine replay of the same exposed flexibility inputs,60s apiece.
 # The original60s points remain in FLEXIBILITY_V1; this is not fresh evidence.
 shutil.copyfile(R/'FLEXIBILITY1190.json',R/'FLEXIBILITY_V1_1190.json');flex=[]
 for name in read(R/'SELECTION1190.json')['selected']:
  jobs=[]
  for i in range(8):
   x=read(G/f'inputs/flex_{name}_{i}.json');jobs.append((x,60,f'cached_flex_{name}_{i}'))
  outs=batch(jobs,f'CACHED_FLEX_SEAL_{name}1190.json');br=[]
  for j,o in zip(jobs,outs):
   check(o,config(name),j[0]['ct']);br.append([1028 if o['status']=='SAT'else o.get('solved_horizon',0)+1,o.get('first_death_cell',1028)])
  lo=statistics.median(v[0]for v in br);hi=statistics.median(v[1]for v in br);flex.append(dict(name=name,intervals=br,median_interval=[lo,hi],status='FLEXIBLE'if lo>=255 else'RIGID'if hi<255 else'UNRESOLVED_CAPPED',cap_each=60,exact=sum(a==b for a,b in br),version='cached exposed replay'))
 write(R/'FLEXIBILITY1190.json',dict(rows=flex,scope='Final-cache60s replay on same exposed8iidstrings per design; original60s points preserved separately, no fresh gate credit.'))
 st=read(R/'STAGE2_STATUS1190.json');st['development']=dev['rows'];st['flexibility']=flex;write(R/'STAGE2_STATUS1190.json',st);write(R/'CACHE_REPLAY1190.json',dict(rows=new,flexibility=flex,original_points_preserved=True,no_fresh_gate_credit=True));clock('cached_engine_complete')
if __name__=='__main__':main()
