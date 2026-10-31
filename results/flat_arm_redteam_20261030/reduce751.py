"""All table/reducer/finalizer/renderer consumers, used on serialized fixtures and rows."""
from audit751 import *
import numpy as np
from scipy.stats import binom,spearmanr
EVENTS=['joint','C5','C5_b','C5B10','C5B15','C5B25','TRIPLE','E','runs13','b_above125904']
SCALARS=['total','removed_total','total64','removed_total64','S2','E8','R','J','M','mean_class','classes_above5','b','Omega','Lmax']
def augment(r):
 r=r.copy();r['C5']=bool(r.get('C5',r.get('group_corner')));r['C5_b']=r['C5'] and r['b']>=110.904
 for w in [10,15,25]:r['C5B'+str(w)]=r['C5'] and abs(r['b']-110.904)<=w
 r['TRIPLE']=r['C5B15'] and r.get('total',math.inf)<=150;r['b_above125904']=r['b']>125.904
 if 'raw' in r:
  r['O']=sum(r['raw'][1:11:2]);r['V']=sum(r['raw'][:11:2]);r['Omega']=r['O']/(r['O']+r['V']) if r['O']+r['V'] else None
 if 'mean_class' not in r:r['mean_class']=r['R']/r['J'] if r['J'] else None
 if 'classes_above5' not in r and 'sizes' in r:r['classes_above5']=sum(s>5 for s in r['sizes'])
 r['E']=r.get('E',r['C5'] and r['R']>=363 and r['J']>=111 and r['M']>=252)
 r['runs13']=r.get('runs13',r.get('run13',False));return r

def quant(v,p):
 v=sorted(x for x in v if x is not None);return v[min(len(v)-1,max(0,math.ceil(p*len(v))-1))] if v else None

def describe(v):
 a=sorted(x for x in v if x is not None);n=len(a)
 if not n:return dict(n=0,undefined=len(v),mean=None,median=None,median95=[None,None],central95=[None,None])
 k=int(binom.ppf(.025,n,.5));lo=a[k-1] if k else None;hi=a[n-k] if k else None
 return dict(n=n,undefined=len(v)-n,mean=statistics.mean(a),median=statistics.median(a),median95=[lo,hi],central95=[quant(a,.025),quant(a,.975)])

def omega(v):
 good=[r for r in v if r.get('Omega') is not None];n=len(good);le=sum(r['O']*11<=5*(r['O']+r['V']) for r in good);ge=sum(r['O']*11>=5*(r['O']+r['V']) for r in good);p=min(1.,2*(1+min(le,ge))/(n+1)) if n else None
 return dict(n=n,undefined=len(v)-n,lower=le,upper=ge,p=p,OUT=n>=1024 and p<=.002)

def group_summary(v):
 out={'n':len(v),'events':{f:event([bool(r[f]) for r in v]) for f in EVENTS if all(f in r for r in v)},'scalar':{f:describe([r.get(f) for r in v]) for f in SCALARS},'Omega_rule':omega(v)}
 if all('occupancy' in r for r in v):out['occupancy']=[describe([r['occupancy'][i] for r in v]) for i in range(5)]
 if all('hits' in r for r in v):out['floors']={f:event([r['hits'][f] for r in v]) for f in FLOORS}
 if all('lag_counts' in r for r in v):out['bin_counts']=[describe([sum(r['lag_counts'][a:b]) for r in v]) for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]]
 if all('b' in r and 'total' in r for r in v):
  out['spearman']={f:float(spearmanr([r['total'] for r in v],[r[f] for r in v]).statistic) if len(set(r[f] for r in v if r[f] is not None))>1 else None for f in ['b','E8','S2'] if all(r[f] is not None for r in v)}
  for field,target in [('total',132),('total64',564)]:
   n=len(v);out[field+'_Eye_placement']=dict(lower=(1+sum(r[field]<=target for r in v))/(n+1),upper=(1+sum(r[field]>=target for r in v))/(n+1))
 if all('R'in r for r in v):
  c=[r for r in v if r['C5']];out['within_C5']={f:describe([r[f] for r in c]) for f in ['R','J','M']};out['within_C5_overshoot']={f:event([r[f]>=target for r in c]) if c else None for f,target in [('R',363),('J',111),('M',252)]}
 return out

