import os,sys
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
sys.dont_write_bytecode=True
import json,hashlib,time,datetime,math
from pathlib import Path
import numpy as np
from scipy.stats import mannwhitneyu
O=Path(__file__).resolve().parent; G=O/'generated'; L=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results'); OPEN=[24,24,24,5,9,5,20,20,20]
START=datetime.datetime.fromisoformat('2026-10-29T15:07:15+00:00'); CAP=9000
P=[(L/'finite_m_card_s2_20261029','main_packets.jsonl','m8'),(L/'marathon10_20261029','screen_packets.jsonl','UR')]
def clock(s):
 t=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds(); q={'stage':s,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed':t,'remaining':CAP-t}; print(json.dumps(q),flush=True)
 with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(q)+'\n')
 assert t<CAP-1200, 'delivery reserve reached'
def save(n,x): (O/n).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def digest(p):
 b=p.read_bytes(); return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def inputs():
 out={}; pins=[]
 for folder,name,group in P:
  manifest=folder/'GENERATED_MANIFEST.json'; m=json.loads(manifest.read_bytes()); pins.append(digest(manifest)); p=folder/'generated'/name; d=digest(p); row=next(x for x in m['files'] if x['path'].endswith('/generated/'+name)); assert d['bytes']==row['bytes'] and d['sha256']==row['sha256'];pins.append(d)
  rows=[]
  with p.open() as f:
   for line in f:
    q=json.loads(line)
    if (group=='m8' and q.get('law')=='m8' and q.get('arm')=='A') or (group=='UR' and q.get('id')=='UR'): rows.append(q)
  assert len(rows)>=64; out[group]=rows[:192]
 return out,pins
def classes(S):
 R=[set() for _ in S]; E=[set() for _ in S]; opening=[set() for _ in S]; hits=[0]*64; opp=[0]*64
 for i in range(9):
  for j in range(i+1,9):
   limit=min(len(S[i]),len(S[j])); s=next((t for t in range(limit) if S[i][t]!=S[j][t]),limit)
   opening[i].update(range(s));opening[j].update(range(s))
   if not 0<s<limit: continue
   for k in range(1,65):
    t=s+k
    if t>=limit: break
    opp[k-1]+=1;E[i].add(t);E[j].add(t)
    if S[i][t]==S[j][t]:R[i].add(t);R[j].add(t);hits[k-1]+=1
 U=[list(range(OPEN[i],len(s))) for i,s in enumerate(S)]; eff=[sorted(R[i].intersection(U[i])) for i in range(9)]
 return {'R':[sorted(r) for r in R],'U':U,'eff':eff,'oldN':[len(E[i]-R[i]-opening[i]) for i in range(9)],'hits':hits,'opp':opp}
def counts(S,drop=None):
 return np.array([np.bincount([v for t,v in enumerate(s) if t>=OPEN[i] and (drop is None or t not in drop[i])],minlength=83) for i,s in enumerate(S)],dtype=np.int64)
def score(c):
 ns=c.sum(axis=-1); N=ns.sum(axis=-1); assert np.all(N>0),'zero total retained: undefined'
 pooled=c.sum(axis=-2); b=(83*np.square(pooled).sum(axis=-1)-N*N)/N
 cross=np.square(pooled).sum(axis=-1)-np.square(c).sum(axis=(-2,-1)); return b,(83*cross-(N*N-np.square(ns).sum(axis=-1)))/N
def independent(c):
 ns=c.sum(1); N=int(ns.sum()); assert N>0
 b=(83*sum(int(x)**2 for x in c.sum(0))-N*N)/N
 d=c-ns[:,None]/83; cross=sum(float(np.dot(d[i],d[j])) for i in range(9) for j in range(i+1,9))*166/N
 return b,cross
def masks(p,seed):
 rng=np.random.default_rng(seed); return [[rng.choice(p['U'][i],size=len(p['eff'][i]),replace=False).tolist() for i in range(9)] for j in range(200)]
def seed(group,i): return 153000000+(0 if group=='m8' else 10000)+i
def checkm(p,ms):
 for m in ms:
  for i in range(9): assert len(m[i])==len(set(m[i]))==len(p['eff'][i]) and set(m[i])<=set(p['U'][i])
def measure(S,p,ms,ind=False):
 base=counts(S); bc=independent if ind else score; b,c=map(float,bc(base)); br,cr=map(float,bc(counts(S,[set(a) for a in p['eff']]))); cs=[];bs=[]
 for m in ms:
  cc=counts(S,[set(a) for a in m]); x,y=bc(cc);bs.append(float(x));cs.append(float(y))
 a=float(np.mean(cs)-cr); ab=float(np.mean(bs)-br)
 return {'b':b,'C6':c,'b_R':br,'C6_R':cr,'A_C':a,'A_b':ab,'rho':a/c if c!=0 else None,'near_zero':abs(c)<1.0,'control_C6':cs,'control_b':bs}
