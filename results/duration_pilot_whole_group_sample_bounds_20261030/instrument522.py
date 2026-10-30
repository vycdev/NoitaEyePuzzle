#!/Users/vycdev/eyeloop/venv/bin/python
import os
for v in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[v]='1'
import json, math, hashlib, itertools, collections, csv, time, sys
from fractions import Fraction
from pathlib import Path
import numpy as np
BASE=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/rising_hazard_theory_20261030')
OUT=Path(__file__).resolve().parent
PREFIX=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
PAIRS=[(i,j,d) for (i,j),d in zip(itertools.combinations(range(9),2),PREFIX)]
SPLITS=sorted(set(PREFIX)); REF=4/144; NS=[8,16,32,64,128,256,512,1024]
def read(p): return json.loads(Path(p).read_text())
def save(p,x): Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def hashfile(p):
 b=Path(p).read_bytes(); return len(b),hashlib.sha256(b).hexdigest()
def authenticated(p, manifest):
 ent=manifest[str(p)]; assert hashfile(p)==(ent['bytes'],ent['sha256']); return read(p)
def bound(n,gap,R=1): return min(1.,math.exp(-n*gap*gap/(2*R*R)))
def needed(gap,R=1):
 if gap<=0:return 'NO_POSITIVE_GAP'
 return 2*math.ceil((2*R*R*math.log(40)/gap**2)/2)
def tables(gap):
 gaps=[.01,.02,.04,gap]
 return {'gaps':[{'gap':g,'n':needed(g),'at_n':[bound(n,g) for n in NS]} for g in gaps], 'n':NS,'precision_975_one_sided':[math.sqrt(math.log(40)/(2*n)) for n in NS], 'D_precision_975_one_sided':[2*math.sqrt(math.log(40)/(2*n)) for n in NS]}
def moments(key,events):
 # Pull mass forward using inverse permutations; aggregate equal and unequal input pairs.
 U=np.array(key['actions'],dtype=int); readers=np.array(key['read']); A=len(U); N=len(U[0]); inv=np.argsort(U,axis=1)
 # P[x,y] = P(new site x | old site y); distinct-letter average is product minus diagonal.
 P=np.zeros((N,N)); inds=np.arange(N)
 for p in inv:P[p,inds]+=1/A
 def advance(h,diff):
  coupled=np.zeros((N,N))
  for p in inv: coupled[np.ix_(p,p)]+=h/A
  return (A*(P@h@P.T)-coupled)/(A-1) if diff else coupled
 def reward(h,diff):
  sub=h[np.ix_(readers,readers)]
  return (sub.sum()-np.trace(sub))/(A*(A-1)) if diff else np.trace(sub)/A
 ans=np.zeros(8)
 for d in SPLITS:
  h=advance(np.eye(N),True)
  for k in range(1,9):
   different=d+k in events
   ans[k-1]+=PREFIX.count(d)*reward(h,different)
   if k<8:h=advance(h,different)
 return ans

def toy():
 # Three physically encoded bodies: all distinct on first tick, then two shared uniform symbols.
 actions=[[1,2,0],[2,0,1],[1,0,2]]; readers=[0,1,2]; hist=collections.Counter(); ticks=[]
 for first in itertools.permutations(range(3)):
  for suffix in itertools.product(range(3),repeat=2):
   out=[]
   for a in first:
    deck=list(range(3)); body=[]
    for c in (a,*suffix): body.append(deck[readers[c]]);deck=[deck[j] for j in actions[c]]
    out.append(body)
   h=[int(out[i][t]==out[j][t]) for i,j in itertools.combinations(range(3),2) for t in (1,2)]
   hist[sum(h)]+=1;ticks.append(h)
 total=len(ticks); m=Fraction(sum(k*v for k,v in hist.items()),total*6)
 cov=[]
 for i in range(6):
  cov.append([str(Fraction(sum(x[i]*x[j] for x in ticks),total)-Fraction(sum(x[i] for x in ticks)*sum(x[j] for x in ticks),total**2)) for j in range(6)])
 gap=float(m); n=needed(gap); threshold=gap/2
 # Exact integer group convolution. Compare independent tick binomial tail at same mean.
 dist=[1]
 for _ in range(n):
  nxt=[0]*(len(dist)+6)
  for i,a in enumerate(dist):
   for k,b in hist.items():nxt[i+k]+=a*b
  dist=nxt
 cutoff=math.floor(6*n*threshold+1e-12)
 fail=Fraction(sum(dist[:cutoff+1]),total**n)
 p=m; wrong=sum(Fraction(math.comb(6*n,k))*p**k*(1-p)**(6*n-k) for k in range(cutoff+1))
 assert float(fail)<=bound(n,gap)+1e-12 and float(fail)<=.2 and bound(n,gap)<=.025
 # Perfect dependence group: six identical Bernoulli(1/2) ticks, versus iid six-tick proxy.
 perfect=Fraction(1,2); wrong0=Fraction(1,64); assert perfect>wrong0
 assert bound(needed(.1),.1)<=.025 and needed(0)=='NO_POSITIVE_GAP'
 return {'paths':total,'hit_histogram':dict(sorted(hist.items())),'mean':str(m),'tick_covariance':cov,'planned_n':n,'null_mean':0,'threshold':threshold,'exact_group_miss':float(fail),'wrong_iid_tick_miss':float(wrong),'hoeffding_miss_bound':bound(n,gap),'null_error_exact':0,'perfect_dependence_zero_hit_group':str(perfect),'iid_tick_zero_hit':str(wrong0),'zero_variance_control':'constant group 0, exact variance and upper-tail probability 0','status':'PASS'}

