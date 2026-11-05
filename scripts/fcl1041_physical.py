"""Separate forward-card CL oracle, including small complete puzzle sets."""
import itertools
def readers(n,a):return [3*x for x in range(a)]if a<=27 else[n*x//a for x in range(a)]
def destinations(n,a,w):
 rs=readers(n,a);out=[]
 for letter in range(a):
  setting=w[letter%4];dest=[None]*n
  for group in (rs,[x for x in range(n)if x not in rs]):
   m=len(group)
   if not m:continue
   ordered=sorted(range(m),key=lambda r:((r+letter+3*setting)%5,(r+2*setting+letter//3)%m))
   for j,rank in enumerate(ordered):dest[group[ordered[(j+1+letter%3)%m]]]=(group[rank]-1)%n
  assert sorted(dest)==list(range(n));out.append(dest)
 return out
def enc(text,w,q,n=83,a=30):
 moves=destinations(n,a,w);rs=readers(n,a);output=[]
 for body in text:
  pos=q[:];ct=[]
  for letter in body:ct.append(pos.index(rs[letter]));pos=[moves[letter][s]for s in pos]
  output.append(ct)
 return output
def dec(ct,w,q,n=83,a=30):
 if sorted(q)!=list(range(n)):return None
 moves=destinations(n,a,w);rs=readers(n,a);out=[]
 for body in ct:
  pos=q[:];text=[]
  for g in body:
   if pos[g]not in rs:return None
   letter=rs.index(pos[g]);text.append(letter);pos=[moves[letter][s]for s in pos]
  out.append(text)
 return out
def brute(p):
 answers=set()
 for w in itertools.product(*p['dom']):
  for q in itertools.permutations(range(p['n'])):
   if any(x>=0 and q[j]!=x for j,x in enumerate(p['q'])):continue
   text=dec(p['ct'],w,list(q),p['n'],p['a'])
   if text is not None and all(t[:len(k)]==k for t,k in zip(text,p['cr'])):answers.add((tuple(w),q,tuple(map(tuple,text))))
 return answers
def grade(p,witness,answer):
 total=sum(map(len,p['ct']))
 if witness is None:return dict(owner_pass=False,exact=False,correct=0,total=total,emissions=0)
 w,q=witness['w'],witness['q'];assert sorted(q)==list(range(p['n']))and all(v in p['dom'][j]for j,v in enumerate(w))
 text=dec(p['ct'],w,q,p['n'],p['a']);assert text==witness['text']
 reen=enc(text,w,q,p['n'],p['a'])==p['ct'];original=enc(answer['text'],answer['w'],answer['q'],p['n'],p['a'])==p['ct']
 diffs=[(b,t)for b,(x,y)in enumerate(zip(text,answer['text']))for t,(i,j)in enumerate(zip(x,y))if i!=j];crib=all(t[:len(k)]==k for t,k in zip(text,p['cr']))
 return dict(owner_pass=reen and original and crib and total-len(diffs)>=math_ceil98(total),exact=not diffs,correct=total-len(diffs),total=total,emissions=1,reencrypts=reen,planted_reencrypts=original,crib_agrees=crib,residuals=diffs,certificate='TRIVIAL_EXACT'if not diffs else'TWO_LEGAL_CL_KEYS_SAME_COMPLETE_CIPHERTEXT')
def math_ceil98(n):return (98*n+99)//100
