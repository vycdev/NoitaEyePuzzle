#!/usr/bin/env python3
"""Independent pull-form physical replay; synthetic step271 packets only."""
import hashlib,json,sys
from pathlib import Path

MASK=(1<<32)-1
class Random:
 def __init__(self,*tags):
  payload=json.dumps([271000000,*tags],separators=(',',':')).encode()
  self.state=int.from_bytes(hashlib.sha256(payload).digest()[:4],'little')
 def take(self,n):
  self.state=(self.state+0x6d2b79f5)&MASK
  x=((self.state^(self.state>>15))*(self.state|1))&MASK
  x=(((x+(((x^(x>>7))*(x|61))&MASK))&MASK)^x)&MASK
  return ((x^(x>>14))&MASK)*n//(1<<32)
 def permutation(self,source):
  a=list(source)
  for i in range(len(a)-1,0,-1):
   j=self.take(i+1); a[i],a[j]=a[j],a[i]
  return a

def chart(k,h):
 tag=h if k['id']=='RA12' else sum((2**i)*v for i,v in enumerate(h))%83
 r=Random('chart',k['id'],k['trial'],tag); q=list(range(83))
 for pool in (k['regionF'],k['regionN']):
  for x,y in zip(pool,r.permutation(pool)):q[x]=y
 return q

def legal(k):
 universe=list(range(83)); assert sorted(k['deck'])==universe
 assert len(set(k['read']))==len(k['read']) and set(k['read'])<=set(universe)
 assert sorted(k['regionF']+k['regionN'])==universe
 assert len(k['regionF'])==41 and len(k['regionN'])==42
 assert set(k['read'])<=set(k['regionF'])
 assert all(sorted(a)==universe for a in k['actions'])
 assert all(all(a[p]!=k['read'][i] for p in k['read']) for i,a in enumerate(k['actions']))
 if k['id']=='RA12':
  for i,pairs in enumerate(k['core_pairs']):
   t=universe.copy()
   for x,y in pairs:t[x],t[y]=t[y],t[x]
   assert [k['S'][p] for p in t]==k['actions'][i]

def run(k,seq,decode=False):
 ident=k['id']; A=len(k['read']); n=k['H']; h=[A]*n if ident in ('RA12','SR12') else []
 deck=k['deck'].copy(); last=None; out=[]; guards=0; cache={}; spare=min(set(range(83))-set(k['read']))
 for x in seq:
  if ident=='TB3': table=deck.copy()
  elif ident in ('RA12','SR12'):
   tag=tuple(h) if ident=='RA12' else sum((2**i)*v for i,v in enumerate(h))%83
   if tag not in cache:cache[tag]=chart(k,h)
   base=deck if ident=='RA12' else k['deck']; table=[base[p] for p in cache[tag]]
  elif ident=='RP16':
   table=k['deck'].copy()
   for a in h: table=[table[p] for p in k['actions'][a]]
  elif ident=='FA16':
   aa,bb=1,0
   for a in h: aa,bb=aa*k['alpha'][a]%83,(bb+aa*k['beta'][a])%83
   table=[k['deck'][(aa*p+bb)%83] for p in range(83)]
  else: raise ValueError(ident)
  assert len(set(table))==83
  if last is not None:
   pos=table.index(last)
   if pos in k['read']:
    table[pos],table[spare]=table[spare],table[pos];guards+=1
  if decode:
   pos=table.index(x); a=k['read'].index(pos); c=x; out.append(a)
  else:
   a=x; c=table[k['read'][a]];out.append(c)
  assert c!=last;last=c
  if ident in ('TB3','RA12'): deck=[deck[p] for p in k['actions'][a]]
  if n:h=(h+[a])[-n:]
 return out,guards

def verify(q):
 k=q['key'];legal(k); total=0; guards=0
 for p,c,t in zip(q['pt'],q['S'],q['trace']):
  enc,g=run(k,p); dec,g2=run(k,c,True)
  assert enc==c and dec==p and g==g2==t['guards']
  total+=len(p);guards+=g
 return total,guards

if __name__=='__main__':
 path=Path(sys.argv[1]); lines=path.read_text().splitlines(); chosen=[]
 for line in lines:
  q=json.loads(line)
  if q['trial'] not in [x['trial'] for x in chosen] and len({x['trial'] for x in chosen})>=2:continue
  chosen.append(q)
 for q in chosen:
  print(q['id'],q['trial'],q['language'],*verify(q),flush=True)
