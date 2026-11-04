"""Whole-field relaxation of the pinned 1012 real and matched-decoy menus."""
from sf1028_common import *
from sf1028_constructor import known
RUNGS=['F1','F3','F3S']
FIELD_NEQ=[[b,24,c,24,6]for b in range(3)for c in range(b+1,3)]+[[b,20,c,20,5]for b in range(6,9)for c in range(b+1,9)]
def entries(A):
 es=[]
 for m in read(ROOT/'results/marathon74_1012_20261104/MENU_FREEZE1012.json')['menus']:
  if m['A']!=A:continue
  menu=read(G/f'menu_{m["family"]}_A{A}.json')
  for kind in['real','D1','D2']:
   es += [dict(e,family=m['family'])for e in menu[kind]]
 assert len(es)==408;return es
def skeleton(e,A,rung):
 k=known(e,A)
 # F1 frees the first primary role. The 14 existing relation positions stay
 # unspecified at every rung; no lexicon or intra-word letter pattern survives.
 for b in([0]if rung=='F1'else[0,1,2]):k[b][24:30]=[-1]*6
 if rung=='F3S':
  for b in[6,7,8]:k[b][20:25]=[-1]*5
 return dict(known=k,ties=[],unequal_fields=FIELD_NEQ)
def signature(e):return digest([e['known'],e['ties'],e['unequal_fields']])
def input_file(name,ct,e,A,N=83,cap=600,mode=0,fault=0,fixed=None,domains=None,rt=28):
 z=[N,A,len(ct),A,cap,10000,mode,fault,-1,rt]
 for d in(domains or[list(range(A)),list(range(A)),[0],[0]]):z +=[len(d)]+d
 z+=fixed or[-1]*N
 for c,k in zip(ct,e['known']):z +=[len(c),len(k)]+c+k
 z +=[len(e['ties'])]+sum(e['ties'],[])+[len(e['unequal_fields'])]+sum(e['unequal_fields'],[])
 ip=G/'inputs'/f'{name}.in';assert not ip.exists();ip.write_text(' '.join(map(str,z))+'\n');return ip
def accepts(text,e):
 return all(a<0 or text[b][t]==a for b,k in enumerate(e['known'])for t,a in enumerate(k))and all(text[b][t:t+n]==text[c][u:u+n]for b,t,c,u,n in e['ties'])and all(text[b][t:t+n]!=text[c][u:u+n]for b,t,c,u,n in e['unequal_fields'])
def parse(ip):
 z=Path(ip).read_text().split();N,A,B,base=map(int,z[:4]);ix=10;ds=[]
 for _ in range(4):n=int(z[ix]);ix+=1;ds.append(list(map(int,z[ix:ix+n])));ix+=n
 q=list(map(int,z[ix:ix+N]));ix+=N;ct=[];crib=[]
 for b in range(B):
  n,c=map(int,z[ix:ix+2]);ix+=2;ct.append(list(map(int,z[ix:ix+n])));ix+=n;crib.append(list(map(int,z[ix:ix+c])));ix+=c
 rel=[]
 for _ in range(2):
  rr=[]
  if ix<len(z):
   n=int(z[ix]);ix+=1
   for i in range(n):rr.append(list(map(int,z[ix:ix+5])));ix+=5
  rel.append(rr)
 return dict(N=N,A=A,B=B,ct=ct,known=crib,ties=rel[0],unequal_fields=rel[1],domains=ds,fixed=q,fault=int(z[7]),rt=int(z[9]))
