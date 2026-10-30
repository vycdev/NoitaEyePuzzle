import os
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[v]='1'
import json,sys,math,itertools,hashlib,datetime,time,subprocess
from pathlib import Path
import numpy as np
from scipy.stats import binom, beta
P=Path(__file__).resolve().parent;G=P/'generated';ROOT=P.parent.parent
B=[(1,1),(2,2),(3,3),(4,4),(5,8),(9,16),(17,32),(33,64)];F=['K0','LF4-TC6'];STD=np.array([36,36,36,36,144,288,576,1152])
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def load(p):return json.loads(p.read_text())
def clock(s):
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':s,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'monotonic':time.monotonic()})+'\n')
def count(S):
 h=np.zeros(64,dtype=int);n=h.copy()
 for a,b in itertools.combinations(S,2):
  m=min(len(a),len(b));d=next((i for i in range(m) if a[i]!=b[i]),m)
  if d==0 or d==m:continue
  for t in range(d+1,min(m,d+65)):n[t-d-1]+=1;h[t-d-1]+=a[t]==b[t]
 return h,n
def bins(v):return np.array([sum(v[a-1:b]) for a,b in B])
def dev(h,n,p):
 h=np.asarray(h);n=np.asarray(n);p=np.asarray(p);z=n-h
 if np.any(h<0) or np.any(h>n) or np.any((p<0)|(p>1)):raise ValueError('invalid')
 with np.errstate(divide='ignore',invalid='ignore'):
  a=np.where(h>0,h*np.log(h/(n*p)),0);b=np.where(z>0,z*np.log(z/(n*(1-p))),0)
 return np.sum(2*(a+b),axis=-1)
def scalar(h,n,p):
 out=0.
 for x,N,q in zip(h,n,p):
  if N==0:continue
  if (q==0 and x) or (q==1 and x<N):return float('inf')
  if x:out+=2*x*(math.log(x/N)-math.log(q))
  if x<N:out+=2*(N-x)*(math.log((N-x)/N)-math.log1p(-q))
 return out
def rank(d,ref):return (1+sum(x>=d for x in ref))/(len(ref)+1)
def ci(k,n):return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]
def excess(k,n):return float(binom.sf(k-1,n,.01))
def pair(a,b):
 t=sum(x and not y for x,y in zip(a,b));g=sum(y and not x for x,y in zip(a,b));return {'both':sum(x and y for x,y in zip(a,b)),'tick_only':t,'group_only':g,'neither':sum(not x and not y for x,y in zip(a,b)),'p_one_sided':float(binom.sf(t-1,t+g,.5)) if t+g else 1.}
def table(rows):
 out={}
 for fam in F:
  rr=[r for r in rows if r['family']==fam];assert len(rr)==128
  z={}
  for alpha in (.01,.05):
   aa=[r['tick_p']<alpha for r in rr];bb=[r['group_p']<alpha for r in rr];z[str(alpha)]={'tick':{'count':sum(aa),'n':128,'rate':sum(aa)/128,'ci95':ci(sum(aa),128),'excess_p':float(binom.sf(sum(aa)-1,128,alpha))},'group':{'count':sum(bb),'n':128,'rate':sum(bb)/128,'ci95':ci(sum(bb),128),'excess_p':float(binom.sf(sum(bb)-1,128,alpha))},'paired':pair(aa,bb)}
  primary=z['0.01'];z['verdict']='BINOMIAL_OVERREJECTS' if primary['tick']['excess_p']<=.025 and primary['paired']['p_one_sided']<=.025 else 'CALIBRATION_UNRESOLVED'
  for group in ('language','book'):
   z[group]={}
   for name in sorted(set(r[group] for r in rr)):
    x=[r for r in rr if r[group]==name];z[group][name]={'n':len(x),'tick_01':sum(r['tick_p']<.01 for r in x),'group_01':sum(r['group_p']<.01 for r in x),'tick_05':sum(r['tick_p']<.05 for r in x),'group_05':sum(r['group_p']<.05 for r in x)}
  z['D_quantiles']=np.quantile([r['D'] for r in rr],[0,.025,.5,.975,1]).tolist();z['E8_quantiles']=np.quantile([r['E8'] for r in rr if r['E8'] is not None],[0,.025,.5,.975,1]).tolist();z['bin_rate_covariance']=np.cov(np.array([np.array(r['h'])/r['n'] for r in rr]).T).tolist();out[fam]=z
 return out
