#!/Users/vycdev/eyeloop/venv/bin/python
"""Step 509 paired synthetic physical route and reporting; no Eye inputs."""
import os
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[v]='1'
import sys,json,hashlib,time,datetime,subprocess,math,itertools
from pathlib import Path
import numpy as np
from scipy.stats import binom
from law509 import inject,shared
import model509 as m

D=Path(__file__).resolve().parent; G=D/'generated';OLD=Path('/Users/vycdev/code/NoitaEyePuzzle/results/rising_hazard_theory_20261030');START=datetime.datetime(2026,10,30,5,24,5,tzinfo=datetime.timezone.utc)
FAMILIES=('K0','WF11','COR38'); LAWS=('uniform','weighted');BINS=((0,4),(4,8),(8,16),(16,32),(32,64));KEYS=json.loads((OLD/'KEYS.json').read_text())['keys']; NAT=json.loads((OLD/'NATURAL_K.json').read_text())['languages']; PROBS=json.loads((D/'INPUTS.json').read_text())['equal_book_probabilities']

def clk(s):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds(); x={'stage':s,'utc':now.isoformat(),'elapsed_s':elapsed,'remaining_s':10800-elapsed}
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(x)+'\n')
 print(json.dumps(x),flush=True)
 if elapsed>10800:raise TimeoutError('awake limit')
 return x

