"""Scalar TC puzzle rules and exact, explicitly conditional prose sources."""
from tc1245_common import *
import functools,unicodedata
from collections import deque
defs('generated/wf1261/frozen/kc1152_models.py',{'readers','banks','encode','decode'},globals())
defs('generated/wf1261/frozen/tc2_1165_models.py',{'defect','endpoint','canonical_tape','legal','pulls','physical','uniform_key'},globals())
defs('generated/wf1261/frozen/rj1224_models.py',{'compose','inverse','trace','union_source'},globals())
V=[(7,97),(8,95)]
def skeleton(kind='S3'):
 if kind=='S3':
  d=read(ROOT/'results/cleanroom_1242_20261110/S3_CONTRACT_REPLAY1242.json');old=read(ROOT/'results/coreskel3_1225_20261109/SKELETON1225.json')['windows'];ws=[w for i,w in enumerate(old) if i not in (10,11)];release=V
 else:
  d=read(ROOT/'results/cleanroom_1242_20261110/SKELETON_FREEZE1242.json');ws=[dict(i=w['left'][0],start=w['left'][1],j=w['right'][0],other_start=w['right'][1],length=w['length']) for w in d['windows']];r=read(R/'DISCOVERY_ROOT1245.json')['rows'][0];assert r['status']=='OPTIMAL';release=list(map(tuple,r['released_cells']))
 es=[(tuple(a),tuple(b)) for a,b in d['opening']+d['mask']];es += [((w['i'],w['start']+i),(w['j'],w['other_start']+i)) for w in ws for i in range(w['length']) if (w['j'],w['other_start']+i) not in release]
 return es,ws,release
@functools.lru_cache(None)
def corpus(lang,role):
 out=[]
 for b in read(R/'SOURCES1245.json')['books']:
  if b['language']==lang and b['role']==role:
   assert pin(ROOT/b['body']['path'])==b['body'];raw=(ROOT/b['body']['path']).read_text();ps=[]
   for para in re.split(r'\n\s*\n',raw):
    s=unicodedata.normalize('NFKD',para.lower()).encode('ascii','ignore').decode();s=re.sub('[^a-z]+',' ',s).strip()
    if len(s)>=140:ps.append(s)
   assert ps;out.append((b['book'],ps))
 assert len(out)==2;return out
def plant(lang,seed,role='development',kind='S3',unrelated=False,support=4):
 rng=random.Random(seed);bs=corpus(lang,role);bid,paras=bs[seed%len(bs)];pt=[];source=[]
 for length in L:
  choices=[(i,s) for i,s in enumerate(paras) if len(s)>=length+2];i,s=rng.choice(choices);off=rng.randrange(1,len(s)-length);pt.append([ABC.index(c) for c in s[off:off+length]]);source.append(dict(book=bid,paragraph=i,offset=off,length=length))
 es,ws,release=skeleton(kind)
 if not unrelated:
  groups=union_source([],extra=es)
  for g in groups:
   value=pt[g[0][0]][g[0][1]]
   for b,t in g:pt[b][t]=value
 key=wide_key(seed+10000,support);ct=physical(pt,key['T'],key['q']);ct2,_=trace(pt,key['T'],key['q']);assert ct==ct2
 p=dict(ciphertext=ct,copies=[[a[0],a[1],b[0],b[1],1] for a,b in es]);a=dict(seed=seed,language=lang,role=role,skeleton=kind,plaintext=pt,T=key['T'],q=key['q'],source=source,release=release,source_prior='Independent within-paragraph windows, A27 accent fold, then explicit source-class projection; artificial copied prose, not natural full passages.')
 return p,a
def crib(pt,rung,kind='S3'):
 release=set(map(tuple,skeleton(kind)[2]));out=[]
 for b,row in enumerate(pt):
  count={'K':len(row),'T':len(row),'L100':min(100,len(row)),'L49':min(49,len(row)),'OT12':12,'R':0}[rung]
  out.append([v if t<count and (rung in ('K','T') or (b,t) not in release) else None for t,v in enumerate(row)])
 return out
