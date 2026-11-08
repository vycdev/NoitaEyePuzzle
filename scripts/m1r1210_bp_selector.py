"""Frozen language selection of certified puzzle namings; no language in R."""
from m1r1210_bp_models import *
import numpy as np,unicodedata
TABLES=None
def prepare():
 global TABLES
 TABLES={};sources=[]
 for x in read(R/'SOURCES1206.json')['books']:
  if x['role']!='calibration':continue
  text=re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',(ROOT/x['body']['path']).read_text().lower()).encode('ascii','ignore').decode()).strip()
  seq=np.array([ABC.index(c)for c in text],dtype=np.int64);ix=((seq[:-3]*27+seq[1:-2])*27+seq[2:-1])*27+seq[3:];counts=np.bincount(ix,minlength=27**4).astype(float);table=np.log((counts+1)/(counts.sum()+27**4))
  p=G/f'selector_{x["language"]}.npy';np.save(p,table);TABLES[x['language']]=table;sources.append(dict(book=x['book'],language=x['language'],source=x['body'],table=pin(p)))
 assert set(TABLES)=={'EN','FI'}
 dump('SELECTOR1206',dict(name='S1206',sources=sources,score='Maximum over EN/FI add-one joint character4gram log likelihood, mean per scored4gram; no body boundary crossing',tie='identity',members='Identity plus power1 alphabet reflection only when reflected tau is constant on every declared memory class and its legal key exactly reencrypts all cells',scope='One frozen rule per design, same calibration books and deterministic formula; reduced accidental short-trace collision classes do not supply universal naming transforms.',language_in_search=False,calibration_disjoint_all_plants=True))
def score(pt):
 global TABLES
 if TABLES is None:TABLES={l:np.load(G/f'selector_{l}.npy')for l in ('EN','FI')}
 ix=[]
 for rr in pt:
  a=np.asarray(rr,dtype=np.int64)
  if len(a)>=4:ix.extend((((a[:-3]*27+a[1:-2])*27+a[2:-1])*27+a[3:]).tolist())
 return {l:float(tab[ix].sum())/max(1,len(ix))for l,tab in TABLES.items()}
def reflect(o):
 k=resultkey(o);assert k['power']==1
 kk=k|dict(multiplier=(-k['multiplier'])%83,shift=(k['shift']+28*k['multiplier'])%83,tau=k['tau'][::-1])
 return o|dict(key={k:v for k,v in kk.items()if k!='tau'},tau=kk['tau'],plaintext=[[26-a for a in rr]for rr in o['plaintext']])
def select(o,cfg,ct):
 if o['status']!='SAT':return o,dict(selected='none',members=[])
 valid(o,cfg,ct);members=[('identity',o)]
 if o['key']['power']==1:
  candidate=reflect(o)
  try:valid(candidate,cfg,ct)
  except AssertionError:pass
  else:members.append(('reflection',candidate))
 rows=[];best=0
 for i,(name,q)in enumerate(members):
  s=score(q['plaintext']);rows.append(dict(member=name,scores=s,score=max(s.values()),exact_reencryption=True))
  if rows[i]['score']>rows[best]['score']:best=i
 return members[best][1],dict(selected=members[best][0],members=rows)
