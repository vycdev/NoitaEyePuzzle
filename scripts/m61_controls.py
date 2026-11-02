"""Exhaust finite action constraints and fresh known-key literal controls."""
from m61_common import *
from m61_models import *
from m61_legacy_frame import map_packet
def main():
 checkpoint('stage3_before_action_controls');started=time.monotonic();fr=read(R/'PROPOSALS_FREEZE.json');assert sha(R/'PROPOSALS.md')==fr['proposals_sha256'] and sha(ROOT/'scripts/m61_models.py')==fr['models_sha256'];rows=[]
 for mi,m in enumerate(SIZES):
  count=0
  for r in range(SIZES[m]):
   state=initial(m,r)
   for b in range(27):
    A,new=action(m,r,state,b);assert sorted(A)==list(range(83));assert RANKS[b] not in {A[c] for c in RANKS},(m,r,b)
    count+=1
  if m in ['N1','N3','N4','N6']:
   for b in range(1,27):assert len({state_step(m,initial(m,r),b)[1] for r in range(SIZES[m])})==SIZES[m],(m,b,'bijection')
  controls=[]
  for j in range(6):
   rng=random.Random(940180000+100*mi+j);key=draw_key(m,rng)
   pt=[[rng.randrange(27) for _ in range(100)] for _ in range(2)] if j<5 else map_packet([46,74,76,1661][mi%4],940181000+mi)['plaintext']
   ct=encode(m,key,pt);assert inverse(m,key,ct)==pt;assert all(x!=y for z in ct for x,y in zip(z,z[1:]))
   controls.append(dict(index=j,characters=sum(map(len,pt)),key=key,plaintext_sha256=digest(pt),ciphertext_sha256=digest(ct),exact_inverse=True))
  # The public anchor, with all keyed initial states, gives an83-cycle orbit.
  for r in range(SIZES[m]):
   key=[r,7,13,29];pt=[[(27-7)%27]*83];ct=encode(m,key,pt)[0];assert len(set(ct))==83
  rows.append(dict(model=m,initial_settings=SIZES[m],exhaustive_state_letter_action_checks=count,known_key_controls=controls,all83_reach_for_every_keyed_state=True,no_doubles_universal_action_condition=True));print(m,'controls pass',flush=True)
 witness=None
 states=[(s,x) for s in range(2) for x in range(8)]
 for a,b,c in product(states,repeat=3):
  left=loopmul(loopmul(a,b),c);right=loopmul(a,loopmul(b,c))
  if left!=right:witness=dict(a=a,b=b,c=c,left=left,right=right);break
 assert witness is not None
 write(R/'CONTROLS.json',dict(label='PASS',rows=rows,known_key_packets=60,nonassociative_loop_witness=witness,proposal_pins_unchanged=True,whole_domain_recovery_claim=False))
 charge('stage3_exhaustive_action_controls',time.monotonic()-started);checkpoint('stage3_action_controls_complete',models=10)
if __name__=='__main__':main()
