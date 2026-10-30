"""Independent physical/control consumer; no solver assignment is exported."""
from common742 import *
import itertools,random

def physical(pt,bits,acts,deck,fault=None,occ_bits=None):
 N=len(deck);outputs=[];sites=[]
 for bi,body in enumerate(pt):
  d=list(deck);origin=list(range(N));out=[];ss=[]
  for i,a in enumerate(body):
   r=(2*a+int(fault=='reader_off_one'))%N;out.append(d[r]);ss.append(origin[r])
   b=bits[a] if occ_bits is None else occ_bits[bi][i]
   u=acts[a][b]
   if fault=='wrong_composition':u=[(u[(x+1)%N]-1)%N for x in range(N)]
   if fault=='crossing_wrong':
    u=list(u);j=u.index(N-1);u[N-1],u[j]=u[j],u[N-1]
   d=[d[u[x]] for x in range(N)];origin=[origin[u[x]] for x in range(N)]
  outputs.append(out);sites.append(ss)
 return outputs,sites

def check(q,fault=None,occ_bits=None):
 pt=q['pins']['pt'];bits=q['pins']['bits'];acts=actions(q);gap=q.get('gap',12)
 if len(q['S'])!=len(pt) or any(len(s)!=len(w) for s,w in zip(q['S'],pt)):return False
 _,sites=physical(pt,bits,acts,list(range(q.get('N',83))),fault,occ_bits)
 seen_bits={};prefix={};children={}
 for bi,(s,body,ss) in enumerate(zip(q['S'],pt,sites)):
  for i,a in enumerate(body):
   b=bits[a] if occ_bits is None else occ_bits[bi][i]
   if a<3 and b:return False
   if fault!='selector_sharing_dropped' and a in seen_bits and seen_bits[a]!=b:return False
   seen_bits[a]=b
   key=tuple(s[:i+1]);parent=tuple(s[:i])
   if fault!='opening_sharing_dropped' and key in prefix and prefix[key]!=a:return False
   prefix[key]=a
   if fault!='opening_sharing_dropped':
    for face,other in children.setdefault(parent,{}).items():
     if face!=s[i] and other==a:return False
    children[parent][s[i]]=a
   endgap=gap-1 if fault=='gap_off_one' else gap
   for j in range(i+1,min(len(body),i+endgap+1)):
    eq=s[i]==s[j]
    if fault=='unequal_dropped' and not eq:continue
    if eq!=(ss[i]==ss[j]):return False
 return True

def pattern(s):
 names={};return tuple(names.setdefault(x,len(names)) for x in s)

def witness_extension(q):
 """Numerically extend true letters to ALL variables in both compilations.
 Checks action-group partitions, CP integer wiring, CNF bit equations/XORs,
 selectors, opening siblings, and every within-body pair independently.
 """
 if not check(q):return False
 acts=actions(q);N=q.get('N',83);width=(N-1).bit_length();pt=q['pins']['pt'];bits=q['pins']['bits'];count=0
 for s,body in zip(q['S'],pt):
  P=list(range(N));zs=[]
  for a in body:
   z=P[2*a];zs.append(z);u=acts[a][bits[a]]
   new=[P[u[x]] for x in range(N)]
   for x in range(N):
    assert new[x]==P[u[x]]
    for b in range(width):assert ((new[x]>>b)&1)==((P[u[x]]>>b)&1)
   P=new;count+=N*width
  for i in range(len(s)):
   for j in range(i+1,min(len(s),i+q.get('gap',12)+1)):
    cp_equal=zs[i]==zs[j];cnf_diff=any(((zs[i]>>b)&1)!=((zs[j]>>b)&1) for b in range(width))
    assert cp_equal==(s[i]==s[j]) and cnf_diff==(s[i]!=s[j])
 return {'cp_extension':True,'cnf_extension':True,'bit_wiring_checks':count,'complete_bodies':len(pt),'characters':sum(map(len,pt))}
