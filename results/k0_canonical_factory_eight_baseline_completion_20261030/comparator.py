"""Exact decimal JSON comparison; number spelling is recorded separately."""
import json
from decimal import Decimal
class Number:
 def __init__(self,s): self.token=s; self.value=Decimal(s)
def pairs(p):
 d={}
 for k,v in p:
  if k in d: raise ValueError('duplicate key '+k)
  d[k]=v
 return d
def bad(s): raise ValueError('nonfinite number '+s)
def parse(s): return json.loads(s,parse_int=Number,parse_float=Number,parse_constant=bad,object_pairs_hook=pairs)
def compare(a,b,path='$',reps=None):
 if reps is None: reps=[]
 if isinstance(a,Number) and isinstance(b,Number):
  if a.value!=b.value: return (path,'numeric value',a.token,b.token)
  if a.token!=b.token: reps.append((path,a.token,b.token))
 elif type(a) is not type(b): return (path,'type',type(a).__name__,type(b).__name__)
 elif isinstance(a,dict):
  if set(a)!=set(b): return (path,'keys',sorted(a),sorted(b))
  for k in sorted(a):
   z=compare(a[k],b[k],path+'.'+k,reps)
   if z:return z
 elif isinstance(a,list):
  if len(a)!=len(b): return (path,'length',len(a),len(b))
  for i,(x,y) in enumerate(zip(a,b)):
   z=compare(x,y,f'{path}[{i}]',reps)
   if z:return z
 elif a!=b: return (path,'value',a,b)
 return None
def from_object(x): return parse(json.dumps(x,ensure_ascii=False,allow_nan=False,separators=(',',':')))
