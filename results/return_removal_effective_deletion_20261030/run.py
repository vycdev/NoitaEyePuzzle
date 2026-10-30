#!/usr/bin/env python3
import os
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']: os.environ[k]='1'
import json, hashlib, time, datetime, pathlib, itertools, sys
import numpy as np
from scipy.stats import mannwhitneyu, binomtest
P=pathlib.Path(__file__).resolve().parent; G=P/'generated'; G.mkdir(exist_ok=True)
ROOT=P.parent.parent; L=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')
PATHS=[L/'results/finite_m_card_s2_20261029/generated/main_packets.jsonl',L/'results/marathon10_20261029/generated/screen_packets.jsonl']
MAN=[p.parent.parent/'GENERATED_MANIFEST.json' for p in PATHS]
OPEN=[24,24,24,5,9,5,20,20,20]; N_MASK=200
START=time.monotonic(); UTC=datetime.datetime.now(datetime.timezone.utc)
def clock(stage):
 elapsed=max(time.monotonic()-START,(datetime.datetime.now(datetime.timezone.utc)-UTC).total_seconds())
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),elapsed=elapsed))+'\n')
 if elapsed>=10800: raise RuntimeError('awake cap')
def dump(p,x): p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def auth():
 prov=json.loads((ROOT/'results/return_anatomy_20261029/PROVENANCE.json').read_text())['files']; out=[]
 for manifest,path in zip(MAN,PATHS):
  for p in [manifest,path]:
   ref=next(x for x in prov if x['path']==str(p)); assert p.stat().st_size==ref['bytes'] and sha(p)==ref['sha256']; out.append(ref)
  entry=next(x for x in json.loads(manifest.read_text())['files'] if x['path'].endswith('/generated/'+path.name))
  assert path.stat().st_size==entry['bytes'] and sha(path)==entry['sha256']
 return out
def load():
 expected=json.loads((ROOT/'results/return_anatomy_20261029/INPUT_COHORTS.json').read_text())['cohorts']; out=[]
 for path,key in zip(PATHS,['92_A_m8','101_screen_UR']):
  rows=[]
  with path.open() as f:
   for line in f:
    x=json.loads(line)
    if (x.get('law')=='m8' and x.get('arm')=='A') if key.startswith('92') else x.get('id')=='UR': rows.append({'trial':x['trial'],'S':x['S']})
  assert [r['trial'] for r in rows]==expected[key]['trials']; assert len({r['trial'] for r in rows})==len(rows)
  out.append(rows[:128])
 return out
def sets(S,opening=OPEN):
 R=[set() for _ in S]; U=[set(range(min(opening[i],len(s)),len(s))) for i,s in enumerate(S)]
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   n=min(len(S[i]),len(S[j])); s=next((k for k in range(n) if S[i][k]!=S[j][k]),n)
   if 0<s<n:
    for t in range(s+1,min(n,s+65)):
     if S[i][t]==S[j][t]: R[i].add(t); R[j].add(t)
 return R,U,[R[i]&U[i] for i in range(len(S))]
def masks(U,E,seed,n=N_MASK):
 rng=np.random.default_rng(seed)
 return [[sorted(map(int,rng.choice(sorted(u),len(e),replace=False))) for u,e in zip(U,E)] for _ in range(n)]
def counts(S,removed):
 c=np.zeros((len(S),83),dtype=np.int64)
 for i,s in enumerate(S):
  for t in range(OPEN[i],len(s)):
   if t not in removed[i]: c[i,s[t]]+=1
 return c
def scalar(c):
 ns=c.sum(axis=1); N=int(ns.sum())
 if N==0 or np.any(ns==0): return None
 total=c.sum(axis=0); b=(83*int(total@total)-N*N)/N
 # Integer-centered cross term: 2*(83*sum pair dot - sum pair n_i*n_j)/N
 sq=int(total@total)-int((c*c).sum()); nprod=N*N-int(ns@ns)
 return [(83*sq-nprod)/N,b]
def pair_oracle(c):
 ns=[int(sum(row)) for row in c]; N=sum(ns)
 if not N or not all(ns): return None
 cross=sum(83*sum(int(c[i,a])*int(c[j,a]) for a in range(83))-ns[i]*ns[j] for i in range(len(ns)) for j in range(i+1,len(ns)))
 total=[sum(int(c[i,a]) for i in range(len(ns))) for a in range(83)]
 return [2*cross/N,(83*sum(x*x for x in total)-N*N)/N]
