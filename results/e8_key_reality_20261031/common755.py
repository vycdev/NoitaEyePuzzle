"""Owned step755 controller; pinned imported scientific routines are unedited."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common754 import *
import numpy as np
from scipy.stats import norm, binom, fisher_exact, spearmanr
D=Path(__file__).resolve().parent; G=D/'generated'; PREV=ROOT/'results/key_selected_return_20261031'
START=datetime.datetime(2026,10,31,1,33,26,tzinfo=datetime.timezone.utc)
os.environ.update(EDIT_NAMESPACE='755000000',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
LANGS=['en','fi']; BINS=['bin1_4','bin5_8','bin9_16','bin17_32','bin33_64']
METRICS=['E8','S2',*BINS,'J',*FLOORS,'joint','C5']
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc); z={'stage':stage,'utc':now.isoformat(),'awake_seconds':(now-START).total_seconds()}
 with (D/'CLOCK.jsonl').open('a') as f:f.write(canon(z)+'\n')
 assert z['awake_seconds']<14400,'hard awake limit';return z
def save(name,z):
 p=D/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(z,sort_keys=True,indent=2,allow_nan=False)+'\n')
def readrows(p):return [json.loads(l) for l in open(p)]
def ledger(**kw):
 p=D/'CONTROL_LEDGER.json';z=json.loads(p.read_text()) if p.exists() else {};z.update(kw);save('CONTROL_LEDGER.json',z);(D/'CONTROL_LEDGER.sha256').write_text(hashlib.sha256(p.read_bytes()).hexdigest()+'\n');return z
def state():
 p=D/'CONTROL_LEDGER.json';assert hashlib.sha256(p.read_bytes()).hexdigest()==(D/'CONTROL_LEDGER.sha256').read_text().strip();return json.loads(p.read_text())
class Server:
 def __init__(self):self.p=subprocess.Popen(['node','--single-threaded','--v8-pool-size=1',str(D/'stream755.cjs')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
 def call(self,q):
  self.p.stdin.write(canon(q)+'\n');self.p.stdin.flush();v=self.p.stdout.readline();assert v,'own Node server stopped';return json.loads(v)
 def close(self):
  self.p.stdin.write('{"mode":"close"}\n');self.p.stdin.flush();self.p.stdin.close();assert self.p.wait(timeout=10)==0
def sources(server,lang,n,base):
 ts=[];t=base
 while len(ts)<n:
  if ('en' if t%9<3 else 'fi')==lang:ts.append(t)
  t+=1
 z=server.call({'mode':'sources','trials':ts});assert all(q['source']['A']==(27 if lang=='en' else 30) for q in z);return z
def keys(server,lang,n,base,arm='K0'):
 return server.call({'mode':'keys','arm':arm,'A':27 if lang=='en' else 30,'trials':list(range(base,base+n))})
def pair_detail(S):
 out=[]
 for i,j in itertools.combinations(range(9),2):
  a,b=S[i],S[j];fork=next((t for t,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)));lags=[g for g in range(1,65) if fork+g<min(len(a),len(b)) and a[fork+g]==b[fork+g]] if 0<fork<min(len(a),len(b)) else []
  runs=[]
  for g in lags:
   if runs and runs[-1][-1]+1==g:runs[-1].append(g)
   else:runs.append([g])
  out.append({'i':i,'j':j,'fork':fork,'lags':lags,'runs':[[r[0],len(r)] for r in runs]})
 return out
def packet(kq,sq,lang,stage,j,i,detail=True):
 k=kq['key'];s=sq['source'];q=dict(trial=755000000+{'pilot':1000000,'rectangle':2000000,'screen':3000000,'spikes':4000000,'held':5000000,'corner':6000000,'tail':7000000}[stage]+(0 if lang=='en' else 250000)+j*64+i,id=k['id'],language=lang,control=False,key=k,pt=s['pt'],key_hash=digest(k),source_hash=digest(s['pt']),book=s['book'],stage=stage,key_index=j,source_index=i,key_trial=kq['trial'],source_trial=sq['trial'])
 q['S']=[codec(k,p) for p in q['pt']];Run.physical_parent(q);r,H=score(q)
 r.update({f:q[f] for f in ['stage','key_index','source_index','key_trial','source_trial','book']});r['object_hash']=digest(q)
 for f,(a,b) in zip(BINS,[(0,4),(4,8),(8,16),(16,32),(32,64)]):r[f]=sum(r['lag_counts'][a:b])
 r['role_seal']=digest([stage,lang,j,i,kq['trial'],sq['trial'],r['key_hash'],r['source_hash']])
 if detail:r['pairs']=pair_detail(q['S'])
 return r,q
def validate(rows,stage=None,shape=None,arm='K0'):
 seen=set()
 for r in rows:
  c=(r['stage'],r['language'],r['key_index'],r['source_index']);assert c not in seen;seen.add(c)
  if stage:assert r['stage']==stage
  if arm:assert r['id']==arm,'spiked/non-K0 row in K0 table'
  assert r['role_seal']==digest([r['stage'],r['language'],r['key_index'],r['source_index'],r['key_trial'],r['source_trial'],r['key_hash'],r['source_hash']])
  assert r['S2']==sum(r['lag_counts'][:32]);assert r['E8']==(sum(r['lag_counts'][:8])/r['S2'] if r['S2'] else None)
  assert r['joint']==all(r['hits'].values());assert r['C5']==A.events(r)['C5'];assert r['M']==r['R']-r['J']
  for f,(a,b) in zip(BINS,[(0,4),(4,8),(8,16),(16,32),(32,64)]):assert r[f]==sum(r['lag_counts'][a:b])
  if 'pairs' in r:assert [sum(g in p['lags'] for p in r['pairs']) for g in range(1,65)]==r['lag_counts']
 if shape:
  nk,ns=shape;assert seen=={(stage,l,j,i) for l in LANGS for j in range(nk) for i in range(ns)}
 return True
def value(r,f):return float(r['hits'][f]) if f in FLOORS else float(r[f]) if r[f] is not None else np.nan
def matrix(rows,lang,f):
 rs=[r for r in rows if r['language']==lang];nk=max(r['key_index'] for r in rs)+1;ns=max(r['source_index'] for r in rs)+1;by={(r['source_index'],r['key_index']):r for r in rs};a=np.array([[value(by[i,j],f) for j in range(nk)] for i in range(ns)]);assert np.isfinite(a).all(),'undefined E8: no imputation';return a
def components(a):
 a=np.asarray(a,float);s,k=a.shape;g=a.mean();rs=a.mean(1);ks=a.mean(0);rawk=float(np.mean((ks-g)**2));raws=float(np.mean((rs-g)**2));rawe=float(np.mean((a-rs[:,None]-ks+g)**2));t=float(np.mean((a-g)**2));v=k/(k-1)*(rawk-rawe/(s-1));u=s/(s-1)*(raws-rawe/(k-1));e=s*k/((s-1)*(k-1))*rawe
 # Nonnegative display shares partition raw total; signed estimates remain available.
 ck=max(0.,v);cs=max(0.,u);ci=max(0.,t-ck-cs);den=ck+cs+ci
 return dict(mean=float(g),total=t,raw=dict(key=rawk,source=raws,interaction=rawe),raw_shares=dict(key=rawk/t if t else 0,source=raws/t if t else 0,interaction=rawe/t if t else 0),signed=dict(key=v,source=u,interaction=e),shares=dict(key=ck/den if den else 0,source=cs/den if den else 0,interaction=ci/den if den else 0),key_SD=math.sqrt(ck))
def variance_interval(a,seed=755900001,reps=499):
 a=np.asarray(a,float);s,k=a.shape;v=components(a)['signed']['key'];rng=np.random.default_rng(seed);w=rng.multinomial(k,np.full(k,1/k),size=reps)/k
 c=a.mean(0);c2=(a*a).mean(0);gm=w@c;rk=w@(c*c)-gm*gm;ri=w@c2-np.mean((w@a.T)**2,axis=1)-w@(c*c)+gm*gm;bs=k/(k-1)*(rk-ri/(s-1));sek=float(np.std(bs,ddof=1));jack=np.array([components(np.delete(a,i,axis=0))['signed']['key'] for i in range(s)]);ses=float(np.sqrt((s-1)/s*np.sum((jack-jack.mean())**2)));se=math.hypot(sek,ses);lo=v-1.959963984540054*se;hi=v+1.959963984540054*se
 return dict(variance=v,se=se,key_bootstrap_se=sek,source_delete1_se=ses,variance95=[lo,hi],SD95=[math.sqrt(max(0,lo)),math.sqrt(max(0,hi))],bootstrap=reps,seed=seed)
def split_reliability(a):
 s,k=a.shape;out=[]
 for ix in itertools.combinations(range(1,s),s//2-1):
  left=[0,*ix];right=[i for i in range(s) if i not in left];x=a[left].mean(0);y=a[right].mean(0);cov=float(np.cov(x,y,ddof=1)[0,1]);cor=float(np.corrcoef(x,y)[0,1]) if np.std(x)>0 and np.std(y)>0 else None;out.append({'left':left,'right':right,'covariance':cov,'correlation':cor})
 cov=float(np.mean([v['covariance'] for v in out]));den=float(np.var(a.mean(0),ddof=1));return {'splits':out,'mean_covariance':cov,'signed_component':components(a)['signed']['key'],'Pearson_reliability_ceiling':math.sqrt(max(0,cov)/den) if den else None,'note':'Pearson attenuation bound under additive uncorrelated random effects; not a universal Spearman theorem'}
def finalizer(z,st):
 assert all(k in st for k in ['controls_done','complete','instrument','logic_repairs','no_value_repairs','formatting_repairs'])
 if not st['controls_done'] or st['logic_repairs']>2 or st['no_value_repairs']>2 or st['formatting_repairs']>3:return 'FAILED_CONTROL'
 if not st['complete']:return 'INCOMPLETE'
 if not st['instrument']:return 'INSTRUMENT_WEAK'
 if z['confirmed']>=2:return 'LATE_TAIL'
 if z['shift']>=.05 and z['p']<.01:return 'LATE_KEYS'
 if z['calibrated'] and z['pooled_SD95'][1]<.03 and z['confirmed']==0:return 'E8_NOT_KEYED'
 if z['shift95'][1]<.05 and z['median95'][1]<.05 and z['confirmed']<2:return 'NO_LATE_KEYS'
 return 'UNCLEAR'
def renderer(z,st):
 return canon({'label':finalizer(z,st),'shift':z['shift'],'shift95':z['shift95'],'p':z['p'],'confirmed':z['confirmed'],'pooled_key_SD95':z['pooled_SD95']})+'\n'
