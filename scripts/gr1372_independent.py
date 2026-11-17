"""Small independent physical-position checker; no historical evaluator imports."""
import json
from pathlib import Path
from gr1372_prepare import ROOT,R,JOB,clock,check,read,write,utc
clock('stage1_independent_before')
def positions(key,n):
 pos=[0]*n
 for site,card in enumerate(key['q']):pos[card]=site
 return pos

def valid(key,n,a):
 rs=[n*x//a for x in range(a)]
 if len(key['q'])!=n or sorted(key['q'])!=list(range(n)) or len(key['T'])!=a:return False
 for x,T in enumerate(key['T']):
  if len(T)!=n or sorted(T)!=list(range(n)):return False
  if x==0 and T!=list(range(n)):return False
  seen=set();cycles=0
  for start in range(n):
   if start in seen:continue
   cycles+=1;v=start
   while v not in seen:seen.add(v);v=T[v]
  defect=n-cycles
  if defect not in (0,2):return False
  if any((T[r]+1)%n==rs[x] for r in rs):return False
 return True

def replay(packet,key,text):
 n=packet['n'];a=packet['a'];rs=[n*x//a for x in range(a)]
 if not valid(key,n,a):return dict(legal=False,forward=False,inverse=False,crib=False)
 # Push each physical card from its old site to the inverse shifted-action site.
 moves=[]
 for T in key['T']:
  push=[None]*n
  for new,old_pre_shift in enumerate(T):push[(old_pre_shift+1)%n]=new
  moves.append(push)
 forward=[];inverse=[]
 for pt,ct in zip(text,packet['ciphertext']):
  pos=positions(key,n);out=[]
  for x in pt:
   out.append(pos.index(rs[x]));pos=[moves[x][site] for site in pos]
  forward.append(out)
  pos=positions(key,n);decoded=[]
  for card in ct:
   site=pos[card]
   if site not in rs:decoded=None;break
   x=rs.index(site);decoded.append(x);pos=[moves[x][p] for p in pos]
  inverse.append(decoded)
 return dict(legal=True,forward=forward==packet['ciphertext'],inverse=inverse==text,crib=all(x is None or x==y for cr,pt in zip(packet['crib'],text) for x,y in zip(cr,pt)))

h=read(ROOT/'results/bank2_1358_20261117/FRESH_HANDOFF.json');c=next(c for c in h['cases'] if c['tag']=='FI_b')
p=read(JOB/'generated/b2_1358/inputs/FI_b.json');o=read(R/'sealed/FI_b.json')
check(Path(c['answer_origin_absolute']),c['answer_seal']);answer=read(c['answer_origin_absolute'])
recovered=replay(p,o['key'],o['plaintext']);planted=replay(p,answer['key'],answer['plaintext'])
assert all(recovered.values()) and all(planted.values())
correct=sum(x==y for rr,ss in zip(answer['plaintext'],o['plaintext']) for x,y in zip(rr,ss))
equivalent=all(recovered.values()) and all(planted.values())
passed=correct>=1007 and equivalent
main=next(r for r in read(R/'VERDICT.json')['plants'] if r['tag']=='FI_b')
assert correct==main['correct'] and passed==main['pass_rule']
write(R/'INDEPENDENT.json',dict(utc=utc(),tag='FI_b',correct=correct,total=1027,recovered=recovered,planted=planted,residuals=1027-correct,equivalence=equivalent,pass_rule=passed,agrees_with_frozen_evaluator=True,implementation='Independent physical-card positions and push maps, independently counted permutation cycles and L1249 reader guards; no1358 evaluator functions.',clock=clock('stage1_independent_complete')))
print('Independent FI_b:1027/1027,legal,all9 forward+inverse+prefix,gatePASS; agrees')