def join(rs,a,b):
 by={(r['trial'],r['id']):r for r in rs};ts=sorted(set(t for t,arm in by if arm==a)&set(t for t,arm in by if arm==b));return [by[t,a] for t in ts],[by[t,b] for t in ts]
def compare(rs,a,b):
 av,bv=join(rs,a,b);n=len(av)
 if not n:return None
 out={'n':n,'events':{f:paired([r[f] for r in av],[r[f] for r in bv]) for f in ['C5','C5B15','TRIPLE','E']},'paired_J':describe([x['J']-y['J'] for x,y in zip(av,bv)]),'hold_lower95':hold([r['C5'] for r in av],[r['C5'] for r in bv])}
 out['total_above']=paired([x['total']>y['total'] for x,y in zip(av,bv)],[x['total']<y['total'] for x,y in zip(av,bv)])
 cells={}
 for x,y in itertools.product([False,True],repeat=2):
  pairs=[(r,s) for r,s in zip(av,bv) if (45<=r['S2']<=95)==x and (45<=s['S2']<=95)==y];cells[str(int(x))+str(int(y))]={'n':len(pairs),'C5_discordance':paired([r['C5'] for r,s in pairs],[s['C5'] for r,s in pairs])}
 out['common_band_2x2']=cells;return out

def tables(rs,archive=False):
 rs=[augment(r) for r in rs];out={'groups':{},'comparisons':{}}
 for arm in sorted({r['id'] for r in rs}):
  for lang in ['all','en','fi']:
   v=[r for r in rs if r['id']==arm and (lang=='all' or r['language']==lang)]
   if v:out['groups'][arm+'/'+lang]=group_summary(v)
 for a in sorted({r['id'] for r in rs}):
  if a=='K0' or a.endswith('_NULL'):continue
  for b in ['K0',a+'_NULL']:
   for lang in ['all','en','fi']:
    sub=rs if lang=='all' else [r for r in rs if r['language']==lang];z=compare(sub,a,b)
    if z:out['comparisons'][a+':'+b+'/'+lang]=z
 return out

def bootstrap(rs,seed=751090000,reps=2000):
 rs=[augment(r) for r in rs];trials=sorted({r['trial'] for r in rs});by={(r['trial'],r['id']):r for r in rs};arms=sorted({r['id'] for r in rs});rng=np.random.default_rng(seed);out={};index={t:i for i,t in enumerate(trials)}
 strata=collections.defaultdict(list)
 for t in trials:strata[(t%9,tuple(a for a in arms if (t,a) in by))].append(t)
 plan=[(ts,rng.integers(0,len(ts),size=(reps,len(ts)))) for ts in strata.values()]
 for arm in arms:
  blocks=[np.asarray([index[t] for t in ts],dtype=np.int64)[ix] for ts,ix in plan if (ts[0],arm) in by];draws=np.concatenate(blocks,axis=1);metrics={};fields=SCALARS+['C5','C5B15','TRIPLE','E']
  for f in fields:
   values=np.asarray([float(by[t,arm][f]) if (t,arm) in by and by[t,arm].get(f) is not None else np.nan for t in trials]);samples=values[draws]
   stats=np.nanmean(samples,axis=1) if f in ['total','removed_total','total64','removed_total64','C5','C5B15','TRIPLE','E'] else np.nanmedian(samples,axis=1)
   finite=sorted(float(v) for v in stats if math.isfinite(v));metrics[f]=[quant(finite,.025),quant(finite,.975)]
  diff=np.asarray([by[t,arm]['J']-by[t,'K0']['J'] if (t,arm) in by and (t,'K0') in by else np.nan for t in trials]);stats=np.nanmedian(diff[draws],axis=1);finite=sorted(float(v) for v in stats if math.isfinite(v));metrics['paired_J']=[quant(finite,.025),quant(finite,.975)];out[arm]=metrics
 return {'seed':seed,'resamples':reps,'strata':'trial%9 and complete role/null allocation; whole paired blocks','intervals':out}

def ledger():
 p=D/'CONTROL_LEDGER.json';b=p.read_bytes();expected=(D/'CONTROL_LEDGER.sha256').read_text().strip();assert hashlib.sha256(b).hexdigest()==expected
 return json.loads(b)

