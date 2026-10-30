"""Fixed-support descriptive summaries and whole-block resampling."""
import itertools, math
from collections import defaultdict
import numpy as np
from scipy.stats import rankdata

def join(rows):
 out={}
 for r in rows:
  key=(r['trial'],r['id'])
  if key in out:raise ValueError('duplicate')
  out[key]=r
 p={t:r for (t,a),r in out.items() if a=='K0'};q={t:r for (t,a),r in out.items() if a=='R_8_0'}
 if not set(q)<=set(p):raise ValueError('missing paired K0')
 for t in q:
  if any(p[t][k]!=q[t][k] for k in ('language','book','source_hash')):raise ValueError('mismatched block')
 return p,q

def rho(x,y):
 if len(x)<2:return None
 a=rankdata(x);b=rankdata(y);a-=a.mean();b-=b.mean();d=float(np.sqrt(a@a*(b@b)))
 return float(a@b/d) if d else None

def ratio(a,b):return float(a/b) if b else None

def describe(rows):
 n=len(rows); j=np.array([r['J'] for r in rows]);s=np.array([r['S2'] for r in rows]); flags={k:np.array([r[k] for r in rows],dtype=bool) for k in ('G','band','early','next','C')};out={'n':n,'rho':rho(j,s),'H':{}}
 for name,m in [('low',j<111),('high',j>=111)]:
  h={'n':int(m.sum()),'corner':int((m&flags['C']).sum()),'band':int((m&flags['band']).sum())}
  h['corner_rate']=ratio(h['corner'],h['n']);h['band_rate']=ratio(h['band'],h['n'])
  x=sorted(s[m].tolist()); h['S2_quantiles']=[x[max(0,math.ceil(p*len(x))-1)] if x else None for p in (.025,.5,.975)]
  h['S2_ranges']=[sum(v<45 for v in x),sum(45<=v<=95 for v in x),sum(v>95 for v in x)]
  mg=m&flags['G'];ng=int(mg.sum());h['within_G']={'n':ng,'corner':int((mg&flags['C']).sum()),'band':int((mg&flags['band']).sum())}
  for k in ('corner','band'):h['within_G'][k+'_rate']=ratio(h['within_G'][k],ng)
  h['truth']={''.join(map(str,bits)):int(np.count_nonzero(m & np.logical_and.reduce([flags[k] if v else ~flags[k] for k,v in zip(('G','band','early','next'),bits)]))) for bits in itertools.product((0,1),repeat=4)}
  out['H'][name]=h
 for k in ('corner','band'):
  lo=out['H']['low'];hi=out['H']['high'];out[k+'_2x2']=[[lo[k],lo['n']-lo[k]],[hi[k],hi['n']-hi[k]]]
  out[k+'_high_minus_low']=None if lo[k+'_rate'] is None or hi[k+'_rate'] is None else hi[k+'_rate']-lo[k+'_rate']
 return out

def metrics(rows):
 j=np.array([r['J'] for r in rows]); s=np.array([r['S2'] for r in rows]); g=np.array([r['G'] for r in rows],bool); c=np.array([r['C'] for r in rows],bool); band=np.array([r['band'] for r in rows],bool)
 out={'rho':rho(j,s)}
 for name,m in [('low',j<111),('high',j>=111)]:
  for k,v in [('corner',c),('band',band)]:
   out[name+'_'+k+'_rate']=ratio(int((m&v).sum()),int(m.sum()))
   out[name+'_within_G_'+k+'_rate']=ratio(int((m&g&v).sum()),int((m&g).sum()))
 for k in ('corner','band'):
  a=out['high_'+k+'_rate'];b=out['low_'+k+'_rate'];out[k+'_high_minus_low']=a-b if a is not None and b is not None else None
 return out

def intervals(draws):
 out={}
 for k,vals in draws.items():
  valid=sorted(v for v in vals if v is not None)
  out[k]={'interval':[valid[max(0,math.ceil(p*len(valid))-1)] if valid else None for p in (.025,.975)],'undefined':len(vals)-len(valid),'draws':len(vals)}
 return out

def bootstrap(p,q,reps=2000,seed=71920261030):
 # One draw per source block. Role membership partitions the baseline strata.
 groups=defaultdict(list)
 for t,r in p.items():groups[(r['language'],r['book'],t in q)].append(t)
 rng=np.random.default_rng(seed);dest=defaultdict(list)
 for _ in range(reps):
  ids=[]
  for key in sorted(groups):
   a=sorted(groups[key]);ids.extend(a[i] for i in rng.integers(0,len(a),size=len(a)))
  common=[t for t in ids if t in q]
  populations={'K0_full':[p[t] for t in ids],'K0_common_R_8_0':[p[t] for t in common],'R_8_0_full':[q[t] for t in common]}
  for scope in ('all','en','fi'):
   m={name:metrics([r for r in rs if scope=='all' or r['language']==scope]) for name,rs in populations.items()}
   for name,vals in m.items():
    for k,v in vals.items():dest[(name,scope,k)].append(v)
   for k in m['R_8_0_full']:
    a=m['R_8_0_full'][k];b=m['K0_common_R_8_0'][k];dest[('paired_R80_minus_K0',scope,k)].append(a-b if a is not None and b is not None else None)
 return {'/'.join(k):v for k,v in intervals(dest).items()}

def render(summary):
 out=['|Population|Scope|n|rho|Low J: corner / band / n|High J: corner / band / n|','|---|---|---:|---:|---|---|']
 for name,scope,d in summary:
  fmt=lambda x:'undefined' if x is None else f'{x:.6f}'
  a=d['H']['low'];b=d['H']['high'];out.append(f"|{name}|{scope}|{d['n']}|{fmt(d['rho'])}|{a['corner']} / {a['band']} / {a['n']}|{b['corner']} / {b['band']} / {b['n']}|")
 return '\n'.join(out)+'\n'