def score(S,E,ms,verify=False):
 base=counts(S,[set() for _ in S]); target=counts(S,E); b=scalar(base); t=scalar(target)
 if b is None or t is None: return {'status':'undefined'}
 vals=[]
 for m in ms:
  c=counts(S,[set(x) for x in m]); v=scalar(c)
  if v is None: return {'status':'undefined'}
  if verify:
   v2=pair_oracle(c); assert max(abs(a-z) for a,z in zip(v,v2))<1e-10
  vals.append(v)
 if verify:
  for c in [base,target]: assert max(abs(a-z) for a,z in zip(scalar(c),pair_oracle(c)))<1e-10
 a=np.mean(vals,axis=0)-t
 return {'status':'ok','base':b,'target':t,'A':a.tolist(),'ratio':[None if b[i]==0 else float(a[i]/b[i]) for i in range(2)]}
def intervention(S,U,E,seed):
 rng=np.random.default_rng(seed); T=[list(s) for s in S]
 for i in range(len(S)):
  hist=[S[i][j] for j in sorted(U[i])]
  if E[i]:
   for pos,v in zip(sorted(E[i]),rng.choice(hist,len(E[i]),replace=True)): T[i][pos]=int(v)
 return T
def make(row,seed,iseed=None,verify=False):
 S=row['S']; R,U,E=sets(S); ms=masks(U,E,seed)
 return {'trial':row['trial'],'packet_sha':hashlib.sha256(json.dumps(S,separators=(',',':')).encode()).hexdigest(),'opening':OPEN,'R':[sorted(x) for x in R],'U':[sorted(x) for x in U],'E':[sorted(x) for x in E],'masks':ms,'score':score(S,E,ms,verify),'intervention':None if iseed is None else score(intervention(S,U,E,iseed),E,ms,verify),'mask_seed':seed,'intervention_seed':iseed}
def independent_sets(S):
 R=[set() for _ in S]; U=[set(range(OPEN[i],len(x))) for i,x in enumerate(S)]
 for i,j in itertools.combinations(range(len(S)),2):
  n=min(len(S[i]),len(S[j])); mismatch=[t for t in range(n) if S[i][t]!=S[j][t]]
  if not mismatch or mismatch[0]==0: continue
  s=mismatch[0]
  for k in range(1,65):
   t=s+k
   if t<n and S[i][t]==S[j][t]: R[i].add(t); R[j].add(t)
 return R,U,[r&u for r,u in zip(R,U)]
def check(record,row,verify=True):
 # Rebuild the entire record from authenticated arrays, including seeds, sets, masks, and statuses.
 assert sets(row['S'])==independent_sets(row['S'])
 ref=make(row,record['mask_seed'],record['intervention_seed'],verify)
 assert record==ref

def tests():
 # Exhaustive uniform reference distribution and edge domains, using the actual score route.
 u=[set(range(4))]; e=[{0,1}]; combos=list(itertools.combinations(range(4),2)); assert len(combos)==6 and all(sum(p in x for x in combos)==3 for p in range(4))
 rng=np.random.default_rng(42); draws=[tuple(x[0]) for x in masks(u,e,42,24000)]; assert all(abs(draws.count(c)-4000)<220 for c in combos)
 S=[[0,1,2,3,4,5],[0,1,9,3,4,7]]; R,U,E=sets(S,[4,4]); assert R[0]=={3,4} and E[0]=={4} and len(R[0])>len(U[0]-R[0])
 assert masks([set(range(4)),set(range(3))],[set(),set(range(3))],1,3)==[[[],[0,1,2]]]*3
 # zero signed C6 for one message; zero b; unequal lengths and empty rows are explicit.
 c=np.zeros((2,83),dtype=np.int64); c[0,0]=83; c[1,:]=1; assert scalar(c)[0]==0 and abs(pair_oracle(c)[0])<1e-10
 assert scalar(np.zeros((2,83),dtype=np.int64)) is None
 # Full-shaped synthetic route, deterministic serialization and corruption rejection.
 s=[[0]+[(i+7*j)%83 for i in range(1,OPEN[j]+8+j)] for j in range(9)]
 row={'trial':1,'S':s}; rec=make(row,11,12,True); rec=json.loads(json.dumps(rec,allow_nan=False)); check(rec,row)
 for mutate in ['masks','E','opening','score','trial','packet']:
  q=json.loads(json.dumps(rec)); r=json.loads(json.dumps(row))
  if mutate=='masks': q['masks'][0][0]=[999]
  if mutate=='E': q['E'][0]=[999]
  if mutate=='opening': q['opening'][0]+=1
  if mutate=='score': q['score']={'status':'undefined'}
  if mutate=='trial': q['trial']=2
  if mutate=='packet': r['S'][0][-1]=(r['S'][0][-1]+1)%83
  try: check(q,r,False); raise RuntimeError('corruption accepted '+mutate)
  except AssertionError: pass
 assert len({r['trial'] for r in [row]})==1
 return {'uniform_exhaustive_combinations':6,'uniform_seeded_draws':24000,'opening_overlap_old_shortage':True,'empty_all_U':True,'zero_signed_C6':True,'empty_domain':True,'roundtrip_corruptions_rejected':6,'pair_tolerance':1e-10}
