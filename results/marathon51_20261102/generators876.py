"""SITE_FREE stream factories: no file reads or observer geometry imports.

All nine streams are 256 ticks before the observer crops them. All parameters
are fixed in PROTOCOL before pilot. Neither algorithm receives Eye positions.
"""
import random,hashlib,json
def rng_for(*x):
 return random.Random(int.from_bytes(hashlib.sha256(json.dumps([876,*x],separators=(',',':')).encode()).digest()[:8],'little'))
def quota(trial,injected_site=None):
 r=rng_for('quota',trial);streams=[];events=[]
 for body in range(9):
  counts=[0]*83;s=[];modes=[]
  for t in range(256):
   # Two-back slips and four-place motor echoes are mutually exclusive choices.
   u=r.randrange(192)
   if t>=2 and u==0 and s[-2]!=s[-1]:face=s[-2];mode='slip2'
   elif t>=4 and 1<=u<=4 and s[-4]not in s[-2:]:face=s[-4];mode='echo4'
   else:
    legal=[c for c in range(83)if c not in s[-2:]];candidates=r.sample(legal,4)
    best=min(counts[c]for c in candidates);face=r.choice([c for c in candidates if counts[c]==best]);mode='balance'
   s.append(face);counts[face]+=1;modes.append(mode)
  streams.append(s);events.append(modes)
 provenance=[dict(origin='synthetic_rng',kind='usage_and_memory')]
 if injected_site is not None:
  # Functional leak canary only. Production never supplies this argument.
  t=int(injected_site[2])%254+1
  face=(streams[0][t]+1)%83
  while face in (streams[0][t-1],streams[0][t+1]):face=(face+1)%83
  streams[0][t]=face
  provenance.append(dict(origin='results/eye_return_ties_20261030/SITES.json',kind='eye_site',value=injected_site))
 return dict(streams=streams,site_free=True,provenance=provenance,carries_message=False,events=events)

def tracker(trial,A,book):
 r=rng_for('tracker',trial,A);library=[]
 for _ in range(8):
  start=r.randrange(len(book)-32);library.append(book[start:start+32])
 charts=[]
 for _ in range(4):
  chart=list(range(83));r.shuffle(chart);charts.append(chart)
 streams=[];texts=[];keys=[]
 for body in range(9):
  rho=list(range(83));r.shuffle(rho);tables=[[rho[c]for c in chart]for chart in charts]
  order=[r.randrange(8)for _ in range(8)];shifts=[[r.randrange(A)for _ in range(4)]for _ in range(8)]
  pt=sum([library[q]for q in order],[]);ct=[]
  for t,a in enumerate(pt):
   phase=t%4;previous=ct[-1]if ct else -1
   bank=[c for c in tables[phase]if c!=previous][:A]
   ct.append(bank[(a+shifts[t//32][phase])%A])
  streams.append(ct);texts.append(pt);keys.append(dict(A=A,tables=tables,shifts=shifts,order=order))
 return dict(streams=streams,pt=texts,keys=keys,site_free=True,carries_message=True,provenance=[dict(origin='public_book',kind='contiguous_patterns'),dict(origin='synthetic_rng',kind='charts_and_order')],library=library)
