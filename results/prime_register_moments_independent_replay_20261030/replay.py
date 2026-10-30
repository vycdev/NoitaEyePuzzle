#!/usr/bin/env python3
"""Independent step 528 synthetic affine-register checks. No Eye inputs."""
import hashlib, json, re, sys, time
from fractions import Fraction as F
from pathlib import Path
from collections import Counter
P=83
ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
CELLS=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/prime_degree_group_registers_20261030/CELLS.json')
BOOKS=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/prime_degree_group_registers_20261030/BOOKS.json')
KFILE=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/rising_hazard_theory_20261030/NATURAL_K.json')
def save(path,x): path.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def digest(b):return hashlib.sha256(b).hexdigest()
def clock(stage):
 with (HERE/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'monotonic':time.monotonic()})+'\n')
def compose(g,h,p=P):return (g[0]*h[0]%p,(g[0]*h[1]+g[1])%p)
def inv(g,p=P):a=pow(g[0],-1,p);return a,-a*g[1]%p
def action(g,x,p=P):return (g[0]*x+g[1])%p
def trace(read,updates,xs,ys,p=P):
 a=b=d=(1,0); physical=[]; relative=[]
 for x,y in zip(xs,ys):
  physical.append(action(a,read[x],p)==action(b,read[y],p))
  relative.append(read[x]==action(d,read[y],p))
  a=compose(a,updates[x],p); b=compose(b,updates[y],p)
  d=compose(compose(inv(updates[x],p),d,p),updates[y],p)
  assert d==compose(inv(a,p),b,p)
 return physical,relative
def normalize(b):
 raw=(ROOT/b['source_pin']['path']).read_bytes()
 assert digest(raw)==b['source_pin']['sha256'] and len(raw)==b['source_pin']['bytes']
 s=raw.decode('utf-8'); s=re.sub(r'^.*?\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n','',s,flags=re.I|re.S,count=1); s=re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',s,flags=re.I,maxsplit=1)[0]
 en=b['language']=='en'; s=re.sub('[^A-Z]+' if en else '[^A-ZÄÖÅ]+',' ',s.upper()).strip(); alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('' if en else 'ÄÖÅ')+' '
 raw=bytes(alphabet.index(c)+1 for c in s)
 assert len(raw)==b['encoded_pin']['bytes'] and digest(raw)==b['encoded_pin']['sha256'],b['book']
 return raw
def fractions(hist):
 n=sum(hist); assert n and hist[0]==0
 return [F(v,n) for v in hist]
def bound(books):
 out={}; allF=F(0)
 for lang,A in [('en',27),('fi',30)]:
  bs=[b for b in books if b['language']==lang]; w=[sum((fractions(b['histogram'])[i] for b in bs),F(0))/len(bs) for i in range(129)]
  ff=sum((sum(w[1:l+1],F(0)) for l in range(1,33)),F(0)); tt=sum((l*sum(w[l+1:],F(0)) for l in range(1,33)),F(0)); coeff=tt/(A-1)-F(A-1,A)*F(A-2,2*(A-1))*ff
  out[lang]={'F':str(ff),'T':str(tt),'coefficient':str(coeff),'coefficient_float':float(coeff)}; allF+=ff/2
 out['ambient_S2']=str(36*allF);out['ambient_S2_float']=float(36*allF)
 return out
def keychecks(cells):
 out=[]
 for c in cells:
  r=c['read']; a=c['alpha']; b=c['beta']; A=c['A']; assert len(set(r))==A
  assert all(r[x]!=(a*r[y]+b[x])%P for x in range(A) for y in range(A))
  updates={(a,z) for z in b}; group={(1,0)}; frontier=[(1,0)]
  while frontier:
   g=frontier.pop()
   for h in updates:
    v=compose(g,h)
    if v not in group:group.add(v);frontier.append(v)
  assert len(group)==c['generated_order']
  assert len({action(g,r[0]) for g in group})==83
  out.append({'id':c['id'],'A':A,'order':len(group),'no_doubles':True})
 return out
def controls():
 import itertools
 p=7; read=[0,1,2]; updates=[(2,3),(3,4),(1,5)]
 # All paired words, including repeat divergences and both common and unequal ticks.
 n=0
 for xs in itertools.product(range(3),repeat=4):
  for ys in itertools.product(range(3),repeat=4):
   ph,rel=trace(read,updates,xs,ys,p); assert ph==rel;n+=1
 # Noncommuting orientation witness on this finite action.
 h,k=updates[:2]; assert compose(h,k,p)!=compose(k,h,p)
 # Unequal first tick, then common at K=1, versus later divergence.
 a=trace(read,updates,[0,0,0,0,0],[1,0,0,0,0],p)[0]
 b=trace(read,updates,[0,0,0,0,0],[1,0,0,0,2],p)[0]
 assert a!=b
 return {'exhaustive_paired_words':n,'ticks':4*n,'noncommuting':True,'later_divergence_witness':{'absorbed':a,'repeated':b}}
if __name__=='__main__':
 clock('controls_start'); cells=json.loads(CELLS.read_text())['cells']; books=json.loads(BOOKS.read_text()); controls_result=controls(); keys=keychecks(cells); save(HERE/'CONTROLS.json',{'finite':controls_result,'keys':keys}); clock('controls_checkpoint');
 clock('source_start'); gen=HERE/'generated'; gen.mkdir(exist_ok=True)
 for b in books:(gen/f"book{b['book']}.bin").write_bytes(normalize(b))
 save(HERE/'BOUND.json',bound(books)); clock('source_checkpoint')
 print(json.dumps({'controls':controls_result,'keys':len(keys),'books':len(books),'bound':bound(books)},indent=2))
