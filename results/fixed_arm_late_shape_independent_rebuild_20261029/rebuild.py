#!/usr/bin/env python3
import os
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']: os.environ[k]='1'
import json,hashlib,math,random,statistics,itertools,csv,sys,time
from fractions import Fraction
from pathlib import Path
P=Path(__file__).resolve().parent; G=P/'generated'; ARMS=('TB3','FA16','RA12'); NAMES=('S2','E8','early','late','slope','ratio'); EDGES=((0,4),(4,8),(8,16),(16,32),(32,64))
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,x): Path(p).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def encode(x):
 if isinstance(x,float) and math.isinf(x): return '+inf' if x>0 else '-inf'
 if isinstance(x,dict): return {k:encode(v) for k,v in x.items()}
 if isinstance(x,(tuple,list)): return [encode(v) for v in x]
 return x
def decode(x): return {'+inf':float('inf'),'-inf':float('-inf')}.get(x,x) if isinstance(x,str) else x
def jhash(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def chart(k,h):
 tag=[271000000,'chart',k['id'],k['trial'],h]; state=int.from_bytes(hashlib.sha256(json.dumps(tag,separators=(',',':')).encode()).digest()[:4],'little'); out=list(range(83))
 for region in (k['regionF'],k['regionN']):
  p=region.copy()
  for i in range(len(p)-1,0,-1):
   state=(state+0x6d2b79f5)&0xffffffff
   t=((state^(state>>15))*(1|state))&0xffffffff
   t=(t+(((t^(t>>7))*(61|t))&0xffffffff))&0xffffffff ^ t
   z=(t^(t>>14))&0xffffffff; j=(z*(i+1))>>32
   p[i],p[j]=p[j],p[i]
  for a,b in zip(region,p):out[a]=b
 return out
def replay(q, inverse=False):
 k=q['key']; reads=k['read']; bank=set(reads); spare=next(i for i in range(83) if i not in bank); chars=0; residual=0; guardcounts=[]; cache={}
 for plain,cipher in zip(q['pt'],q['S']):
  deck=k['deck'].copy(); hist=[len(reads)]*12 if q['id']=='RA12' else []; last=-1; guards=0
  for a,c in zip(plain,cipher):
   if q['id']=='TB3': p=deck.copy()
   elif q['id']=='FA16':
    aa=1;bb=0
    for h in hist: bb=(aa*k['beta'][h]+bb)%83;aa=aa*k['alpha'][h]%83
    p=[k['deck'][(aa*i+bb)%83] for i in range(83)]
   else:
    key=tuple(hist)
    if key not in cache:cache[key]=chart(k,hist)
    p=[deck[j] for j in cache[key]]
   pos=p.index(last) if last>=0 else -1
   if pos in bank:p[pos],p[spare]=p[spare],p[pos];guards+=1
   if inverse:
    scatter={p[site]:i for i,site in enumerate(reads)}; got=scatter.get(c,-1); residual+=got!=a; use=got
    if use<0: raise ValueError('unreadable ciphertext')
   else: residual+=p[reads[a]]!=c;use=a
   last=c if inverse else p[reads[a]]
   if q['id'] in ('TB3','RA12'):deck=[deck[j] for j in k['actions'][use]]
   if q['id']=='FA16':hist=(hist+[use])[-16:]
   if q['id']=='RA12':hist=(hist+[use])[-12:]
   chars+=1
  guardcounts.append(guards)
 return chars,residual,guardcounts
def count1(S):
 c=[0]*64;o=[0]*64
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   a,b=S[i],S[j]; n=min(len(a),len(b)); d=next((x for x in range(n) if a[x]!=b[x]),n)
   if d==0 or d==n:continue
   for t in range(d+1,min(n,d+65)):
    l=t-d-1;o[l]+=1;c[l]+=a[t]==b[t]
 return c,o
def count2(S):
 c=[0]*64;o=[0]*64
 for a,b in itertools.combinations(S,2):
  d=None
  for t,(x,y) in enumerate(zip(a,b)):
   if d is None:
    if x!=y:d=t
   elif d>0 and t-d<=64:
    o[t-d-1]+=1;c[t-d-1]+=x==y
 return c,o
def calc(c,o):
 C=[sum(c[a:b]) for a,b in EDGES];O=[sum(o[a:b]) for a,b in EDGES];s=sum(C[:4]); early=late=slope=ratio=None
 if s and all(O[:4]):
  early=C[0]/s;late=C[3]/s;xx=[2.5,6.5,12.5,24.5]; yy=[math.log((v+.5)/w) for v,w in zip(C[:4],O[:4])]; w=O[:4]; mx=sum(x*z for x,z in zip(xx,w))/sum(w);my=sum(y*z for y,z in zip(yy,w))/sum(w);slope=sum(z*(x-mx)*(y-my) for x,y,z in zip(xx,yy,w))/sum(z*(x-mx)**2 for x,z in zip(xx,w))
  plateau=Fraction(sum(C[1:4]),sum(O[1:4])); near=Fraction(sum(C[1:3]),sum(O[1:3]))
  if plateau and near:
   u=Fraction(C[0],O[0])/plateau;v=Fraction(C[3],O[3])/near
   ratio=float(u/v) if v else (float('inf') if u else None)
 return encode(dict(S2=s,E8=sum(C[:2])/s if s else None,E8_fraction=[sum(C[:2]),s] if s else None,early=early,late=late,slope=slope,ratio=ratio,lag_counts=c,opportunities=o,bins=C,bin_opportunities=O))
def score(q):
 c,o=count1(q['S']);assert (c,o)==count2(q['S']);return dict(id=q['id'],trial=q['trial'],language=q['language'],source_hash=q['source_hash'],base_key_hash=q['base_key_hash'],**calc(c,o))
def quant(xs):
 v=sorted(x for x in xs if x is not None and not math.isnan(x));n=len(v)
 if not n:return dict(n=0,missing=len(xs),median=None,central95=None)
 lo=math.ceil(.025*n);hi=math.ceil(.975*n)
 return encode(dict(n=n,missing=len(xs)-n,infinite=sum(math.isinf(x) for x in v),median=statistics.median(v),central95=[v[lo-1],v[hi-1]],ranks=[lo,hi]))
def delta(a,b):
 if a is None or b is None:return None
 z=a-b;return None if math.isnan(z) else z
def sign(ds):
 p=sum(x>0 for x in ds);n=sum(x<0 for x in ds);m=p+n;return dict(positive=p,negative=n,ties=len(ds)-m,numerator=sum(math.comb(m,i) for i in range(p,m+1)),denominator=2**m,holm_floor=min(1,2**(1-m)))
def aggregate(ss,bootstrap=True):
 by={(r['trial'],r['id']):r for r in ss};ids=sorted({r['trial'] for r in ss});cells={};pairs={};tests={}
 for arm in ARMS:
  cells[arm]={}
  for lang in ('all','en','fi'):
   a=[r for r in ss if r['id']==arm and (lang=='all' or r['language']==lang)];z={k:quant([decode(r[k]) for r in a]) for k in NAMES}
   for dst,src,sz in [('pooled_counts','bins',5),('pooled_opportunities','bin_opportunities',5),('lag_counts','lag_counts',64),('lag_opportunities','opportunities',64)]:z[dst]=[sum(r[src][i] for r in a) for i in range(sz)]
   z['pooled_rates']=[c/o if o else None for c,o in zip(z['pooled_counts'],z['pooled_opportunities'])];cells[arm][lang]=z
 for arm in ARMS[1:]:
  rows=[];ds=[]
  for t in ids:
   a=by[t,'TB3'];b=by[t,arm]; ea=a['E8_fraction'];eb=b['E8_fraction'];ds.append(Fraction(*ea)-Fraction(*eb) if ea and eb else None)
   rows.append(dict(trial=t,language=a['language'],**{k:delta(decode(a[k]),decode(b[k])) for k in NAMES}))
  good=[x for x in ds if x is not None];v=sign(good);v['missing']=len(ds)-len(good);v['p']=v['numerator']/v['denominator'];v['floor_pass']=v['holm_floor']<.01;tests[arm]=v
  pairs[arm]={lang:{k:quant([r[k] for r in rows if lang=='all' or r['language']==lang]) for k in NAMES} for lang in ('all','en','fi')}
  if bootstrap:
   rng=random.Random(287900000); strata={l:[r for r in rows if r['language']==l] for l in ('en','fi')}; samples={k:[] for k in NAMES}
   for _ in range(4096):
    draw=[rng.choice(strata[l]) for l in ('en','fi') for _ in range(len(strata[l]))]
    for k in NAMES:
     xs=sorted(r[k] for r in draw if r[k] is not None)
     if xs:samples[k].append(statistics.median(xs))
   pairs[arm]['bootstrap']={k:quant(x) for k,x in samples.items()}
 order=sorted(ARMS[1:],key=lambda a:(tests[a]['p'],a));running=0
 for rank,a in enumerate(order):running=max(running,min(1,(2-rank)*tests[a]['p']));tests[a]['holm_p']=running
 for a in ARMS[1:]:tests[a]['outcome']='UNRESOLVED' if not tests[a]['floor_pass'] else ('SIGNIFICANT' if tests[a]['holm_p']<.01 else 'NOT SIGNIFICANT')
 return encode(dict(groups=len(ids),cells=cells,paired_TB3_minus_arm=pairs,directional=tests,eye_marginal_scalars={'early':4/66,'late':34/66,'slope':.010473108393564188,'ratio':.4958886780518659},assumption='Exchangeable independent group direction signs under the null; pairing alone does not establish this.',bootstrap='4096 stratified whole-triplet resamples; conditional on finite books/source prior.'))
def read(p):return [json.loads(x) for x in Path(p).read_text().splitlines()]
def compare(a,b,path='',bad=None,schemas=None):
 if bad is None:bad=[];schemas=[]
 if isinstance(a,dict) and isinstance(b,dict):
  for k in a.keys()-b.keys():schemas.append(['missing historical',path+'/'+k])
  for k in b.keys()-a.keys():schemas.append(['extra historical',path+'/'+k])
  for k in a.keys()&b.keys():compare(a[k],b[k],path+'/'+k,bad,schemas)
 elif isinstance(a,list) and isinstance(b,list):
  if len(a)!=len(b):bad.append([path,'length',len(a),len(b)])
  for i,(x,y) in enumerate(zip(a,b)):compare(x,y,path+'/'+str(i),bad,schemas)
 elif isinstance(a,(int,float)) and not isinstance(a,bool) and isinstance(b,(int,float)) and not isinstance(b,bool):
  if (isinstance(a,int) and isinstance(b,int) and a!=b) or not math.isclose(a,b,abs_tol=1e-9,rel_tol=1e-10):bad.append([path,a,b])
 elif a!=b:bad.append([path,a,b])
 return bad,schemas
def r_key_hash(k):return jhash({a:b for a,b in k.items() if a not in ('id','H')})
def validate(packets,scores,ids,physical=True):
 assert len(packets)==len(scores)==3*len(ids) and len(set(ids))==len(ids); seen={}; characters=0
 for q,r in zip(packets,scores):
  t=q['trial'];arm=q['id'];assert t in ids and arm in ARMS and (t,arm) not in seen;seen[t,arm]=q
  assert q['language']==('en' if t%9<3 else 'fi');assert q['source_hash']==jhash(q['pt']);assert len(q['pt'])==len(q['S'])==9 and sum(map(len,q['pt']))==1027 and all(len(a)==len(b) for a,b in zip(q['pt'],q['S']))
  assert all(all(a!=b for a,b in zip(s,s[1:])) for s in q['S']);assert not any(compare(score(q),r))
  if physical:
   a,b,g=replay(q);a2,b2,g2=replay(q,True);assert a==a2==1027 and b==b2==0 and g==g2==[v['guards'] for v in q['trace']];characters+=a
 for t in ids:
  x,y,z=[seen[t,a] for a in ARMS];assert r_key_hash(x['key'])==x['base_key_hash'];assert x['pt']==y['pt']==z['pt'] and x['book']==y['book']==z['book'] and x['source_hash']==y['source_hash']==z['source_hash'] and x['base_key_hash']==y['base_key_hash']==z['base_key_hash']
  assert all(y['key'][k]==v for k,v in x['key'].items() if k not in ('id','H'));assert all(z['key'][k]==v for k,v in x['key'].items() if k not in ('id','H','actions'))
 return dict(packets=len(packets),groups=len(ids),characters=characters,forward_residual=0,inverse_residual=0,doubles=0)
def write_scores(packets,path):
 with open(path,'w') as f:
  for p in packets:f.write(json.dumps(score(p),separators=(',',':'),allow_nan=False)+'\n')
def deliver(ss,dest):
 dest.mkdir(parents=True,exist_ok=True); summary=aggregate(ss,True);dump(dest/'SUMMARY.json',summary)
 with (dest/'CASES.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=['trial','id','language','source_hash','base_key_hash']+list(NAMES));w.writeheader();w.writerows({k:r[k] for k in w.fieldnames} for r in ss)
 (dest/'REPORT.md').write_text('# Independent fixed-arm calculation\n\n'+ '\n'.join(f"{a}: {summary['directional'][a]['outcome']}, Holm p={summary['directional'][a]['holm_p']:.12g}." for a in ARMS[1:])+'\n')
 return summary
def finalizer(ss,summary):
 assert not any(compare(aggregate(ss,True),summary));return True
