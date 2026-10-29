import os
for x in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']: os.environ[x]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import sys,json,hashlib,time,datetime,subprocess,math,random,collections
from pathlib import Path
import numpy as np
from scipy.stats import binomtest,beta
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]; GEN=HERE/'generated'; OLD=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029'); START=datetime.datetime.fromisoformat('2026-10-29T14:32:23+00:00')
sys.path.insert(0,str(ROOT/'scripts'))
import marathon8b_card_20261029 as C
import step137_independent as V, step137_onset as O
C.OUT=HERE;C.GEN=GEN
P=json.loads((OLD/'protocol.json').read_text()); PREFIX=P['framing']['prefix']; OPEN=P['framing']['open']
def sha(p):
 b=Path(p).read_bytes();return {'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
def write(name,obj): (HERE/name).write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n')
def rows(p):
 with Path(p).open() as f:return [json.loads(x) for x in f if x.strip()]
def checkpoint(s):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds();print(s,now.isoformat(),elapsed,flush=True)
 with (HERE/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=s,utc=now.isoformat(),elapsed=elapsed))+'\n')
 assert elapsed<9600,'reserve 20 minutes for delivery'
def balanced(base,n):
 a=[[],[]]
 while min(map(len,a))<n//2:
  k=0 if base%9<3 else 1
  if len(a[k])<n//2:a[k].append(base)
  base+=1
 return [x for pair in zip(*a) for x in pair]
def pairs():return [(i,j,PREFIX[k]) for k,(i,j) in enumerate(( (i,j) for i in range(9) for j in range(i+1,9)))]
def badcolumns(pt):
 return sorted({t for i,j,d in pairs() for t in range(d+1) if (pt[i][t]==pt[j][t])!=(t<d)})
def repair(base,pt):
 bad=badcolumns(pt);out=[a[:] for a in pt]
 for t in bad:
  for i in range(9):out[i][t]=base[i][t]
 return out,bad
def jobs_run(name,jobs,ns):
 src=GEN/(name+'_jobs.json');dst=GEN/(name+'_packets.jsonl');src.write_text(json.dumps(jobs)+'\n')
 e=os.environ.copy();e.update(NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',SOURCE_NAMESPACE=str(ns),TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'))
 with (GEN/(name+'.log')).open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(HERE/'step137_worker.cjs'),'batch',str(src),str(dst),str(time.time()+max(1,9600-(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()))],cwd=ROOT,env=e,stdout=f,stderr=f,check=True)
 return rows(dst)
def score(q):
 s=C.score(q)[0];o=O.recount(q['S']);s.update({k:q[k] for k in ['id','trial','book','language']});s.update({k:o[k] for k in ['S2','E8','P8','median_onset','pairs_with_returns','lag_counts','opportunities','bins']});s.update(C6=q['values']['C6'],attempts=q['structural_attempts'],rejections=q['rejections'],guards=sum(x['guards'] for x in q['trace']));return s
def independent(q,s):
 assert V.decode(q)==q['pt']; v=V.measure(q,OPEN)
 for k,x in v.items():
  assert x is None and s[k] is None or x is not None and abs(x-s[k])<1e-9,(k,x,s[k])
 assert all(V.lcp(q['pt'][i],q['pt'][j])==d and V.lcp(q['S'][i],q['S'][j])==d for i,j,d in pairs())
