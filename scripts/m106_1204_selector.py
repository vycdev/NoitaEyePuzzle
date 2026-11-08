"""S1199 score, restricted to proved automorphisms of each finite clock."""
from m106_1204_models import *
import numpy as np,unicodedata
_TABLES=None

def prepare():
 global _TABLES
 tabs={};sources=[]
 for x in read(R/'SOURCES1204.json')['books']:
  if x['role']!='calibration':continue
  txt=re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',(ROOT/x['body']['path']).read_text().lower()).encode('ascii','ignore').decode()).strip();seq=np.fromiter((ABC.index(c)for c in txt),np.int64);ix=((seq[:-3]*27+seq[1:-2])*27+seq[2:-1])*27+seq[3:];counts=np.bincount(ix,minlength=27**4).astype(np.float64);tab=np.log((counts+1)/(counts.sum()+27**4));p=G/f'selector_{x["language"]}.npy';np.save(p,tab);tabs[x['language']]=tab;sources.append(dict(book=x['book'],language=x['language'],body=x['body'],table=pin(p)))
 _TABLES=tabs;return sources

def reflection_audit(cfg):
 # Every reachable pair under a and26-a, over every public cell/body reset.
 # A collision in context mapping forbids a universal reusable-table transform.
 mapping={};reverse={};pairs_count=0
 for b in range(9):
  pairs={(cfg['initial'],cfg['initial'])}
  for t in range(L[b]):
   pairs={(before(cfg,s,b,t),before(cfg,u,b,t))for s,u in pairs}
   if t:
    for s,u in pairs:
     c,d=cfg['context'][s],cfg['context'][u];pairs_count+=1
     if 'tau_fixed'in cfg:
      if cfg['steps'][cfg['tau_fixed'][c]]!=cfg['steps'][cfg['tau_fixed'][d]]:return dict(legal=False,first_cell=t,body=b,reason='Fixed numeric clock detents disagree under alphabet reflection',reachable_pairs_checked=pairs_count)
     elif(c in mapping and mapping[c]!=d)or(d in reverse and reverse[d]!=c):return dict(legal=False,first_cell=t,body=b,reason='No bijective reusable-context renaming exists',reachable_pairs_checked=pairs_count)
     mapping[c]=d;reverse[d]=c
   pairs={(advance(cfg,s,a,t),advance(cfg,u,26-a,t))for s,u in pairs for a in range(27)}
 missing_a=[c for c in range(cfg['contexts'])if c not in mapping];missing_b=[c for c in range(cfg['contexts'])if c not in reverse];mapping.update(zip(missing_a,missing_b))
 return dict(legal=True,context_map=[mapping[c]for c in range(cfg['contexts'])],reachable_pairs_checked=pairs_count)

def freeze(ds):
 sources=prepare();audits={d['name']:reflection_audit(d)for d in ds};dump('SELECTOR1204',dict(utc=utc(),name='S1199 adapted only by exact clock automorphism filter',sources=sources,score='maxEN/FIadd-onecharacter4gramloglikelihoodmean; body boundaries never crossed; identity on ties',members='Identity; alphabetreflection only when full DFA numeric-context conjugacy proof passes. Every candidate also independently physically reencrypts.',language_enters_search=False,reflection_audits=audits))
 return audits

def scores(pt):
 global _TABLES
 if _TABLES is None:_TABLES={l:np.load(G/f'selector_{l}.npy')for l in ('EN','FI')}
 ix=[]
 for row in pt:
  a=np.asarray(row,np.int64)
  if len(a)>=4:ix.extend((((a[:-3]*27+a[1:-2])*27+a[2:-1])*27+a[3:]).tolist())
 return {l:float(tab[ix].sum())/max(1,len(ix))for l,tab in _TABLES.items()}

def select(o,cfg,ct):
 if o['status']!='SAT':return o,dict(selected='none',members=[])
 valid(o,cfg,ct);members=[('identity',o)];audit=read(R/'SELECTOR1204.json')['reflection_audits'][cfg['name']]
 if o['key']['power']==1 and audit['legal']:
  k=resultkey(o);tau=[0]*cfg['contexts']
  for c,d in enumerate(audit['context_map']):tau[d]=k['tau'][c]
  rk=k|dict(multiplier=(-k['multiplier'])%83,shift=(k['shift']+28*k['multiplier'])%83,tau=tau);q=o|dict(key={k:v for k,v in rk.items()if k!='tau'},tau=tau,plaintext=[[26-a for a in rr]for rr in o['plaintext']]);valid(q,cfg,ct);members.append(('reflection',q))
 rows=[];best=0
 for i,(n,q)in enumerate(members):
  s=scores(q['plaintext']);rows.append(dict(member=n,scores=s,score=max(s.values()),physical_reencryption=True))
  if rows[-1]['score']>rows[best]['score']:best=i
 return members[best][1],dict(selected=members[best][0],members=rows)
