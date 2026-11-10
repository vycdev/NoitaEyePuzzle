"""Pinned synthetic card puzzle with task-owned runtime only."""
from cp1288_common import *
import types,functools,unicodedata
fc=types.ModuleType('tc1245_common');fc.__dict__.update({k:v for k,v in globals().copy().items() if not k.startswith('__')});sys.modules['tc1245_common']=fc
import cp1288_model as model
sys.modules['tc1245_model']=model
import cp1288_fold
sys.modules['tc1245_fold']=cp1288_fold

def independent_encode(text,T,q,n=83,a=27):
 """Direct array action, without canonical tapes or SAT graph operations."""
 readers=model.banks(n,a);initial=[0]*n
 for card,position in enumerate(q):initial[position]=card
 result=[]
 for row in text:
  deck=initial[:];out=[]
  for letter in row:
   out.append(deck[readers[letter]])
   advanced=deck[1:]+deck[:1]
   deck=[advanced[T[letter][position]] for position in range(n)]
  result.append(out)
 return result

def verify(p,key):
 assert model.verify(p,key)
 assert independent_encode(key['plaintext'],key['T'],key['q'],p.get('n',83),p.get('a',27))==p['ciphertext']
 return True

def dev_cases():
 out=[]
 for origin in ('wf1261','wd1259'):
  for lang,i in (('EN',0),('FI',1)):
   ip=ROOT/f'generated/sp1265/inputs/diag_{origin}_s6_{lang}_m8.json'
   ap=ROOT/f'generated/{origin}/answers/width6_plant{i}_{lang}.json'
   p=read(ip);answer=read(ap)
   assert verify(p,dict(T=answer['T'],q=answer['q'],plaintext=answer['plaintext']))
   out.append((origin+'_'+lang,p,answer))
 return out
