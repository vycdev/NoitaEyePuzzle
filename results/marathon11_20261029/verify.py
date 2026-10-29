"""Second physical coordinate decoder and independent NumPy statistic audit."""
import os,sys
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
sys.dont_write_bytecode=True
from audit import *
import random,collections,statistics
import numpy as np
from scipy.stats import rankdata
OPEN=[24,24,24,5,9,5,20,20,20]

def inverse(u):
 z=[0]*len(u)
 for i,p in enumerate(u):z[p]=i
 return z

def decode(p,i):
 k=p['key'];id=k['id'];A=k['A'];base=k['base'];readers=base['read'];clock=inverse(base['deck']);pos=clock[:];history=[];prev=None;state=0;ans=[]
 si=inverse(base['S']);ui=[inverse(u)for u in base['actions']];ti=[inverse(u)for u in k['T']]
 def scatter(P,v):return [v[x]for x in P]
 def exchange(P,u,v):
  for label in range(83):
   if P[label]==u:P[label]=v
   elif P[label]==v:P[label]=u
 def guarded(P):
  if prev is not None and P[prev]in readers:exchange(P,P[prev],next(x for x in range(83)if x not in readers))
 def rng(seed):
  # Independent unsigned32 translation, yields integer randomwords.
  s=seed&0xffffffff
  while True:
   s=(s+0x6d2b79f5)&0xffffffff
   z=((s^(s>>15))*(s|1))&0xffffffff
   z^=(z+((z^(z>>7))*(z|61)&0xffffffff))&0xffffffff
   yield(z^(z>>14))&0xffffffff
 for t,c in enumerate(p['S'][i]):
  if id in ['LD20','CF20']:
   order=base['deck'][:];g=rng(state^k['salt']^(((t+1)*2654435761)&0xffffffff))
   for j in range(82,0,-1):
    v=next(g)*(j+1)//4294967296;order[j],order[v]=order[v],order[j]
   bank=[x for x in order if x!=prev][:A]
  else:
   if id=='EX16'or(id=='DL'and t%4):
    current=clock[:]
    for a in history:current=scatter(current,ti[a])
   else:current=pos
   guarded(current);at=inverse(current);bank=[at[r]for r in readers]
  assert c in bank,(id,i,t,c,bank)
  a=bank.index(c);ans.append(a)
  if id in ['LD20','CF20']:state=((state*2)^k['taps'][a if id=='LD20'else c])%1048576
  if id in ['SW4','AS','DL']:pos=scatter(pos,ui[a])
  clock=scatter(clock,si)
  if id=='SW4':
   target=inverse(clock)
   for s in [(4*t+j)%83 for j in range(4)]:exchange(pos,s,pos[target[s]])
  if id=='AS'and a==A-1:pos=clock[:]
  history=(history+[a])[-16:];prev=c
 assert ans==p['pt'][i],(id,i,'physical decoding mismatch')
 return len(ans)

def independent(S,H=None):
 arrays=[np.asarray(x,dtype=np.int64)for x in S];counts=np.stack([np.bincount(s[o:],minlength=83)for s,o in zip(arrays,OPEN)])
 totals=counts.sum(axis=1);N=int(totals.sum());pooled=counts.sum(axis=0)
 b=(83*int(pooled@pooled)-N*N)/N
 # Diagonal subtraction of aggregate square, no pairwise float centering.
 raw=int(pooled@pooled)-sum(int(c@c)for c in counts)
 centered=raw-(N*N-sum(int(n)**2 for n in totals))/83
 c6=83*centered/N
 lag=np.zeros(64,dtype=np.int64);op=np.zeros(64,dtype=np.int64);on=[];pairs=[]
 for i in range(9):
  for j in range(i+1,9):
   n=min(len(S[i]),len(S[j]));same=arrays[i][:n]==arrays[j][:n];diff=np.flatnonzero(~same)
   if not len(diff)or diff[0]==0:continue
   d=int(diff[0]);end=min(n,d+65);returned=same[d+1:end]
   lag[:len(returned)]+=returned;op[:len(returned)]+=1
   first=np.flatnonzero(returned[:32]);
   if len(first):on.append(int(first[0])+1)
 s2=int(lag[:32].sum());z=dict(b=b,C6=c6,S2=s2,E8=int(lag[:8].sum())/s2 if s2 else None,P8=sum(x<=8 for x in on)/len(on)if on else None,median_onset=statistics.median(on)if on else None,lag_counts=lag.tolist(),opportunities=op.tolist())
 if H is None:return z
 maskb=[np.arange(len(s))<o for s,o in zip(arrays,OPEN)];maskbc=[m.copy()for m in maskb]
 for h in H:
  maskbc[h['i']][h['start']:h['end']]=True;maskbc[h['j']][h['other_start']:h['other_end']]=True
 def pearson(v,bins):
  if not len(v):return None
  c=np.bincount(v,minlength=bins);n=len(v);return(bins*int(c@c)-n*n)/n
 def kept(masks):return np.concatenate([s[~m]for s,m in zip(arrays,masks)])
 def transitions(masks):
  return np.concatenate([(s[:-1]*83+s[1:])[~(m[:-1]|m[1:])]for s,m in zip(arrays,masks)])
 east=counts[[0,2,4,6,8]].sum(axis=0);west=counts[[1,3,5,7]].sum(axis=0);x=rankdata(east);y=rankdata(west);x-=x.mean();y-=y.mean()
 z.update(flatness=pearson(np.concatenate(arrays),83),bc=pearson(kept(maskbc),83),T_b=pearson(transitions(maskb),83*82),T_bc=pearson(transitions(maskbc),83*82),EW_b=float(x@y/np.sqrt((x@x)*(y@y))),doubles=sum(int(np.sum(s[1:]==s[:-1]))for s in arrays))
 return z

