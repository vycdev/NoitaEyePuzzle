#!/usr/bin/env python3
"""Independent equality-pattern and graph witness tests on owned synthetic fixtures."""
import itertools,random
from structure284 import find,graph,validate

def brute(a,b):
 hits=[];cut=0
 while cut<min(len(a),len(b)) and a[cut]==b[cut]:cut+=1
 def ok(x,y,n):
  return all((a[x+i]==a[x+j])==(b[y+i]==b[y+j]) for i in range(n) for j in range(i))
 for x in range(len(a)):
  for y in range(cut,len(b)):
   for n in range(24,min(len(a)-x,len(b)-y)+1):
    if not ok(x,y,n):break
    if n-len(set(a[x:x+n]))<3 or 4*sum(a[x+t]==b[y+t] for t in range(n))>n:continue
    if x and y>cut and ok(x-1,y-1,n+1):continue
    if x+n<len(a) and y+n<len(b) and ok(x,y,n+1):continue
    hits.append((x,y,n))
 return hits

def validate_graph(bodies,hits,g):
 for w in g['closures']['witnesses']:
  es=w['edges'];lo,hi=w['interval'];assert lo<hi and len(es)>=2
  t=lo;start=es[0][1];node=start
  for idx,a,b in es:
   assert a==node;h=hits[idx];forward=a==h['i']; x,y=(h['x'],h['y']) if forward else (h['y'],h['x'])
   assert x<=t<x+h['n'];assert bodies[a][t]==bodies[a][t];t+=y-x;node=b
  assert node==start and t==lo
 if g['triangle_agreements']:
  w=g['triangle_witness'];es=w['edges'];lo,hi=w['interval'];labels=set()
  for t in range(lo,hi):
   pos=t;root=es[0][1];node=root;label=bodies[root][t]
   for idx,a,b in es:
    assert a==node;h=hits[idx];fwd=a==h['i'];x,y=(h['x'],h['y']) if fwd else (h['y'],h['x']); assert x<=pos<x+h['n'];pos+=y-x;node=b
   assert node==root and pos==t;labels.add(label)
  assert sorted(labels)==w['labels'] and len(labels)==g['triangle_agreements']
 for i,j,x in g['noncommuting_witnesses']:
  a=dict(hits[i]['map']);b=dict(hits[j]['map']);assert x in a and x in b and a[x] in b and b[x] in a and b[a[x]]!=a[b[x]]

def main():
 r=random.Random(284000000)
 for z in range(20):
  a=[r.randrange(9) for _ in range(28)]; perm=list(range(9));r.shuffle(perm);b=[perm[x] for x in a]
  if z%2:b[r.randrange(28)]=r.randrange(9)
  expected=brute(a,b);got=[(h['x'],h['y'],h['n']) for h in find([a,b])]
  assert expected==got,(z,expected,got)
  for h in find([a,b]):validate([a,b],h)
 # Exact threshold, overlap and mapping break.
 a=list(range(21))+[0,1,2];b=[x+30 for x in a]
 hits=find([a,b]);assert [(h['x'],h['y'],h['n']) for h in hits]==[(0,0,24)]
 broken=b.copy();broken[-1]=40;assert not find([a,broken])
 # Independent random bijections of a repeated, nonliteral 30-position carrier.
 motif=list(range(27))+[0,1,2];bodies=[]
 for i in range(9):
  p=list(range(83));r.shuffle(p);bodies.append([p[x] for x in motif*4])
 h=find(bodies)
 for q in h:validate(bodies,q)
 g=graph(bodies,h);validate_graph(bodies,h,g)
 six=[g['passages'],g['extras'],g['offsets'],g['closures']['count'],g['noncommuting'],g['triangle_agreements']]
 print('positive carrier',six,'closure status',g['closures']['status'],'triangle failures',g['triangle_failures'],flush=True)
 # Broke symbol consistency and independently randomised each body.
 broken=[[r.randrange(83) for _ in body] for body in bodies]
 hb=find(broken);gb=graph(broken,hb);sixb=[gb['passages'],gb['extras'],gb['offsets'],gb['closures']['count'],gb['noncommuting'],gb['triangle_agreements']]
 print('breaking control',sixb,flush=True)
 assert all(x>=t for x,t in zip(six,(18,13,4,69,119,25))) and not g['triangle_failures']
 assert all(x<t for x,t in zip(sixb,(18,13,4,69,119,25)))
 print('PASS independent exhaustive detector, exact threshold, broken repeat, overlapping positives, graph witnesses, six-floor carrier/break',flush=True)
if __name__=='__main__':main()
