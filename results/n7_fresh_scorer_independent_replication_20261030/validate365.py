"""Strict verification of frozen search catalogue and selected witness."""
import collections,hashlib
from fractions import Fraction as Q
from pathlib import Path
from aggregate365 import canonical,split,distance
from physical365 import valid,encrypt,decrypt
from scorer365 import likelihood
from tc365 import coefficient

def check(packet,result,path):
 if result.get('tag')!=packet['tag'] or type(result.get('accepted')) is not bool:raise ValueError('tag/acceptance')
 if result.get('failure'):
  if result['accepted'] or result['selected_key'] is not None or result['selected_text'] is not None or result['classes']:raise ValueError('late selection')
  return
 if result.get('candidate_sha256')!=hashlib.sha256(Path(path).read_bytes()).hexdigest():raise ValueError('candidate hash')
 n=packet['params']['n'];lengths=packet['params']['lengths'];ct=packet['ciphertext'];classes=collections.defaultdict(lambda:[Q(0),0,0]);seen=set()
 for line in Path(path).read_text().splitlines():
  parts=line.split('\t')
  if len(parts)!=8:raise ValueError('truncated candidate')
  hits,encoded,ss,rr,ff,*pairs=parts
  if tuple(parts[2:]) in seen:raise ValueError('duplicate candidate')
  seen.add(tuple(parts[2:]));hits=int(hits)
  if hits<=0:raise ValueError('invalid hits')
  s=list(map(int,ss.split(',')));read=list(map(int,rr.split(',')));f=list(map(int,ff.split(',')));actions=[];factors=[]
  for ps in pairs:
   xy=list(map(int,ps.split(',')))
   if len(xy)!=2:raise ValueError('factor')
   x,y=xy;u=s[:];u[x],u[y]=u[y],u[x];actions.append(u);factors.append([xy])
  key={'n':n,'a':3,'m':1,'S':s,'read':read,'F':f,'deck':list(range(n)),'pairs':factors,'actions':actions}
  if not valid(key):raise ValueError('invalid candidate key')
  text=decrypt(key,ct)
  if text is None or encrypt(key,text)!=ct:raise ValueError('bad candidate ciphertext')
  flat=canonical(x for row in text for x in row)
  if ''.join(map(str,flat))!=encoded:raise ValueError('bad class label')
  bank=set(read);inverse=[s.index(i) for i in range(n)]
  k=sum(inverse[x] not in bank for x in read);nf=ng=0
  for letter,r in enumerate(read):
   if inverse[r] in bank:continue
   x,y=factors[letter][0];nf+=x in bank and y in bank;ng+=x not in bank and y not in bank
  c=classes[flat];c[0]+=coefficient(k,nf,ng);c[1]+=hits;c[2]+=1
 rows=result['classes'];reported={tuple(row['plaintext']):row for row in rows}
 if len(reported)!=len(rows) or set(reported)!=set(classes):raise ValueError('duplicate or missing class')
 weights={}
 for text,(mass,hits,num) in classes.items():
  row=reported[text];source=likelihood(packet['params'],split(text,lengths))
  if Q(row['source'])!=source or Q(row['discovered_key_mass'])!=mass or Q(row['weight'])!=source*mass or row['hits']!=hits or row['witnesses']!=num:raise ValueError('class mass')
  if source:weights[text]=mass*source
 if result['all_witnesses_independently_replayed']!=len(seen):raise ValueError('witness count')
 if bool(weights)!=result['accepted']:raise ValueError('acceptance')
 if not weights:
  if result['selected_text'] is not None or result['selected_key'] is not None:raise ValueError('empty selection')
  return
 text=result['selected_text'];key=result['selected_key'];flat=tuple(v for row in text for v in row)
 if encrypt(key,text)!=ct or canonical(flat)!=flat:raise ValueError('selected witness')
 balls={x:sum((v for y,v in weights.items() if distance(x,y)<=9),Q()) for x in weights}
 if flat!=min(x for x,v in balls.items() if v==max(balls.values())):raise ValueError('selected ball')