def finalizer(z,state):
 # State must come from a sealed on-disk ledger in production; fixtures explicitly supply serialized state.
 if not state['controls_done'] or state['logic_repairs']>2:return {'replication':'FAILED_CONTROL','natural':'NOT_RUN','two_sided':'NOT_RUN'}
 if not state['complete']:return {'replication':'INCOMPLETE','natural':'NOT_RUN','two_sided':'NOT_RUN'}
 groups=z['groups'];comp=z['comparisons']
 def held(a):
  return comp[a+':K0/all']['hold_lower95']>=-.02 and comp[a+':K0/all']['paired_J']['median']>=-5 and groups[a+'/all']['scalar']['total']['mean']<=150 and not groups[a+'/all']['Omega_rule']['OUT']
 if state['numeric_fault']:rep='NUMERIC_FAULT'
 elif not state['instrument']:rep='INSTRUMENT_WEAK'
 elif not state['powered']:rep='UNPOWERED'
 elif held('SWAP_CROSS_025'):rep='FLAT_REPLICATES'
 elif held('SHUFFLE_LEAK_020'):rep='FLAT_PARTIAL'
 else:rep='FLAT_FAILS_FRESH'
 natural='NOT_RUN'
 if 'K0_LOW/all' in groups:
  natural='LOW_LEVEL_MISSES' if groups['K0_LOW/all']['scalar']['total']['mean']>150 else 'LOW_HOLDS' if held('K0_LOW') else 'LOW_LOSES'
 def above(a,b):
  c=comp.get(a+':'+b+'/all')
  if c:return c['events']['C5B15']['p']<.01
  c=comp.get(b+':'+a+'/all');return c is not None and paired_tail(c['events']['C5B15']['losses'],c['events']['C5B15']['wins'])<.01
 def below(a,b):return above(b,a)
 if state.get('two_sided_run',True):
  if above('K0','R_6_3') and above('K0','SWAP_CROSS_025'):two='B15_K0'
  elif above('R_6_3','K0') and above('R_6_3','SWAP_CROSS_025'):two='B15_CONTEXT'
  elif any(above(a,'K0') and not below(a,'R_6_3') for a in ['SWAP_CROSS_025','K0_LOW']):two='B15_FLAT'
  else:two='B15_MIXED'
 else:two='NOT_RUN'
 return {'replication':rep,'natural':natural,'two_sided':two}
def paired_tail(w,l):return float(binom.sf(w-1,w+l,.5)) if w+l else 1.

def complete_tables(rs):
 z=tables(rs)
 for a,b in [('K0','R_6_3'),('K0','SWAP_CROSS_025'),('R_6_3','SWAP_CROSS_025'),('K0_LOW','R_6_3'),('SWAP_CROSS_025','R_6_3')]:
  c=compare([augment(r) for r in rs],a,b)
  if c:z['comparisons'][a+':'+b+'/all']=c
 return z

def renderer(z,labels):
 lines=['Labels: '+', '.join(labels[k] for k in ['replication','natural','two_sided']),'','|Arm|n|Total|S2|E8|J|b median|C5|C5B15|TRIPLE|E|','|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
 for arm in ARMS:
  if arm+'/all' not in z['groups']:continue
  v=z['groups'][arm+'/all'];s=v['scalar'];e=v['events'];lines.append('|'+arm+'|'+str(v['n'])+'|'+ '|'.join(f"{s[f]['mean' if f=='total' else 'median']:.5g}" for f in ['total','S2','E8','J','b'])+'|'+ '|'.join(str(e[f]['count']) for f in ['C5','C5B15','TRIPLE','E'])+'|')
 return '\n'.join(lines)+'\n'

def validate_identity(rs,expected=None):
 seen=set();last_trial=None;seen_roles=[]
 for r in rs:
  key=(r['trial'],r['id']);assert key not in seen;seen.add(key)
  assert r['role_seal']==digest([r['trial'],r['id'],r.get('key_hash'),r.get('source_hash')])
  if expected is not None:assert (r.get('key_hash'),r.get('source_hash'))==expected[key]
 if expected is not None:assert seen==set(expected)
 return True
