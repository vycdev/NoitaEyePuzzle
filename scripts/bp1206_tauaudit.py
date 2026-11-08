"""General free-tau alias separation: exact finite graph and rank basis."""
from bp1206_common import *
from bp1206_supervisor import run
clock('stage1_tau_period_structure')
with(G/'logs/build_taustruct.log').open('w')as f:m=run(['/usr/bin/clang++','-O3','-std=c++17','scripts/bp1206_taustruct.cpp','-o',str(G/'taustruct')],120,G/'logs/build_taustruct.resource.json',stdout=f)
assert m['reason']=='EXIT',(G/'logs/build_taustruct.log').read_text()
proof='For source tau identically0, output depends on current letter and clock, never predecessor. Any alias target must have constant tau: two target tau values v,w would differ at some current site at t=Ptarget, as exhaustively checked. The48 post-BOS pre-chart ordered-row sequence then has periods Psource and Ptarget. For distinct legal periods, the finite graph with edges at those two distances is connected, forcing the row sequence constant; ordered phase0/1 differ, contradiction. Hence periods equal. At t=0 and t=P, source rows agree; a nonzero target constant tau would require its phase0 and phase1/2 ordered rows equal, also contradicted. Thus target tau is0, and the full all-zero support fingerprint census separates every remaining outer representative. This permits arbitrary common glyph and source bijections and even an assignment-dependent tau reparameterization; no period, phase-shift or mixed-tau alias is silently assumed.'
for name,bid in [('STERN17',2),('BEATTY17',0),('COSTAS19',1)]:
 with(G/f'logs/taustruct_{name}.log').open('w')as f:m=run([str(G/'taustruct'),str(bid),str(G/f'outputs/taustruct_{name}.json')],60,G/f'logs/taustruct_{name}.resource.json',stdout=f)
 assert m['reason']=='EXIT',m
 q=read(G/f'outputs/taustruct_{name}.json');assert q['status']=='PASS';dump('TAU_QUOTIENT_'+name,q|dict(resource=m,proof=proof,all_zero_census=pin(R/f'QUOTIENT_{name}.json')));print(name,q,flush=True)
clock('stage1_tau_period_structure_complete')
