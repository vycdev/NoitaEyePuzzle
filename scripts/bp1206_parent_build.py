from bp1206_common import *
from bp1206_supervisor import run
with(G/'logs/build_parent_library.log').open('w')as f:m=run(['/usr/bin/clang++','-O2','-std=c++17','-dynamiclib','scripts/bp1206_nullnative.cpp','-o',str(G/'independent.dylib')],120,G/'logs/build_parent_library.resource.json',stdout=f)
assert m['reason']=='EXIT',(G/'logs/build_parent_library.log').read_text()
for script in ['bp1206_parent_test.py','bp1206_counter_aliases.py']:
 with(G/f'logs/{script}_final.log').open('w')as f:m=run([PY,'-B','scripts/'+script],120,G/f'logs/{script}_final.resource.json',stdout=f)
 assert m['reason']=='EXIT',(m,(G/f'logs/{script}_final.log').read_text())
for p in read(R/'PINS1206.json')['pins']:assert pin(ROOT/p['path'])==p
clock('stage1_all_complete');checkpoint('stage1 full geometry tau proof joint complete-keysets and built parent detector controls')
