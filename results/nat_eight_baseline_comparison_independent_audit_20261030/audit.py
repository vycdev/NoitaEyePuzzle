import json, hashlib, pathlib, re, time, statistics, shutil, sys
from fractions import Fraction
from collections import Counter
P=pathlib.Path(__file__).resolve().parent
OLD=P.parent/'k0_canonical_factory_eight_baseline_completion_20261030'
IDS=[398100000,398100006,398100007,398100001,398100008,398100002,398100015,398100003]
FILES=['packets.jsonl','scores.jsonl','historical_selected_packets.jsonl','historical_selected_scores.jsonl']
PHY=['trial','pt','key','S']; COMP=['book','language','source_hash','base_source_hash','histograms','base_histograms','key_hash','gap','source_attempts','Q','H']
class N:
 def __init__(self,s): self.s=s
 def __repr__(self): return self.s
 def __eq__(self,o): return isinstance(o,N) and self.s==o.s
 def __hash__(self): return hash(self.s)
def pairs(xs):
 d={}
 for k,v in xs:
  if k in d: raise ValueError('duplicate key '+k)
  d[k]=v
 return d
def parse(s): return json.loads(s,parse_int=N,parse_float=N,parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)),object_pairs_hook=pairs)
def tupleval(s):
 m=re.fullmatch(r'(-?)(0|[1-9]\d*)(?:\.(\d+))?(?:[eE]([+-]?\d+))?',s)
 if not m: raise ValueError(s)
 sign,whole,dec,exp=m.groups(); dec=dec or ''; digits=(whole+dec).lstrip('0'); e=int(exp or 0)-len(dec)
 if not digits:return (0,0,0)
 while digits.endswith('0'): digits=digits[:-1]; e+=1
 return (-1 if sign else 1,int(digits),e)
def rational(s):
 # Independent arithmetic parse via decimal Fraction, without binary floats.
 return Fraction(s)
def compare(a,b,mode,path='$'):
 sem=[]; rep=[]
 def walk(x,y,p):
  if isinstance(x,N) and isinstance(y,N):
   eq=(rational(x.s)==rational(y.s)) if mode=='rational' else (tupleval(x.s)==tupleval(y.s))
   if not eq: sem.append([p,x.s,y.s])
   elif x.s!=y.s: rep.append([p,x.s,y.s])
  elif type(x)!=type(y):sem.append([p,repr(x),repr(y)])
  elif isinstance(x,dict):
   for k in sorted(x.keys()|y.keys()):
    q=p+'/'+k.replace('~','~0').replace('/','~1')
    if k not in x or k not in y:sem.append([q,'<missing>' if k not in x else repr(x[k]),'<missing>' if k not in y else repr(y[k])])
    else:walk(x[k],y[k],q)
  elif isinstance(x,list):
   if len(x)!=len(y):sem.append([p+'/length',str(len(x)),str(len(y))])
   for i,(v,w) in enumerate(zip(x,y)):walk(v,w,p+'/'+str(i))
  elif x!=y:sem.append([p,repr(x),repr(y)])
 walk(a,b,path);return sem,rep
def native(x):
 if isinstance(x,N): return json.loads(x.s)
 if isinstance(x,dict):return {k:native(v) for k,v in x.items()}
 if isinstance(x,list):return [native(v) for v in x]
 return x
