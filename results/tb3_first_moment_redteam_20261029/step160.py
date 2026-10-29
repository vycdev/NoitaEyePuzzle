import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']: os.environ[k]='1'
import json,hashlib,sys,time,itertools,math,pathlib
import numpy as np
from scipy.stats import binom
P=pathlib.Path(__file__).resolve().parent; G=P/'generated'; G.mkdir(exist_ok=True)
SRC=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029'); PK=SRC/'generated/confirm_packets.jsonl'
B=[(0,4),(4,8),(8,16),(16,32),(32,64)]; L=math.log(4*40/.05)
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(name,x): (P/name).write_text(json.dumps(x,indent=2)+'\n')
def clock(stage):
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'monotonic':time.monotonic()})+'\n')
def records():
 proto=SRC/'protocol.json'; data=proto.read_bytes(); assert sha(data)==(SRC/'protocol.sha256').read_text().strip()
 for v in json.loads(data)['pins']:
  p=pathlib.Path(v['path']); b=p.read_bytes(); assert len(b)==v['bytes'] and sha(b)==v['sha256'],str(p)
 manifest=json.loads((SRC/'GENERATED_MANIFEST.json').read_text()); pin=next(v for v in manifest['files'] if v['path']==str(PK)); b=PK.read_bytes(); assert len(b)==pin['bytes'] and sha(b)==pin['sha256']
 counts={'en':0,'fi':0}; out=[]
 for i,line in enumerate(b.splitlines()):
  x=json.loads(line); lang=x['language']
  if x['id']=='TB3' and counts[lang]<2:
   counts[lang]+=1; assert x['stage']=='confirm' and x['m']==16 and x['level']==3 and x['key']['trial']==x['trial']; assert sha(json.dumps(x['key'],separators=(',',':'),ensure_ascii=False).encode())==x['key_hash']; assert sha(json.dumps(x['pt'],separators=(',',':'),ensure_ascii=False).encode())==x['source_hash'];out.append((i,x))
 assert counts=={'en':2,'fi':2};return out

def inv(u):return np.argsort(u)
def physical(k,seq):
 d=np.array(k['deck']);u=np.array(k['actions']);r=k['read']; out=[]
 for a in seq:out.append(int(d[r[a]]));d=d[u[a]]
 return out

def exact(k,a,b):
 u=np.array(k['actions']);r=np.array(k['read']);A=len(r);n=len(u[0]);d=inv(u[a])[u[b]];v=(d==np.arange(n)).astype(float);w=np.bincount(r,minlength=n)/A
 M=np.zeros((n,n));
 for q in u:M[np.arange(n),q]+=1/A
 vals=[]
 for _ in range(64):vals.append(float(w@v));v=M@v
 return np.array(vals)

def finite():
 rec=records(); ids=[]; witnesses=0; nchecks=0; maxerr=0; noncommute=False
 for i,x in rec:
  k=x['key'];u=np.array(k['actions']);r=np.array(k['read']);A=len(r);n=len(k['deck']); assert n==83 and sorted(k['deck'])==list(range(n)) and len(set(r))==A
  for q in range(A):
   assert sorted(u[q].tolist())==list(range(n)); assert all(u[q,j]!=r[q] for j in r)
   t=np.arange(n)
   for j,h in k['pairs'][q]:t[j],t[h]=t[h],t[j]
   assert np.array_equal(u[q],np.array(k['S'])[t])
  for pt,ct in zip(x['pt'],x['S']):assert physical(k,pt)==ct
  ids.append({'line_zero_based':i,'id':x['id'],'trial':x['trial'],'language':x['language'],'book':x['book'],'key_hash':x['key_hash'],'source_hash':x['source_hash'],'record_sha256':sha(json.dumps(x,separators=(',',':'),ensure_ascii=False).encode())})
  for a,b in [(0,1),(A-2,A-1)]:
   d=inv(u[a])[u[b]]; p=exact(k,a,b); counts=[0,0]
   for q in range(A):
    for z in range(A):
     seq=[q,z]; p1=physical(k,[a]+seq); p2=physical(k,[b]+seq); dd=d.copy()
     for t,letter in enumerate(seq):
      hit=p1[t+1]==p2[t+1]; assert hit==bool(dd[r[letter]]==r[letter]);counts[t]+=hit;dd=inv(u[letter])[dd[u[letter]]];nchecks+=1
     wrong=u[q][d[inv(u[q])]]
     if any((wrong[r[z]]==r[z]) != (inv(u[q])[d[u[q]]][r[z]]==r[z]) for z in range(A)): witnesses+=1
   err=max(abs(counts[t]/A**2-p[t]) for t in range(2));maxerr=max(maxerr,err);assert err<1e-12
   noncommute |= not np.array_equal(u[a][u[b]],u[b][u[a]])
 assert noncommute and witnesses>0
 # Explicit closed-orbit and identity/nonidentity controls.
 k={'deck':list(range(6)),'read':[0,3],'actions':[[1,2,0,4,5,3],[2,0,1,3,5,4]]};u=np.array(k['actions']); assert set(u[0][:3])==set(range(3)) and set(u[1][3:])==set(range(3,6));assert np.all(exact(k,0,0)==1);assert np.any(inv(u[0])[u[1]]!=np.arange(6));assert not np.array_equal(u[0][u[1]],u[1][u[0]])
 dump('FINITE.json',{'status':'PASS','selected':ids,'physical_saved_characters':sum(sum(map(len,x['pt'])) for _,x in rec),'pathwise_comparisons':nchecks,'max_matrix_error':maxerr,'wrong_convention_witnesses':witnesses,'closed_orbit_identity_nonidentity_noncommuting':'PASS','universal_no_double':'PASS','protocol_sha256':sha((SRC/'protocol.json').read_bytes()),'packet_sha256':sha(PK.read_bytes()),'pinned_dependencies':57});clock('finite_pass')

