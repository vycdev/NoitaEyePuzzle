"""Separate Python reconstruction of selected-law suffixes and donor coordinates.

The opening prefix is supplied by the replayed historical source. Full rejected
census hashes independently authenticate those prefixes; no prefix truth is
invented for the main cohort, which did not save rejected-source hashes.
"""
from base793 import *
from books793 import normalized
import re
MASK=(1<<32)-1
class RNG:
 def __init__(self,law,trial):
  tag=json.dumps([781000000,'source',law,trial],separators=(',',':')).encode()
  self.x=int.from_bytes(hashlib.sha256(tag).digest()[:4],'little')
 def below(self,n):
  assert n>0;self.x=(self.x+0x6d2b79f5)&MASK;t=self.x
  t=((t^(t>>15))*(t|1))&MASK
  t=(t^(t+(((t^(t>>7))*(t|61))&MASK)))&MASK
  return ((t^(t>>14))&MASK)*n//(1<<32)

BOOKS={}
def rebuild(q):
 if q['book'] not in BOOKS:
  b=next(b for b in read(D/'INPUT_ALLOWLIST.json')['books'] if b['book']==q['book']);text=normalized(b)
  matches=list(re.finditer(r'[^ ]+ *',text));BOOKS[q['book']]=([m.group() for m in matches],[m.start() for m in matches])
 words,at=BOOKS[q['book']];r=RNG(q['law'],q['trial']);streams=[[] for _ in L];plan=[];traces=[]
 def shuffle(x):
  x=list(x)
  for i in range(len(x)-1,0,-1):j=r.below(i+1);x[i],x[j]=x[j],x[i]
  return x
 def word():return words[r.below(len(words))]
 def private(n):return [word() for _ in range(n)]
 def passage(n):
  start=r.below(len(words)-n);traces.append(dict(word_index=start,at=at[start],end=at[start+n-1]+len(words[start+n-1]),n=n));return words[start:start+n]
 def add(i,kind,value,donor=None):
  a=OPEN[i]+1+sum(map(len,streams[i]));text=''.join(value);streams[i].extend(value)
  plan.append(dict(body=i,kind=kind,donor=donor,start=a,end=a+len(text),text=text))
 bodies=shuffle(range(9));lists=[[] for _ in L]
 if q['law']=='CIRCULATION_URN':
  donors=[passage(6) for _ in range(4)]
  for k,w in enumerate(donors):
   order=shuffle(bodies);degree=2+r.below(4)
   for i in order[:degree]:lists[i].append(k)
  for i in range(9):
   add(i,'private-introduction',private(1+r.below(3)))
   for k in shuffle(lists[i]):add(i,'circulated-excerpt',donors[k],k);add(i,'private-comment',private(1+r.below(3)))
 elif q['law']=='RECORD_LEMMA_FIELDS':
  donors=[passage(7) for _ in range(3)]
  for k,w in enumerate(donors):
   order=shuffle(bodies);degree=3+r.below(3)
   for i in order[:degree]:lists[i].append(k)
  for i in range(9):
   for k in lists[i]:add(i,'real-word-field',private(1+r.below(2)));add(i,'unique-form-label',donors[k],k)
 else:raise AssertionError(q['law'])
 alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ ' if q['language']=='en' else 'ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ '
 pt=[]
 for i in range(9):
  text=''.join(streams[i]);needed=L[i]-OPEN[i]-1
  while len(text)<needed:text+=''.join(passage(12))
  pt.append(q['pt'][i][:OPEN[i]+1]+[alphabet.index(c) for c in text[:needed]])
 assert plan==q['plan'] and traces==q['passageTrace'] and pt==q['pt']
 return True
