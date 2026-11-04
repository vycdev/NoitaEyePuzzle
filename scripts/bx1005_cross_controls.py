"""Post-pilot verification of hash-class filters; no new power claim."""
from bx1005_common import *
from bx1005_controls import signature,tied,verify,bridge_extra
from bx1005_physical_cl import encrypt

def main():
 clock('post_pilot_cross_class_controls_begin');out=[];chars=0;witnesses=0
 for i in range(4):
  rng=random.Random(1005070000+i);N=7;A=2;w=[rng.randrange(A)for _ in range(4)];q=list(range(N));rng.shuffle(q)
  pt=[[rng.randrange(A)for _ in range(n)]for n in [8,9,10]];pt[0][3:5]=pt[0][:2];pt[1][4:6]=pt[0][:2];pairs=[[0,0,0,3,2],[0,0,1,4,2]]
  p=dict(N=N,A=A,ct=encrypt(pt,w,q,N,A),crib=[[],[],[]],domains=[list(range(A))for _ in range(4)],fixed=[-1]*N,cap=30,limit=1000000,enum=1)
  rr,rs=call(f'cross{i}_981',p,G/'reference');mr,ms=call(f'cross{i}_1003',p,G/'middle','-',extra=extra(0,3,3,pairs))
  br,bs=call(f'cross{i}_bridge',p,G/'bridge','-',extra=bridge_extra(0,3,3,pairs,2),bridge_memory=1 if i==0 else None)
  assert rs['exhaustive']and ms['exhaustive']and bs['exhaustive']and bs['key_classes']==2
  assert signature(mr)==signature(br)==signature([h for h in rr if tied(h,pairs)])
  for hs in [rr,mr,br]:chars+=verify(hs,p);witnesses+=len(hs)
  out.append(dict(case=i,expected=len(mr),bridge=len(br),key_classes=bs['key_classes'],forced_spill=i==0))
 write(R/'CROSS_CONTROLS1005.json',dict(passed=True,post_pilot=True,not_power_or_gate_credit=True,rows=out,physical_witnesses=witnesses,physical_characters=chars))
 clock('post_pilot_cross_class_controls_complete')
if __name__=='__main__':main()