def freeze():
 checkpoint('freeze before');assert sha(OLD/'protocol.json')['sha256']==(OLD/'protocol.sha256').read_text().strip()
 pins=[]
 for x in P['pins']:
  z=sha(x['path']);assert z['sha256']==x['sha256'] and z['bytes']==x['bytes'],x['path'];pins.append(x)
 manifest=json.loads((OLD/'GENERATED_MANIFEST.json').read_text());historical=[]
 for name in ('pilot_packets.jsonl','pilot_scores.jsonl'):
  x=next(z for z in manifest['files'] if Path(z['path']).name==name);assert sha(x['path'])=={k:x[k] for k in ('sha256','bytes')};historical.append(x)
 saved=[q for q in rows(OLD/'generated/pilot_packets.jsonl') if q['id']=='TB3'];assert len(saved)==32 and sum(q['language']=='en' for q in saved)==16
 protocol={'start_utc':START.isoformat(),'limit_seconds':10800,'delivery_reserve_seconds':1200,'namespace':137000000,'historical_stream_namespace':121000000,'historical_replay_ids':[q['trial'] for q in saved],'pilot_ids':balanced(137020000,32),'main_ids':balanced(137100000,256),'key':'unchanged step109 TC m16 L3 c=.015673386, key salt 109000000','source':'step121 TB3: child uniform per fork 2,5,9,20,24; same-book length3; descendants inherit, later overwrite; SHA256 namespace source TB3 trial; reject whole proposal unless 36 LCPs match, max100000','repair':'first proposal; simultaneously restore all nine bodies at every column violating any LCP equal-before or unequal-at condition to paired T0; no language or score filter','pilot':'32 balanced; >=8 require repair; paired McNemar power n256 discordance .25/.05, exact two-sided alpha .01, 10000 seeded simulations, one-sided 95% Clopper-Pearson lower bound >=.90; time forecast 1.5x','main':'256 paired T0, rejection and repaired plants, balanced; seal packets and scores before aggregation; corner b>=110.904 and S2<=66; triple adds C6>=32.5091324; onset adds E8<=.227. Paired exact McNemar and 10000 seeded paired bootstrap; material >=.10 and CI excludes zero; descriptive only','seeds':{'power':137800001,'bootstrap':137800002},'shared_dependencies':'historical step121/109 modules and books in authenticated historical pins; historical card/scorer modules as pinned and local scripts hashed','historical_pins':pins,'historical_manifests':historical,'local_scripts':{p.name:sha(p) for p in [HERE/'step137.py',HERE/'step137_worker.cjs',HERE/'step137_independent.py',HERE/'step137_onset.py']}}
 write('PROTOCOL.json',protocol);(HERE/'PROTOCOL.sha256').write_text(sha(HERE/'PROTOCOL.json')['sha256']+'\n');checkpoint('freeze complete')
def precheck():
 checkpoint('precheck before');assert sha(HERE/'PROTOCOL.json')['sha256']==(HERE/'PROTOCOL.sha256').read_text().strip()
 saved=[q for q in rows(OLD/'generated/pilot_packets.jsonl') if q['id']=='TB3'];refs={(q['id'],q['trial']):q for q in rows(OLD/'generated/pilot_scores.jsonl')};jobs=[{k:q[k] for k in ['id','trial','m','level','c','stage']} for q in saved];new=jobs_run('precheck',jobs,121000000)
 maxerr=0
 for q,z in zip(saved,new):
  assert q==z,('packet',q['trial']);s=score(z);ref=refs[q['id'],q['trial']]
  assert s.keys()==ref.keys()
  for k in s:
   if isinstance(s[k],float):maxerr=max(maxerr,abs(s[k]-ref[k]));assert abs(s[k]-ref[k])<1e-9,(k,s[k],ref[k])
   else:assert s[k]==ref[k],k
  independent(z,s)
 # Hand controls based on a valid baseline: equality and inequality failures, preserved columns.
 b=saved[0]['pt'];assert not badcolumns(b);out,bad=repair(b,b);assert out==b and not bad
 i,j,d=pairs()[0];p=[x[:] for x in b];p[i][0]=(p[i][0]+1)%27;assert 0 in badcolumns(p);z,cols=repair(b,p);assert z==b and 0 in cols
 p=[x[:] for x in b];p[i][d]=p[j][d];assert d in badcolumns(p);z,cols=repair(b,p);assert z==b and d in cols
 # A copied ancestor fork can erase its descendant's distinct fork symbol.
 p=[x[:] for x in b];i,j,d=next((i,j,d) for i,j,d in pairs() if d==5);p[i][d]=p[j][d];assert 5 in badcolumns(p);z,cols=repair(b,p);assert not badcolumns(z) and all(z[k][t]==p[k][t] for k in range(9) for t in range(len(p[k])) if t not in cols)
 # Replay all discarded proposals using the adapter and compare final object to historic.
 auditjobs=[dict(x,audit=True) for x in jobs];aud=jobs_run('precheck_proposals',auditjobs,121000000)
 for a,q in zip(aud,saved):
  assert len(a['proposals'])==q['structural_attempts'] and a['proposals'][-1]['edits']==q['edits'] and a['proposals'][-1]['pt']==q['pt']
  assert all(bool(badcolumns(x['pt'])) != x['valid'] for x in a['proposals'])
 write('PRECHECK.json',{'status':'PASS','packets':32,'en':16,'fi':16,'complete_packets_and_saved_scores_exact':True,'max_scalar_error':maxerr,'independent_scatter_scalar_return_and_36_relations':True,'reconstructed_proposals':sum(len(a['proposals']) for a in aud),'hand_controls':'unchanged valid, ancestor erases fork, equality and inequality rollback, valid columns unchanged'})
 (HERE/'PRECHECK_PASS.sha256').write_text(sha(HERE/'PRECHECK.json')['sha256']+'\n');checkpoint('precheck PASS sealed')
