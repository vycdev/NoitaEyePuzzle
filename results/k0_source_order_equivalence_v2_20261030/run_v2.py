import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import json,sys,subprocess,math,time,itertools
from pathlib import Path
import numpy as np
from scipy.stats import t,binomtest,chi2,norm
from scipy.integrate import quad
from scipy.optimize import brentq
from scorer import score
P=Path(__file__).resolve().parent;G=P/'generated';F=G/'factory';(G/'tmp').mkdir(exist_ok=True);(G/'cache').mkdir(exist_ok=True)
def canon(x):return json.dumps(json.loads(json.dumps(x,allow_nan=False)),sort_keys=True,separators=(',',':'))
def save(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def read(p):return [json.loads(x) for x in open(p)]
def ck(stage,**kw):
 from datetime import datetime,timezone
 p=P/'CHECKPOINT.json'; x=json.loads(p.read_text());x.setdefault('stages',[]).append(dict(stage=stage,utc=datetime.now(timezone.utc).isoformat(),**kw));save(p,x)
def trials(n):
 en=[];fi=[];i=569000000
 while len(en)<n//2 or len(fi)<n//2:
  v=en if i%9<3 else fi
  if len(v)<n//2:v.append(i)
  i+=1
 return [v for pair in zip(en,fi) for v in pair]
def generate(jobs,d):
 d.mkdir(parents=True,exist_ok=False);save(d/'jobs.json',jobs);env=os.environ.copy();env.update(NOITA_DATA_ROOT=str(F),EDIT_NAMESPACE='271000000',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'generate.cjs'),str(d/'jobs.json'),str(d/'raw.jsonl')],env=env,check=True)
 return read(d/'raw.jsonl')
def coverage(q):
 bodies=q['pt']; total=0;covered=0; overlaps=0
 for i,j in itertools.combinations(range(9),2):
  a,b=bodies[i][25:],bodies[j][25:]; marks=set()
  words={tuple(b[k:k+16]) for k in range(len(b)-15)}
  for k in range(len(a)-15):
   if tuple(a[k:k+16]) in words:marks.update(range(k,k+16))
  total+=len(a);covered+=len(marks)
  overlaps+=max(0,min(q['starts'][i]+len(a),q['starts'][j]+len(b))-max(q['starts'][i],q['starts'][j]))
 return {'covered':covered,'denominator':total,'source_interval_overlap':overlaps}
def row(q):
 z=score(q); occ=z['occupancy']; opp=z['opportunities'];early=occ[0]/sum(opp[:4]);late=occ[1]/sum(opp[4:8]);z.update(trial=q['trial'],arm=q['arm'],book=q['book']['id'],occupancy_1_4=early,occupancy_5_8=late,late_minus_early=late-early)
 if q['arm']=='INDEP':z['coverage']=coverage(q)
 return z
def control(d):
 old=Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/k0_nat_all_books_transfer_completed_20261030/generated/main');raw=read(old/'raw.jsonl')[:8];expected=read(old/'scores.jsonl')[:8];matches=[]
 for x,y in zip(raw,expected):
  z=score(x);keys=('S2','E8','lag_counts','opportunities','hits','joint','graph');matches.append(canon({k:z[k] for k in keys})==canon({k:y[k] for k in keys}))
 assert len(matches)==8 and all(matches)
 q=generate([{'trial':trials(2)[0],'arms':['NAT','IDENTITY','WSH','LSH','INDEP']}],d)
 a,b=q[:2];same=canon({k:v for k,v in a.items() if k not in ('arm','seed')})==canon({k:v for k,v in b.items() if k not in ('arm','seed')});assert same and q[2]['wordOk'] and q[3]['letterOk'];assert all(x[:25]==y[:25] for x,y in zip(q[0]['pt'],q[4]['pt']))
 out={'expected_first':'8/8 exact scorer; identity exact; both shuffle multisets preserved; INDEP retains openings and approximately zero >=16 run coverage','scorer_matches':matches,'identity':same,'word_multiset':q[2]['wordOk'],'letter_multiset':q[3]['letterOk'],'indep_openings_equal':True,'indep_coverage':coverage(q[4])};save(P/'CONTROL.json',out);return out
def measure(d,ts):
 raw=generate([{'trial':x,'arms':['NAT','WSH','LSH','INDEP']} for x in ts],d);rows=[]
 for i in range(0,len(raw),4):
  q=raw[i:i+4];assert len({canon(x['key']) for x in q})==1;assert len({x['book']['id'] for x in q})==1
  rows.extend(map(row,q))
 save(d/'scores.json',rows);return rows
def power(sd,n,margin):
 if sd==0:return 1.
 df=n-1;crit=t.ppf(.95,df);a=margin*math.sqrt(n)/sd
 return float(quad(lambda v:max(0,2*norm.cdf(a-crit*math.sqrt(v/df))-1)*chi2.pdf(v,df),0,chi2.ppf(1-1e-11,df),epsabs=1e-8)[0])
