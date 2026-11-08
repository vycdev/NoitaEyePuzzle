"""Frozen S1199 score, certified identity/reflection only; projected alphabet view."""
from hv1201_model import *
import numpy as np,unicodedata
TABLES={}
def projected(c,pt):
 abc='abcdefghijklmnopqrstuvwxyzåäö 'if c['alphabet']==30 else ABC[:c['alphabet']]
 return [[ABC.index(unicodedata.normalize('NFKD',abc[a]).encode('ascii','ignore').decode())for a in row]for row in pt]
def scores(c,pt):
 if not TABLES:
  for l in('EN','FI'):
   p=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/generated/rg1199')/f'selector_{l}.npy';TABLES[l]=np.load(p)
 ix=[]
 for row in projected(c,pt):
  a=np.asarray(row,np.int64)
  if len(a)>=4:ix.extend((((a[:-3]*27+a[1:-2])*27+a[2:-1])*27+a[3:]).tolist())
 return {l:float(tab[ix].sum())/max(1,len(ix))for l,tab in TABLES.items()}
def select(o,c,ct):
 if o['status']!='SAT':return o,dict(selected='none',members=[])
 check(o,c,ct);members=[('identity',o)];A=c['alphabet']
 if o['key']['power']==1:
  k=o['key'];q=o|dict(key=k|dict(multiplier=(-k['multiplier'])%83,shift=(k['shift']+(A+1)*k['multiplier'])%83),tau=o['tau'][::-1],plaintext=[[A-1-a for a in r]for r in o['plaintext']]);check(q,c,ct);members.append(('reflection',q))
 rows=[];best=0
 for i,(name,q)in enumerate(members):
  ss=scores(c,q['plaintext']);rows.append(dict(member=name,scores=ss,score=max(ss.values()),exact_reencryption=True))
  if rows[i]['score']>rows[best]['score']:best=i
 return members[best][1],dict(selected=members[best][0],members=rows)
def grade(o,c,ct,a):
 assert o['status']!='UNSAT','Known legal puzzle plant rejected';q,s=select(o,c,ct);check(o,c,ct);assert encode(c,a['key'],a['sigma'],a['plaintext'])==ct
 n=sum(x==y for r,t in zip(q.get('plaintext',[]),a['plaintext'])for x,y in zip(r,t))if q['status']=='SAT'else None
 return dict(status=q['status'],correct=n,equivalence_certified=q['status']=='SAT',all9_exact_reencryption=q['status']=='SAT',success=n is not None and n>=1007,selection=s,seconds=o['seconds'])