def gen(name,ids):
 jobs=[]
 for t in ids:
  b=dict(trial=t,m=16,level=3,c=.015673386,stage=name)
  jobs.extend([dict(b,id='T0'),dict(b,id='TB3',audit=True),dict(b,id='TB3',audit=True,repair=True)])
 return jobs_run(name,jobs,137000000)
def checktrip(qs,full_independent=False):
 repaired=0
 for k in range(0,len(qs),3):
  base,orig,rep=qs[k:k+3];assert base['trial']==orig['trial']==rep['trial'];assert base['key']==orig['key']==rep['key'];pr=orig['proposals'];assert pr[0]==rep['proposals'][0];assert len(pr)==orig['structural_attempts']; assert all(not x['valid'] for x in pr[:-1]) and pr[-1]['valid']
  output,columns=repair(base['pt'],pr[0]['pt']);assert output==rep['pt'] and columns==rep['columns'];assert not badcolumns(output);repaired+=bool(columns)
  if pr[0]['valid']:assert orig['pt']==rep['pt'] and orig['S']==rep['S'] and orig['key']==rep['key']
  for q in (base,orig,rep):
   assert all(V.lcp(q['pt'][i],q['pt'][j])==d and V.lcp(q['S'][i],q['S'][j])==d for i,j,d in pairs());assert not q['doubles'] and all(not x['guards'] for x in q['trace'])
   if full_independent:independent(q,score(q))
 return repaired
def pilot():
 checkpoint('pilot before');assert sha(HERE/'PRECHECK.json')['sha256']==(HERE/'PRECHECK_PASS.sha256').read_text().strip();t=time.monotonic();qs=gen('pilot',balanced(137020000,32));count=checktrip(qs,True);generation=time.monotonic()-t
 rng=np.random.default_rng(137800001);pvals={}
 for n in range(257):
  for k in range(n+1):pvals[n,k]=binomtest(k,n,.5).pvalue if n else 1.
 hits=0
 for _ in range(10000):
  a,b,_=rng.multinomial(256,[.25,.05,.70]);hits+=pvals[a+b,a]<.01
 lower=float(beta.ppf(.05,hits,10000-hits+1)) if hits else 0
 ok=count>=8 and lower>=.90;write('PILOT.json',{'status':'PASS' if ok else 'STOP','trials':32,'requiring_repair':count,'mechanics_and_independent_checks':'PASS','power_hits':hits,'power_simulations':10000,'power_lower_one_sided_95':lower,'main_forecast_seconds_1_5x':generation*8*1.5,'pilot_seconds':generation});checkpoint('pilot checkpoint '+str(ok));assert ok,'binding pilot failed'
def main():
 checkpoint('main before');assert json.loads((HERE/'PILOT.json').read_text())['status']=='PASS';q=gen('main',balanced(137100000,256));n=checktrip(q);scores=[score(x) for x in q]
 with (GEN/'main_scores.jsonl').open('w') as f:
  for s in scores:f.write(json.dumps(s)+'\n')
 seal={p.name:sha(p) for p in [GEN/'main_jobs.json',GEN/'main_packets.jsonl',GEN/'main_scores.jsonl']};write('SEAL.json',seal);checkpoint('main sealed before aggregation')
 write('MAIN_MECHANICS.json',{'trials':256,'first_proposals_requiring_repair':n,'tree_and_roundtrip_checks':'PASS','seal':seal})
 checkpoint('main before independent audits')
 for k in range(0,96,3):
  for z,s in zip(q[k:k+3],scores[k:k+3]):independent(z,s)
 # Independent rebuilding of every edited column, including overlap, using saved token plans.
 for k in range(0,96,3):
  base,orig,rep=q[k:k+3];p=[x[:] for x in base['pt']]
  for e in orig['proposals'][0]['edits']:
   for i in e['members']:p[i][e['at']:e['at']+e['L']]=e['tokens']
  assert p==orig['proposals'][0]['pt'];out,cols=repair(base['pt'],p);assert out==rep['pt'] and cols==rep['columns']
 ids=[q[k]['trial'] for k in range(0,24,3)];again=gen('main_replay',ids)
 for a,b in zip(q[:24],again):
  a=a.copy();b=b.copy();a.pop('stage');b.pop('stage');assert a==b
 write('AUDIT.json',{'status':'PASS','independent_reconstructed_repaired_columns_triplets':32,'scatter_and_scalar_return_rescores':96,'entire_streams_replayed':8,'includes_discarded_proposals':True,'shared_dependencies':'same pinned original source/key/encoding and saved proposal token plans; independent Python physical scatter, scalar and LCP/rollback implementation; card scorer shared'})
 checkpoint('independent audits pass');aggregate(q,scores)