def pilot(rows):
 out={}
 for arm in ('WSH','LSH','INDEP'):
  x=np.array([r['S2'] for r in rows if r['arm']=='NAT'])-np.array([r['S2'] for r in rows if r['arm']==arm]);sd=float(np.std(x,ddof=1));out[arm]={'mean':float(x.mean()),'sd':sd,'power_n96':power(sd,96,8),'power_n192':power(sd,192,8)}
 n=192 if min(v['power_n96'] for v in out.values())<.8 else 96
 for v in out.values():v['detectable_margin_80pct']=float(brentq(lambda m:power(v['sd'],n,m)-.8,.001,100))
 result={'n_pilot':16,'contrasts':out,'selected_n':n,'selection':'192 if any S2 contrast power below .8 at 96','unpowered_contrasts':[a for a,v in out.items() if power(v['sd'],n,8)<.8]};save(P/'POWER.json',result);return result
MET={'S2':8.,'E8':.03,'occupancy_1_4':.015,'occupancy_5_8':.015,'late_minus_early':.015}
def tables(rows):
 rng=np.random.default_rng(569000001);arms=('NAT','WSH','LSH','INDEP');n=sum(r['arm']=='NAT' for r in rows);ix=rng.integers(0,n,(2000,n));out={'n':n,'arms':{},'contrasts':{},'verdicts':{}}
 for a in arms:
  rs=[r for r in rows if r['arm']==a];v={}
  for k in MET:
   x=np.array([r[k] for r in rs],float);bs=np.median(x[ix],axis=1);v[k]={'median':float(np.median(x)),'median_95_bootstrap':list(map(float,np.quantile(bs,[.025,.975])))}
  v['floors']={k:sum(r['hits'][k] is True for r in rs) for k in rs[0]['hits']};v['joint_true']=sum(r['joint'] is True for r in rs);v['joint_unknown']=sum(r['joint'] is None for r in rs);v['occupancy_rise']=v['late_minus_early']['median']>=.03
  if a=='INDEP':
   cs=[r['coverage'] for r in rs];v['cross_body_coverage']={k:sum(c[k] for c in cs) for k in cs[0]}
  out['arms'][a]=v
 for a in arms[1:]:
  out['contrasts'][a]={}
  for k,margin in MET.items():
   x=np.array([r[k] for r in rows if r['arm']=='NAT'])-np.array([r[k] for r in rows if r['arm']==a]);mean=float(x.mean());sd=float(x.std(ddof=1));se=sd/math.sqrt(n)
   if se:
    ci=[mean-t.ppf(.975,n-1)*se,mean+t.ppf(.975,n-1)*se];p=float(2*t.sf(abs(mean/se),n-1));p1=float(t.sf((mean+margin)/se,n-1));p2=float(t.cdf((mean-margin)/se,n-1))
   else:ci=[mean,mean];p=0. if mean else 1.;p1=0. if mean>-margin else 1.;p2=0. if mean<margin else 1.
   pos=int(sum(x>0));neg=int(sum(x<0));sg=float(binomtest(pos,pos+neg,.5).pvalue) if pos+neg else 1.
   out['contrasts'][a][k]={'mean':mean,'ci95':list(map(float,ci)),'paired_t_p':p,'sign_p':sg,'positive':pos,'negative':neg,'tost_p':max(p1,p2),'equivalent':max(p1,p2)<.05}
 for k,margin in MET.items():
  z=[out['contrasts'][a][k] for a in ('WSH','LSH')];out['verdicts'][k]='ORDER_IRRELEVANT' if all(x['equivalent'] for x in z) else 'ORDER_MATTERS' if any(x['paired_t_p']<.05 and abs(x['mean'])>margin for x in z) else 'UNRESOLVED'
 z=out['contrasts']['INDEP']['S2'];out['verdicts']['inheritance']='INHERITANCE_CARRIES_S2' if z['mean']>=15 and z['paired_t_p']<.01 else 'INHERITANCE_NOT_NEEDED' if z['equivalent'] else 'UNRESOLVED'
 return out
if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='control':print(control(G/'control'));ck('control')
 elif mode=='pilot':
  rows=measure(G/'pilot',trials(16));print(pilot(rows));ck('power')
 elif mode=='main':
  n=json.loads((P/'POWER.json').read_text())['selected_n'];rows=json.loads((G/'pilot/scores.json').read_text())+measure(G/'main',trials(n)[16:]);save(G/'all_scores.json',rows);z=tables(rows);save(P/'TABLES.json',z);ck('main',n=n);print(z['verdicts'])
 elif mode=='replay':
  n=json.loads((P/'POWER.json').read_text())['selected_n'];rows=measure(G/'rebuild',trials(n));original=json.loads((G/'all_scores.json').read_text());sc=canon(rows)==canon(original);tb=canon(tables(rows))==canon(json.loads((P/'TABLES.json').read_text()));assert sc and tb;save(P/'REPLAY.json',{'score_rows_equal':sc,'tables_equal':tb,'rows':len(rows),'groups':n});ck('replay');print('replay passed')