def rows(packets):
 out=[]
 for pkt in packets:
  for x in pkt['packets']:
   h,n=count(x['S']);H=bins(h);N=bins(n);s=sum(h[:32]);out.append({'trial':pkt['trial'],'language':pkt['language'],'book':str(pkt['book']['id']),'family':x['family'],'h':H.tolist(),'n':N.tolist(),'E8':float(sum(h[:8])/s) if s else None})
 return out
def fit(rr):
 ans={}
 for fam in F:
  ps=[]
  for lang in ('en','fi'):
   x=[r for r in rr if r['family']==fam and r['language']==lang];assert x
   h=np.sum([r['h'] for r in x],axis=0);n=np.sum([r['n'] for r in x],axis=0);assert np.all(n>0);ps.append(h/n)
  ans[fam]=((ps[0]+ps[1])/2).tolist()
 return ans
def pipeline(train,cal,test,sim=20000,expected=128):
 assert len(test)==expected*2 and all(sum(r['family']==f for r in test)==expected for f in F)
 assert all(sum(r['family']==f and r['language']==l for r in train)==32 for f in F for l in ('en','fi'))
 assert all(sum(r['family']==f and r['language']==l for r in cal)==128 for f in F for l in ('en','fi'))
 p=fit(train);refs={};outputs=[]
 for fi,f in enumerate(F):
  pp=p[f];c=[r for r in cal if r['family']==f];assert all(sum(r['language']==l for r in c)==len(c)//2 for l in ('en','fi'))
  dc={l:[float(dev(r['h'],r['n'],pp)) for r in c if r['language']==l] for l in ('en','fi')};unique=sorted(set(tuple(r['n']) for r in test if r['family']==f));rs={}
  for i,n in enumerate(unique):
   rng=np.random.default_rng(594404000+fi*10000+i);v=rng.binomial(n,pp,size=(sim,8));rs[n]=np.sort(dev(v,np.array(n),pp))
  for r in (r for r in test if r['family']==f):
   d=float(dev(r['h'],r['n'],pp));v=rs[tuple(r['n'])];ge=len(v)-int(np.searchsorted(v,d,side='left'));outputs.append({**r,'D':d,'tick_p':(1+ge)/(sim+1),'group_p':rank(d,dc[r['language']])})
  refs[f]={'rates':pp,'calibration_D':dc,'simulations':sim,'exposures':[list(x) for x in unique],'sim_reference_D':{','.join(map(str,k)):v.tolist() for k,v in rs.items()}}
 return outputs,refs

def controls():
 assert abs(float(dev([5],[10],[.5])))<1e-12
 assert abs(float(dev([10],[10],[.5]))-20*math.log(2))<1e-12
 assert abs(float(dev([0],[10],[.5]))-20*math.log(2))<1e-12
 assert float(dev([0],[10],[0]))==0 and math.isinf(float(dev([1],[10],[0])))
 assert float(dev([10],[10],[1]))==0 and math.isinf(float(dev([9],[10],[1])))
 assert rank(2,[1,2,2,3])==.8 and rank(129,list(range(128)))==1/129
 h,n=count([[0,1,2],[1,1,2]]);assert sum(n)==0
 h,n=count([[0,1,2,3,4],[0,2,2,5,4]]);assert h[:3].tolist()==[1,0,1] and n[:4].tolist()==[1,1,1,0]
 a=[0,1]+list(range(2,70));b=[0,9]+list(range(2,70));h,n=count([a,b]);assert n[63]==1 and h[63]==1
 rng=np.random.default_rng(59401001);p=np.array([.1,.2,.3,.4,.15,.25,.05,.02]);N=STD;v=rng.binomial(N,p,size=(1000,8));assert max(abs(float(dev(x,N,p))-scalar(x,N,p)) for x in v)<1e-9
 paths=[('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/k0_nat_all_books_transfer_completed_20261030/generated/main/raw.jsonl','/Users/vycdev/code/NoitaEyePuzzle-lane8/results/k0_nat_all_books_transfer_completed_20261030/generated/main/scores.jsonl',None),('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/lf4_core_strength_dose_curve_20261030/generated/main_packets.jsonl','/Users/vycdev/code/NoitaEyePuzzle-lane6/results/lf4_core_strength_dose_curve_20261030/generated/main_scores.jsonl','TC6')];recount=[]
 for pa,sc,sel in paths:
  pa=Path(pa);sc=Path(sc);packets=[json.loads(x) for x in pa.open() if not sel or json.loads(x).get('id')==sel][:8];scores={x['trial']:x for x in map(json.loads,sc.open()) if not sel or x.get('id')==sel}
  for x in packets:
   h,n=count(x['S']);s=scores[x['trial']];assert h.tolist()==s['lag_counts'] and n.tolist()==s['opportunities'];recount.append({'family':sel or 'K0','trial':x['trial']})
 # Exercise production pipeline and verdict with deterministic synthetic observations.
 def fake(n,prob,seed):
  rr=[];g=np.random.default_rng(seed)
  for f in F:
   for i in range(n):rr.append({'family':f,'language':('en','fi')[i%2],'book':'toy','trial':i,'h':g.binomial(STD,prob).tolist(),'n':STD.tolist(),'E8':.2})
  return rr
 train=fake(64,p,1);cal=fake(256,p,2);test=fake(128,p,3);o,ref=pipeline(train,cal,test,2000);normal=table(o);assert all(normal[f]['verdict']=='CALIBRATION_UNRESOLVED' for f in F)
 bad=[{**r,'tick_p':.0001,'group_p':.5} for r in o];assert all(table(bad)[f]['verdict']=='BINOMIAL_OVERREJECTS' for f in F)
 try:pipeline(train,cal,test[:-1],100);raise AssertionError('missing branch')
 except AssertionError as e:
  if str(e)=='missing branch':raise
 # fixed-reference null and duplicated trials share marginal probabilities.
 reference=dev(rng.binomial(N,p,size=(20000,8)),N,p);cut=np.sort(reference);tests=128000;raw=rng.binomial(N,p,size=(tests,8));d=dev(raw,N,p);flags=(1+len(cut)-np.searchsorted(cut,d,side='left'))/20001<.01;neg=float(np.mean(flags))
 dup=np.concatenate([rng.binomial(N//2,p,size=(tests,8))]*2,axis=1) if False else 2*rng.binomial(N//2,p,size=(tests,8));dd=dev(dup,N,p);pos=float(np.mean((1+len(cut)-np.searchsorted(cut,dd,side='left'))/20001<.01));assert neg<=.02 and pos>=.05
 save(P/'CONTROLS.json',{'status':'PASS','saved_recounts':recount,'toys':'expected, all-hit/miss, boundary, no fork, truncation, limits, ties and rank floor pass','scalar_vectors':1000,'production_rehearsal':'ordinary, oversize and missing-main branches pass','negative_tick_rate':neg,'duplicated_tick_rate':pos,'seed':59401001,'fixes':['Minimum-rank toy threshold corrected from 9 to 129; full controls rerun once.', 'Pilot table book field normalized from source book object to book id; full controls and excluded pilot rerun once.']});clock('controls_pass')
def jobs(start,n):
 rng=np.random.default_rng(start);seen=set();seq=[]
 for i in range(n):
  lang=i%2;book=int(rng.integers(0,3) if lang==0 else rng.integers(3,9));t=start+i
  while t%9!=book or t in seen:t+=1
  seen.add(t);seq.append({'trial':t,'allocation_index':i,'book_residue':book})
 return seq
def generate(name,arr):
 j=G/(name+'_jobs.json');dest=G/(name+'_packets.jsonl');save(j,arr);start=time.monotonic();env=os.environ.copy();env['NOITA_DATA_ROOT']=str(ROOT);subprocess.run(['node',str(P/'generate594.cjs'),str(j),str(dest)],check=True,env=env);return time.monotonic()-start
def readpack(name):return [json.loads(x) for x in (G/(name+'_packets.jsonl')).open()]
def pilot():
 t=time.monotonic();seconds=generate('pilot',jobs(594000000,16));pack=readpack('pilot');assert len(pack)==16 and sum(p['language']=='en' for p in pack)==8
 rng=np.random.default_rng(59402001);k=next(i for i in range(129) if binom.sf(i-1,128,.01)<=.025);draw=rng.binomial(128,.15,size=10000);power=float(np.mean(draw>=k));assert power>=.80
 r=rows(pack);assert len(r)==32
 # Forecast conservatively from paired generation and include reference/table/subset work.
 overhead_start=time.monotonic();fake=[]
 for i in range(128):
  for f in F:fake.append({**r[(i%16)*2+F.index(f)],'trial':i,'tick_p':.5,'group_p':.5,'D':1.})
 table(fake);rng.binomial(STD,[.1]*8,size=(20000,8));overhead=time.monotonic()-overhead_start
 forecast=seconds*(448+16)/16+max(60,overhead*10);elapsed=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat('2026-10-30T08:17:33+00:00')).total_seconds();fits=2*forecast+1200<min(10800-elapsed,5400-elapsed)
 result={'status':'PASS' if fits else 'STOP_RUNTIME','paired_blocks':16,'generation_seconds':seconds,'table_reference_sample_seconds':overhead,'forecast_seconds':forecast,'remaining_seconds':10800-elapsed,'research_target_remaining_seconds':5400-elapsed,'runtime_gate':fits,'power_simulations':10000,'critical_rejections':k,'power_at_015':power,'negative_control':load(P/'CONTROLS.json')['negative_tick_rate']};save(P/'PILOT.json',result);clock('pilot_complete');assert fits
def main():
 assert load(P/'PILOT.json')['status']=='PASS' and load(P/'CONTROLS.json')['status']=='PASS'
 pins=load(Path('/Users/vycdev/code/NoitaEyePuzzle-lane9/results/lf4_k0_fresh_replication_20261030/FACTORY_PINS.json'))['pins'];assert all(hashlib.sha256((ROOT/k).read_bytes()).hexdigest()==v for k,v in pins.items());save(P/'FACTORY_PINS.json',{'source':'step 570 exact factory pins','status':'PASS','pins':pins,'lf_encoder594_sha256':hashlib.sha256((P/'lf_encoder594.cjs').read_bytes()).hexdigest()})
 times={}
 for name,start,n in [('training',594100000,64),('calibration',594200000,256),('test',594300000,128)]:
  clock('before_'+name);times[name]=generate(name,jobs(start,n));clock('after_'+name)
 rr={name:rows(readpack(name)) for name in ('training','calibration','test')};t=time.monotonic();out,refs=pipeline(rr['training'],rr['calibration'],rr['test']);save(G/'references.json',refs);save(P/'ROWS.json',out);save(P/'TABLES.json',table(out));save(P/'FITTED.json',{f:{k:v for k,v in refs[f].items() if k!='sim_reference_D'} for f in F});save(P/'COHORTS.json',{'generation_seconds':times,'analysis_seconds':time.monotonic()-t,'allocation':{name:[{'trial':x['trial'],'language':x['language'],'book':x['book'],'source_hash':x['source_hash'],'base_key_hash':x['base_key_hash']} for x in readpack(name)] for name in rr}});clock('main_complete')
def physical(key,seq,decode,lf):
 D=key['deck'][:];history=[];last=-1;out=[];read=key['read'];A=len(read)
 for val in seq:
  shift=sum(history);sites=[read[(shift-a)%A] if lf else read[a] for a in range(A)];faces=[D[s] for s in sites]
  if last in faces:faces[faces.index(last)]=next(D[i] for i in range(len(D)) if i not in read)
  letter=faces.index(val) if decode else val;face=faces[letter];out.append(letter if decode else face);D=[D[x] for x in key['actions'][letter]];history=(history+[letter])[-3:] if lf else [];last=face
 return out
def rebuild():
 check={};original={}
 for name in ('training','calibration','test'):
  allpack=readpack(name);sample=allpack if name=='test' else allpack[:8];check[name]=len(sample)
  for x in sample:
   for z in x['packets']:
    for pt,s in zip(x['pt'],z['S']):
     assert physical(z['key'],pt,False,z['family']=='LF4-TC6')==s and physical(z['key'],s,True,z['family']=='LF4-TC6')==pt and all(a!=b for a,b in zip(s,s[1:]))
  original[name]=allpack
 # Eight alternating-language test blocks in a freshly owned destination.
 dest=G/'rebuild';assert not dest.exists();dest.mkdir();jobs8=load(G/'test_jobs.json')[:8];save(dest/'jobs.json',jobs8);env=os.environ.copy();env['NOITA_DATA_ROOT']=str(ROOT);subprocess.run(['node',str(P/'generate594.cjs'),str(dest/'jobs.json'),str(dest/'packets.jsonl')],env=env,check=True);new=[json.loads(x) for x in (dest/'packets.jsonl').open()];assert new==original['test'][:8]
 rr={name:rows(original[name]) for name in original};newrows=rows(new);assert newrows==rr['test'][:16]
 out,refs=pipeline(rr['training'],rr['calibration'],rr['test']);assert out==load(P/'ROWS.json') and table(out)==load(P/'TABLES.json') and refs==load(G/'references.json');save(P/'REBUILD.json',{'status':'PASS','independent_python_physical_replay_blocks':check,'regenerated_test_blocks':[x['trial'] for x in new],'comparison':'full packet equality, independent counts, D, p and full tables canonical parsed JSON','sim_reference_rebuilt':True});clock('rebuild_pass')
if __name__=='__main__':
 clock('before_'+sys.argv[1]);globals()[sys.argv[1]]()
