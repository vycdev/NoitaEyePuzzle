"""Reconstruct independent endpoint windows from authenticated normalized books."""
import hashlib,json
from census import SRC
BOOKS=json.loads((SRC/'books.json').read_text())
def audit(b):
 book=BOOKS[b['trial']%9];assert b['language']==book['language'];seed=f"569000000:{b['trial']}:INDEP";counter=0;buf=[]
 def rand(n):
  nonlocal counter,buf
  while True:
   if not buf:
    h=hashlib.sha256(f'{seed}:{counter}'.encode()).digest();counter+=1;buf=[int.from_bytes(h[i:i+4],'little') for i in range(0,32,4)]
   x=buf.pop(0)
   if x<(2**32//n)*n:return x%n
 for i,(nat,indep) in enumerate(zip(b['nat'],b['indep'])):
  tail=len(nat)-25;start=rand(len(book['text'])-tail+1);assert start==b['starts'][i];expected=nat[:25]+[book['alphabet'].index(x) for x in book['text'][start:start+tail]];assert expected==indep
 return sum(map(len,b['indep']))
