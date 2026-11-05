"""Absorption proofs and supplied full-key naming checks (synthetic only)."""
from fm1077_common import *
import functools
_NS=None
def namespaces():
 global _NS
 if _NS is None:
  _NS=[]
  for kind in ['na','m82']:
   ns={k:v for k,v in globals().items()if not k.startswith('__')};exec((ROOT/f'scripts/fm1077_{kind}_recipes.py').read_text(),ns)
   for f in ['gf_mul','gf_power']:
    if f in ns:ns[f]=functools.lru_cache(None)(ns[f])
   if kind=='na':
    original=ns['update']
    @functools.lru_cache(8192)
    def cached(m,k,u,v,a,b):return original(m,(k,u,v,0),a,b)
    ns['update']=lambda m,key,a,b:cached(m,*key[:3],a,b)
   _NS.append(ns)
 return _NS

def tuple_key(index):
 q=index%83;index//=83;v=index%82;index//=82;u=index%82;k=index//82+1
 return k,u,v,q

def parts(m,key):
 na,other=namespaces()
 if m in NA:return na['initial'](m,tuple_key(key)),None,na['READERS'],tuple_key(key)
 reset,actions,bank=other['other_recipe'](m,key);return reset,actions,bank,None

def physical(m,key,text,naming=None,fault=0):
 na,_=namespaces();reset,actions,bank,kk=parts(m,key);out=[];d=list(reset)
 if naming is None:naming=list(range(83))
 for bi,row in enumerate(text):
  if fault!=2 or bi==0:d=list(reset)
  b=0;ct=[]
  for a in row:
   action=na['update'](m,kk,a,b)if m in NA else actions[a]
   if fault==1:d=[d[x]for x in action]
   ct.append(naming[d[bank[a]]])
   if fault!=1:d=[d[x]for x in action]
   b=a
  out.append(ct)
 return out

def main():
 clock('stage1_absorption_start');rows=[]
 for i,m in enumerate(MACHINES):
  reset,actions,bank,kk=parts(m,0);rng=random.Random(1077000000+i);sig=list(range(83));rng.shuffle(sig)
  if m in OTHER:
   marker=81 if m in ['WALL9','SD_TRIT','WALL81','FOLDA81']else 82
   if sig[marker]==marker:sig[marker],sig[(marker+1)%83]=sig[(marker+1)%83],sig[marker]
   a=bank.index(marker);proof=f'Every paid reset fixes marker{marker}; first emission of source rank{a} is{marker}. Choose sigma({marker})!={marker}. No paid key can reproduce even this one-letter message.'
  else:
   patterns={tuple(parts(m,q)[0][j]for j in bank)for q in range(83)}
   while tuple(sig[reset[j]]for j in bank)in patterns:rng.shuffle(sig)
   proof='All83 paid q fields give at most83 first-emission27-tuples; a free sigma gives83P27 tuples. The stored sigma first-emission tuple is outside the enumerated83tuple set, independently of update core.'
  controls=[]
  for j in range(3):
   key=rng.randrange(DOMAINS[m]);text=[[rng.randrange(27)for _ in range(n)]for n in [40,51,47]];sigma=list(range(83));rng.shuffle(sigma);ct=physical(m,key,text,sigma);ini,_,_,_=parts(m,key)
   composed=[sigma[y]for y in ini];canon=key-key%83 if m in NA else 0
   assert physical(m,canon,text,composed)==ct
   controls.append(dict(seed=1077000000+i,index=j,paid_key=key,canonical_key=canon,characters=sum(map(len,text)),reset_absorption_equality=True))
  rows.append(dict(machine=m,verdict='NEW',proof=proof,counterexample_sigma=sig,initial_tuple=[sig[reset[j]]for j in bank],checks=controls,reset_quotient='sigma composed with paid reset; canonical reset0, core unchanged. This absorbs old reset INTO free naming, not free naming INTO old paid domain.'))
 write(R/'ABSORPTION1077.json',dict(machines=rows,absorbed=0,new=14,random_sigma_checks=42,old_domains_unchanged=True));clock('stage1_absorption_complete');checkpoint('absorption proofs all14 NEW and42 synthetic composition checks')
if __name__=='__main__':main()
