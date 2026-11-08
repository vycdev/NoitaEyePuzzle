from bp1206_common import *
from bp1206_supervisor import run
for src,dst in [('bp1206_solver.cpp','bp1206_solver'),('bp1206_baseline.cpp','baseline')]:
 with (G/f'logs/build_{dst}.log').open('w')as log:m=run(['/usr/bin/clang++','-O3','-std=c++17',str(ROOT/'scripts'/src),'-o',str(G/dst)],120,G/f'logs/build_{dst}.resource.json',stdout=log)
 assert m['reason']=='EXIT',(m,(G/f'logs/build_{dst}.log').read_text())
with (G/'logs/fetch.log').open('w')as log:m=run([PY,'-B','scripts/bp1206_fetch.py'],400,G/'logs/fetch.resource.json',stdout=log)
assert m['reason']=='EXIT',(m,(G/'logs/fetch.log').read_text())
print('BUILD_FETCH PASS',flush=True)
