import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):os.environ[k]='1'
import json,sys,hashlib,importlib.util,datetime
from pathlib import Path
import numpy as np
from scipy.stats import binomtest,beta
O=Path(__file__).resolve().parent; G=O/'generated';tau=.08167097614201096
spec=importlib.util.spec_from_file_location('stat', '/Users/vycdev/code/NoitaEyePuzzle-lane4/results/favoured_set_eye_test_20261029/statistic.py');stat=importlib.util.module_from_spec(spec);spec.loader.exec_module(stat)
def save(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
def pin(p):
 b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def jobs(start,n):
 out=[];c=[0,0];v=start
 while len(out)<n:
  a=0 if v%9<3 else 1
  if c[a]<n//2:out.append(v);c[a]+=1
  v+=1
 return out
def ci(k,n):return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]
def pval(a,b,alt='two-sided'):
 x=int(np.sum((a==1)&(b==0)));y=int(np.sum((a==0)&(b==1)));return (float(binomtest(x,x+y,.5,alternative=alt).pvalue) if x+y else 1.,x,y)
def holm(p):
 order=sorted(range(len(p)),key=lambda x:p[x]);out=[0]*len(p);v=0
 for rank,i in enumerate(order):v=max(v,min(1,p[i]*(len(p)-rank)));out[i]=v
 return out
def power():
 rng=np.random.default_rng(161000007);success=0
 for i in range(1000):
  x=rng.multinomial(128,[.35,.05,.05,.55]);ps=[binomtest(x[0],x[0]+x[1],.5).pvalue]
  for _ in range(5):
   y=rng.multinomial(128,[.05,.05,.05,.75]);ps.append(binomtest(y[0],y[0]+y[1],.5).pvalue if y[0]+y[1] else 1.)
  success+=holm(ps)[0]<.05
 return {'success':success,'repetitions':1000,'rate':success/1000,'definition':'one target contrast plus five null contrasts; multinomial counts independent across tests, Holm six two-sided','seed':161000007}
def score(stage):
 rows=[]
 with (G/(stage+'_packets.jsonl')).open() as f:
  for line in f:
   p=json.loads(line);s=stat.score(p['S']);rows.append({k:p[k] for k in ('trial','law','arm','language','book','source_hash','key_hash')}|{'score':s,'flag':s['T']>tau})
 save(G/(stage+'_scores.json'),rows);save(O/(stage.upper()+'_SEAL.json'),{'packets':pin(G/(stage+'_packets.jsonl')),'scores':pin(G/(stage+'_scores.json'))})
 return rows
def pilot(rows):
 a={r['trial']:{q['law']:q for q in rows if q['trial']==r['trial'] and q['arm']=='A'} for r in rows};tc=np.array([int(v['TC']['flag']) for v in a.values()]);un=np.array([int(v['uniform']['flag']) for v in a.values()]);p,x,y=pval(tc,un,'greater');pow=power();out={'TC_flags':int(tc.sum()),'uniform_flags':int(un.sum()),'difference':float(np.mean(tc-un)),'discordance_TC_only':x,'discordance_uniform_only':y,'p_one_sided':p,'power':pow,'pass':bool(np.mean(tc-un)>=.20 and p<.01 and pow['rate']>=.8)};save(O/'PILOT.json',out);return out
if __name__=='__main__':
 if sys.argv[1]=='freeze':
  a=jobs(161000000,32);b=jobs(161010000,128);save(G/'pilot_jobs.json',a);save(G/'main_jobs.json',b)
  save(O/'PROTOCOL.json',{'namespace':161000000,'pilot_jobs':a,'main_jobs':b,'threshold':tau,'score':'step149 exact rational score; strict greater','masks':stat.MASK,'folds':stat.GROUPS,'laws':['TC m16 L3 c=.015673386','uniform K m16'],'sources':'unchanged Q.source trial A B C D','pairing':'same trial and source across laws; law key reused across sources','pilot':'32 paired; TC-A minus uniform-A >=.20 and one-sided exact discordance p<.01; capability >=.80','power':'1000 simulations seed161000007, multinomial target [.35,.05,.05,.55], five independent null tests [.05,.05,.05,.75], Holm six two-sided alpha .05','main':'128 paired; six source-minus-A contrasts by law; exact paired two-sided p with Holm six; material if abs difference >=.15 and Holm p<.05','bootstrap':'5000 trial-cluster resamples stratified EN/FI, seed 161000008, percentile 2.5 and 97.5','pins':[pin(O/'worker_step161.cjs'),pin(O/'analysis_step161.py'),pin(O/'precheck_step161.py'),pin(G/'runtime.json')]})
  save(O/'PROTOCOL_SEAL.json',pin(O/'PROTOCOL.json'))
 elif sys.argv[1]=='pilot':print(json.dumps(pilot(score('pilot'))))
 elif sys.argv[1]=='main':
  rows=score('main');ids=sorted(set(r['trial'] for r in rows));lookup={(r['trial'],r['law'],r['arm']):r for r in rows};cells={};contrasts=[];rng=np.random.default_rng(161000008);en=[i for i in ids if lookup[i,'TC','A']['language']=='en'];fi=[i for i in ids if i not in en];boot=[list(rng.choice(en,len(en),replace=True))+list(rng.choice(fi,len(fi),replace=True)) for _ in range(5000)]
  for law in ['TC','uniform']:
   for arm in 'ABCD':
    rs=[lookup[i,law,arm] for i in ids];ts=np.array([r['score']['T'] for r in rs]); k=sum(r['flag'] for r in rs);groups={}
    for lang in ['en','fi']:
     rr=[r for r in rs if r['language']==lang];n=len(rr);kk=sum(r['flag'] for r in rr);groups[lang]={'flags':kk,'n':n,'interval':ci(kk,n)}
    cells[law+'_'+arm]={'flags':k,'n':128,'interval':ci(k,128),'language':groups,'T_quantiles':np.quantile(ts,[0,.025,.25,.5,.75,.975,1]).tolist()}
   for arm in 'BCD':
    a=np.array([int(lookup[i,law,arm]['flag']) for i in ids]);b=np.array([int(lookup[i,law,'A']['flag']) for i in ids]);pv,x,y=pval(a,b);delta=float(np.mean(a-b));bs=[np.mean([int(lookup[i,law,arm]['flag'])-int(lookup[i,law,'A']['flag']) for i in sample]) for sample in boot];td=[lookup[i,law,arm]['score']['T']-lookup[i,law,'A']['score']['T'] for i in ids];contrasts.append({'law':law,'arm':arm,'difference':delta,'bootstrap95':np.quantile(bs,[.025,.975]).tolist(),'discordant_source_only':x,'discordant_A_only':y,'p':pv,'T_difference_quantiles':np.quantile(td,[0,.25,.5,.75,1]).tolist()})
  for c,p in zip(contrasts,holm([c['p'] for c in contrasts])):c['holm_p']=p;c['material']=abs(c['difference'])>=.15 and p<.05
  save(O/'MAIN.json',{'cells':cells,'contrasts':contrasts})
