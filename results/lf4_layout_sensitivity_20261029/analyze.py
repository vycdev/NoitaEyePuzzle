import sys,json,collections,math,statistics,hashlib,subprocess,itertools,os
from pathlib import Path
from fractions import Fraction
from scipy.stats import binom
import numpy as np
import counts,floors
P=Path(__file__).resolve().parent
CELLS=['baseline','length','depth','both']; IDS=['LF4','K0']
def evaluate(path,n,ns):
 subprocess.run(['node',str(P/'validate.cjs'),str(path),str(n),str(ns)],check=True)
 rows=[json.loads(s) for s in Path(path).read_text().splitlines()]; output=[]
 for row in rows:
  S=row['S']; h=row.get('H')
  if h is None:
   proc=subprocess.run(['node',str(P/'detect_one.cjs')],input=json.dumps(S),text=True,capture_output=True,check=True);h=json.loads(proc.stdout)
  z=counts.check(S);f=floors.evaluate(S,h)
  opening=[max((next((k for k,(x,y) in enumerate(zip(S[i],S[j])) if x!=y),min(len(S[i]),len(S[j]))) for j in range(9) if j!=i),default=0) for i in range(9)]
  sc=floors.scalars(S,opening)
  output.append({k:row[k] for k in ['index','trial','cell','truth','null','language','book','lengths','depths','draw']}|{'measure':z,'floors':f,'scalars':sc,'opens':opening,'templates_AE':{str(t): ('out_of_range' if t[2]+t[4]>len(S[t[0]]) or t[3]+t[4]>len(S[t[1]]) else 'present' if any((h0['i'],h0['j'],h0['start'],h0['other_start'],h0['length'])==t for h0 in h) else 'absent') for t in sorted(floors.AE)}})
 verify_scores(rows,output)
 return output
def verify_scores(rows,scores):
 assert len(rows)==len(scores)
 for row,score in zip(rows,scores):
  h,o,r,e,t=counts.recount(row['S']);z=score['measure']
  assert (h,o,r,e,t)==(z['lag_counts'],z['opportunities'],z['run_histogram'],z['eligibility'],z['templates']) and z==counts.measure(row['S']), 'count corruption'
def sign(v):
 nplus=sum(x>0 for x in v if x is not None);nminus=sum(x<0 for x in v if x is not None);ties=sum(x==0 for x in v if x is not None);missing=sum(x is None for x in v);n=nplus+nminus
 p=min(1.,2*sum(math.comb(n,k) for k in range(min(nplus,nminus)+1))/2**n) if n else 1.
 return {'plus':nplus,'minus':nminus,'ties':ties,'missing':missing,'p':p,'floor':min(1.,2/2**n)}
def gaps(data):
 by={(x['index'],x['cell'],x['truth']):x for x in data if not x['null']};out={}
 for i in sorted({x['index'] for x in data}):
  out[i]={}
  for c in CELLS:
   a=by[i,c,'K0']['measure']['E8'];b=by[i,c,'LF4']['measure']['E8'];out[i][c]=Fraction(*a)-Fraction(*b) if a and b else None
 return out
def contrasts(g):
 return {c:[(v[c]-v['baseline'] if v[c] is not None and v['baseline'] is not None else None) for v in g.values()] for c in ['length','depth','both']}
def power(vals):
 finite=[float(x) for x in vals if x is not None]; median=statistics.median(finite) if finite else 0; missing=1-len(finite)/len(vals);result={}
 for delta in [.1,-.1]:
  residual=[x-median+delta for x in finite];pplus=sum(x>0 for x in residual)/len(vals);pminus=sum(x<0 for x in residual)/len(vals);pother=1-pplus-pminus
  power=0.
  for n in range(33):
   pn=binom.pmf(n,32,1-pother)
   if not n or not 1-pother:continue
   pp=pplus/(1-pother)
   power+=pn*sum(binom.pmf(k,n,pp) for k in range(n+1) if sign([1]*k+[-1]*(n-k))['p']<=.025+1e-15)
  result[str(delta)]={'power':power,'p_plus':pplus,'p_minus':pminus,'p_tie_or_missing':pother,'missing':missing,'pilot_ties':sum(x==0 for x in residual),'n32_attainable_floor':2/2**32}
 return result

def summary(data,stage):
 g=gaps(data);d=contrasts(g); s={k:sign(v) for k,v in d.items()};ordered=sorted(['length','depth'],key=lambda k:s[k]['p']);s[ordered[0]]['holm']=min(1,2*s[ordered[0]]['p']);s[ordered[1]]['holm']=max(s[ordered[0]]['holm'],s[ordered[1]]['p'])
 def means(v):
  v=[float(x) for x in v if x is not None];return sum(v)/len(v) if v else None
 cells={}
 for c in CELLS:
  cells[c]={'gap_mean':means([x[c] for x in g.values()]),'gap_median':statistics.median([float(x[c]) for x in g.values() if x[c] is not None]) if any(x[c] is not None for x in g.values()) else None,'arms':{}}
  for id in IDS:
   for isnull in [False,True]:
    v=[x for x in data if x['cell']==c and x['truth']==id and x['null']==isnull]
    cells[c]['arms'][id+('_null' if isnull else '')]={'n':len(v),'S2':sum(x['measure']['S2'] for x in v),'opportunities':sum(sum(x['measure']['opportunities'][:32]) for x in v),'floors':{k:sum(x['floors']['hits'][k] for x in v) for k in floors.LIMIT},'joint':sum(x['floors']['joint'] for x in v),'doubles':sum(x['scalars']['doubles'] for x in v)}
 result={'stage':stage,'groups':len(g),'cells':cells,'contrasts':s,'group_gaps':{str(i):{k:str(x) if x is not None else None for k,x in v.items()} for i,v in g.items()}}
 if stage=='pilot':result['power']={k:power(d[k]) for k in ['length','depth']};result['pilot_pass']=all(t['power']>=.8 for k in result['power'].values() for t in k.values())
 if stage=='main':
  rng=np.random.default_rng(348100000);boot={c:[] for c in CELLS};dv={c:[] for c in d}; n=len(g); G=list(g.values())
  for _ in range(2000):
   ix=rng.integers(0,n,n)
   for c in CELLS:boot[c].append(means([G[j][c] for j in ix]))
   for c in d:dv[c].append(means([d[c][j] for j in ix]))
  result['bootstrap_mean_95']={k:list(map(float,np.quantile([x for x in v if x is not None],[.025,.975]))) for k,v in (boot|{f'change_{k}':v for k,v in dv.items()}).items()}
  result['verdict']='LAYOUT_SENSITIVE' if any(s[c]['holm']<=.05 for c in ['length','depth']) else 'NOT_ESTABLISHED'
 return result
if __name__=='__main__':
 stage,n,ns=sys.argv[1:];n=int(n);ns=int(ns);gen=Path(os.environ.get('LAYOUT_GEN',P/'generated'));src=gen/f'{stage}.jsonl';data=evaluate(src,n,ns);(gen/f'{stage}_scores.json').write_text(json.dumps(data,sort_keys=True,indent=2)+'\n');dst=Path(os.environ.get('LAYOUT_SUMMARY',P));(dst/f'{stage.upper()}.json').write_text(json.dumps(summary(data,stage),sort_keys=True,indent=2)+'\n')
