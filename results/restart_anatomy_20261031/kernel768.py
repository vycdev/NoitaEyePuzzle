"""Consecutive-event restart kernel; no Eye IO."""
from io768 import *
import numpy as np
from scipy.optimize import minimize_scalar,brentq
from scipy.stats import rankdata
TRIO={6,7,8};FRAME={6:1,7:-2,8:0}
def merge(hits):
 groups=collections.defaultdict(list)
 for h in hits:groups[h['i'],h['j'],h['offset']].append(h)
 out=[]
 for (i,j,d),hs in sorted(groups.items()):
  for h in sorted(hs,key=lambda h:(h['start'],h['end'])):
   if out and (out[-1]['i'],out[-1]['j'],out[-1]['offset'])==(i,j,d) and h['start']<out[-1]['end']:
    out[-1]['end']=max(out[-1]['end'],h['end']);out[-1]['windows'].append(h)
   else:out.append(dict(i=i,j=j,offset=d,start=h['start'],end=h['end'],windows=[h]))
 return out
def events(a,b,start=0):
 sides=[]
 for v in [a,b]:
  last={};found=set()
  for t,x in enumerate(v,start):
   if x in last:found.add((last[x],t))
   last[x]=t
  sides.append(found)
 return [dict(p=p,q=q,lag=q-p,consistent=(p,q) in sides[0] and (p,q) in sides[1],side='both' if (p,q) in sides[0]&sides[1] else 'left' if (p,q) in sides[0] else 'right') for p,q in sorted(sides[0]|sides[1])]
def cuts_exact(ev,start,end):
 bad=[(e['p'],e['q']) for e in ev if not e['consistent']];good=[(e['p'],e['q']) for e in ev if e['consistent']]
 if not bad:return dict(e_min=0,c_cross=0,c_cross_max=0,cuts=[],cuts_max=[])
 # DAG of successive cut positions. A transition cannot skip an uncovered conflict.
 nodes=list(range(start,end+1));dp={start:(0,0,0,[],[])}
 for b in nodes[1:]:
  candidates=[]
  for a,(n,lo,hi,path,highpath) in dp.items():
   if a>=b or any(p>=a and q<b for p,q in bad):continue
   add=sum(a<=p<b<=q for p,q in good)
   candidates.append((n+1,lo+add,hi+add,path+[b],highpath+[b]))
  if candidates:
   n=min(x[0] for x in candidates);v=[x for x in candidates if x[0]==n];low=min(v,key=lambda x:(x[1],x[3]));high=max(v,key=lambda x:(x[2],[-z for z in x[4]]));dp[b]=(n,low[1],high[2],low[3],high[4])
 finals=[v for a,v in dp.items() if not any(p>=a for p,q in bad)];n=min(v[0] for v in finals);v=[x for x in finals if x[0]==n];lo=min(v,key=lambda x:(x[1],x[3]));hi=max(v,key=lambda x:(x[2],[-z for z in x[4]]))
 # Independent greedy interval-stabbing cardinality.
 greedy=[]
 for p,q in sorted(bad,key=lambda x:x[1]):
  if not any(p<t<=q for t in greedy):greedy.append(q)
 assert n==len(greedy)
 return dict(e_min=n,c_cross=lo[1],c_cross_max=hi[2],cuts=lo[3],cuts_max=hi[4])
def estimate_mu(observations):
 # Conditional independent-Bernoulli working model. Exact equal-tail inversion
 # of the Poisson-binomial total; not an unconditional interval for correlated events.
 obs=[(b,int(k)) for b,k in observations if b];N=len(obs);K=sum(k for b,k in obs)
 if not N:return dict(mu_hat=None,exact95=[0.,1.],n=0,k=0,b_counts={})
 def nll(mu):
  if mu<=0:return 0. if K==0 else math.inf
  if mu>=1:return 0. if K==N else math.inf
  return -sum(math.log(-math.expm1(b*math.log1p(-mu))) if k else b*math.log1p(-mu) for b,k in obs)
 hat=0. if K==0 else 1. if K==N else float(minimize_scalar(nll,bounds=(1e-12,1-1e-12),method='bounded').x)
 def tails(mu):
  pmf=np.array([1.])
  for b,k in obs:
   p=1-(1-mu)**b;pmf=np.convolve(pmf,[1-p,p])
  return float(pmf[K:].sum()),float(pmf[:K+1].sum())
 low=0. if K==0 else float(brentq(lambda u:tails(u)[0]-.025,0.,1.));high=1. if K==N else float(brentq(lambda u:tails(u)[1]-.025,0.,1.))
 return dict(mu_hat=hat,exact95=[low,high],n=N,k=K,b_counts={str(b):sum(bb==b for bb,k in obs) for b in sorted({b for b,k in obs})})
