"""Written-spec block null. No imports of any historical sampler or diagnostics."""
import os
for v in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS']:os.environ[v]='1'
import json,random,subprocess,time,hashlib
import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.stats import rankdata,norm
from redteam_detector_20261029 import OUT,ROOT,save,checkpoint,cuts_for
from redteam_run_counter_20261029 import AE
SEED=202610290014;CHAINS=4;N=2048;BURN=65536;THIN=256
class Detector:
 def __init__(self):self.p=subprocess.Popen([str(OUT/'generated/detector')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
 def __call__(self,b):
  self.p.stdin.write(str(len(b))+'\n'+'\n'.join(str(len(v))+' '+' '.join(map(str,v)) for v in b)+'\n');self.p.stdin.flush();return json.loads(self.p.stdout.readline())
 def close(self):self.p.stdin.close();self.p.wait(timeout=10)
def rhat(a):
 if np.all(a==a.flat[0]):return 1.
 n=a.shape[1];W=np.var(a,axis=1,ddof=1).mean();B=n*np.var(a.mean(axis=1),ddof=1)
 return float(np.sqrt(((n-1)/n*W+B/n)/W)) if W else float('inf')
def ess(a):
 m,n=a.shape;S=m*n
 if np.all(a==a.flat[0]):return float(S)
 W=np.var(a,axis=1,ddof=1).mean();V=(n-1)/n*W+np.var(a.mean(axis=1),ddof=1)
 if not W or not V:return 0.
 d=a-a.mean(axis=1)[:,None];f=np.fft.rfft(d,n=2*n,axis=1);ac=np.fft.irfft(f*np.conj(f),n=2*n,axis=1)[:,:n]/n
 rho=1-(W-ac.mean(axis=0))/V;rho[0]=1
 pairs=rho[:n//2*2].reshape(-1,2).sum(axis=1);neg=np.flatnonzero(pairs<0)
 if len(neg):pairs=pairs[:neg[0]]
 pairs=np.minimum.accumulate(pairs);tau=max(1/np.log10(S),-1+2*pairs.sum())
 return float(S/tau)
def diagnostics(x):
 a=np.asarray(x,dtype=float);n=a.shape[1]//2;a=np.concatenate([a[:,:n],a[:,-n:]],axis=0)
 def ranks(v):return norm.ppf((rankdata(v.ravel()).reshape(v.shape)-.375)/(v.size+.25))
 z=ranks(a);fold=ranks(abs(a-np.median(a)));lo,hi=np.quantile(a,[.05,.95])
 out=dict(rank_split_rhat=rhat(z),folded_split_rhat=rhat(fold),bulk_ESS=ess(z),tail_ESS=min(ess((a<=lo).astype(float)),ess((a>=hi).astype(float))))
 out['Rhat']=max(out['rank_split_rhat'],out['folded_split_rhat']);out['pass_rule']=out['Rhat']<=1.05 and out['bulk_ESS']>=400 and out['tail_ESS']>=400
 return out
def main():
 start=time.monotonic();checkpoint('stage4_start')
 s=json.load(open(OUT/'SAVED_BODIES.json'));maps=json.load(open(ROOT/'results/passage_map_group_structure_20261029/MAPS.json'))
 opening=[max(next((k for k,(a,b) in enumerate(zip(x,y)) if a!=b),min(len(x),len(y))) for j,y in enumerate(s) if j!=i) for i,x in enumerate(s)]
 block=[[False]*len(v) for v in s]
 for h in maps:
  if (h['i'],h['j'],h['start'],h['end'],h['other_start']) in AE:
   for i,a in [(h['i'],h['start']),(h['j'],h['other_start'])]:block[i][a:a+h['length']]=[True]*h['length']
 tot=np.array([np.bincount(v,minlength=83) for v in s]);op=np.array([np.bincount(v[:opening[i]+1],minlength=83) for i,v in enumerate(s)])
 bc=np.array([np.bincount([x for t,x in enumerate(v) if block[i][t] and t>opening[i]],minlength=83) for i,v in enumerate(s)])
 allowed=np.all(bc[:,:,None]<= (tot-op)[:,None,:],axis=0)
 for i,v in enumerate(s):
  for t in range(1,len(v)):
   if t-1<=opening[i] and t>opening[i] and block[i][t]:allowed[v[t],v[t-1]]=False
   if t<=opening[i] and t-1>opening[i] and block[i][t-1]:allowed[v[t-1],v[t]]=False
 assert np.all(allowed.diagonal());starts=[list(range(83))]
 for chain in range(1,CHAINS):
  rng=np.random.default_rng(SEED+110000000+chain*1009);cost=-rng.random((83,83));cost[~allowed]=1e6;rows,cols=linear_sum_assignment(cost);assert np.all(allowed[rows,cols]);starts.append(cols.tolist())
 allow=allowed.tolist();weights=bc.sum(axis=0).tolist();free=[[t for t in range(len(v)) if t>opening[i] and not block[i][t]] for i,v in enumerate(s)]
 expected_prefix=[next((k for k,(a,b) in enumerate(zip(x,y)) if a!=b),min(len(x),len(y))) for i,x in enumerate(s) for y in s[i+1:]]
 save('STAGE4_PROTOCOL.json',dict(seed=SEED,chains=CHAINS,retained_per_chain=N,burn=BURN,thin=THIN,threshold_Rhat=1.05,threshold_ESS=400,stage_cap_s=3600,allowed_edges=int(allowed.sum()),openings=opening,starts=starts,stationary_target='Uniform allowed perfect matching; uniform no-double residual conditional on matching.',independence='Certified step60 sampler/diagnostics source not read. Historical step59 null source was incidentally displayed in the shared counter module after Stage2 initial output; this exposure is disclosed. New sampler uses only written allowed-edge/cycle/residual specification, Python RNG and scipy matching.'))
 detector=Detector();assert detector(s)['count']==18
 changed=[];extras=[];allrows=[];audit_count=0;accepts=[]
 try:
  with (OUT/'generated/NULL_PACKETS.jsonl').open('w') as bulk:
   for chain in range(CHAINS):
    P=starts[chain][:];rng=random.Random(SEED+100000000+chain*1000003);acc=0;cy=[];ex=[]
    for sample in range(N+1):
     steps=BURN if sample==0 else THIN
     for _ in range(steps):
      if rng.randrange(16):
       u=rng.randrange(83);v=rng.randrange(83)
       if allow[u][P[v]] and allow[v][P[u]]:P[u],P[v]=P[v],P[u];acc+=1
      else:
       inds=rng.sample(range(83),rng.randrange(2,84));images=[P[u] for u in inds];images=images[1:]+images[:1]
       if all(allow[u][v] for u,v in zip(inds,images)):
        for u,v in zip(inds,images):P[u]=v
        acc+=1
     if sample==0:continue
     if sample%32==0 and time.monotonic()-start>3550:raise RuntimeError('stage4 time cap exceeded')
     T=[]
     for i,v in enumerate(s):
      base=[x if t<=opening[i] or not block[i][t] else P[x] for t,x in enumerate(v)]
      rem=tot[i].copy()
      for t in range(len(v)):
       if t not in free[i]:rem[base[t]]-=1
      assert min(rem)>=0
      values=np.repeat(np.arange(83),rem).tolist();assert len(values)==len(free[i])
      for attempt in range(100000):
       rng.shuffle(values)
       for t,x in zip(free[i],values):base[t]=x
       if all(x!=y for x,y in zip(base,base[1:])):break
      else:raise RuntimeError('residual cap exceeded')
      assert np.array_equal(np.bincount(base,minlength=83),tot[i])
      assert all(base[t]==P[v[t]] for t in range(opening[i]+1,len(v)) if block[i][t]);T.append(base)
     assert [next((k for k,(a,b) in enumerate(zip(x,y)) if a!=b),min(len(x),len(y))) for i,x in enumerate(T) for y in T[i+1:]]==expected_prefix
     z=detector(T);ch=sum(w for u,w in enumerate(weights) if P[u]!=u);cy.append(ch);ex.append(z['extra']);audit_count+=1
     row=dict(chain=chain,sample=sample,changed=ch,**z);allrows.append(row);bulk.write(json.dumps(dict(row=row,P=P,S=T))+'\n')
     if sample%256==0:print(json.dumps(dict(chain=chain,sample=sample,seconds=time.monotonic()-start)),flush=True)
    changed.append(cy);extras.append(ex);accepts.append(acc)
    save('STAGE4_PARTIAL.json',dict(chains_complete=chain+1,packets=audit_count,seconds=time.monotonic()-start));checkpoint('null_chain_'+str(chain)+'_done')
 finally:detector.close()
 d=dict(changed=diagnostics(changed),extra=diagnostics(extras));passed=all(x['pass_rule'] for x in d.values())
 tails={}
 for key,cut in [('extra',13),('max_offsets',4)]:
  exc=sum(r[key]>=cut for r in allrows);tails[key]=dict(observed=cut,exceedances=exc,N=len(allrows),raw_p=(exc+1)/(len(allrows)+1),bonferroni3_p=min(1,3*(exc+1)/(len(allrows)+1)))
 save('STAGE4.json',dict(status='certified' if passed else 'not certified',diagnostics=d,tails=tails,minimum_p=1/(len(allrows)+1),invariants_audited=audit_count,seconds=time.monotonic()-start,accepted_proposals=accepts,original_certified_source_consulted=False,detector_seconds=sum(x['seconds'] for x in allrows)))
 save('STAGE4_ENDPOINTS.json',dict(changed=changed,extras=extras,max_offsets=[[r['max_offsets'] for r in allrows if r['chain']==c] for c in range(CHAINS)]))
 checkpoint('stage4_done');print((OUT/'STAGE4.json').read_text(),flush=True)
if __name__=='__main__':main()