def main():
 clock('Stage5 before independent validation')
 from run import node,onset,IDS,verify_pins
 verify_pins();rng=random.Random(107400000)
 ps=[json.loads(x)for x in read(GEN/'screen_packets.jsonl').splitlines()];ss=[json.loads(x)for x in read(GEN/'screen_scores.jsonl').splitlines()];by={(s['id'],s['trial']):s for s in ss}
 samples=[]
 for id in IDS:samples.extend(rng.sample([p for p in ps if p['id']==id],5))
 samples.extend(rng.sample([p for p in ps if (p['id'],p['trial'])not in {(q['id'],q['trial'])for q in samples}],2));assert len(samples)==32
 physical=[];chars=0
 for id in IDS:
  for q in [p for p in samples if p['id']==id][:2]:
   n=sum(decode(q,i)for i in range(9));chars+=n;physical.append(dict(id=id,trial=q['trial'],characters=n,exact=True))
 errors=collections.defaultdict(float);rechecks=[]
 for p in samples:
  actual=independent(p['S'],p['H']);wanted=by[p['id'],p['trial']];fresh=onset.recount(p['S'])
  for k in ['lag_counts','opportunities']:assert actual[k]==fresh[k]
  for k,v in actual.items():
   if k in ['lag_counts','opportunities']:continue
   if v is None:assert wanted[k]is None
   else:errors[k]=max(errors[k],abs(v-wanted[k]));assert abs(v-wanted[k])<1e-8,(k,v,wanted[k])
  rechecks.append(dict(id=p['id'],trial=p['trial'],all_card_scalars_C6_S2_E8_P8=True))
 saved=[json.loads(x)for x in read(GEN/'saved_validation_packets.jsonl').splitlines()][:16]
 for p in saved:
  actual=independent(p['S']);fresh=onset.recount(p['S']);assert actual['lag_counts']==fresh['lag_counts'] and actual['opportunities']==fresh['opportunities']
  for k in ['b','C6','S2','E8','P8']:
   a,w=actual[k],p['values'][k];assert(a is None and w is None)or abs(a-w)<1e-8
 # Replays re-use trial/key/source IDs; no new independent cases.
 replay=rng.sample(ps,16);jobs=[{k:q[k]for k in ['id','trial','stage','detect']}for q in replay];rp=node('batch',jobs,'validation_replay')
 for old,new in zip(replay,rp):assert old==new,(old['id'],old['trial'])
 checks={}
 for stage in ['validation','screen']:
  packets=[json.loads(x)for x in read(GEN/(stage+'_packets.jsonl')).splitlines()];group={}
  for id in IDS:
   a=[p for p in packets if p['id']==id and 'KILL'not in p];group[id]=dict(n=len(a),characters=sum(p['roundtrip_characters']for p in a),doubles=sum(p['doubles']for p in a),languages=dict(collections.Counter(p['language']for p in a)),books=dict(collections.Counter(str(p['book']['id'])for p in a)))
  checks[stage]=group
 verify_pins();old=obj(OUT/'VALIDATION.json');old.update(status='PASS',independent_new_packets=32,independent_saved_packets=len(saved),independent_rescores=rechecks,max_abs_errors=dict(errors),physical_coordinate_decoder=physical,physical_characters=chars,exact_seed_replays=len(replay),cohorts=checks,all_frozen_pins_unchanged=True,Eye_reads_hashes_computations=0,recovery_gate_credit=0)
 save('VALIDATION.json',old);clock('Stage5 independent validation checkpoint');print(json.dumps(dict(status='PASS',max_abs_errors=dict(errors),physical_characters=chars,replays=len(replay))),flush=True)
if __name__=='__main__':main()
