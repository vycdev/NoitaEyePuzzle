"""Unchanged S1199 naming choice, restricted to legal equality-preserving keys."""
from sk1205_model import *
import numpy as np
_TABLES=None

def scores(pt,A=27):
 global _TABLES
 if _TABLES is None:_TABLES={lang:np.load(G/f'selector_{lang}.npy')for lang in('EN','FI')}
 if A==30:
  abc='abcdefghijklmnopqrstuvwxyzåäö ';pt=[[ABC.index(v)for v in unicodedata.normalize('NFKD',''.join(abc[a]for a in row)).encode('ascii','ignore').decode()]for row in pt]
 ix=[]
 for row in pt:
  a=np.asarray(row,np.int64)
  if len(a)>=4:ix.extend((((a[:-3]*27+a[1:-2])*27+a[2:-1])*27+a[3:]).tolist())
 return {lang:float(tab[ix].sum())/max(1,len(ix))for lang,tab in _TABLES.items()}

def reflect(o,c):
 A=c['alphabet'];k=o['key']|dict(tau=o['tau'][:A]);assert k['power']==1
 rk=k|dict(multiplier=(-k['multiplier'])%83,shift=(k['shift']+(A+1)*k['multiplier'])%83,tau=k['tau'][::-1]);return o|dict(key={k:v for k,v in rk.items()if k!='tau'},tau=rk['tau'],plaintext=[[A-1-a for a in row]for row in o['plaintext']])

def select(o,c,ct,classes):
 if o['status']!='SAT':return o,dict(selected='none',members=[])
 check(o,c,ct,classes);members=[('identity',o)]
 if o['key']['power']==1:members.append(('reflection',reflect(o,c)))
 rows=[];best=0
 for i,(name,q)in enumerate(members):
  check(q,c,ct,classes);s=scores(q['plaintext'],c['alphabet']);rows.append(dict(member=name,scores=s,score=max(s.values()),exact_physical_reencryption=True,ties_preserved=True))
  if rows[i]['score']>rows[best]['score']:best=i
 return members[best][1],dict(selected=members[best][0],members=rows,certified_class_size=len(members),language_enters_search=False)

def grade(o,a,c,ct,classes,tag):
 if o['status']!='SAT':return dict(status=o['status'],success=False,correct=None,seconds=o['seconds'],readable=False)
 check(o,c,ct,classes);assert encode(c,a['key'],a['sigma'],a['plaintext'])==ct
 q,sel=select(o,c,ct,classes);write(G/f'outputs/selected_{tag}.json',q)
 correct=sum(x==y for r,s in zip(q['plaintext'],a['plaintext'])for x,y in zip(r,s));return dict(status='SAT',correct=correct,total=1027,success=correct>=1007,seconds=o['seconds'],before=sum(x==y for r,s in zip(o['plaintext'],a['plaintext'])for x,y in zip(r,s)),equivalence_certified=True,all_residuals_same_ciphertext=True,selector=sel,selected=pin(G/f'outputs/selected_{tag}.json'))
