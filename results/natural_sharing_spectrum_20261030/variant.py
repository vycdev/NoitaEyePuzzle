#!/usr/bin/env python3
"""Unplanted diagnostic variant; not the literal 532 TB3 A source."""
import hashlib,json,random,re,sys,time
from pathlib import Path
from collections import defaultdict
from datetime import datetime,timezone
ROOT=Path('/Users/vycdev/code/NoitaEyePuzzle')
OUT=Path(__file__).parent
GEN=OUT/'generated'; GEN.mkdir(exist_ok=True)
LENGTH=[98,102,117,101,136,123,118,119,113]
OPEN=[24,24,24,5,9,5,20,20,20]
PREFIX=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
KS=[4,6,8,12,16,24,32,40]
def canon(x): return json.dumps(json.loads(json.dumps(x,ensure_ascii=False)),sort_keys=True,ensure_ascii=False)
def eq(a,b): return canon(a)==canon(b)
class RNG:
 def __init__(self,s): self.x=s&0xffffffff
 def below(self,n):
  self.x=(self.x+0x6d2b79f5)&0xffffffff; z=self.x
  z=((z^(z>>15))*(z|1))&0xffffffff
  z=(z^((z+(((z^(z>>7))*(z|61))&0xffffffff))&0xffffffff))&0xffffffff
  return (((z^(z>>14))&0xffffffff)*n)//4294967296
 def shuffle(self,a):
  a=list(a)
  for i in range(len(a)-1,0,-1):
   j=self.below(i+1);a[i],a[j]=a[j],a[i]
  return a

def books():
 spec=json.loads((ROOT/'results/fingerprint_catalogue_20261029/PROTOCOL.json').read_text())['source']['books'];out=[]
 for b in spec:
  raw=(ROOT/b['path']).read_bytes()
  if not eq(hashlib.sha256(raw).hexdigest(),b['sha256']): raise Exception('pin mismatch')
  s=raw.decode('utf8');s=re.sub(r'^.*?\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n','',s,flags=re.I|re.S);s=re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',s,flags=re.I)[0].upper()
  s=re.sub('[^A-Z]+' if eq(b['language'],'en') else '[^A-ZÄÖÅ]+',' ',s).strip();out.append((b,s))
 return out

def packet(b,s,trial):
 alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZ '+'' if eq(b['language'],'en') else 'ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ '
 r=RNG(202610292314+300000000+trial*107);start=r.below(len(s)-400);base=s[start:start+400]; pt=[list(base[:n]) for n in LENGTH]
 pair=[[0]*9 for _ in range(9)]; k=0
 for i in range(9):
  for j in range(i+1,9):pair[i][j]=pair[j][i]=PREFIX[k];k+=1
 for t in range(25):
  seen=set()
  for i in range(9):
   if i in seen:continue
   parent=[j for j in range(9) if eq(j,i) or pair[i][j]>=t];seen.update(parent);groups=[];done=set()
   for a in parent:
    if a in done:continue
    g=[j for j in parent if eq(j,a) or pair[a][j]>t];done.update(g);groups.append(g)
   if len(groups)>1:
    letters=r.shuffle(alpha)[:len(groups)]
    for g,ch in zip(groups,letters):
     for j in g:pt[j][t]=ch
   elif len(parent)>1:
    for j in parent:pt[j][t]=pt[parent[0]][t]
 for i in range(9):
  for t in range(OPEN[i]+1,len(pt[i])):
   if r.below(100)<12:
    a=r.below(len(alpha)-1);old=alpha.index(pt[i][t]);a+=a>=old;pt[i][t]=alpha[a]
 p=[''.join(x) for x in pt]
 lengths=[len(x) for x in p];assert eq(lengths,LENGTH) and sum(lengths)==1027 and sum(n-o-1 for n,o in zip(LENGTH,OPEN))==867
 actual=[]
 for i in range(9):
  for j in range(i+1,9):
   n=0
   while n<min(len(p[i]),len(p[j])) and eq(p[i][n],p[j][n]):n+=1
   actual.append(n)
 assert eq(actual,PREFIX)
 return p,start