def inference(m,u,it,resamples,seed):
 if any(r['score']['status']!='ok' for r in m+u) or any(r['intervention']['status']!='ok' for r in m): return {'status':'undefined'}
 x=np.array([r['score']['A'][0] for r in m]); y=np.array([r['score']['A'][0] for r in u]); z=np.array([r['intervention']['A'][0] for r in m]); d=x-z
 def mw(a,b):return float(mannwhitneyu(a,b,alternative='two-sided',method='asymptotic',use_continuity=True).pvalue)
 def sign(a):
  pos=int((a>0).sum()); neg=int((a<0).sum()); return float(binomtest(pos,pos+neg,.5).pvalue) if pos+neg else 1.0
 p=mw(x,y); q=sign(d); rng=np.random.default_rng(seed); hits=[0,0]; effects=[]
 for _ in range(resamples):
  ii=rng.integers(0,len(x),len(x)); jj=rng.integers(0,len(y),len(y)); xx=x[ii]; yy=y[jj]; dd=d[ii]
  hits[0]+=mw(xx,yy)<.01; hits[1]+=sign(dd)<.01 and np.median(dd)>0
  effects.append([np.median(xx)-np.median(yy),np.median(dd)])
 Ustat=mannwhitneyu(x,y,alternative='two-sided',method='asymptotic').statistic
 return {'status':'ok','n':[len(x),len(y)],'mw_p':p,'sign_p':q,'paired_positive':int((d>0).sum()),'paired_negative':int((d<0).sum()),'paired_zero':int((d==0).sum()),'median_difference':float(np.median(d)),'median_m8_minus_UR':float(np.median(x)-np.median(y)),'rank_biserial':float(2*Ustat/(len(x)*len(y))-1),'detections':[h/resamples for h in hits],'bootstrap_median_intervals':np.quantile(effects,[.025,.975],axis=0).tolist(),'pass':bool(p<.01 and q<.01 and np.median(d)>0 and all(h/resamples>=.8 for h in hits))}
def summaries(rows):
 out={}
 for k,select in [('m8',lambda r:r['score']),('UR',lambda r:r['score']),('intervention',lambda r:r['intervention'])]:
  rr=rows[1] if k=='UR' else rows[0]; scores=[select(r) for r in rr]; good=[s for s in scores if s and s['status']=='ok']
  out[k]={'n':len(rr),'undefined':len(rr)-len(good),'A_quantiles':np.quantile([s['A'] for s in good],[.025,.5,.975],axis=0).tolist() if good else None,'ratio_missing':[sum(s['ratio'][i] is None for s in good) for i in range(2)],'ratio_quantiles':[[float(x) for x in np.quantile([s['ratio'][i] for s in good if s['ratio'][i] is not None],[.025,.5,.975])] if any(s['ratio'][i] is not None for s in good) else None for i in range(2)]}
 return out
def describe(rows):
 return [[{'trial':r['trial'],'raw':[len(x) for x in r['R']],'effective':[len(x) for x in r['E']],'U':[len(x) for x in r['U']],'mean_random_overlap':[sum(len(set(m[i])&set(r['E'][i])) for m in r['masks'])/len(r['masks']) for i in range(9)]} for r in group] for group in rows]
def stage(rows,offset,n,maskbase,intbase,verify=False):
 return [[make(row,maskbase+g*1000+i,intbase+i if g==0 else None,verify) for i,row in enumerate(group[offset:offset+n])] for g,group in enumerate(rows)]
def finalize(records,rows,offset):
 for g in range(2):
  assert len(records[g])==64 and [r['trial'] for r in records[g]]==[r['trial'] for r in rows[g][offset:offset+64]] and len(set(r['trial'] for r in records[g]))==64
  for record,row in zip(records[g],rows[g][offset:offset+64]): check(record,row,True)
