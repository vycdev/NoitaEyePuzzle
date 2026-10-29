"""Closed-record exporter, semantic validator, and final aggregation."""
import json,hashlib,math,statistics,itertools,collections
from pathlib import Path
from fractions import Fraction
from detector_audit import fast
from block_null import make,audit
from counts import check
from card_counter import scalar_count
from floors import evaluate,scalars,LIMIT
O=Path(__file__).resolve().parent;G=O/'generated'
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def digest(x):return hashlib.sha256(canon(x)).hexdigest()
def metrics(S,H):return {'returns':check(S),'structure':evaluate(S,H),'scalars':scalar_count(S,H)}
def seal(row):
 row=json.loads(json.dumps(row));return {'row':row,'sha256':digest(row)}
def create(groups,path,nulls):
 flat=[(g['trial'],g['language'],g['family'],g['book'],arm,g['arms'][arm]['S']) for g in groups for arm in g['arms']]
 hs=fast([x[5] for x in flat]); original=[]; null=[]
 for (trial,lang,family,book,arm,S),H in zip(flat,hs):
  original.append({'trial':trial,'language':lang,'family':family,'book':book,'arm':arm,'control':False,'S':S,'H':H,'metrics':metrics(S,H)})
  if nulls:
   T,info=make(S,H,trial,arm);null.append((trial,lang,family,book,arm,T,info))
 if null:
  nh=fast([x[5] for x in null])
  for (trial,lang,family,book,arm,S,info),H in zip(null,nh):original.append({'trial':trial,'language':lang,'family':family,'book':book,'arm':arm,'control':True,'S':S,'H':H,'metrics':metrics(S,H),'null_info':info})
 with Path(path).open('x') as f:
  for row in original:f.write(json.dumps(seal(row),sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
 return len(original)
def validate(path,expected):
 records=[json.loads(s) for s in Path(path).read_text().splitlines() if s.strip()]; seen={}
 for r in records:
  q=r['row'];key=(q['trial'],q['arm'],q['control'])
  if key in seen:raise ValueError('duplicate row')
  if digest(q)!=r['sha256']:raise ValueError('invalid row hash')
  if len(q['S'])!=9 or any(any(type(x)!=int or not 0<=x<83 for x in s) for s in q['S']):raise ValueError('packet shape')
  seen[key]=q
 if set(seen)!=set(expected):raise ValueError('missing/unexpected rows')
 hs=fast([r['row']['S'] for r in records])
 for r,H in zip(records,hs):
  q=r['row']
  if q['H']!=H:raise ValueError('detector semantic corruption')
  if canon(q['metrics'])!=canon(json.loads(json.dumps(metrics(q['S'],H)))):raise ValueError('measurement semantic corruption')
  if q['control']:
   base=seen[(q['trial'],q['arm'],False)]
   audit(base['S'],q['S'],base['H'],q['null_info']['permutation'])
 return list(seen.values())
def quantile(x,p):
 x=sorted(x);return x[max(0,math.ceil(p*len(x))-1)]
def dist(x):
 v=[math.inf if a=='+inf' else a for a in x if a is not None]
 def safe(x):return '+inf' if x==math.inf else x
 return {'n':len(v),'median':safe(statistics.median(v)) if v else None,'central95':[safe(quantile(v,.025)),safe(quantile(v,.975))] if v else None}
def summarize(rows):
 out={}
 for arm,control,lang in itertools.product(sorted({r['arm'] for r in rows}),[False,True],['pooled','en','fi']):
  a=[r for r in rows if r['arm']==arm and r['control']==control and (lang=='pooled' or r['language']==lang)]
  if not a:continue
  m=[r['metrics'] for r in a]; returns=[v['returns'] for v in m]; structural=[v['structure'] for v in m]; scalar=[v['scalars'] for v in m]
  out[f'{arm}/{"null" if control else "original"}/{lang}']={'n':len(a),'six_floors':{k:sum(s['hits'][k] for s in structural) for k in LIMIT},'joint_six':sum(s['joint'] for s in structural),'doubles':sum(x['doubles'] for x in scalar),'b':dist([s['b'] for s in scalar]),'C6':dist([s['C6'] for s in scalar]),'card_items':{k:dist([s[k] for s in scalar]) for k in ('flatness','b','bc','T_b','T_bc','EW_b')},'S2':dist([s['S2'] for s in returns]),'E8':dist([float(Fraction(*s['E8'])) if s['E8'] else None for s in returns]),'155':[dist([s['marginals155'][i] for s in returns]) for i in range(4)],'Lmax':dist([s['Lmax'] for s in returns]),'N4':sum(s['N4'] for s in returns),'N8':sum(s['N8'] for s in returns),'RF':dist([s['RF'] for s in returns]),'groups_with_run13':sum(s['run13']>0 for s in returns),'runs13':sum(s['run13'] for s in returns),'template_hits':sum(s['templates'] for s in returns),'groups_with_template':sum(s['templates']>0 for s in returns),'eligible_pairs':sum(s['eligibility'] for s in returns),'run_histogram':dict(sorted(sum((collections.Counter({int(k):v for k,v in s['run_histogram'].items()}) for s in returns),collections.Counter()).items()))}
 return out
def signs(rows,left='LF4',right='K0'):
 a={(r['trial'],r['arm']):r for r in rows if not r['control']}; ids=sorted({t for t,arm in a if arm==left});positive=negative=ties=missing=0
 for t in ids:
  x=a[(t,left)]['metrics']['returns']['E8'];y=a[(t,right)]['metrics']['returns']['E8']
  if x is None or y is None:missing+=1;continue
  x,y=Fraction(*x),Fraction(*y)
  positive+=x<y;negative+=x>y;ties+=x==y
 n=positive+negative;tail=sum(math.comb(n,k) for k in range(positive,n+1));return {'decreases':positive,'increases':negative,'ties':ties,'missing':missing,'n':n,'p_numerator':tail,'p_denominator':2**n,'p':tail/2**n,'attainable_floor':2**-n}
def report(path,expected,sign_arms=('LF4','K0')):
 rows=validate(path,expected);return {'cells':summarize(rows),'signs':signs(rows,*sign_arms)}
