"""Independent label-location transition and direct return counter."""
def physical(key, data, h, decode):
 pos=[0]*len(key['deck'])
 for i,v in enumerate(key['deck']): pos[v]=i
 history=[]; prior=None; result=[]; guards=0
 for value in data:
  bank=[]
  for p in key['read']:
   for a in history: p=key['fast'][a][p]
   bank.append(p)
  if prior is not None and pos[prior] in bank:
   old=pos[prior]; new=next(p for p in range(len(pos)) if p not in bank); other=pos.index(new)
   pos[prior],pos[other]=new,old; guards+=1
  if decode:
   if value<0 or value>=len(pos) or pos[value] not in bank: raise ValueError('face')
   a=bank.index(pos[value]); face=value; result.append(a)
  else:
   a=value; face=pos.index(bank[a]); result.append(face)
  inverse=[0]*len(pos)
  for i,p in enumerate(key['actions'][a]): inverse[p]=i
  pos=[inverse[p] for p in pos]; history=(history+[a])[-h:]; prior=face
 return result,guards

def profile(S):
 counts=[0]*64; opp=[0]*64
 for i in range(len(S)):
  for j in range(i):
   a,b=S[i],S[j]; n=min(len(a),len(b)); different=[k for k in range(n) if a[k]!=b[k]]
   if not different or different[0]==0:continue
   d=different[0]
   for t in range(d+1,min(n,d+65)):
    opp[t-d-1]+=1; counts[t-d-1]+=int(a[t]==b[t])
 return counts,opp

def windows(q):
 S=q['S']; cuts=[max([0]+[next((k for k,(x,y) in enumerate(zip(S[i],S[j])) if x!=y),min(len(S[i]),len(S[j]))) for j in range(i)]) for i in range(len(S))]
 for h in q['H']:
  i,j=h['i'],h['j']; a,b=h['start'],h['end']; c,d=h['other_start'],h['other_end']; assert i<j and a>=cuts[i] and c>=cuts[j] and b-a==d-c==h['length'] and c-a==h['offset']
  f={};rev={}; identity=0
  for x,y in zip(S[i][a:b],S[j][c:d]):
   assert (x not in f or f[x]==y) and (y not in rev or rev[y]==x)
   f[x]=y; rev[y]=x; identity+=x==y
  assert len(f)==h['distinct'] and b-a-len(f)==h['strength'] and identity==h['literal_equalities'] and sorted(map(list,f.items()))==sorted(h['arrows'])
  assert b-a>=24 and 4*identity<=b-a and h['strength']>=3
 return len(q['H'])

def subset_tail(d):
 # Different representation: positive subset sums with multiplicities, not signed sums.
 from collections import Counter
 table=Counter({0:1})
 for v in d:
  v=abs(v); z=Counter(table)
  for x,n in table.items():z[x+v]+=n
  table=z
 threshold=(sum(d)+sum(abs(x) for x in d))
 return sum(n for x,n in table.items() if 2*x>=threshold),2**len(d)

def scalar(q):
 from collections import Counter
 from math import sqrt,fsum
 S,H=q['S'],q['H'];op=[24,24,24,5,9,5,20,20,20]; masks=[set(range(n)) for n in op]; full=[v for a in S for v in a]
 masked=[set(x) for x in masks]
 for h in H:
  masked[h['i']].update(range(h['start'],h['end']));masked[h['j']].update(range(h['other_start'],h['other_end']))
 def chisq(data,bins):
  c=Counter(data);n=sum(c.values());return bins*sum(v*v for v in c.values())/n-n
 def keep(mask):return [v for i,a in enumerate(S) for j,v in enumerate(a) if j not in mask[i]]
 def pairs(mask):return [(a[t],a[t+1]) for i,a in enumerate(S) for t in range(len(a)-1) if t not in mask[i] and t+1 not in mask[i]]
 def ranks(a):return [sum(y<x for y in a)+(sum(y==x for y in a)-1)/2 for x in a]
 counts=[Counter(a[o:]) for a,o in zip(S,op)]; N=sum(sum(c.values()) for c in counts);lengths=[sum(c.values()) for c in counts]
 c6=83/N*2*fsum((counts[i][v]-lengths[i]/83)*(counts[j][v]-lengths[j]/83) for i in range(9) for j in range(i+1,9) for v in range(83))
 e=Counter(v for i,a in enumerate(S) if i%2==0 for v in a[op[i]:]);w=Counter(v for i,a in enumerate(S) if i%2 for v in a[op[i]:]);er=ranks([e[v] for v in range(83)]);wr=ranks([w[v] for v in range(83)]);em=sum(er)/83;wm=sum(wr)/83
 rho=fsum((a-em)*(b-wm) for a,b in zip(er,wr))/sqrt(fsum((a-em)**2 for a in er)*fsum((b-wm)**2 for b in wr))
 return {'flatness':chisq(full,83),'b':chisq(keep(masks),83),'bc':chisq(keep(masked),83),'T_b':chisq(pairs(masks),83*82),'T_bc':chisq(pairs(masked),83*82),'EW_b':rho,'C6':c6}
