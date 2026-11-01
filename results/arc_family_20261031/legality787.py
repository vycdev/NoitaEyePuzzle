print('787_LEGALITY_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from adapter787 import *
from decoder787 import *
def state_after(k,letters):
 deck=k['deck'][:];pending=[-1]*k['d']
 for a in letters:
  commit=pending[0]if pending else a;u=k['S']if commit<0 else k['actions'][commit];deck=[deck[p]for p in u]
  if pending:pending=pending[1:]+[a]
 return deck,pending
def encode_state(k,letters,deck,pending):
 out=[]
 for a in letters:
  sh=sum(x+1 for x in pending if x>=0);out.append(deck[k['read'][(a+sh)%len(k['read'])]])
  old=pending[0]if pending else a;u=k['S']if old<0 else k['actions'][old];deck=[deck[p]for p in u]
  if pending:pending=pending[1:]+[a]
 return out
def run():
 checkpoint('stage2_before');jobs=[dict(trial=787030000+i,index=i,A=27 if i%2==0 else 30)for i in range(128)];kk=keys(jobs,G/'legality/keys');out={}
 for a in ['Q4_WIDE','I_ARC','Q4_D0']:
  z=dict(built=True,keys=0,alphabets=Counter(),orbits=Counter(),support_spans=[],odd_witness=None,roundtrip_characters=0,settling=0 if a=='Q4_D0'else 3,fixed_relabelling_checks=0)
  for j in jobs:
   k=makekey(a,kk[j['trial']]['keys'],j['trial']);auditkey(a,k);A=j['A'];seq=[int(x)for x in np.random.Generator(np.random.PCG64(j['trial'])).integers(A,size=1027)];ct=IN.encode(seq,k);assert decode_observer(ct,k)==seq;assert all(x!=y for x,y in zip(ct,ct[1:]))
   z['roundtrip_characters']+=len(seq);z['keys']+=1;z['alphabets'][A]+=1;z['orbits'][T.LAW.orbit(k)]+=1
   if a=='I_ARC':z['support_spans'].append(dict(trial=j['trial'],A=A,X_span=max(k['geometry']['support_X'])-min(k['geometry']['support_X']),Y_span=max(k['geometry']['support_Y'])-min(k['geometry']['support_Y'])))
   if not z['odd_witness']:
    for gap in [3,5,7,9,11]:
     hit=next((t for t in range(len(ct)-gap)if ct[t]==ct[t+gap]),None)
     if hit is not None:z['odd_witness']=dict(trial=j['trial'],gap=gap,start=hit,letters=seq[:hit+gap+1],key_hash=digest(k));break
   # Different pasts plus common settling letters produce equal pending queues.
   p1=seq[:17];p2=seq[17:42];common=seq[42:42+k['d']];suffix=seq[60:260]
   d1,q1=state_after(k,p1+common);d2,q2=state_after(k,p2+common);assert q1==q2
   rho={x:y for x,y in zip(d1,d2)};c1=encode_state(k,suffix,d1[:],q1[:]);c2=encode_state(k,suffix,d2[:],q2[:]);assert [rho[c]for c in c1]==c2
   z['fixed_relabelling_checks']+=1
  assert z['odd_witness'];z['alphabets']=dict(z['alphabets']);z['orbits']=dict(z['orbits']);z['support_sizes']=[SX,SY]if a=='I_ARC'else None;z['keys_rejected']=0
  z['zero_double_proof']='Every read is in X. All swap permutations preserve X and its complement. S maps X disjointly outside X. Thus U=S after an X-preserving permutation maps every next read outside the previous read bank, including the initial S-only delayed steps. Adjacent outputs cannot equal. No guard needed.'
  z['settling_proof']='After d common letters, FIFO read rotations and every subsequent right action agree; deck differences are one fixed left output-label permutation (198/490). d=0 has no pending register.'
  out[a]=z;heartbeat()
 write(D/'LEGALITY.json',dict(machines=out,no_key_rejected=True,decoders='decoder787.py: inverse label positions, separately written from native pull-deck encoders'))
 checkpoint('stage2_complete',keys_per_machine=128,built=list(out))
if __name__=='__main__':run()