def aggregate(q,s):
 checkpoint('aggregation before');rng=np.random.default_rng(137800002);idx=rng.integers(0,256,(10000,256));arms=['T0','rejection','repair'];sc={a:s[i::3] for i,a in enumerate(arms)}
 def pred(x,kind):
  c=x['b']>=110.904 and x['S2']<=66
  tr=c and x['C6']>=32.5091324
  return {'corner':c,'triple':tr,'onset':tr and x['E8'] is not None and x['E8']<=.227}[kind]
 def cell(xs):
  res={kind:sum(pred(x,kind) for x in xs) for kind in ['corner','triple','onset']};res['n']=len(xs);res['card']=C.summarize(xs)
  def dist(vals,eye):
   vals=sorted(v for v in vals if v is not None);n=len(vals);lo=vals[math.ceil(.025*n)-1];hi=vals[math.ceil(.975*n)-1];return {'central95':[lo,hi],'inside':lo<=eye<=hi,'median':float(np.median(vals))}
  res['S2']=dist([x['S2'] for x in xs],66);res['E8']=dist([x['E8'] for x in xs],.227);res['card_s2_joint']=res['card']['pass'] and res['S2']['inside'];res['lag_counts']=[sum(x['lag_counts'][i] for x in xs) for i in range(64)];res['opportunities']=[sum(x['opportunities'][i] for x in xs) for i in range(64)];res['lag_rates']=[a/b if b else None for a,b in zip(res['lag_counts'],res['opportunities'])];return res
 cells={a:cell(xs) for a,xs in sc.items()};languages={a:{l:cell([x for x in xs if x['language']==l]) for l in ['en','fi']} for a,xs in sc.items()}
 comparisons={}
 for a,b in [('rejection','repair'),('rejection','T0'),('repair','T0')]:
  z={}
  for kind in ['corner','triple','onset']:
   x=np.array([int(pred(v,kind)) for v in sc[a]]);y=np.array([int(pred(v,kind)) for v in sc[b]]);diff=x-y;u=int(sum((x==1)&(y==0)));v=int(sum((x==0)&(y==1)));ci=np.quantile(diff[idx].mean(axis=1),[.025,.975]);rate=float(diff.mean())
   z[kind]={'table':[[int(sum((x==0)&(y==0))),v],[u,int(sum((x==1)&(y==1)))]],'table_rows':a+' 0/1','table_columns':b+' 0/1','difference_rate':rate,'difference_count':int(diff.sum()),'bootstrap_rate_95':ci.tolist(),'bootstrap_count_95':(ci*256).tolist(),'exact_mcnemar_p':float(binomtest(u,u+v,.5).pvalue) if u+v else 1.,'material':bool(kind in ('corner','onset') and abs(rate)>=.10 and (ci[0]>0 or ci[1]<0))}
  comparisons[a+'_minus_'+b]=z
 forks=collections.defaultdict(collections.Counter);attempts=collections.Counter();rolled=changed=diff=survive=0;violations=0
 for k in range(0,len(q),3):
  base,orig,rep=q[k:k+3];attempts[orig['structural_attempts']]+=1;violations+=not orig['proposals'][0]['valid'];rolled+=len(rep['columns']);changed+=sum(base['pt'][i][t]!=rep['pt'][i][t] for i in range(9) for t in range(len(base['pt'][i])));diff+=sum(orig['pt'][i][t]!=rep['pt'][i][t] for i in range(9) for t in range(len(base['pt'][i])))
  for proposal in orig['proposals']:
   for e in proposal['edits']:forks[str(e['fork'])][str(e['members'])]+=1
  for e in orig['proposals'][0]['edits']:
   survive+=all(rep['pt'][i][e['at']:e['at']+3]==e['tokens'] for i in e['members'])
 result={'cells':cells,'languages':languages,'comparisons':comparisons,'mechanics':{'first_invalid':violations,'attempt_distribution':dict(attempts),'rejections':sum((x['structural_attempts']-1) for x in q[1::3]),'child_frequencies_all_attempts_by_fork':{k:dict(v) for k,v in forks.items()},'rolled_columns':rolled,'repair_characters_different_from_T0':changed,'rejection_vs_repair_different_characters':diff,'first_plan_intervals_fully_surviving':survive,'first_plan_intervals_total':256*len(q[1]['edits'])},'bootstrap_seed':137800002,'bootstrap_draws':10000,'source_caveat':'total effect of repair versus rejection, including changed edit severity; no unconditioned population inference'}
 write('RESULTS.json',result);checkpoint('aggregation complete')
if __name__=='__main__':globals()[sys.argv[1]]()
