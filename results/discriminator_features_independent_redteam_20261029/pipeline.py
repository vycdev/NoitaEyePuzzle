"""Synthetic-only serialization, finalization, verification, and sealing path."""
import copy,hashlib,json,math,random,time,sys
from fractions import Fraction
from pathlib import Path
from detector import detect
from partial import extract_pts,extract_card
ROOT=Path(__file__).resolve().parent
NAMES=json.loads((ROOT/'DEFINITION_FREEZE.json').read_text())['names']
LENGTHS=(98,102,117,101,136,123,118,119,113)

def wire(x):
 if isinstance(x,Fraction): return [x.numerator,x.denominator]
 if isinstance(x,float):
  if not math.isfinite(x):raise ValueError('nonfinite')
  return x
 if isinstance(x,dict):return {str(k):wire(v) for k,v in x.items()}
 if isinstance(x,(list,tuple)):return [wire(v) for v in x]
 return x

def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def rename(S,seed):
 perm=list(range(83));random.Random(seed).shuffle(perm)
 return [[perm[x] for x in s] for s in S]
def measure(S):
 if len(S)!=9 or tuple(map(len,S))!=LENGTHS or any(type(x)!=int or not 0<=x<83 for s in S for x in s):raise ValueError('invalid input body shape or labels')
 found=detect(S);views=[]
 for drop in range(-1,9):
  a,sa=extract_pts(S,drop);b,sb=extract_card(S,drop,found);a.update(b)
  if set(a)!=set(NAMES) or len(a)!=189:raise ValueError('feature schema')
  views.append({'drop':drop,'values':wire([a[n] for n in NAMES]),'sufficient':wire({'P':sa['P'],'T':sa['T'],'S':sa['S'],'C':sb})})
 return {'cuts':wire(found[0]),'windows':wire(found[1]),'views':views}
def equivalent(a,b):
 if type(a) is int and type(b) is int:return a==b
 if isinstance(a,(int,float)) and isinstance(b,(int,float)):
  return math.isclose(a,b,abs_tol=1e-12,rel_tol=1e-12)
 if type(a)!=type(b):return False
 if isinstance(a,list):return len(a)==len(b) and all(equivalent(x,y) for x,y in zip(a,b))
 if isinstance(a,dict):return a.keys()==b.keys() and all(equivalent(a[k],b[k]) for k in a)
 return a==b

def build(packet_id,S,seed):
 original=measure(S);renamed=measure(rename(S,seed))
 for a,b in zip(original['views'],renamed['views']):
  if not equivalent(a['values'],b['values']):raise ValueError('rename feature disagreement')
  if not equivalent(a['sufficient'],b['sufficient']):raise ValueError('rename sufficient disagreement')
 if original['cuts']!=renamed['cuts'] or original['windows']!=renamed['windows']:raise ValueError('rename windows disagreement')
 item={'id':packet_id,'seed':seed,'names':NAMES,'body_hash':digest(S),'original':original,'renamed':renamed}
 return {'payload':item,'sha256':digest(item)}

def finalize(path,packets,expected_ids,*,cap=False,deadline=None):
 """Production path consumes ciphertext-only packets, seals, reloads and rebuilds."""
 def report(result):
  path.with_suffix('.report.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
  return result
 if cap:return report({'status':'CAPPED','reason':'predeclared cap'})
 if len(packets)!=len(expected_ids) or [p['id'] for p in packets]!=expected_ids:return report({'status':'DISCREPANCY','reason':'packet inventory'})
 try:
  def compute(stage):
   result=[]
   for p in packets:
    if deadline is not None and time.time()>=deadline:raise TimeoutError(stage)
    result.append(build(p['id'],p['S'],p['seed']))
    if len(result)%8==0:print(stage,len(result),'/',len(packets),file=sys.stderr,flush=True)
   return result
  rows=compute('extract')
  path.write_text(''.join(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n' for x in rows))
  reopened=[json.loads(x) for x in path.read_text().splitlines()]
  rebuilt=compute('rebuild')
  reason=verify_rows(reopened,rebuilt,expected_ids)
  if reason:raise ValueError(reason)
  summary=aggregate(path)
  return report({'status':'SUCCESS',**summary,'rebuild':'verified','sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
 except TimeoutError as e:return report({'status':'CAPPED','reason':'deadline in '+str(e)})
 except (ValueError,TypeError,KeyError) as e:return report({'status':'DISCREPANCY','reason':str(e)})

def verify_rows(rows,expected,ids,replay_ok=True):
 if not replay_ok:return 'seed replay'
 if len(rows)!=len(ids) or [x.get('payload',{}).get('id') for x in rows]!=ids:return 'inventory'
 for got,truth in zip(rows,expected):
  if got.get('sha256')!=digest(got.get('payload')):return 'hash'
  if got['payload'].get('names')!=NAMES:return 'schema'
  if not equivalent(got,truth):return 'semantic'
 return None

def aggregate(path):
 rows=[json.loads(x) for x in path.read_text().splitlines()]
 return {'packets':len(rows),'views':sum(len(x['payload']['original']['views']) for x in rows),'names':len(NAMES),'undefined_ratios':sum(v['values'][NAMES.index('C.R_ratio_defined')]==0 for x in rows for v in x['payload']['original']['views'])}
