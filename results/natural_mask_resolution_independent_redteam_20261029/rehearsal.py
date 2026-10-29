"""Small nonphysical JSON round-trip and validation smoke test; not full barrier."""
import copy, hashlib, json, pathlib
from scipy.stats import beta
from counters import direct,stream
ROOT=pathlib.Path(__file__).resolve().parent
ARMS=('TB3','FA16','SR12','LF4')
CELLS=tuple(f'L{l}Q{q}' for l in (8,24,48) for q in (0,1,2))
def digest(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def pair(positive):
 bits=[True]*24+([False]*4+[True]*4+[False]*4+[True]*13 if positive else [False]*25)+[False]*30
 return [[i%2 for i in range(len(bits))],[(i%2 if x else 2+i%2) for i,x in enumerate(bits)]]
def build():
 return [{'id':f'{cell}/{arm}/{lang}', 'cell':cell,'arm':arm,'lang':lang,
          'S':pair(arm=='LF4')} for cell in CELLS for arm in ARMS for lang in ('en','fi')]
def validate(obj):
 if set(obj)!= {'packets','sha256'} or digest(obj['packets'])!=obj['sha256']: raise ValueError('hash')
 packets=obj['packets']
 expected={f'{c}/{a}/{l}' for c in CELLS for a in ARMS for l in ('en','fi')}
 ids=[p['id'] for p in packets]
 if len(ids)!=len(set(ids)): raise ValueError('duplicate')
 if set(ids)!=expected: raise ValueError('missing or unexpected')
 rows=[]
 for c in CELLS:
  for a in ARMS:
   pp=[p for p in packets if p['cell']==c and p['arm']==a]
   if len(pp)!=2: raise ValueError('semantic metadata')
   vals=[]
   for p in pp:
    if p['id']!=f"{p['cell']}/{p['arm']}/{p['lang']}": raise ValueError('semantic metadata')
    if len(p['S'])!=2 or any(len(s)!=79 for s in p['S']): raise ValueError('truncated sequence')
    x=direct(*p['S']); y=stream(*p['S'])
    if x!=y: raise ValueError('counters disagree')
    if p['arm']=='LF4' and not x['mask'] or p['arm']!='LF4' and x['mask']: raise ValueError('instrument semantics')
    vals.append(x['mask'])
   n=len(vals);k=sum(vals)
   rows.append({'cell':c,'arm':a,'n':n,'mask':k,'ci':[0 if k==0 else float(beta.ppf(.025,k,n-k+1)),1 if k==n else float(beta.ppf(.975,k+1,n-k))]})
 return rows
packets=build(); obj={'packets':packets,'sha256':digest(packets)}
text=json.dumps(obj,sort_keys=True); reloaded=json.loads(text); rows=validate(reloaded)
assert len(rows)==36 and all(r['mask']==(2 if r['arm']=='LF4' else 0) for r in rows)
failures={}
for kind in ('missing','duplicate','truncated','rehashed_semantic_fault'):
 o=copy.deepcopy(obj)
 if kind=='missing': o['packets'].pop()
 if kind=='duplicate': o['packets'].append(copy.deepcopy(o['packets'][0]))
 if kind=='truncated': o['packets'][0]['S'][0].pop()
 if kind=='rehashed_semantic_fault': o['packets'][0]['S']=pair(True)
 o['sha256']=digest(o['packets'])
 try: validate(o)
 except ValueError as e: failures[kind]=str(e)
 else: raise AssertionError(kind)
assert failures=={'missing':'missing or unexpected','duplicate':'duplicate','truncated':'truncated sequence','rehashed_semantic_fault':'instrument semantics'}
print(json.dumps({'scope':'nonphysical smoke only; not actual full export or production report','rows':len(rows),'packets':len(packets),'zero_vs_positive':'0/2 versus 2/2 in each cell','fault_rejections':failures,'discrepancies':0},indent=2))
