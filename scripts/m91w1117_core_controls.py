"""Synthetic checks of physical-fact core tooling before Eye access."""
from m91w1117_sources import *
from m91w1117_core import *
def main():
 clock('stage1_core_controls_before')
 subprocess.run(['clang++','-O2','-std=c++17',str(ROOT/'scripts/m91w1117_core.cpp'),'-o',str(G/'core')],check=True)
 rows=[]
 for r in read(R/'CONTROLS1117.json')['rows']:
  x=read(ROOT/r['reduced']['artifact']['path']);m=r['model'];ct=x['ciphertext'];facts=physical_facts(ct,x['switch'],x['n'])
  native=native_check(m,facts,n=5,A=2,B=3);ind=independent_enumeration(m,facts,n=5,A=2,cap=30)
  assert native['status']==ind['status']=='SAT'
  # Prove a constant-chart zero increment impossible before either oracle.
  fault=copy.deepcopy(ct);fault[0][1]=fault[0][0];ff=physical_facts(fault,3,5)
  assert all(d%5!=0 for d in steps(m,5,2))
  no=native_check(m,ff,n=5,A=2,B=3);io=independent_enumeration(m,ff,n=5,A=2,cap=30)
  assert no['status']==io['status']=='UNSAT' and not brute(m,fault,[],5,2,3,0)
  rows.append(dict(model=m,supplied=native['status'],independent=ind['status'],fault=no['status'],fault_literal=io['status'],exhaustive_fault_zero=True))
 switch=[]
 for mi,m in enumerate(['CUBIC_JUMP','BITREVERSE_JUMP','GRAY_JUMP']):
  rng=random.Random(1117120000+mi);pt=[[rng.randrange(27) for _ in range(k)] for k in L];sig=list(range(83));rng.shuffle(sig)
  u,a,v=next((u,a,(u+d)%83) for u in range(83) for a,d in enumerate(steps(m)) if chart(m,1)[(u+d)%83]==u)
  q=(u-sum(steps(m)[a] for a in pt[1][:49]))%83;pt[1][49]=a;ct=physical_literal(m,q,pt,sig);assert ct[1][48]==ct[1][49]
  path=G/f'controls/switch_double_{m}.json';write(path,dict(model=m,q=q,naming=sig,plaintext=pt,ciphertext=ct,seed=1117120000+mi))
  o,c=solve(m,ct,f'switch_double_{m}',cap=30);assert o['status']=='COMPLETE' and o['accepted_keys']>0
  co=native_check(m,physical_facts(ct));assert co['status']=='SAT'
  switch.append(dict(model=m,artifact=pin(path),legal_switch_double=True,call=c,core_status=co['status']))
 write(R/'CORE_CONTROLS1117.json',dict(status='PASS',reduced_native_literal_exhaustive_comparisons=26,legal_switch_double_full_plants=3,rows=rows,switch_controls=switch,independence='Core reference constructs allowed glyph-coordinate pairs by literal source-step simulation and enumerates finite assignments in Python; native solver separately builds inverse-chart predicates. No Eye data used.'))
 clock('stage1_core_controls_complete');checkpoint('stage1 qualify literal core verifier and switch-double positives')
if __name__=='__main__':main()
