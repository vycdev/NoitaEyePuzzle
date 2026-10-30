import json,pathlib
from controls import action_only
from compact import Compact
import oracle as o
from runner import save,clock
P=pathlib.Path(__file__).parent
clock('before fixed-action edge controls')
rows=[]
for n,m,t,label,expected in [(4,2,[1,2,3,0],'support4_distance3',False),(4,1,[0,1,2,3],'odd_parity_identity',False),(4,2,[0,1,2,3],'repeated_swap_cancellation',True),(4,1,[1,0,2,3],'site0_moved',True)]:
 s=list(range(1,n))+[0];u=[s[t[i]] for i in range(n)];k=dict(D=list(range(n)),S=s,r=[0],U=[u]);p=dict(N=n,A=1,m=m,cell='generic-tiny',known=[])
 for enc in ('F1','F2'):
  c=Compact(p,enc,cap=60,fixed=k);z=c.solve();c.s.delete();assert (z['status']=='SAT')==expected,(label,enc,z['status'])
  if expected:o.replay(z['key'],p)
  rows.append(dict(label=label,encoding=enc,status=z['status']))
# K=1 is unreachable for N>=2: min(2m,N) is 0 or >=2. Test the degenerate N=1 encoding separately, not as a scientific domain.
c=action_only(1,1); assert c.s.solve();model=set(c.s.get_model());slot=c.actions[0][0];assert c.number(slot[0],model)==1 and c.number(slot[1],model)==1;assert not c.s.solve(assumptions=[-c.equal(slot[0],c.const(1))]);c.s.delete()
save(P/'EDGE_CONTROLS.json',dict(rows=rows,K1='N1 auxiliary-only boundary: sole slot is inactive sentinel; K1 cannot occur in N>=2 scientific domain',K0='N2..5 m0 included in complete bit projection'));clock('checkpoint fixed-action edge controls')