def edit(S,p,i):
 rng=np.random.default_rng(153030000+i); out=[list(s) for s in S]
 for j in range(9):
  u=p['U'][j]; e=p['eff'][j]
  if e:
   assert u; draws=rng.choice([S[j][t] for t in u],size=len(e),replace=True)
   for t,v in zip(e,draws):out[j][t]=int(v)
 return out
def dist(v):
 a=np.asarray(v,dtype=float);return {'n':len(a),'mean':float(a.mean()),'median':float(np.median(a)),'central95':np.quantile(a,[.025,.975]).tolist()}
def summarize(rows):
 return {k:dist([r[k] for r in rows if r[k] is not None]) for k in ('A_C','A_b','C6','rho')}
def tests(a,b,e,stage):
 av=np.array([x['A_C'] for x in a]);bv=np.array([x['A_C'] for x in b]); ev=np.array([x['A_C'] for x in e]);z=mannwhitneyu(av,bv,alternative='two-sided',method='asymptotic',use_continuity=True);d=av-ev; rng=np.random.default_rng(153050000+(0 if stage=='pilot' else 1)); observed=float(d.mean()); exceed=0
 for _ in range(9999):exceed+=float(np.mean(d*rng.choice([-1,1],len(d))))>=observed-1e-15
 p=(1+exceed)/10000;return {'MW_U':float(z.statistic),'MW_p':float(z.pvalue),'rank_biserial':float(2*z.statistic/(len(av)*len(bv))-1),'m8_minus_UR_mean':float(av.mean()-bv.mean()),'paired_mean':observed,'paired_median':float(np.median(d)),'paired_permutation_p':p,'direction':bool(av.mean()>bv.mean() and observed>0),'pass':bool(z.pvalue<.01 and p<.01 and av.mean()>bv.mean() and observed>0)}