def verify(p,k):
 n=p.get('n',83);a=p.get('a',27);T=k['T'];q=k['q'];pt=k['plaintext'];assert sorted(q)==list(range(n));assert wide_legal(T,n,a,p.get('support',4),legacy=p.get('legacy',False));assert physical(pt,T,q,n,a)==p['ciphertext'];assert encode(pt,pulls(T,n),q,n,a)==p['ciphertext'];assert decode(p['ciphertext'],pulls(T,n),q,n,a)==pt
 for b,row in enumerate(p.get('crib',[])):
  for t,v in enumerate(row):assert v is None or pt[b][t]==v
 for b,t,c,u,l in p.get('copies',[]):assert pt[b][t:t+l]==pt[c][u:u+l]
 for name,actual in [('T',T),('q',q)]:
  fixed=p.get('fixed_key',{}).get(name,p.get('fixed_'+name));assert fixed is None or actual==fixed
 for j,row in p.get('fixed_actions',{}).items():assert T[int(j)]==row
 return True
def matched_null(p,seed,kind='S3'):
 rng=random.Random(seed);ct=p['ciphertext'];bad=[r[:] for r in ct];es,ws,release=skeleton(kind);protected={c for e in es for c in e}|{(b,t) for b,row in enumerate(ct) for t in range(min(49,len(row)))}
 # Protect complete borders as well, to preserve every selected isomorph.
 for w in ws:
  for b,s in [(w['i'],w['start']),(w['j'],w['other_start'])]:protected.update((b,t) for t in range(max(0,s-1),min(len(ct[b]),s+w['length']+1)))
 swaps=[]
 for _ in range(10000):
  b=rng.randrange(len(ct));free=[t for t in range(len(ct[b])) if (b,t) not in protected]
  if len(free)<2:continue
  s,t=rng.sample(free,2)
  if bad[b][s]==bad[b][t]:continue
  bad[b][s],bad[b][t]=bad[b][t],bad[b][s]
  if any(x==y for x,y in zip(bad[b],bad[b][1:])):bad[b][s],bad[b][t]=bad[b][t],bad[b][s];continue
  swaps.append([b,s,t])
  if len(swaps)==24:break
 assert len(swaps)==24 and bad!=ct;assert all(collections.Counter(x)==collections.Counter(y) for x,y in zip(ct,bad));assert all(bad[b][t]==ct[b][t] for b,t in protected)
 cert=dict(seed=seed,swaps=swaps,changed_cells=sum(x!=y for row,z in zip(ct,bad) for x,y in zip(row,z)),protected=len(protected),same_histograms=True,no_doubles=True,all_selected_windows_and_borders_identical=True,scope='Paired isomorph-preserving shuffle, not asserted mathematically TC-impossible. Cribs preserved as paired natural text; no true-language routing.')
 return dict(p,ciphertext=bad),cert


def wide_local(row,j,rs,s,legacy=False):
 n=len(row)
 if sorted(row)!=list(range(n)):return False
 moved=sum(i!=v for i,v in enumerate(row))
 if j==0 and moved:return False
 if legacy:
  if defect(row)>2 or defect(row)%2:return False
 elif j and moved!=s:return False
 return all((row[r]+1)%n!=rs[j] for r in rs)
def wide_legal(T,n,a,s,legacy=False):
 return len(T)==a and all(len(row)==n and wide_local(row,j,banks(n,a),s,legacy) for j,row in enumerate(T))
def wide_key(seed,s,n=83,a=27,unmoved=()):
 rng=random.Random(seed);rs=banks(n,a);T=[list(range(n))];attempts=[]
 assert 2<=s<=n
 for j in range(1,a):
  count=0
  while True:
   count+=1;subset=sorted(rng.sample(range(n),s));images=subset[:]
   while True:
    rng.shuffle(images)
    if all(u!=v for u,v in zip(subset,images)):break
   row=list(range(n))
   for u,v in zip(subset,images):row[u]=v
   if j in unmoved:row=list(range(n))
   if wide_local(row,j,rs,s):break
  T.append(row);attempts.append(count)
 q=list(range(n));rng.shuffle(q);assert wide_legal(T,n,a,s)
 return dict(T=T,q=q,rejection_attempts=attempts)
