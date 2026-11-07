"""Pin unchanged puzzle consumers and exercise exposed synthetic controls."""
from cb1183_harness import *
def main():
 clock('stage0_before')
 rows=[]
 for src,out in [('cb1183_native.cpp','cb1183_native'),('cb1183_prefilter.cpp','cb1183_prefilter')]:
  m=child(['clang++','-O3','-std=c++17','-I','scripts','scripts/'+src,'-o',G/out],120,'build_'+out,native=True);assert m['reason']=='EXIT'
 for name in ['TOFFOLI19','POLEFIX17']:
  src=ROOT/f'generated/fg1179/inputs/control_{name}.json';x=read(src)
  z=call(name,x['ct'],x['crib'],'control_true_'+name,600)
  assert z['status']=='SAT',(name,z)
  wrong=[list(x)for x in x['crib']];wrong[1][0]=(wrong[0][0]+1)%27
  q=call(name,x['ct'],wrong,'control_wrong_'+name,600)
  assert q['status']=='UNSAT'
  rows.append(dict(consumer=name,true='SAT',wrong='UNSAT',independent_reencryption=z['independent_reencryption'],source=pin(src),correct_cap=True,synthetic_exposed=True,seconds=z.get('seconds',z.get('total_seconds'))))
  write(R/'CONTROLS1183.json',dict(rows=rows))
 clock('stage0_complete');checkpoint('stage0 pinned consumers reservations and synthetic controls')
if __name__=='__main__':main()