def shuffle_words(s,r):
 words=re.findall(r'[^ ]+',s);r.shuffle(words); parts=re.split(r'([^ ]+)',s);it=iter(words)
 return ''.join(next(it) if i%2 else x for i,x in enumerate(parts))

def measure(bodies,natural,opens=OPEN):
 result={}; maxrun=0
 # Dictionary keys are JSON-round-tripped, sorted canonical forms before equality.
 for k in KS:
  groups=defaultdict(list)
  for b,s in enumerate(bodies):
   for t in range(len(s)-k+1):groups[canon(s[t:t+k])].append((b,t))
  masks={c:[set() for _ in bodies] for c in ('inherited','cross','same','total')}
  for occ in groups.values():
   if len(occ)<2:continue
   for x,(a,i) in enumerate(occ):
    for b,j in occ[x+1:]:
     cat='same' if eq(a,b) else ('inherited' if natural and eq(i,j) else 'cross')
     for body,start in ((a,i),(b,j)):
      for pos in range(max(start,opens[body]+1),start+k):
       masks[cat][body].add(pos);masks['total'][body].add(pos)
  result[str(k)]={c:sum(map(len,sets)) for c,sets in masks.items()}
 # Longest duplicate, exact scan above 40; threshold groups of each tested length guarantee monotonicity.
 def has(n):
  seen=set()
  for s in bodies:
   for i in range(len(s)-n+1):
    key=canon(s[i:i+n])
    if key in seen:return True
    seen.add(key)
  return False
 lo,hi=0,max(map(len,bodies))+1
 while hi-lo>1:
  m=(lo+hi)//2
  if has(m):lo=m
  else:hi=m
 return {'lengths':result,'max_window':lo}

def run(count,offset,filename):
 allbooks=books(); rows=[];begin=time.monotonic()
 for bi,(b,s) in enumerate(allbooks):
  if eq(count,8) and bi not in (0,3):continue
  for i in range(count):
   trial=offset+bi*9+i*81;p,start=packet(b,s,trial);r=random.Random(550000000+trial)
   shuffled=[];word=[]
   for st in p:
    a=list(st);r.shuffle(a);shuffled.append(''.join(a));word.append(shuffle_words(st,r))
   assert all(eq(sorted(x),sorted(y)) for x,y in zip(p,shuffled));assert all(eq(sorted(re.findall(r'[^ ]+',x)),sorted(re.findall(r'[^ ]+',y))) for x,y in zip(p,word))
   rows.append({'book':b['book'],'language':b['language'],'seed':trial,'start':start,'natural':measure(p,True),'letter':measure(shuffled,False),'word':measure(word,False)})
   print(f'{bi} {i+1}/{count} {time.monotonic()-begin:.1f}s',flush=True)
 (GEN/filename).write_text(json.dumps(rows,sort_keys=True)+'\n')
def controls():
 cases=[(['ABCDX','ABCDY','ZBCDZ'], {'total4':8,'max':4}), (['ABCDEFGHIJKLMNOPQRSTUVWXYZ'], {'total4':0,'max':0}), (['ABCDEF','ABCDEF'], {'total4':12,'max':6})]
 rows=[]
 for bodies,expected in cases:
  m=measure(bodies,False,[-1]*len(bodies));actual={'total4':m['lengths']['4']['total'],'max':m['max_window']};rows.append({'expected':expected,'actual':actual,'pass':eq(actual,expected)})
 assert all(r['pass'] for r in rows)
 (OUT/'VARIANT_CONTROLS.json').write_text(json.dumps(rows,indent=2)+'\n')
if __name__=='__main__':
 if eq(sys.argv[1],'controls'): controls();sys.exit(0)
 run(8,550100000,'pilot.json') if eq(sys.argv[1],'pilot') else run(32,550200000,'main.json')