def rehearse():
 import tempfile
 s=[[0]+[(i+7*j)%83 for i in range(1,OPEN[j]+4)] for j in range(9)]
 rows=[[{'trial':g*1000+i,'S':s} for i in range(64)] for g in range(2)]
 records=[[make(r,100+i,None) for i,r in enumerate(group)] for group in rows]
 finalize(records,rows,0)
 for mode in ('missing','duplicate'):
  bad=json.loads(json.dumps(records))
  if mode=='missing': bad[0].pop()
  else: bad[0][1]=bad[0][0]
  try: finalize(bad,rows,0); raise RuntimeError('accepted '+mode)
  except AssertionError: pass
 # Exercise both inference decisions and explicit undefined status at full n.
 def fake(v,iv): return {'score':{'status':'ok','A':[v,0], 'ratio':[None,None]},'intervention':{'status':'ok','A':[iv,0], 'ratio':[None,None]}}
 a=[fake(10+i/100,0) for i in range(64)]; b=[fake(i/100,0) for i in range(64)]
 passed=inference(a,b,None,1000,1); stopped=inference(a,a,None,1000,1); a[0]['score']={'status':'undefined'}; undefined=inference(a,b,None,1000,1)
 assert passed['pass'] and not stopped['pass'] and undefined['status']=='undefined'
 with tempfile.TemporaryDirectory(dir=G) as d:
  p=pathlib.Path(d); dump(p/'records.json',records); rebuilt=json.loads((p/'records.json').read_text()); finalize(rebuilt,rows,0); dump(p/'branches.json',{'PASS':passed,'STOP':stopped,'undefined':undefined}); assert json.loads((p/'branches.json').read_text())['undefined']['status']=='undefined'
 return {'full_shape_n_per_cohort':64,'serialized_rebuild_empty_destination':True,'missing_duplicate_rejected':True,'inference_branches':['PASS','STOP','undefined']}
def main():
 clock('before authenticate'); a=auth(); rows=load(); dump(P/'AUTH.json',a); clock('authenticated')
 checks=tests(); checks['rehearsal']=rehearse(); dump(P/'TESTS.json',checks); clock('preflight tests')
 # Freeze includes code, packet manifests, selection, full protocol, and preflight result before scores.
 freeze={'code_sha256':sha(P/'run.py'),'authenticated':a,'tests_sha256':sha(P/'TESTS.json'),'cohort_order_sha256':[hashlib.sha256(json.dumps([r['trial'] for r in x]).encode()).hexdigest() for x in rows], 'opening':OPEN,'pilot':'first 64','main':'indices 64:128','mask_count':200,'seed_scheme':'pilot mask 376010000 + 1000*group + index, intervention 376020000 + index; main 376100000/376110000 analogously','R':'eligible first mismatch 0<s<min length; same-clock s+1..s+64 equality union endpoints','reference':'d=|R intersect U| uniformly without replacement from U, permits overlap R; 200 independent masks','A':'mean random C6 minus targeted C6; b descriptive; ratios signed no epsilon','intervention':'IID replacement at original R_eff from original retained message histogram, fixed sets and masks','gate':'all defined; two-sided tie/continuity asymptotic MW p<.01; exact two-sided sign excluding zero p<.01 and median positive; both 1000 resample detections >=.80','bootstrap':'whole packet, paired intervention together; seed 376030000 pilot and 376200000 main','tolerance':1e-10}
 dump(P/'PROTOCOL.json',freeze); clock('freeze before pilot')
 t=time.monotonic(); pilot=stage(rows,0,64,376010000,376020000); dump(G/'pilot.json',pilot); clock('pilot scores sealed')
 finalize(pilot,rows,0); inf=inference(*pilot,None,1000,376030000); dump(P/'PILOT.json',{'inference':inf,'summary':summaries(pilot),'per_message':describe(pilot)}); elapsed=time.monotonic()-t; clock('pilot finalization one')
 t=time.monotonic(); re=json.loads((G/'pilot.json').read_text()); finalize(re,rows,0); assert inference(*re,None,1000,376030000)==inf; elapsed2=time.monotonic()-t; clock('pilot reconstruction two')
 forecast=2*(elapsed+elapsed2)+1200; remaining=10800-(time.monotonic()-START); decision=inf.get('pass',False) and forecast<remaining
 dump(P/'STAGE_STATUS.json',{'pilot_pass':inf.get('pass',False),'forecast_pass':forecast<remaining,'timings_s':[elapsed,elapsed2],'doubled_forecast_plus_reserve_s':forecast,'remaining_s':remaining,'main_authorized':decision})
 if decision:
  clock('before main'); mainrows=stage(rows,64,64,376100000,376110000); dump(G/'main.json',mainrows); clock('main scores sealed'); finalize(mainrows,rows,64)
  mi=inference(*mainrows,None,2000,376200000); dump(P/'MAIN.json',{'inference':mi,'summary':summaries(mainrows),'per_message':describe(mainrows)})
  clock('main finalization'); auth(); fresh=load(); finalize(json.loads((G/'pilot.json').read_text()),fresh,0); finalize(json.loads((G/'main.json').read_text()),fresh,64)
  assert inference(*mainrows,None,2000,376200000)==mi; clock('independent reconstruction')
 else: auth(); clock('binding pilot stop and reauthentication')
 dump(P/'GENERATED_MANIFEST.json',{'files':[{'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(G.glob('*.json'))]}); clock('checkpoint')
if __name__=='__main__': main()