def analyze(S,hits=None,details=False,mu_interval=False):
 hs=[h for h in (detect(S) if hits is None else hits) if h['i'] in TRIO and h['j'] in TRIO];ms=merge(hs);all_ev=[];observations=[];pieces=[]
 for w in ms:
  # Restart anatomy uses actual merged restart components (>=2 windows).
  # Singleton detector hits contribute no extra windows and no restart events.
  if len(w['windows'])<2:continue
  i,j,d,s,t=(w[k] for k in ['i','j','offset','start','end']);ev=events(S[i][s:t],S[j][s+d:t+d],s);cut=cuts_exact(ev,s,t)
  for e in ev:e.update(i=i,j=j,offset=d,other_p=e['p']+d,other_q=e['q']+d)
  for e in ev:observations.append((sum(e['p']<x<=e['q'] for x in cut['cuts']),not e['consistent']))
  pieces.append(dict(i=i,j=j,offset=d,start=s,end=t,window_count=len(w['windows']),**cut,events=ev));all_ev+=ev
 c=sum(e['consistent'] for e in all_ev);k=len(all_ev)-c
 signatures=collections.defaultdict(list)
 for e in all_ev:
  if e['offset']==FRAME[e['i']]-FRAME[e['j']]:signatures[e['p']+FRAME[e['i']],e['q']+FRAME[e['i']]].append(e)
 odd=[]
 for sig,es in signatures.items():
  conflicts=[e for e in es if not e['consistent']];consistent=[e for e in es if e['consistent']]
  if len(conflicts)==2 and len(consistent)==1:
   common=set([conflicts[0]['i'],conflicts[0]['j']])&set([conflicts[1]['i'],conflicts[1]['j']])
   if len(common)==1:odd.append(dict(frame_p=sig[0],frame_q=sig[1],odd_body=next(iter(common)),records=2))
 overlap=max([max(0,min(a['end'],b['end'])-max(a['start'],b['start'])) for z in merge(hs) for a,b in itertools.combinations(z['windows'],2)]+[0])
 r=dict(X=len(hs)-len(ms),W=sum(len(w['windows'])>=2 for w in ms),merged=len(ms),windows=len(hs),pair_windows={f'{i}/{j}':sum(h['i']==i and h['j']==j for h in hs) for i,j in itertools.combinations(sorted(TRIO),2)},k=k,c=c,rho=k/(k+c) if k+c else None,e_min=sum(w['e_min'] for w in pieces),c_cross=sum(w['c_cross'] for w in pieces),c_cross_max=sum(w['c_cross_max'] for w in pieces),maximum_overlap=overlap,conflict_lags=[e['lag'] for e in all_ev if not e['consistent']],odd_conflict_share=sum(o['records'] for o in odd)/k if k else None)
 if mu_interval:r['mu']=estimate_mu(observations);r['mu_hat']=r['mu']['mu_hat']
 else:
  obs=[(b,k) for b,k in observations if b]
  if not obs:r['mu_hat']=None
  elif all(b==1 for b,k in obs):r['mu_hat']=sum(k for b,k in obs)/len(obs)
  else:
   def ll(u):return -sum(math.log(max(1e-300,1-(1-u)**b)) if k else b*math.log(max(1e-300,1-u)) for b,k in obs)
   r['mu_hat']=float(minimize_scalar(ll,bounds=(0,1),method='bounded').x)
 if details:r.update(merged_windows=pieces,odd_events=odd)
 return r
def auc(a,b):
 # Probability the second sample is larger, with half credit for ties.
 v=list(a)+list(b);r=rankdata(v);return float((r[len(a):].sum()-len(b)*(len(b)+1)/2)/(len(a)*len(b)))
def desc(v):
 v=[x for x in v if x is not None]
 return dict(n=len(v),median=float(np.median(v)) if v else None,central95=[float(x) for x in np.quantile(v,[.025,.975],method='inverted_cdf')] if v else [None,None],mean=float(np.mean(v)) if v else None)
