"""S1199: language chooses only among certified same-ciphertext namings."""
from m6e1202_model import *
import numpy as np,unicodedata
_TABLES=None
def normalize(s):return re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode()).strip()
def prepare():
 global _TABLES
 tabs={};sources=[]
 for x in read(R/'SOURCES1202.json')['books']:
  if x['role']!='calibration':continue
  text=normalize((ROOT/x['body']['path']).read_text());seq=np.fromiter((ABC.index(c)for c in text),np.int64)
  ix=((seq[:-3]*27+seq[1:-2])*27+seq[2:-1])*27+seq[3:]
  counts=np.bincount(ix,minlength=27**4).astype(np.float64)
  # Add-one joint 4-gram likelihood, normalized per scored character.
  table=np.log((counts+1)/(counts.sum()+27**4));path=G/f'selector_{x["language"]}.npy';np.save(path,table);tabs[x['language']]=table
  sources.append(dict(book=x['book'],language=x['language'],body=x['body'],normalized_chars=len(text),table=pin(path)))
 assert set(tabs)=={'EN','FI'};_TABLES=tabs
 write(R/'SELECTOR1202.json',dict(name='S1199',revision=1,sources=sources,training_only='Reserved calibration books; no plant, historical return, or Eye text trains these tables.',score='max(EN,FI) sum log((4gram count+1)/(total4grams+27^4)) / number of scored characters; body boundaries never crossed',ties='Keep solver output on exact tie',class_members='Identity; exact alphabet reflection when power=1. Unused tau and unused naming completions are plaintext-identical local equivalences, quotiented.',language_enters_search=False))
 return tabs
def scores(pt):
 global _TABLES
 if _TABLES is None:_TABLES={lang:np.load(G/f'selector_{lang}.npy')for lang in ('EN','FI')}
 ix=[]
 for row in pt:
  a=np.asarray(row,np.int64)
  if len(a)>=4:ix.extend((((a[:-3]*27+a[1:-2])*27+a[2:-1])*27+a[3:]).tolist())
 return {lang:float(tab[ix].sum())/max(1,len(ix))for lang,tab in _TABLES.items()}
def reflect(o):
 k=result_key(o);assert k['power']==1
 rk=k|dict(multiplier=(-k['multiplier'])%83,shift=(k['shift']+28*k['multiplier'])%83,tau=k['tau'][::-1])
 return o|dict(key={k:v for k,v in rk.items()if k!='tau'},tau=rk['tau'],plaintext=[[26-a for a in row]for row in o['plaintext']])
def select(o,cfg,ct):
 if o['status']!='SAT':return o,dict(selected='none',members=[])
 check(o,cfg,ct);members=[('identity',o)]
 if o['key']['power']==1:members.append(('reflection',reflect(o)))
 rows=[];best=0
 for i,(name,q)in enumerate(members):
  check(q,cfg,ct);s=scores(q['plaintext']);rows.append(dict(member=name,scores=s,score=max(s.values()),exact_physical_reencryption=True))
  if rows[i]['score']>rows[best]['score']:best=i
 return members[best][1],dict(selected=members[best][0],members=rows,certified_class_size=len(members),plaintext_identical_unused_key_completions_quotiented=True)
if __name__=='__main__':prepare()
