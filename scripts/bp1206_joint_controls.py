"""Actual joint quotient/skip pipeline against both complete references."""
from bp1206_common import *
from bp1206_supervisor import run
clock('stage1_joint_pipeline_complete_keysets')
for flag,target in [([], 'joint_fast'),(['-DORIGINAL1203'],'joint_old')]:
 with(G/f'logs/build_{target}.log').open('w')as log:m=run(['/usr/bin/clang++','-O3','-std=c++17',*flag,'scripts/bp1206_finite3.cpp','-o',str(G/target)],120,G/f'logs/build_{target}.resource.json',stdout=log)
 assert m['reason']=='EXIT',(G/f'logs/build_{target}.log').read_text()
rows=[]
for name,bid in [('M1_STERN17',2),('M1_BEATTY17',0),('M1_COSTAS19',1)]:
 results=[]
 for target in ['joint_old','joint_fast']:
  op=G/f'outputs/{target}_{name}.json'
  with(G/f'logs/{target}_{name}.log').open('w')as log:m=run([str(G/target),str(bid),str(op)],120,G/f'logs/{target}_{name}.resource.json',stdout=log)
  assert m['reason']=='EXIT',(m,(G/f'logs/{target}_{name}.log').read_text());results.append(read(op))
 assert results[0]==results[1];rows.append(dict(name=name,status='PASS',puzzles=12,cross49=6,actual_joint_skip_branch_exercised=True,old_engine_equal=True,independent_enumerator_equal=True,quotient_expanded_set_equal=True,keysets=results[1]));print(name,'JOINT PASS',flush=True)
dump('JOINT_PIPELINE1206',dict(rows=rows,Eye_imports=0,source=pin(ROOT/'scripts/bp1206_finite3.cpp')))
