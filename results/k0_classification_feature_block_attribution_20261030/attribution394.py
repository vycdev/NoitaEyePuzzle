"""Step 394 numerical-only attribution. Never imports feature extraction or raw Eye data."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
import sys,json,pickle,hashlib,time,datetime,shutil
from pathlib import Path
import numpy as np
from scipy.special import logsumexp
import learn394 as L
import solver394 as S
O=Path(__file__).resolve().parent; G=O/'generated'
P=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/discriminator_ceiling_v3_20261029')
TR=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/discriminator_ceiling_v2_20261029/generated/train_with_omissions.pkl')
ARMS=['K0','LF4','LF3','TB3','FA16','SR12','TB3-S90']
def hashfile(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def save(p,x): Path(p).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def stamp(stage):
 q=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),monotonic=time.monotonic())
 with open(O/'CLOCK.jsonl','a') as f:f.write(json.dumps(q)+'\n')
def loadp(p):
 with open(p,'rb') as f:return pickle.load(f)
def dump(p,x):
 with open(p,'wb') as f:pickle.dump(x,f,protocol=4)
def names():return json.loads((P/'FEATURE_SEAL.json').read_text())['features']
def eye():return json.loads((P/'EYE_READ.json').read_text())['full']
def vector(v,n):
 assert isinstance(v,dict) and list(v)==n and len(n)==189 and len(set(n))==189,'named vector/order mismatch'
 x=np.array(list(v.values()),float);assert np.isfinite(x).all();return x
def rows(n):
 assert len(n)==189 and len(set(n))==189
 out=[i for i,s in enumerate(n) if not s.startswith('C.')];all_=list(range(189))
 assert [sum(s.startswith(b+'.') for s in n) for b in 'PTSC']==[54,58,50,27]
 return {s+'/'+b:[i for i in ix if b=='baseline' or not n[i].startswith(b[-1]+'.')] for s,ix in [('out',out),('all',all_)] for b in ['baseline','drop-P','drop-T','drop-S','drop-C']}
def score(model,typ,x):
 z=L.logits(model['model'],x[None,:])[0];p=L.probability(z,model['T']);res={}
 for a,m in typ.items():
  d=float(L.typical_distance(m,x[None,:])[0]); ref=m['reference']; less=int(np.sum(ref<d)); eq=int(np.sum(ref==d)); rank=(less+.5*eq+.5)/(len(ref)+1)
  res[a]=dict(distance=d,typicality=1-rank,less=less,equal=eq,n=len(ref))
 return dict(logits=z.tolist(),probabilities=dict(zip(ARMS,map(float,p))),typicality=res)
def independent(m,X,y):
 Z=np.column_stack((np.ones(len(X)),(X-m['mean'])/m['scale'])); z=Z@m['W']; p=np.exp(z-logsumexp(z,axis=1)[:,None]); grad=np.zeros_like(m['W'])
 for i in range(len(X)):
  e=p[i].copy();e[y[i]]-=1;grad+=np.outer(Z[i],e)
 grad[1:]+=m['penalty']*m['W'][1:]
 return float(np.max(np.abs(grad)))
def cohort(data,groups=None):
 idx=[i for i,q in enumerate(data['meta']) if q['id'] in ARMS and (groups is None or q['trial'] in groups)]
 return data['X'][idx],np.array([ARMS.index(data['meta'][i]['id']) for i in idx]),np.array([data['meta'][i]['trial'] for i in idx])
def fitrow(train,test,cols):
 X,y,g=cohort(train); Q,t,h=cohort(test); X=X[:,cols];Q=Q[:,cols];f=L.folds(g); oof=[]; errors=[]
 for pen in L.PENALTIES:
  z=np.zeros((len(X),7))
  for k in range(4):
   m=S.fit_soft(X[f!=k],y[f!=k],pen);assert independent(m,X[f!=k],y[f!=k])<=1e-8
   z[f==k]=L.logits(m,X[f==k])
  oof.append(z);errors.append(float(np.mean(logsumexp(z,axis=1)-z[np.arange(len(z)),y])))
 ix=int(np.argmin(errors)); z=oof[ix];T=L.temperature(z,y);cross=np.zeros_like(z)
 for k in range(4):cross[f==k]=L.probability(z[f==k],L.temperature(z[f!=k],y[f!=k]))
 m=S.fit_soft(X,y,L.PENALTIES[ix]); grad=independent(m,X,y); assert grad<=1e-8
 typ={a:L.typical_fit(X[y==i],Q[t==i]) for i,a in enumerate(ARMS)}
 probs=L.probability(L.logits(m,Q),T)
 return dict(model=dict(model=m,T=T),typical=typ,cv=dict(losses=errors,penalty=L.PENALTIES[ix],T=T,crosscalibration=L.reliability(y,cross)),test=dict(reliability=L.reliability(t,probs),mean_probabilities={a:dict(zip(ARMS,map(float,probs[t==i].mean(0)))) for i,a in enumerate(ARMS)},K0_independent_mean=dict(zip(ARMS,map(float,L.probability(L.logits(m,test['X'][[i for i,q in enumerate(test['meta']) if q['id']=='K0-independent']][:,cols]),T).mean(0))))),independent_gradient=grad,constant_features=np.flatnonzero(X.std(0)<1e-10).tolist())
def subset(data,groups):return {k:(v[[i for i,q in enumerate(data['meta']) if q['trial'] in groups]] if k=='X' else [q for q in v if q['trial'] in groups] if k=='meta' else None) for k,v in data.items()}
def compare(a,b):
 if isinstance(a,dict):
  assert a.keys()==b.keys();return max([compare(a[k],b[k]) for k in a] or [0])
 if isinstance(a,(list,tuple)):
  assert len(a)==len(b);return max([compare(x,y) for x,y in zip(a,b)] or [0])
 if isinstance(a,np.ndarray):return float(np.max(np.abs(a-b))) if a.size else 0.
 if isinstance(a,(float,np.floating)):return abs(float(a)-float(b))
 assert a==b;return 0.
def clean(x):
 if isinstance(x,dict):return {k:clean(v) for k,v in x.items() if k not in ('certificate',)}
 if isinstance(x,list):return [clean(v) for v in x]
 return x
# Report exporter is finalized before the pilot; the report is deterministic given receipts.
def export(results, path):
 lines=['# K0 classification feature-block attribution — step 394','', 'No readable Eye plaintext appeared. These are descriptive probabilities under the exposed, fitted synthetic mixture; block effects do not establish causal cipher evidence or family posterior odds. No verdict or weight is revised.','', 'New Eye leave-one-message-out vectors: **UNAVAILABLE**; the nine vectors were not saved. No raw Eye input was read.','', '| Set / removed block | K0 probability | Change from refit baseline | K0 typicality | K0 distance | Top / runner-up | Test accuracy | Test ECE |','|---|---:|---:|---:|---:|---:|---:|---:|']
 for key,r in results['rows'].items():
  z=r['eye']; p=z['probabilities']; vals=sorted(p.values(),reverse=True); base=results['rows'][key.split('/')[0]+'/baseline']['eye']['probabilities']['K0'];t=z['typicality']['K0'];rel=r['test']['reliability']
  lines.append(f"| {key} | {p['K0']:.9f} | {p['K0']-base:+.9f} | {t['typicality']:.9f} | {t['distance']:.6f} | {vals[0]/vals[1]:.4f} | {rel['accuracy']:.6f} | {rel['ECE']:.6f} |")
 lines+=['','All seven calibrated probabilities follow in order K0, LF4, LF3, TB3, FA16, SR12, TB3-S90.','','| Set / block | Probabilities |','|---|---|']
 for k,r in results['rows'].items():lines.append('| '+k+' | '+', '.join(f'{r["eye"]["probabilities"][a]:.8f}' for a in ARMS)+' |')
 lines+=['',f"Original saved baseline K0 out/all: {results['original']['out']['probabilities']['K0']:.9f} / {results['original']['all']['probabilities']['K0']:.9f}; typicality {results['original']['out']['typicality']['K0']['typicality']:.9f} / {results['original']['all']['typicality']['K0']['typicality']:.9f}. Differences from the independently refitted baselines are reported in BASELINE.json and reflect numerical refitting, if any.",'','Each row independently uses the original grouped folds, five-penalty summed-loss multinomial selection, train-only scaling, cross-calibration and per-arm shrinkage reference. Out/drop-C is the identity. Full model and test performance receipts, including K0/LF synthetic mean probabilities, feature names, convergence certificates and independent replay, are in RESULTS.json and generated artifacts. Finite reference rank uses (less + 0.5 equal + 0.5)/(n + 1).','', 'All results are conditional on the exposed cohorts, model and feature bank. No new test campaign, key fitting, or recovery-gate credit is claimed.']
 Path(path).write_text('\n'.join(lines)+'\n')
def init():
 stamp('stage0 start'); G.mkdir(exist_ok=True)
 pin=json.loads((P/'INPUT_PIN.json').read_text()); entry=next(x for x in pin['files'] if x['path'].endswith('/train_with_omissions.pkl')); assert hashfile(TR)==entry['sha256']
 manifest=json.loads((P/'GENERATED_MANIFEST.json').read_text()); entries=manifest.get('files',manifest.get('artifacts',[]));
 v2protocol=TR.parents[1]/'PROTOCOL_V2.json'; vp=next(q for q in pin['files'] if q['path']==str(v2protocol));assert hashfile(v2protocol)==vp['sha256']
 files=[TR,v2protocol,P/'EYE_READ.json',P/'generated/final_models.pkl',P/'generated/test_with_omissions.pkl',P/'FEATURE_SEAL.json',P/'PROTOCOL_V3.json',P/'INPUT_PIN.json',P/'FINAL_SEAL.json',P/'GENERATED_MANIFEST.json',P/'solver_v3.py',P/'learn.py']
 receipt=[]
 for p in files:
  sha=hashfile(p);matches=[v for v in entries if v.get('path')==str(p)]
  if p.name in ('final_models.pkl','test_with_omissions.pkl'):assert matches and matches[0]['sha256']==sha,(p,matches)
  receipt.append(dict(path=str(p),bytes=p.stat().st_size,sha256=sha,authenticated='step346 manifest' if matches else 'step346 input pin' if p in (TR,v2protocol) else 'recorded'))
 n=names(); rr=rows(n);save(O/'INPUTS_AND_MATRIX.json',dict(start_utc='2026-10-30T00:43:15Z',owned_paths=[str(O),'notes/K0_CLASSIFICATION_FEATURE_BLOCK_ATTRIBUTION_20261030.md','notes/pending/step394_IDEAS_ROWS.md'],inputs=receipt,features=n,rows={k:[n[i] for i in v] for k,v in rr.items()},reconstruction='none',eye_lomo='UNAVAILABLE'))
 b=loadp(P/'generated/final_models.pkl');e=eye();x=vector(e['features'],n);original={}
 for s in ('out','all'):
  original[s]=score(b['soft'][s],b['typical']['-1'][s],x[rr[s+'/baseline']]);
  for a in ARMS:
   assert abs(original[s]['probabilities'][a]-e['probabilities'][s][a])<=1e-8
   for k in ('typicality','distance') :assert abs(original[s]['typicality'][a][k]-e['typicality'][s][a][k])<=1e-8
 save(O/'BASELINE.json',dict(original=original,max_probability_difference=max(abs(original[s]['probabilities'][a]-e['probabilities'][s][a]) for s in original for a in ARMS),max_typicality_difference=max(abs(original[s]['typicality'][a]['typicality']-e['typicality'][s][a]['typicality']) for s in original for a in ARMS)))
 stamp('stage0 baseline and matrix checkpoint')
def rehearsal():
 stamp('rehearsal start');n=names();rr=rows(n);x={k:float(i) for i,k in enumerate(n)};assert len(vector(x,n))==189
 for fault in (dict(list(x.items())[1:]+list(x.items())[:1]),dict(list(x.items())[:-1]),dict(list(x.items())[:-1]+[(n[0],1)])):
  try:vector(fault,n);raise AssertionError('fault passed')
  except AssertionError as e:assert str(e)=='named vector/order mismatch'
 assert rr['out/baseline']==rr['out/drop-C']
 # Exercise write/reload, semantic verification, sealing and exporter for each row.
 fake={};r=loadp(P/'generated/final_models.pkl');v=vector(x,n)
 for key,cols in rr.items():
  s=key.split('/')[0]; mm=r['soft'][s];t=r['typical']['-1'][s]
  # Synthetic row model with matching dimensions for all five routes.
  mm={'model':{'mean':np.zeros(len(cols)),'scale':np.ones(len(cols)),'W':np.zeros((len(cols)+1,7))},'T':1.};t={a:dict(mean=np.zeros(len(cols)),scale=np.ones(len(cols)),inv=np.eye(len(cols)),reference=np.zeros(64)) for a in ARMS}
  q=dict(model=mm,typical=t,names=[n[i] for i in cols]);p=G/('rehearsal_'+key.replace('/','_')+'.pkl');dump(p,q);q2=loadp(p);assert q2['names']==[n[i] for i in cols];seal=hashfile(p);assert hashfile(p)==seal
  fake[key]=dict(eye=score(mm,t,v[cols]),test=dict(reliability=dict(accuracy=0.,ECE=0.)))
 temp=G/'rehearsal_report.md';export(dict(rows=fake,original={s:fake[s+'/baseline']['eye'] for s in ('out','all')}),temp);before=temp.read_bytes();temp.unlink();export(dict(rows=fake,original={s:fake[s+'/baseline']['eye'] for s in ('out','all')}),temp);assert temp.read_bytes()==before
 # Explicit convergence failure uses the actual solver's iteration cap.
 old=S.MAXITER;S.MAXITER=0
 try:
  try:S.fit_soft(np.array([[0.],[1.],[2.],[3.],[4.],[5.],[6.]]),np.arange(7),1.);raise RuntimeError('convergence fault passed')
  except AssertionError as e:assert str(e)=='Newton iteration cap'
 finally:S.MAXITER=old
 save(O/'REHEARSAL.json',dict(rows=list(rr),write_reload_seal=True,empty_report_rebuild=True,shift_missing_duplicate_faults='rejected',convergence_failure='rejected',identity='out/drop-C',utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 stamp('rehearsal checkpoint')
def pilot():
 stamp('pilot start');train=loadp(TR);test=loadp(P/'generated/test_with_omissions.pkl');tg=sorted(set(q['trial'] for q in train['meta']));vg=sorted(set(q['trial'] for q in test['meta']));
 # first 16 per frozen language group
 def choose(g,n):return [x for lang in (False,True) for x in [v for v in g if (v%9>=3)==lang][:n]]
 tg=choose(tg,16);vg=choose(vg,8);save(O/'PILOT_GROUP_SEAL.json',dict(train=tg,test=vg,selection='first sorted 16/8 per language; excluded development subset'))
 a=subset(train,tg);b=subset(test,vg);cols=rows(names())['all/drop-P'];start=time.monotonic();r=fitrow(a,b,cols);elapsed=time.monotonic()-start
 dump(G/'pilot.pkl',r);r2=loadp(G/'pilot.pkl');assert compare(clean(r),clean(r2))==0
 Q,_,_=cohort(b);Q=Q[:,cols];m=r['model']['model'];z=np.column_stack((np.ones(len(Q)),(Q-m['mean'])/m['scale']))@m['W'];z/=r['model']['T'];z-=np.max(z,axis=1)[:,None];p=np.exp(z);p/=p.sum(axis=1)[:,None];pd=float(np.max(np.abs(p-L.probability(L.logits(m,Q),r['model']['T']))));assert pd<1e-12
 start2=time.monotonic();r3=fitrow(a,b,cols);rebuild=time.monotonic()-start2;delta=compare(clean(r),clean(r3));assert delta<=1e-8
 # 10 fits and full rebuild; double pilot route conservatively scaled by four for 128 groups.
 forecast=2*10*4*(elapsed+rebuild);remaining=10800-(time.time()-datetime.datetime.fromisoformat('2026-10-30T00:43:15+00:00').timestamp());ok=forecast<remaining-600
 save(O/'PILOT.json',dict(seconds=elapsed,rebuild_seconds=rebuild,independent_gradient=r['independent_gradient'],independent_probability_max_delta=pd,rebuild_max_delta=delta,doubled_forecast_seconds=forecast,remaining_seconds=remaining,passed=ok));stamp('pilot checkpoint');assert ok,'forecast exceeds budget'
def runfit():
 stamp('final fit start');assert json.loads((O/'PILOT.json').read_text())['passed'];n=names();train=loadp(TR);test=loadp(P/'generated/test_with_omissions.pkl');rr=rows(n);results={}
 for key,cols in rr.items():
  t=time.monotonic();r=fitrow(train,test,cols);r['names']=[n[i] for i in cols];results[key]=r;dump(G/(key.replace('/','_')+'.pkl'),r);print(key,time.monotonic()-t,flush=True)
 save(O/'MODEL_SEAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),models={k:dict(path=str(G/(k.replace('/','_')+'.pkl')),sha256=hashfile(G/(k.replace('/','_')+'.pkl')),features=v['names']) for k,v in results.items()},eye_vector_scored=False));stamp('all models sealed before vector score')
def finish():
 stamp('score and independent rebuild start');n=names();rr=rows(n);e=eye();x=vector(e['features'],n);train=loadp(TR);test=loadp(P/'generated/test_with_omissions.pkl');seal=json.loads((O/'MODEL_SEAL.json').read_text());out={};errors={};rebuilddir=G/'empty_rebuild';assert not rebuilddir.exists();rebuilddir.mkdir()
 for key,cols in rr.items():
  p=G/(key.replace('/','_')+'.pkl');assert hashfile(p)==seal['models'][key]['sha256'];r=loadp(p);assert r['names']==[n[i] for i in cols];reb=fitrow(train,test,cols);reb['names']=r['names'];d=compare(clean(r),clean(reb));assert d<=1e-8,(key,d);dump(rebuilddir/(p.name),reb)
  sc=score(r['model'],r['typical'],x[cols]);sc2=score(reb['model'],reb['typical'],x[cols]);assert compare(sc,sc2)<=1e-8
  # Independent logits, softmax and explicit distance/rank arithmetic.
  m=r['model']['model'];z=np.r_[1.,(x[cols]-m['mean'])/m['scale']]@m['W'];p2=np.exp(z/r['model']['T']-np.max(z/r['model']['T']));p2/=sum(p2);assert max(abs(p2-np.array(list(sc['probabilities'].values()))))<1e-12
  for a,t in r['typical'].items():
   v=(x[cols]-t['mean'])/t['scale'];dist=float(v@t['inv']@v);ref=t['reference'];rank=(sum(ref<dist)+.5*sum(ref==dist)+.5)/(len(ref)+1);assert abs(dist-sc['typicality'][a]['distance'])<1e-8 and abs(1-rank-sc['typicality'][a]['typicality'])<1e-12
  out[key]=dict(eye=sc,test=r['test'],cv=r['cv'],independent_gradient=r['independent_gradient'],constant_features=[r['names'][i] for i in r['constant_features']],names=r['names']);errors[key]=d;print('rebuild',key,d,flush=True)
 result=dict(original=json.loads((O/'BASELINE.json').read_text())['original'],rows=out,rebuild_max_delta=errors,eye_lomo='UNAVAILABLE');save(O/'RESULTS.json',result);export(result,O/'REPORT.md');export(result,rebuilddir/'REPORT.md');assert (O/'REPORT.md').read_bytes()==(rebuilddir/'REPORT.md').read_bytes();stamp('full rebuild and report checkpoint')
if __name__=='__main__':globals()[sys.argv[1]]()