def tables(rs,expected,stage):
 assert len(rs)==expected*len(MACHINES)*len(HYP),(stage,len(rs),expected)
 assert len({(r['index'],r['machine'],r['hypothesis']) for r in rs})==len(rs)
 assert all(r['stage']==stage for r in rs)
 out={}
 for m,h,lang in itertools.product(MACHINES,HYP,['all','en','fi']):
  sub=[r for r in rs if r['machine']==m and r['hypothesis']==h and (lang=='all' or r['language']==lang)];assert len(sub)==(expected if lang=='all' else expected//2)
  z={key:desc([r[key] for r in sub]) for key in ['X','W','windows','merged','k','c','rho','e_min','c_cross','c_cross_max','mu_hat','maximum_overlap','odd_conflict_share']}
  z.update(n=len(sub),X_ge3=sum(r['X']>=3 for r in sub),rho_X_ge3=desc([r['rho'] for r in sub if r['X']>=3]),pair_windows={p:desc([r['pair_windows'][p] for r in sub]) for p in ['6/7','6/8','7/8']},conflict_lags=dict(sorted(collections.Counter(str(g) for r in sub for g in r['conflict_lags']).items(),key=lambda x:int(x[0]))))
  out[f'{m}/{h}/{lang}']=z
 return out
def bounds(table):
 return {m:{h:dict(X=table[f'{m}/{h}/all']['X']['central95'],rho=table[f'{m}/{h}/all']['rho_X_ge3']['central95'],n=table[f'{m}/{h}/all']['rho_X_ge3']['n']) for h in HYP} for m in MACHINES}
def compatibility(bs,eye,active):
 out={}
 for m in MACHINES:
  if m not in active:out[m]=dict(status='NOT_RUN');continue
  v={h:('UNDEFINED' if bs[m][h]['n']<64 else bool(bs[m][h]['X'][0]<=eye['X']<=bs[m][h]['X'][1] and eye['rho'] is not None and bs[m][h]['rho'][0]<=eye['rho']<=bs[m][h]['rho'][1])) for h in HYP}
  cl={name:any(v[h] is True for h in hs) for name,hs in dict(DIFF=['S1','S2','S3','S4'],BOUNDARY=['ISLAND'],NOSTATE=['NS1','NS2'],WHOLESALE=['FM1','FM2'],EXACT=['H0']).items()}
  out[m]=dict(status='RUN',hypotheses=v,classes=cl)
 return out
def finalizer(control,compat):
 if not control['controls_done'] or control['logic_repairs']>2 or control['failed'] or control.get('early_eye_reads',0):return 'FAILED_CONTROL'
 if not control['complete']:return 'INCOMPLETE'
 if not control['active']:return 'UNPOWERED'
 cs=[compat[m]['classes'] for m in control['active']]
 alone=lambda c:c['DIFF'] and not any(c[x] for x in ['BOUNDARY','NOSTATE','WHOLESALE','EXACT'])
 if any(alone(c) for c in cs):return 'BREAK_DIFFERENCE'
 if any(c['BOUNDARY'] and not c['DIFF'] for c in cs) and not any(alone(c) for c in cs):return 'BREAK_BOUNDARY'
 if all(c['NOSTATE'] and not c['DIFF'] and not c['BOUNDARY'] for c in cs):return 'BREAK_NO_STATE'
 if not any(any(c.values()) for c in cs):return 'BREAK_NONE'
 return 'BREAK_AMBIGUOUS'
def eye_guard(control,sealed,reader):
 if not sealed or not control['controls_done'] or not control['complete'] or not control['active'] or control.get('eye_reads',0)!=0 or control['failed']:raise RuntimeError('Eye read forbidden before complete successful seal')
 return reader()
def render(table,label,compat):
 lines=['Label: '+label,'','|Machine|Hypothesis|X median [95%]|rho median [95%]|rho n X>=3|Compatible|','|---|---|---|---|---:|---|']
 for m,h in itertools.product(MACHINES,HYP):
  t=table[f'{m}/{h}/all'];z=compat.get(m,{}).get('hypotheses',{}).get(h,'NOT_RUN');lines.append(f"|{m}|{h}|{t['X']['median']} {t['X']['central95']}|{t['rho_X_ge3']['median']} {t['rho_X_ge3']['central95']}|{t['rho_X_ge3']['n']}|{z}|")
 return '\n'.join(lines)+'\n'
