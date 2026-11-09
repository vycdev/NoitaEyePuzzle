"""Independent exhaustive checks of sound deletion cores, including reflections."""
from nc1227_oracle import brute
from nc1227_engine import *
def main():
 clock('core_oracle',True);rng=random.Random(3122900200);rows=[];total=0
 for i in range(30):
  kind,lens=[('C83',[5]),('D83',[5]),('C41_42',[2,3]),('C27_28_28',[1,2,2]),('MULTIPLY',[1,4])][i%5]
  obs=[[(rng.randrange(5),rng.randrange(5),(w,t))for t in range(3)]for w in range(2)];cs,why=cores(obs,kind,alphabet=5,lens_override=lens);pool={c for r in obs for g,h,c in r};lb,V=hitting(cs,pool);expected,_=brute(obs,kind,lens,5);assert lb<=expected
  for core in cs:
   sub=[[(g,h,c)for g,h,c in row if c in core]for row in obs];cost,_=brute(sub,kind,lens,5);assert cost>0,(kind,core);total+=1
  rows.append(dict(case=i,kind=kind,core_count=len(cs),lower=lb,minimum=expected))
 # A full supported reflection is a legal zero-cost dihedral packet.
 obs=[[(g,(-g)%83,(0,g))for g in range(83)]];cs,_=cores(obs,'D83');assert not cs
 dump('CORE_ORACLE1227',dict(status='PASS',cases=30,individually_exhausted_cores=total,full83reflection='PASS',rows=rows,code=pin(Path(__file__))))
 dump('D83_AMENDMENT1227',dict(utc=utc(),before_fresh_D83_cases=True,old_code_revision='555a18888',old_failure='First zero-variant dihedral plant was rejected by a rotation-only supported-cycle bound. The supplied complete key replay was legal; no Eye access or D83 panel verdict had occurred.',correction='Dihedral83 allows supported cycle lengths1,2,83; only the D83 necessary cycle filter changes. All prior non-D83 controls/outputs are unchanged and preserved.',failed_files=[pin(p)for p in sorted((G/'development_failed').glob('*'))],oracle=pin(R/'CORE_ORACLE1227.json'),new_code=[pin(ROOT/'scripts/nc1227_engine.py'),pin(ROOT/'scripts/nc1227_pilot.py')],fresh_D83_seed_range=[3122718000,3122718399],null_seed_range=[3122801000,3122801199],null_relabel_range=[3122811000,3122811199],same_stage1_deadline=read(R/'PILOT_FREEZE1227.json')['stage1_deadline']))
 checkpoint('stage1 correct dihedral cycle core before fresh amended panel');pushed('D83_AMENDMENT1227');print('CORE_ORACLE',total,'cores PASS; D83 amendment pushed',flush=True)
if __name__=='__main__':main()
