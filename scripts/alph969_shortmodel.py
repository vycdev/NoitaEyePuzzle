from alph969_common import *
from alph969_shortref import expand
from alph969_shortnative import Engine
ENG=None
def engine():
 global ENG
 if ENG is None:ENG=Engine()
 return ENG
def drawkey(A,seed):
 r=random.Random(seed);return dict(A=A,w=[r.randrange(A)for _ in range(6)],mul=r.randrange(1,83),off=r.randrange(83))
def expanded(k,rule):return expand(dict(A=k['A'],law=rule,word=k['w'],label_multiplier=k['mul'],label_offset=k['off'],counter=0,table=[]))
def encode(rule,k,pt):
 key=expanded(k,rule);out=[];A=k['A']
 for text in pt:
  D=key['deck'][:];row=[]
  for t,a in enumerate(text):
   row.append(D[key['read'][(a+sum(x+1 for x in text[max(0,t-3):t]))%A]])
   pull=key['S']if t<3 else key['actions'][text[t-3]];D=[D[p]for p in pull]
  out.append(row)
 return out
def physical(rule,k,pt):
 # Independent position update rather than production pull on a deck array.
 key=expanded(k,rule);initial=[key['deck'].index(y)for y in range(83)];out=[];A=k['A']
 for text in pt:
  positions=initial[:];row=[];history=[]
  for t,a in enumerate(text):
   target=83*((a+sum(history))%A)//A;row.append(positions.index(target))
   pull=key['S']if len(history)<3 else key['actions'][text[t-3]];inverse=[0]*83
   for j,p in enumerate(pull):inverse[p]=j
   positions=[inverse[p]for p in positions];history.append(a+1);history=history[-3:]
  out.append(row)
 return out
def solve(inp,cap=120):
 A=len(ALPH[inp['alphabet']]);rule=inp['model'];eng=engine();labels,st=eng.labels(inp['ciphertext'],A,rule);out=eng.search(dict(A=A,labels=labels,ciphertext=inp['ciphertext']),rule,[-1]*6,cap=cap)
 out['status']='INCOMPLETE'if out['stats']['capped']else'EXHAUSTIVE';out['labels']=dict(count=len(labels),**st);out['seconds']+=st['seconds'];out['stats']['legal']=len(out['hits']);return out
