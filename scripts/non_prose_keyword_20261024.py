"""Stdlib adapter of existing literal keyword rules, with early invalid-slot stopping."""
from __future__ import annotations
import functools,hashlib,pickle
from pathlib import Path
import card_trick_key_sweep as ref
ROOT=Path(__file__).resolve().parents[1]
ref.GEN=ROOT/'results/non_prose_search_20261024/generated/reference'
ref.CORE={
 'deck':ref.core('tier1_keyword_deck.py',['initial_deck']),
 'xgak':ref.core('tier1_keyword_xgak.py',['q_bank','action_bank']),
 'chao':ref.core('tier1_keyword_chaocipher.py',['update_discs','encipher','decipher','direct_update_oracle']),
 'sol':ref.core('tier1_solitaire83_cyclic.py',['GeneratorCap','Solitaire'])}
@functools.lru_cache(8192)
def deck(word,dm):return bytes(ref.CORE['deck']['initial_deck'](word,['numericmix','columnar'][dm]))
@functools.lru_cache(8192)
def actions(word,mode):
 return tuple(bytes(q) for q in ref.CORE['xgak']['action_bank'](ref.CORE['xgak']['q_bank'](word,['unicode_sort','sha256_sort'][mode])))
@functools.lru_cache(8192)
def powers(op,e):
 q=bytes(ref.tail_shuffle({9:'faro_out_hold',10:'faro_in_hold',11:'gilbreath_hold'}[op]))
 ans=bytes(range(83))
 while e:
  if e&1:ans=mag_compose(ans,q)
  q=mag_compose(q,q);e//=2
 return ans
def mag_compose(a,b):return bytes(a[i] for i in b)
@functools.lru_cache(8192)
def sol_state(word,x):
 sol=ref.CORE['sol']['Solitaire'](83,[i+1 for i in deck(word,0)] if x else None)
 if not x:sol.key(word)
 return bytes(sol.deck)
@functools.lru_cache(8192)
def sol_stream(word,x):
 sol=ref.CORE['sol']['Solitaire'](83,list(sol_state(word,x)))
 return tuple(sol.output() for _ in range(136))
def prepared(word,v):
 op,dm,pal,x,y,z,m,usage=v['cfg']
 supported=not ((op in (9,10,11) or (op==4 and x==0)) and any(c not in ref.AZ for c in word))
 d=deck(word,dm);sigma=deck(word,0) if op==4 else d
 p=dict(word=word,op=op,dm=dm,pal=pal,x=x,y=y,z=z,D=d,sigma=sigma,inv={c:i for i,c in enumerate(sigma)},supported=supported)
 if op==2:p['actions']=actions(word,x)
 if op==3:p['left']=deck(word,x);p['right']=deck(word,y)
 if op in (9,10,11) and supported:
  p['shuffles']=(powers(op,sum(ord(c)-64 for c in word)),) if x else tuple(powers(op,ord(c)-64) for c in word)
 if op==4 and supported:
  try:p['stream']=sol_stream(word,x)
  except ref.CORE['sol']['GeneratorCap']:p['supported']=False
 return p
def crypt(data,m,p,previous=0,decrypt=False,stop=False):
 if not p['supported']:return [-1]*len(data),False
 op=p['op'];x=p['x'];y=p['y'];z=p['z'];D=list(p['D']);sigma=p['sigma'];inv=p['inv'];prev=inv[previous]
 ranks=[1+j if p['pal']==0 else 1+81*j//(m-1) for j in range(m)]
 ri={r:i for i,r in enumerate(ranks)}
 out=[]
 if op==3:L=list(p['left']);R=list(p['right'])
 for t,value in enumerate(data):
  token=-1
  if op==0:
   if decrypt:
    now=inv[value];token=ri.get((x*(now-prev))%83,-1);prev=now
   else:prev=(prev+x*ranks[value])%83;out.append(sigma[prev]);continue
  elif op==4:
   k=p['stream'][t]
   if decrypt:
    now=inv[value]
    if y:
     q=(now-prev)%83;token=(q-1-k)%82 if q else -1;prev=now
    else:token=(now-k)%82 if now!=82 else -1
   else:
    if y:prev=(prev+1+(value+k)%82)%83;out.append(sigma[prev])
    else:out.append(sigma[(value+k)%82])
    continue
  elif op==3:
   if decrypt:rank=L.index(value);token=ri.get(R[rank],-1)
   else:rank=R.index(ranks[value]);out.append(L[rank])
   if decrypt and stop and token<0:out.append(-1);break
   L,R=ref.CORE['chao']['update_discs'](L,R,rank,z)
   if not decrypt:continue
  else:
   rank=D.index(value) if decrypt else ranks[value]
   if not decrypt and op==1 and x==82:rank=82-rank
   plainrank=82-rank if op==1 and x==82 else rank
   token=ri.get(plainrank,-1)
   if decrypt and stop and token<0:out.append(-1);break
   if not decrypt:out.append(D[rank])
   if op==1:card=D.pop(rank);D.insert(x,card)
   elif op==2:D=[D[i] for i in p['actions'][rank]]
   elif op==12:D=[D[(rank+(pow(i,-1,83) if i else 0))%83] for i in range(83)]
   elif op in (9,10,11):
    D[0],D[rank]=D[rank],D[0];D=[D[i] for i in p['shuffles'][t%len(p['shuffles'])]]
   if not decrypt:continue
  if token<0 or token>=m:
   out.append(-1)
   if stop:break
  else:out.append(token)
 return out,True
def signature(p,m,frame):
 op=p['op'];pal=p['pal'];r=bytes(1+j if pal==0 else 1+81*j//(m-1) for j in range(m))
 if op in (0,1):parts=(op,p['D'],r,p['x'],m,frame)
 elif op==2:parts=(op,p['D'],r,p['word'],p['x'],m,frame)
 elif op==3:parts=(op,p['left'],p['right'],r,p['z'],m,frame)
 elif op==4:parts=(op,p['sigma'],p['stream'],p['y'],m,frame)
 elif op in (9,10,11):parts=(op,p['D'],r,p['shuffles'],m,frame)
 else:parts=(op,p['D'],r,m,frame)
 return hashlib.sha256(pickle.dumps(parts)).digest()