def canon(x):return (json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def save(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(canon(x))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def plan(seed,lang):
 rng=np.random.default_rng(seed);p=NAT[lang]['equal_book_mixture'];ks={d:int(rng.choice(129,p=p)) for d in m.SPLITS};assert all(v>=1 for v in ks.values());return ks,sorted({t for d,k in ks.items() for t in range(d,d+k)})
def source(seed,lang,law,events):
 A=len(PROBS[lang]);p=PROBS[lang] if law=='weighted' else [1/A]*A;ev=set(events);seq=[[] for _ in range(9)]
 for t in range(max(m.LENGTHS)):
  groups=m.group_ids(t);g=max(groups)+1
  vals=inject(p,g,seed,t) if t in ev else [shared(p,seed,t)]*g
  for i,L in enumerate(m.LENGTHS):
   if t<L:seq[i].append(vals[groups[i]])
 for i,j,d in m.PAIRS:assert seq[i][:d]==seq[j][:d] and seq[i][d]!=seq[j][d]
 return seq

def expected(key,lang,law,events):
 A=len(PROBS[lang]);p=PROBS[lang] if law=='weighted' else [1/A]*A;L=max(m.LENGTHS);ev=set(events);groups=[max(m.group_ids(t))+1 for t in range(L)]; on=[int(t in ev) for t in range(L)]
 s=' '.join(map(str,[A,*p,*key['read'],*(x for a in key['actions'] for x in a),L,*groups,*on]))
 result=subprocess.run([str(G/'moment509')],input=s,text=True,capture_output=True,check=True);vals=[float(x) for x in result.stdout.split()];assert len(vals)==64 and all(-1e-8<=v<=36+1e-8 for v in vals);return vals

def physical_pair(key,pt):
 # Physical encoding with distinct inverse-location implementation and common-input covariance audit.
 out,audit=m.encode_and_audit(key,pt);return out,audit

def pairwise(key,pt):
 U=np.array(key['actions']);r=key['read'];inv=np.argsort(U,axis=1);rows=[]
 for i,j,d in m.PAIRS:
  delta=inv[pt[i][d],U[pt[j][d]]];alive=True;occ=[];risk=[];first=[]
  for ell in range(1,65):
   t=d+ell;a=pt[i][t];b=pt[j][t];hit=bool(delta[r[b]]==r[a]);occ.append(int(hit));risk.append(int(alive));first.append(int(alive and hit));alive &= not hit;delta=inv[a,delta[U[b]]]
  rows.append({'pair':[i,j], 'fork':d,'occ':occ,'risk':risk,'first':first})
 return rows

def reduce_independent(S):
 rows=[]
 for i,j,d in m.PAIRS:
  hits=[int(S[i][d+ell]==S[j][d+ell]) for ell in range(1,65)]; seen=0; risk=[];first=[]
  for hit in hits:risk.append(int(seen==0));first.append(int(seen==0 and hit));seen+=hit
  rows.append({'pair':[i,j],'fork':d,'occ':hits,'risk':risk,'first':first})
 return rows

def summarize(pair):
 arr={name:np.array([x[name] for x in pair],int).sum(axis=0).tolist() for name in ('occ','risk','first')};arr['opportunities']=[len(pair)]*64;return arr

def ratio(a,b):return a/b if b else None

def report_cell(rows):
 out={};o=np.array([r['counts']['occ'] for r in rows]);risk=np.array([r['counts']['risk'] for r in rows]);first=np.array([r['counts']['first'] for r in rows]);pred=np.array([r['expected'] for r in rows]); rr=[]
 for n,(lo,hi) in enumerate(BINS):
  hit=int(o[:,lo:hi].sum());den=len(rows)*36*(hi-lo);fi=int(first[:,lo:hi].sum());rs=int(risk[:,lo:hi].sum());rr.append({'lags':[lo+1,hi],'hits':hit,'opportunities':den,'occupancy':hit/den,'expected_occupancy':float(pred[:,lo:hi].sum()/den),'first':fi,'risk':rs,'hazard':ratio(fi,rs)})
 out['bins']=rr;out['H']=ratio(rr[1]['hazard'],rr[0]['hazard']) if rr[1]['hazard'] is not None and rr[0]['hazard'] else None
 out['groups']=[]
 for j,r in enumerate(rows):
  bins=[]
  for lo,hi in BINS:
   fi=int(first[j,lo:hi].sum());rs=int(risk[j,lo:hi].sum());bins.append({'hits':int(o[j,lo:hi].sum()),'occupancy':float(o[j,lo:hi].sum()/(36*(hi-lo))),'expected':float(pred[j,lo:hi].sum()/(36*(hi-lo))),'first':fi,'risk':rs,'hazard':ratio(fi,rs)})
  s2=int(o[j,:32].sum());out['groups'].append({'id':r['id'],'language':r['language'],'bins':bins,'S2':s2,'expected_S2':float(pred[j,:32].sum()),'E8':ratio(int(o[j,:8].sum()),s2),'H':ratio(bins[1]['hazard'],bins[0]['hazard']) if bins[1]['hazard'] is not None and bins[0]['hazard'] else None})
 out['pooled_S2_per_group']=float(o[:,:32].sum()/len(rows));out['expected_S2_per_group']=float(pred[:,:32].sum()/len(rows));out['pooled_E8']=ratio(int(o[:,:8].sum()),int(o[:,:32].sum()));return out

def flip_p(x):
 # All 2^16 group-level paired swaps; integer contrasts, two-sided.
 x=np.asarray(x,dtype=np.int64);v=np.array([0],dtype=np.int64)
 for z in x:v=np.concatenate((v+z,v-z))
 return float(np.count_nonzero(np.abs(v)>=abs(int(x.sum())))/len(v))
def compare(rows):
 by={(r['family'],r['law'],r['id']):r for r in rows}; ids=sorted(set(r['id'] for r in rows));assert len(ids)==16
 rng=np.random.default_rng(509200000);idx=np.concatenate((rng.integers(0,8,(4000,8)),rng.integers(8,16,(4000,8))),axis=1);out={};pvalues=[]
 for family in FAMILIES:
  a=[by[family,'weighted',i] for i in ids];b=[by[family,'uniform',i] for i in ids]; da=[];ds=[]
  for w,u in zip(a,b):
   z=np.array(w['counts']['occ'])-np.array(u['counts']['occ']);da.append(int(z[4:8].sum()-z[:4].sum()));ds.append(int(z[:32].sum()))
  x=np.array(da);y=np.array(ds);p1=flip_p(x);p2=flip_p(y);pvalues.extend([(family,'delta_shape',p1),(family,'delta_S2',p2)])
  def boot(z,scale):
   v=z[idx].mean(axis=1)/scale;return {'interval95':np.quantile(v,[.025,.975]).tolist(),'undefined':int(np.count_nonzero(~np.isfinite(v)))}
  def arm_boot(rs):
   o=np.array([z['counts']['occ'] for z in rs])[idx].sum(axis=1);rr=np.array([z['counts']['risk'] for z in rs])[idx].sum(axis=1);ff=np.array([z['counts']['first'] for z in rs])[idx].sum(axis=1)
   def frac(n,d):return np.divide(n,d,out=np.full(len(n),np.nan),where=d!=0)
   def ci(v):
    valid=v[np.isfinite(v)];return {'interval95':np.quantile(valid,[.025,.975]).tolist() if len(valid) else None,'undefined':int(len(v)-len(valid))}
   early=frac(ff[:,:4].sum(axis=1),rr[:,:4].sum(axis=1));late=frac(ff[:,4:8].sum(axis=1),rr[:,4:8].sum(axis=1))
   return {'occupancy':[ci(o[:,lo:hi].sum(axis=1)/(16*36*(hi-lo))) for lo,hi in BINS],'S2':ci(o[:,:32].sum(axis=1)/16),'E8':ci(frac(o[:,:8].sum(axis=1),o[:,:32].sum(axis=1))),'H':ci(frac(late,early))}
  out[family]={'weighted':report_cell(a),'uniform':report_cell(b),'bootstrap_weighted':arm_boot(a),'bootstrap_uniform':arm_boot(b),'delta_shape':float(x.mean()/144),'delta_S2':float(y.mean()),'bootstrap_shape':boot(x,144),'bootstrap_S2':boot(y,1),'raw_p_shape':p1,'raw_p_S2':p2}
 order=sorted(pvalues,key=lambda t:t[2]);reject=[]
 for k,(f,n,p) in enumerate(order):
  if p<=.05/(6-k):reject.append([f,n,p])
  else:break
 return {'families':out,'holm_rejections':reject,'verdict':'LETTER_LAW_EFFECT' if reject else 'NO_DETECTED_LETTER_LAW_EFFECT','bootstrap':'4000 shared language-stratified whole-group draws','test':'two-sided exact within-group label swaps, 2^16, Holm over six contrasts'}

def produce(name,ids,langs,base):
 clk(name+'_source_forecasts_start');target=G/base/name;target.mkdir(parents=True,exist_ok=True); cases=[];sourcefiles=[]
 for seed,lang in zip(ids,langs):
  ks,events=plan(seed,lang)
  for law in LAWS:
   pt=source(seed,lang,law,events);sp=target/f'{seed}_{law}_source.json';save(sp,{'id':seed,'language':lang,'law':law,'K':ks,'events':events,'plaintext':pt});sourcefiles.append(str(sp));
   for fam in FAMILIES:
    key=next(k for k in KEYS if k['family']==fam and k['language']==lang);forecast=pairwise(key,pt);ex=expected(key,lang,law,events);f=target/f'{seed}_{law}_{fam}_forecast.json';save(f,{'pathwise':forecast,'expected':ex});cases.append((seed,lang,law,fam,sp,f))
 clk(name+'_forecasts_sealed');save(target/'forecast_seal.json',{'files':{p.name:sha(p) for p in sorted(target.glob('*_forecast.json'))},'sources':{Path(p).name:sha(Path(p)) for p in sourcefiles}})
 rows=[]
 for seed,lang,law,fam,sp,fp in cases:
  key=next(k for k in KEYS if k['family']==fam and k['language']==lang);src=json.loads(sp.read_text());forecast=json.loads(fp.read_text());carrier,audit=physical_pair(key,src['plaintext']);measured=reduce_independent(carrier);assert measured==forecast['pathwise']; counts=summarize(measured)
  cp=target/f'{seed}_{law}_{fam}_carrier.json';mp=target/f'{seed}_{law}_{fam}_measurement.json';save(cp,carrier);save(mp,{'pairwise':measured,'counts':counts,'audit':audit});rows.append({'id':seed,'language':lang,'law':law,'family':fam,'counts':counts,'expected':forecast['expected']})
 save(target/'measurement_seal.json',{'forecasts':sha(target/'forecast_seal.json'),'carriers':{p.name:sha(p) for p in sorted(target.glob('*_carrier.json'))},'measurements':{p.name:sha(p) for p in sorted(target.glob('*_measurement.json'))}});clk(name+'_measurements_sealed');save(target/'rows.json',rows)
 return rows

def main():
 stage=sys.argv[1]
 if stage in ('pilot','main'):
  freeze=json.loads((D/'FREEZE.json').read_text())
  for name,digest in freeze['pins'].items():assert sha(D/name)==digest, 'frozen implementation changed: '+name
  for name,digest in freeze['inherited'].items():assert sha(OLD/name)==digest, 'inherited input changed: '+name
 if stage=='main':assert json.loads((D/'PILOT_GATE.json').read_text())['status']=='PASS', 'pilot gate did not pass'
 if stage=='pilot':rows=produce('pilot',[509000000+i for i in range(4)],['en']*2+['fi']*2,'run');save(D/'PILOT_ROWS.json',rows)
 elif stage=='main':rows=produce('main',[509100000+i for i in range(16)],['en']*8+['fi']*8,'run');save(D/'MAIN_REPORT.json',compare(rows))
 elif stage=='instrument':produce('instrument',[509200100],['en'],'instrument')
 else:raise ValueError(stage)
if __name__=='__main__':main()
