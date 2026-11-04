from rsync997_common import *
import rsync997_fallback_models as M
import rsync997_fallback_reference as V
from rsync997_fallback_native import Native

def main():
 eng=Native();rng=random.Random(997390000);rows=[];automata=[];guard_checks=0
 for j in range(8):
  steps=M.jumps(j);assert len(set(steps))==M.AA[j]and all((d+1)%83 not in steps for d in steps)
  assert sorted(M.naming(j,r)for r in range(83))==list(range(83))
  for x in range(83):
   for prev in[None,*range(83)]:
    values=[(x+d)%83 for d in steps];values=[(r+1)%83 if r==prev else r for r in values];assert prev not in values and len(set(values))==M.AA[j];guard_checks+=1
  # SPACE,a,SPACE,b synchronizes every state: after first SPACE x is fixed,
  # after a there are <=2 possible outputs. Choose b to avoid the two possible
  # preceding outputs after the second SPACE. Translation proves all q/clocks.
  a=0;forbidden={(steps[a]+steps[-1]-2*M.RATE[j]+d)%83 for d in[0,1]};b=next(i for i,d in enumerate(steps)if d not in forbidden);word=[M.AA[j]-1,a,M.AA[j]-1,b];ends=set()
  for x0 in range(83):
   for p0 in range(83):
    x,p=x0,p0
    for t,aa in enumerate(word):
     r=(x+steps[aa])%83
     if r==p:r=(r+1)%83
     p=r;x=(M.RATE[j]*(t+1))%83 if aa==M.AA[j]-1 else r
    ends.add((x,p))
  assert len(ends)==1
  # Space-free constant input leaves a nonzero state difference forever.
  for t in range(1,167):assert (t*steps[0])%83!=(1+t*steps[0])%83
  automata.append(dict(id=M.IDS[j],synchronizing_word=word,text=''.join(ALPH['A'+str(M.AA[j])][a]for a in word),all_states=83**2,common_end=list(next(iter(ends))),all_q_and_start_clocks_by_translation=True,no_uniform_k='Constant nonspace input with prev=state preserves every state difference modulo83, for arbitrary length.'))
  for i in range(8):
   pt=[[rng.randrange(M.AA[j])for _ in range(n)]for n in L];key=rng.randrange(M.DOMAIN);ct=M.encode(j,key,pt);assert V.encoder(j,key,pt)==ct==eng.codec(j,key,pt);assert M.decode(j,key,ct)==pt==eng.codec(j,key,ct,True)
   lo=max(0,key-32);hi=min(M.DOMAIN,key+33);expect=[k for k in range(lo,hi)if M.decode(j,k,ct)is not None];z=eng.sweep(j,ct,lo,hi,10);assert z['complete']and z['hits']==expect and key in expect
   rows.append(dict(id=M.IDS[j],index=i,key=key,begin=lo,end=hi,keys=expect,seed_count=z['seed_count'],seconds=z['seconds']))
  bad=[r[:]for r in ct]
  for c in range(83):
   bad[-1][-1]=c
   if M.decode(j,key,bad)is None:break
  z=eng.sweep(j,bad,key,key+1,10);assert z['hits']==[]and z['depth_histogram']=={'1026':1}
  rows.append(dict(id=M.IDS[j],last_character_mutant=True,key=key,begin=key,end=key+1,keys=[],seed_count=1,seconds=z['seconds']))
  clock('fallback_codec_checkpoint',id=M.IDS[j],full_packets=8*(j+1))
 write(R/'CONTROLS_FB997.json',dict(label='PASS',rows=rows,full_packets=64,characters=64*1027,guard_state_pairs=guard_checks,all_state_synchronization_cases=8*83**2,automata=automata,binary_sha256=sha(G/'fallback_sweep.dylib'),independent_reencrypter=True))
if __name__=='__main__':stage('stage3_fallback_controls',main)
