"""Synthetic controls and exact calls for the frozen finite puzzle recipes."""
from ec1075_common import *
import functools
_NS=None

def namespaces():
 global _NS
 if _NS is None:
  _NS=list(recipe_modules())
  for ns in _NS:
   for k in ['gf_mul','gf_power']:
    if k in ns:ns[k]=functools.lru_cache(None)(ns[k])
  na=_NS[0];original_update=na['update']
  @functools.lru_cache(8192)
  def cached_update(m,k,u,v,a,b):return original_update(m,(k,u,v,0),a,b)
  def update(m,key,a,b):return cached_update(m,*key[:3],a,b)
  na['update']=update
  original_law=na['no_double_key']
  @functools.lru_cache(None)
  def legal(m,k,u,v):return original_law(m,(k,u,v,0))
  na['no_double_key']=lambda m,key:legal(m,*key[:3])
 return _NS

def tuple_key(index):
 q=index%83;index//=83;v=index%82;index//=82;u=index%82;k=index//82+1
 return k,u,v,q

def parts(m,key):
 na,other=namespaces()
 if m in NA:
  kk=tuple_key(key);return na['initial'](m,kk),None,na['READERS'],kk
 reset,actions,bank=other['other_recipe'](m,key)
 return reset,actions,bank,None

def physical(m,key,text,fault=0):
 na,other=namespaces();reset,actions,bank,kk=parts(m,key);out=[];d=list(reset)
 for bi,row in enumerate(text):
  if fault!=2 or bi==0:d=list(reset)
  b=0;ct=[]
  for a in row:
   action=na['update'](m,kk,a,b) if m in NA else actions[a]
   if fault==1:d=[d[x]for x in action]
   ct.append(d[bank[a]])
   if fault!=1:d=[d[x]for x in action]
   b=a
  out.append(ct)
 return out

def oracle(m,cipher,lo,hi,enforce=True):
 na,_=namespaces();out=[]
 for key in range(lo,hi):
  reset,actions,bank,kk=parts(m,key)
  if m in NA and enforce and not na['no_double_key'](m,kk):continue
  pt=[];ok=True
  for row in cipher:
   d=list(reset);b=0;pr=[]
   for y in row:
    try:a=[d[x]for x in bank].index(y)
    except ValueError:ok=False;break
    pr.append(a);action=na['update'](m,kk,a,b)if m in NA else actions[a];d=[d[x]for x in action];b=a
   if not ok:break
   pt.append(pr)
  if ok:out.append(dict(key=key,text=pt))
 return out

def solve(m,cipher,label,lo=0,hi=None,fault=0,enforce=None,laws=False,cap=None):
 hi=DOMAINS[m]if hi is None else hi
 if enforce is None:enforce=m not in ['DTRI','S3C7C41','W13C5']
 if cap is None:cap=300 if m=='FOLDA81'else 1800 if m in ['DTRI','S3C7C41','W13C5']else 120
 stage_cutoff=10800 if m in ['DTRI','S3C7C41','W13C5']else 8400 if m in ['WALL81','FOLDA81']else 5400
 remaining=min(11700,stage_cutoff)-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
 if remaining<=0:raise subprocess.TimeoutExpired('frozen-overall-budget-reserve',0)
 cap=min(cap,remaining)
 inp=G/'inputs'/f'{label}.txt';inp.parent.mkdir(parents=True,exist_ok=True)
 inp.write_text(str(len(cipher))+'\n'+'\n'.join(str(len(b))+' '+' '.join(map(str,b))for b in cipher)+'\n')
 args=[str(G/'ec1075_engine'),m,str(lo),str(hi),str(fault),str(int(enforce))]+(['laws']if laws else [])
 tick=time.monotonic();res=subprocess.run(args,input=inp.read_text(),text=True,capture_output=True,timeout=cap,check=True);seconds=time.monotonic()-tick
 obj=json.loads(res.stdout);output=G/'outputs'/f'{label}.json';write(output,obj)
 receipt=dict(machine=m,label=label,lo=lo,hi=hi,fault=fault,enforce_admissibility=enforce,laws_only=laws,seconds=seconds,input=pin(inp),output=pin(output),nominal_keys_covered=obj['nominal_keys_covered'],admissible_keys=obj['admissible_keys'],legal_keys=obj['legal_keys'])
 with (G/'CALLS1075.jsonl').open('a')as f:f.write(json.dumps(receipt,sort_keys=True)+'\n')
 return obj,receipt