def canon(x):return json.dumps(native(x),sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def read_inputs():
 manifest=json.loads((OLD/'GENERATED_MANIFEST.json').read_text()); pins={x['path']:x for x in manifest['files']}; out=[]; inv=[]
 for f in FILES:
  p=OLD/'generated/rebuild'/f; b=p.read_bytes(); pin=pins['rebuild/'+f]; assert len(b)==pin['bytes'] and sha(b)==pin['sha256'], f
  lines=b.decode('utf8').splitlines(); arr=[parse(x) for x in lines]; assert len(arr)==8
  ids=[int(x['trial'].s) for x in arr]; assert ids==IDS and len(set(ids))==8,(f,ids)
  assert Counter(x['language'] for x in arr)=={'en':4,'fi':4}
  for x in arr: assert x['control'] is False and x['id']=='NAT' and x['stage']=='pilot'
  out.append(arr); inv.append({'file':f,'sha256':sha(b),'bytes':len(b),'ids':ids,'languages':dict(Counter(x['language'] for x in arr))})
 for i in range(8):
  for arr in out[1:]:
   for k in ['trial','id','language','stage','control']: assert arr[i][k]==out[0][i][k],(i,k)
 return out,inv
def analyze(arr, indices):
 rows=[]; differences=[]
 for i in indices:
  a,s,b,t=(x[i] for x in arr); trial=IDS[i]; row={'trial':trial,'language':a['language'],'fields':{}}
  for layer,x,y in [('physical',{k:a[k] for k in PHY},{k:b[k] for k in PHY}),('companion',{k:a[k] for k in COMP},{k:b[k] for k in COMP}),('score',s,t)]:
   r=compare(x,y,'rational'); d=compare(x,y,'tuple'); assert r==d,(trial,layer,'comparators disagree')
   byte=(canon(x)==canon(y)) if layer=='physical' else None
   row['fields'][layer]={'semantic':len(r[0]),'representation':len(r[1]),'physical_bytes':byte,'first_mismatch':r[0][0] if r[0] else None}
   for p,l,rr in r[0]:differences.append({'trial':trial,'layer':layer,'kind':'semantic','path':p,'left':l,'right':rr})
   for p,l,rr in r[1]:differences.append({'trial':trial,'layer':layer,'kind':'representation','path':p,'left':l,'right':rr})
  row['physical_match']=row['fields']['physical']['semantic']==0 and row['fields']['physical']['physical_bytes']
  row['full_match']=row['physical_match'] and all(row['fields'][k]['semantic']==0 for k in ['companion','score'])
  rows.append(row)
 return rows,differences
def summary(arr):
 s=arr[1]; n=lambda x:float(x.s)
 return {'E8_median':statistics.median(n(x['E8']) for x in s),'S2_median':statistics.median(n(x['S2']) for x in s),'joint':sum(x['joint'] is True for x in s),'triangle_agreements_median':statistics.median(n(x['triangle_agreements']) for x in s),'triangle_failures':sum(int(x['triangle_failures'].s) for x in s),'hits':{k:sum(x['hits'][k] is True for x in s) for k in s[0]['hits']}}
def render(rows,diffs,s):
 status='INCOMPLETE' if len(rows)!=8 else ('MATCH' if all(x['full_match'] for x in rows) else 'DISCREPANCY')
 return f"{status}: physical {sum(x['physical_match'] for x in rows)}/{len(rows)}, full {sum(x['full_match'] for x in rows)}/{len(rows)}; semantic {sum(x['kind']=='semantic' for x in diffs)}, representation {sum(x['kind']=='representation' for x in diffs)}. Shared-score E8 median {s['E8_median']}, S2 median {s['S2_median']}, joint {s['joint']}/8, triangle agreement median {s['triangle_agreements_median']}, triangle conflicts {s['triangle_failures']}."
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
def export(dest,arr,inv):
 dest.mkdir(parents=True,exist_ok=False)
 for f in FILES: shutil.copyfile(OLD/'generated/rebuild'/f,dest/f)
 rows,diffs=analyze(arr,range(8)); su=summary(arr); out={'inventory':inv,'rows':rows,'differences':diffs,'summary':su,'prose':render(rows,diffs,su)}; write(dest/'result.json',out);return out
if __name__=='__main__':
 cmd=sys.argv[1]; arr,inv=read_inputs(); g=P/'generated'
 if cmd=='pilot':
  t=time.monotonic(); rows,diffs=analyze(arr,range(2)); write(g/'pilot_sealed.json',{'rows':rows,'differences':diffs,'elapsed':time.monotonic()-t,'inventory':inv});print('pilot',time.monotonic()-t)
 elif cmd=='all':
  t=time.monotonic(); out=export(g/'first',arr,inv); print(out['prose'], 'seconds',time.monotonic()-t)
 elif cmd=='rebuild':
  t=time.monotonic(); out=export(g/'empty_rebuild',*read_inputs()); old=json.loads((g/'first/result.json').read_text()); assert out==old; print('rebuild identical',time.monotonic()-t)