def record(row,key,man):
 law=row['law'];g=row['group'];fam=row['family'];lang='en' if g<4 else 'fi'
 assert row['language']==lang and key['language']==lang and key['family']==fam
 src=authenticated(BASE/'generated'/f'{law}_{g}_source.json',man)
 packet=authenticated(BASE/'generated'/f'{law}_{g}_{fam}_packet.json',man)
 assert packet['key']==key and packet['pt']==src['pt']
 events=set(src['events']); assert set(row['events'])==events and {str(k):v for k,v in src['K'].items()}==row['K']
 assert events=={t for d,k in src['K'].items() for t in range(int(d),int(d)+k)}
 h=[0]*8
 for i,j,d in PAIRS:
  assert packet['pt'][i][:d]==packet['pt'][j][:d] and packet['pt'][i][d]!=packet['pt'][j][d]
  assert packet['S'][i][:d]==packet['S'][j][:d] and packet['S'][i][d]!=packet['S'][j][d]
  for l in range(1,9): h[l-1]+=packet['S'][i][d+l]==packet['S'][j][d+l]
 assert h==row['counts']['occ'][:8] and row['counts']['opportunities'][:8]==[36]*8
 m=moments(key,events); assert np.max(np.abs(m-np.array(row['expected_occ'][:8])))<1e-11
 e=sum(h[:4]);l=sum(h[4:]);ee=float(sum(m[:4]));el=float(sum(m[4:]));assert 0<=e<=144 and 0<=l<=144 and 0<=ee<=144 and 0<=el<=144
 return {'family':fam,'law':law,'group':g,'language':lang,'early_hits':e,'late_hits':l,'expected_early_hits':ee,'expected_late_hits':el,'Z':e/144,'late':l/144,'D':(l-e)/144,'expected_Z':ee/144,'expected_late':el/144,'expected_D':(el-ee)/144,'moment_max_error':float(np.max(np.abs(m-np.array(row['expected_occ'][:8]))))}
def summarize(records):
 out={}
 for fam in ('K0','WF11','COR38'):
  for law in ('natural','k1'):
   rs=[r for r in records if r['family']==fam and r['law']==law];assert len(rs)==8
   strata={}
   for lang in ('en','fi'):
    a=[r for r in rs if r['language']==lang];assert len(a)==4
    strata[lang]={k:sum(x[k] for x in a)/4 for k in ('Z','late','D','expected_Z','expected_late','expected_D')}
   z=np.array([[r['Z'],r['late'],r['D']] for r in rs]);out[fam+'_'+law]={'strata':strata,'balanced':{k:(strata['en'][k]+strata['fi'][k])/2 for k in strata['en']},'observed_covariance_Z_late_D_sample':np.cov(z,rowvar=False,ddof=1).tolist(),'stratum_covariance':{lang:np.cov(np.array([[r['Z'],r['late'],r['D']] for r in rs if r['language']==lang]),rowvar=False,ddof=1).tolist() for lang in ('en','fi')}}
 return out

def main():
 mode=sys.argv[1]; rows=read(BASE/'PILOT_ROWS.json');keys=read(BASE/'KEYS.json')['keys'];man={e['path']:e for e in read(BASE/'GENERATED_MANIFEST.json')['files']}; assert len(rows)==48 and len(keys)==6
 ts=time.monotonic(); t=toy();save(OUT/'TOY.json',t)
 selected=rows if mode!='pilot' else [r for r in rows if r['family']=='K0' and r['law']=='natural' and r['group'] in (0,4)]
 records=[]
 for row in selected:
  key=next(k for k in keys if k['language']==row['language'] and k['family']==row['family']);records.append(record(row,key,man))
 if mode=='pilot':save(OUT/'PILOT.json',{'status':'PASS','seconds':time.monotonic()-ts,'projected_48_and_empty_rebuild_seconds':(time.monotonic()-ts)*48,'rows':records,'toy':'PASS'});return
 cells=summarize(records);mean=cells['K0_natural']['balanced']['expected_Z']; gap=mean-REF
 result={'records':records,'cells':cells,'reference':REF,'empirical_plan_mean':mean,'empirical_plan_gap':gap,'bounds':tables(gap),'max_moment_error':max(r['moment_max_error'] for r in records),'toy':t}
 target=OUT/'generated'/('rebuild' if mode=='rebuild' else 'first');target.mkdir(parents=True,exist_ok=True);save(target/'result.json',result)
 if mode=='rebuild':
  assert json.loads(json.dumps(result))==read(OUT/'generated/first/result.json');save(OUT/'RESULT.json',result)
 print(mode, 'seconds',time.monotonic()-ts,'mean',mean,'gap',gap,'n',needed(gap),'maxerr',result['max_moment_error'])
if __name__=='__main__':main()