def precheck(groups,pins):
 clock('precheck start'); a=groups['UR'][:16];checks=[]
 for q in a:
  p=classes(q['S']); c=counts(q['S']); b,z=map(float,score(c)); bi,zi=independent(c); v=q['values'];assert abs(b-v['b'])<1e-9 and abs(z-v['C6'])<1e-9 and abs(b-bi)<1e-9 and abs(z-zi)<1e-9
  assert sum(p['hits'][:32])==v['S2']; assert sum(p['opp'][:32])==v['opportunities32']
  for row in v['rows']:
   i,j=row['i'],row['j']; s=row['divergence']; assert [k for k in range(1,33) if s+k<min(len(q['S'][i]),len(q['S'][j])) and q['S'][i][s+k]==q['S'][j][s+k]]==row['distances']
  checks.append({'trial':q['trial'],'b_error':b-v['b'],'C6_error':z-v['C6'],'S2':v['S2']})
 # explicit mask/score fixtures, including an overlap and old-contract shortage
 p={'U':[[0,1],[0],[],[],[],[],[],[],[]],'eff':[[0,1],[],[],[],[],[],[],[],[]]};ms=masks(p,153099999);checkm(p,ms);assert all(set(m[0])=={0,1} and m[1]==[] for m in ms)
 c=np.zeros((9,83),dtype=np.int64);c[0,:]=1;c[1,:]=1;assert abs(float(score(c)[1]))<1e-12
 c=np.zeros((9,83),dtype=np.int64);c[0,0]=1;c[1,1]=1;assert float(score(c)[1])<0;c[1,0]=1;c[1,1]=0;assert float(score(c)[1])>0
 feasibility=[]
 for group in ('m8','UR'):
  for i,q in enumerate(groups[group][:64]):
   p=classes(q['S']);ms=masks(p,seed(group,i));checkm(p,ms);assert sum(len(u)-len(e) for u,e in zip(p['U'],p['eff']))>0
   feasibility.append({'cohort':group,'trial':q['trial'],'k':[len(e) for e in p['eff']],'U':[len(u) for u in p['U']],'opening_overlap':sum(len(r)-len(e) for r,e in zip(p['R'],p['eff'])),'old_shortage':any(len(r)>n for r,n in zip(p['R'],p['oldN']))})
 assert any(x['opening_overlap'] for x in feasibility) and sum(x['old_shortage'] for x in feasibility if x['cohort']=='m8')==3
 save('PRECHECK_PASS.json',{'status':'PRECHECK_PASS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'inputs':pins,'saved_baselines':checks,'profile':'UR saved 32-lag pair distances, opportunities and S2; 16 saved b/C6; tolerance 1e-9','fixtures':['opening overlap in real inputs','k=0','k=|U|','old shortage 3 m8','zero and signed C6','tied masks'],'feasibility':feasibility,'masks_checked':128*200*9,'zero_total':'undefined: abort, no case dropped'})
 clock('precheck sealed')
def runstage(groups,stage):
 clock(stage+' start'); start=time.monotonic(); lo,hi=(0,64) if stage=='pilot' else (64,192); records={'m8':[],'UR':[],'edited':[]}; all_masks=[]
 for group in ('m8','UR'):
  for i in range(lo,hi):
   q=groups[group][i];p=classes(q['S']);ms=masks(p,seed(group,i));checkm(p,ms);all_masks.append({'cohort':group,'trial':q['trial'],'seed':seed(group,i),'masks':ms})
 # seal masks and trial IDs before scoring or aggregation
 path=G/(stage+'_masks.jsonl');path.write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in all_masks));save(stage.upper()+'_SEAL.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'masks':digest(path),'trial_ids':{g:[q['trial'] for q in groups[g][lo:hi]] for g in ('m8','UR')}})
 for group in ('m8','UR'):
  for i in range(lo,hi):
   q=groups[group][i];p=classes(q['S']);ms=all_masks[(0 if group=='m8' else hi-lo)+i-lo]['masks'];v=measure(q['S'],p,ms);v.update(trial=q['trial'],language=q.get('language'));records[group].append(v)
   if group=='m8':
    v=measure(edit(q['S'],p,i),p,ms);v.update(trial=q['trial'],language=q.get('language'));records['edited'].append(v)
 path2=G/(stage+'_scores.json');path2.write_text(json.dumps(records,separators=(',',':'))+'\n');save(stage.upper()+'_SCORES_SEAL.json',digest(path2))
 t=tests(records['m8'],records['UR'],records['edited'],stage);summ={g:summarize(v) for g,v in records.items()};z={'status':('PASS' if t['pass'] else 'TOO WEAK') if stage=='pilot' else ('SYNTHETIC CALIBRATION SUPPORTED' if t['pass'] else 'NOT ESTABLISHED'),'tests':t,'summary':summ,'zero_C6':{g:sum(r['C6']==0 for r in v) for g,v in records.items()},'near_zero_abs_C6_lt_1':{g:sum(r['near_zero'] for r in v) for g,v in records.items()},'seconds':time.monotonic()-start}
 if stage=='main':
  z['strata']={g:{lang:summarize([r for r in v if r['language']==lang]) for lang in ('en','fi') if any(r['language']==lang for r in v)} for g,v in records.items()}
  for g,v in records.items():
   z.setdefault('control_spread',{})[g]={k:dist([float(np.std(r[k],ddof=1)) for r in v]) for k in ('control_C6','control_b')};z['control_spread'][g]['C6_mean_SE']=dist([float(np.std(r['control_C6'],ddof=1)/np.sqrt(200)) for r in v]);z['control_spread'][g]['C6_central95_lower']=dist([float(np.quantile(r['control_C6'],.025)) for r in v]);z['control_spread'][g]['C6_central95_upper']=dist([float(np.quantile(r['control_C6'],.975)) for r in v])
  d=np.array([a['A_C']-b['A_C'] for a,b in zip(records['m8'],records['edited'])]); rng=np.random.default_rng(153060000); boot=[float(rng.choice(d,size=len(d),replace=True).mean()) for _ in range(9999)];z['paired_bootstrap_mean_95']=np.quantile(boot,[.025,.975]).tolist()
  errs=[]
  for group in ('m8','UR'):
   for i in range(lo,lo+8):
    q=groups[group][i];p=classes(q['S']);m=all_masks[(0 if group=='m8' else hi-lo)+i-lo]['masks'];ind=measure(q['S'],p,m,True);old=records[group][i-lo];errs.append(max(abs(ind[k]-old[k]) for k in ('b','C6','b_R','C6_R','A_C','A_b')));assert np.max(np.abs(np.array(ind['control_C6'])-old['control_C6']))<1e-9
  for row in all_masks[:8]:
   idx=next(i for i in range(lo,hi) if groups['m8'][i]['trial']==row['trial']);assert masks(classes(groups['m8'][idx]['S']),row['seed'])==row['masks']
  z['audit']={'independent_packets':16,'controls_per_packet':200,'max_error':max(errs),'seed_replays':8,'cardinality_masks':len(all_masks)*200*9}
 save(stage.upper()+'.json',z);clock(stage+' checkpoint');return z
if __name__=='__main__':
 mode=sys.argv[1];groups,pins=inputs()
 if mode=='precheck':precheck(groups,pins)
 elif mode=='pilot':
  assert json.loads((O/'PRECHECK_PASS.json').read_text())['status']=='PRECHECK_PASS';runstage(groups,'pilot')
 elif mode=='main':
  assert json.loads((O/'PILOT.json').read_text())['status']=='PASS';runstage(groups,'main')