def simulate(k,a,b,n,seed):
 rng=np.random.default_rng(seed); u=np.asarray(k['actions'],dtype=np.uint8);r=np.asarray(k['read']); init=np.asarray(k['deck'],dtype=np.uint8); A=len(r); inds=np.arange(n); d1=np.broadcast_to(init[u[a]],(n,83)).copy();d2=np.broadcast_to(init[u[b]],(n,83)).copy(); bins=np.zeros((n,5),dtype=np.uint8)
 for t in range(64):
  q=rng.integers(A,size=n);bins[:,next(i for i,(lo,hi) in enumerate(B) if lo<=t<hi)] += (d1[inds,r[q]]==d2[inds,r[q]])
  d1=np.take_along_axis(d1,u[q],axis=1);d2=np.take_along_axis(d2,u[q],axis=1)
 return bins

def widths(v,n):return np.sqrt(2*v*L/n)+7*L/(3*(n-1))
def stage(which):
 rec=records(); n=1024 if which=='pilot' else 32768; allrows=[]; start=time.monotonic()
 for idx,(_,x) in enumerate(rec):
  k=x['key'];A=len(k['read'])
  for j,(a,b) in enumerate([(0,1),(A-2,A-1)]):
   cell=2*idx+j; seed=160000000+(0 if which=='pilot' else 10000)+cell; t=time.monotonic();arr=simulate(k,a,b,n,seed);path=G/f'{which}_{cell}.npy';np.save(path,arr,allow_pickle=False)
   # Scalar independently reconstruct first 128 RNG paths, and replay each cell seed.
   rng=np.random.default_rng(seed);qs=np.stack([rng.integers(A,size=n)[:128] for _ in range(64)],axis=1)
   for h in range(128):
    s=qs[h].tolist();p1=physical(k,[a]+s);p2=physical(k,[b]+s); expected=[sum(p1[t+1]==p2[t+1] for t in range(lo,hi)) for lo,hi in B];assert expected==arr[h].tolist()
   assert np.array_equal(arr,simulate(k,a,b,n,seed)); m=exact(k,a,b)
   for i,(lo,hi) in enumerate(B):
    z=arr[:,i].astype(float)/(hi-lo);mean=float(z.mean());var=float(z.var(ddof=1));pred=float(m[lo:hi].mean());hw=float(widths(var,n));se=math.sqrt(var/n)
    allrows.append({'cell':cell,'trial':x['trial'],'language':x['language'],'fork':[a,b],'bin':[lo+1,hi],'n':n,'observed':mean,'exact':pred,'difference':mean-pred,'variance':var,'half_width':hw,'interval':[max(0,mean-hw),min(1,mean+hw)],'accepted':abs(mean-pred)<=hw,'old_2se_pass':abs(mean-pred)<=2*se,'projected_main_half_width':float(widths(var,32768))})
   print(which,cell,'seconds',round(time.monotonic()-t,2),flush=True)
 dump(which.upper()+'.json',{'elapsed_seconds':time.monotonic()-start,'rows':allrows,'all_scalar128_and_seed_replays':'PASS','bins_sealed_sha256':[sha((G/f'{which}_{i}.npy').read_bytes()) for i in range(8)]});clock(which+'_sealed_and_aggregated')
 if which=='pilot':
  # Exact power for Binomial(n,.15), interval excludes .10 under the frozen empirical-Bernstein rule.
  ks=np.arange(32769); ph=ks/32768; variance=ph*(1-ph)*32768/32767; reject=(abs(ph-.10)>widths(variance,32768)); power=float(np.sum(binom.pmf(ks,32768,.15)[reject])); projected=max(z['projected_main_half_width'] for z in allrows);dump('CAPABILITY.json',{'method':'exact binomial power, n=32768, null .10, planted .15, frozen 40-test empirical-Bernstein rule','power':power,'expected_detected_per_1000':1000*power,'minimum':.99,'maximum_projected_half_width':projected,'limit':.015,'pass':power>=.99 and projected<=.015});assert power>=.99 and projected<=.015
if __name__=='__main__':
 clock('start_'+sys.argv[1]); {'finite':finite,'pilot':lambda:stage('pilot'),'main':lambda:stage('main')}[sys.argv[1]]()
