"""Unknown-plaintext extension of step318's inverse card-position CNF."""
from encoding308 import actions,inv
from pysat.formula import IDPool
from pysat.card import CardEnc,EncType


def build(p, fixed=None):
 n=p['n'];rs=p['reads'];A=len(rs);f=min(set(range(n))-set(rs));pool=IDPool();cs=[]
 def v(*x):return pool.id(x)
 def one(xs):cs.extend(CardEnc.equals(xs,bound=1,vpool=pool,encoding=EncType.seqcounter).clauses)
 def vec(tag):
  z=[v(*tag,i) for i in range(A)];one(z);return z
 def add(x,y,tag,sign=1):
  z=vec(tag)
  for i in range(A):
   for j in range(A):cs.append([-x[i],-y[j],z[(i+sign*j)%A]])
  return z
 choices=[];maps=[];ls=[]
 for a in range(A):
  rows=actions(n,rs,a);ls.append(rows);ch=[v('a',a,j) for j in range(len(rows))];one(ch);choices.append(ch)
  ma=[]
  for x in range(n):
   row=[v('m',a,x,y) for y in range(n)];one(row);ma.append(row)
   for j,t in enumerate(rows):cs.append([-ch[j],row[inv(t)[(x-1)%n]]])
  maps.append(ma)
 initial=[[v('i',c,x) for x in range(n)] for c in range(n)]
 for row in initial:one(row)
 for x in range(n):one([initial[c][x] for c in range(n)])
 words=[[vec(('l',b,t)) for t in range(len(ct))] for b,ct in enumerate(p['cipher'])]
 if fixed:
  key=fixed['key']
  for c,x in enumerate(inv(key['deck'])):cs.append([initial[c][x]])
  for a,t in enumerate(key['actions']):cs.append([choices[a][ls[a].index(t)]])
  for b,w in enumerate(fixed['words']):
   for t,a in enumerate(w):cs.append([words[b][t][a]])
 for b,i,d,j,L in p.get('equalities',[]):
  for k in range(L):
   for a in range(A):
    x=words[b][i+k][a];y=words[d][j+k][a];cs.extend([[-x,y],[-y,x]])
 for b,t,a in p.get('known',[]):cs.append([words[b][t][a]])
 for b,ct in enumerate(p['cipher']):
  # Shared selected action at each body/tick, then card paths query that map.
  transitions=[]
  for tick in range(len(ct)-1):
   rows=[]
   for x in range(n):
    row=[v('q',b,tick,x,y) for y in range(n)];one(row);rows.append(row)
    for a in range(A):
     for y in range(n):cs.append([-words[b][tick][a],-maps[a][x][y],row[y]])
   transitions.append(rows)
  states={}
  for c in set(ct):
   end=min(len(ct)-1,max(t for t,z in enumerate(ct) if z==c)+1);states[c]=[initial[c]]
   for tick in range(end):
    old=states[c][-1];new=[v('p',b,c,tick+1,x) for x in range(n)];one(new)
    for x in range(n):
     for y in range(n):cs.append([-old[x],-transitions[tick][x][y],new[y]])
    states[c].append(new)
  for tick,c in enumerate(ct):
   cur=states[c][tick]
   if p['mode']=='K0':read=words[b][tick]
   elif tick==0:
    read=[words[b][tick][(-a)%A] for a in range(A)]
   else:
    h=words[b][max(0,tick-3)]
    for z in range(max(0,tick-3)+1,tick):h=add(h,words[b][z],('h',b,tick,z))
    read=add(h,words[b][tick],('r',b,tick),-1)
   for a,r in enumerate(rs):
    if tick==0:cs.append([-read[a],cur[r]])
    else:
     prev=states[ct[tick-1]][tick];cs.extend([[-read[a],-prev[r],cur[f]],[-read[a],prev[r],cur[r]]])
 return {'clauses':cs,'pool':pool,'initial':initial,'choices':choices,'actions':ls,'words':words,'n':n}
