from bp1206_common import *
from bp1206_supervisor import run
clock('stage1_quotient_start')
with (G/'logs/build_quotient.log').open('w')as f:m=run(['/usr/bin/clang++','-O3','-std=c++17','scripts/bp1206_quotient.cpp','-o',str(G/'quotient')],120,G/'logs/build_quotient.resource.json',stdout=f)
assert m['reason']=='EXIT',(G/'logs/build_quotient.log').read_text()
for name,bid in [('STERN17',2),('BEATTY17',0),('COSTAS19',1)]:
 clock('stage1_quotient_'+name)
 with (G/f'logs/quotient_{name}.log').open('w')as f:m=run([str(G/'quotient'),str(bid),str(G/f'outputs/quotient_{name}.json')],700,G/f'logs/quotient_{name}.resource.json',stdout=f,heartbeat=lambda:print('QUOTIENT',name,utc(),flush=True))
 assert m['reason']=='EXIT',m
 q=read(G/f'outputs/quotient_{name}.json');dump('QUOTIENT_'+name,q|dict(classes=pin(G/f'outputs/quotient_{name}.json.classes'),resource=m,claim='Exact site-set equality quotient under source-letter transport and identity glyph transport. Maximality additionally tested by49row support partition invariant with tau transported by source renaming and offsets fixed. Unresolved pairs are never collapsed.'))
 print(name,q,flush=True)
