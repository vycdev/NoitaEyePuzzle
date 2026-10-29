import json, sys, math, hashlib, re, collections, pathlib, random, statistics
from itertools import combinations
D=pathlib.Path(__file__).resolve().parent
ARMS=('LF4','LF3','K0','TB3'); CAND=ARMS[:3]
L=[98,102,117,101,136,123,118,119,113]; OPEN=[24,24,24,5,9,5,20,20,20]
PAIRS=[(0,1,24),(0,2,24),(1,2,24),(3,4,5),(3,5,5),(3,6,5),(3,7,5),(3,8,5),(4,5,5),(4,6,9),(4,7,9),(4,8,9),(5,6,5),(5,7,5),(5,8,5),(6,7,20),(6,8,20),(7,8,20)]
PREFIX=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
def js_hash(x): return hashlib.sha256(json.dumps(x,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def lcp(a,b):
 for i,(x,y) in enumerate(zip(a,b)):
  if x!=y:return i
 return min(len(a),len(b))
def tree(S):return [lcp(S[i],S[j]) for i,j in combinations(range(9),2)]
def physical(k,inp,decode=False):
 n=len(k['deck']); A=len(k['read']); loc=[0]*n
 for i,v in enumerate(k['deck']):loc[v]=i
 inv=[]
 for action in k['actions']:
  q=[0]*n
  for j,p in enumerate(action):q[p]=j
  inv.append(q)
 latin=k['id'].startswith('LF'); h=[0]*(k['H'] if latin else 0); last=-1; out=[]; guards=0
 spare=next(i for i in range(n) if i not in k['read'])
 for v in inp:
  sites=k['read'][:]
  if last>=0 and loc[last] in sites:sites[sites.index(loc[last])]=spare;guards+=1
  g=sum(h)
  if decode:
   assert loc[v] in sites
   j=sites.index(loc[v]); a=(g-j)%A if latin else j; c=v
  else:
   a=v; j=(g-a)%A if latin else a; c=loc.index(sites[j])
  assert 0<=a<A
  out.append(a if decode else c);last=c;loc=[inv[a][p] for p in loc]
  if latin:h=h[1:]+[a]
 return out,guards
def validate(rows,n,ns):
 assert len(rows)==8*n
 m={}
 for r in rows:
  i=r['index']; t=r['truth']; nu=r['null']; assert 0<=i<n and t in ARMS and isinstance(nu,bool)
  assert r['trial']==ns+i and r['namespace']==ns and r['fold']==(i if n==2 else (i//2)%8)
  assert r['language']==('en' if i%2==0 else 'fi') and r['book']==(1400 if i%2==0 else 11940)
  key=(i,t,nu);assert key not in m;m[key]=r
  S=r['S'];assert list(map(len,S))==L and tree(S)==PREFIX and all(all(a!=b for a,b in zip(s,s[1:])) for s in S)
 for i in range(n):
  sources=[]
  for t in ARMS:
   a=m[i,t,False];b=m[i,t,True];S=a['S'];T=b['S'];p=a['pt'];k=a['key']
   assert a['source_hash']==js_hash(p) and a['key_hash']==js_hash(k) and b['parent_hash']==js_hash(S)
   assert tree(p)==PREFIX; sources.append(a['source_hash']);gu=0
   for pt,c in zip(p,S):
    enc,g=physical(k,pt);dec,_=physical(k,c,True);assert enc==c and dec==pt;gu+=g
   assert gu==a['guards']
   P=b['null_receipt']['P'];assert sorted(P)==list(range(83))
   for j in range(9):
    assert collections.Counter(S[j])==collections.Counter(T[j]);assert S[j][:OPEN[j]+1]==T[j][:OPEN[j]+1]
   for h in a['H']:
    for j,start in ((h['i'],h['start']),(h['j'],h['other_start'])):
     for v,w in zip(S[j][start:start+h['length']],T[j][start:start+h['length']]):assert P[v]==w
  assert len(set(sources))==1
 return m
def bursts(S):
 out=[]
 for i,j,o in PAIRS:
  eq=[a==b for a,b in zip(S[i],S[j])]; assert eq[o-1]
  last=max((t for t in range(o,len(eq)) if eq[t]),default=o-1)
  t=o
  while t<=last:
   if eq[t]:t+=1;continue
   s=t
   while t<=last and not eq[t]:t+=1
   if t<=last:out.append(t-s)
 return out
def recount(S):
 result=[]
 for i,j,o in PAIRS:
  mask=''.join('=' if a==b else '!' for a,b in zip(S[i],S[j])); tail=mask[o-1:]; result += [len(x) for x in re.findall(r'(?<==)!+(?==)',tail)]
 return result
def auc(x,y):return sum((a>b)+.5*(a==b) for a in x for b in y)/(len(x)*len(y))
def rankauc(x,y):
 z=sorted([(v,1) for v in x]+[(v,0) for v in y]);rank=0;pos=0; k=0
 while k<len(z):
  j=k+1
  while j<len(z) and z[j][0]==z[k][0]:j+=1
  rank+=sum(v for _,v in z[k:j])*(k+1+j)/2;pos+=sum(v for _,v in z[k:j]);k=j
 return (rank-pos*(pos+1)/2)/(len(x)*len(y))
def bootstrap_scores(n, count, get_scores):
 import numpy as np
 rng=random.Random(355200000); vals=[[],[],[]]
 for _ in range(count):
  idx=[rng.choice(range(0,n,2)) for _ in range(n//2)]+[rng.choice(range(1,n,2)) for _ in range(n//2)]
  mult=[idx.count(i) for i in range(n)]
  for v,s in zip(vals,get_scores(mult)):
   v.append(auc([s[i,'LF4',False] for i in idx],[s[i,'LF3',False] for i in idx]))
 return {name:[float(x) for x in np.quantile(v,[.025,.975])] for name,v in zip(('S1','S2_fixed','S2_refit'),vals)},vals

def process(rows,n,ns,bootstrap=0,fixture=None):
 import numpy as np
 m=validate(rows,n,ns); hist={}; hs={}
 for key,r in m.items():
  b=bursts(r['S']); assert b==recount(r['S']) and all(1<=x<=120 for x in b)
  if fixture is not None: b=fixture['bursts'][str(key[0])][key[1]+('_null' if key[2] else '')]
  c=collections.Counter(b);hist[key]=np.array([c.get(i,0) for i in range(1,121)],dtype=np.int64);hs[key]=dict(sorted(c.items()))
 spec=json.loads((D/'S1_SPECTRUM.json').read_text()); s1=np.log(np.array(spec['LF4']['probabilities'])/np.array(spec['LF3']['probabilities']))
 def v1(h):return float(h[:24]@s1[:24]+h[24:].sum()*s1[24])
 scores1={k:v1(h) for k,h in hist.items()}
 folds=[i if n==2 else (i//2)%8 for i in range(n)]
 def s2(mults):
  model={}
  for f in set(folds):
   counts={a:sum((hist[i,a,False]*mults[i] for i in range(n) if folds[i]!=f),np.zeros(120,dtype=np.int64)) for a in CAND}
   model[f]={a:(counts[a]+.5)/(counts[a].sum()+60) for a in CAND}
  return {k:float(h@np.log(model[folds[k[0]]]['LF4']/model[folds[k[0]]]['LF3'])) for k,h in hist.items()}, {str(f):{a:((model[f][a]*(sum(hist[i,a,False].sum()*mults[i] for i in range(n) if folds[i]!=f)+60))-.5).round().astype(int).tolist() for a in CAND} for f in model}
 scores2,spectra=s2([1]*n)
 if fixture is not None and fixture.get("scores") is not None:
  scores1={k:fixture["scores"][k[1]][k[0]] for k in hist}; scores2=scores1.copy()
 def calc(scores,indices):return auc([scores[i,'LF4',False] for i in indices],[scores[i,'LF3',False] for i in indices])
 A=[calc(s,list(range(n))) for s in (scores1,scores2)]
 for s,a in zip((scores1,scores2),A):assert abs(a-rankauc([s[i,'LF4',False] for i in range(n)],[s[i,'LF3',False] for i in range(n)]))<1e-12
 intervals={}; draws={}
 if bootstrap:
  intervals,draws=bootstrap_scores(n,bootstrap,lambda mult:(scores1,scores2,scores2 if fixture is not None and fixture.get("scores") is not None else s2(mult)[0]))
 summary={}
 for a in ARMS:
  for null in (False,True):
   ks=[(i,a,null) for i in range(n)]; summary[a+('_null' if null else '')]={'burst_counts':[int(hist[k].sum()) for k in ks],'histogram':{str(j):int(sum(hist[k][j-1] for k in ks)) for j in range(1,121) if sum(hist[k][j-1] for k in ks)},'S1':[scores1[k] for k in ks],'S2':[scores2[k] for k in ks]}
 ties=[sum(scores[i,'LF4',False]==scores[j,'LF3',False] for i in range(n) for j in range(n)) for scores in (scores1,scores2)]
 return {'fixture_label': fixture.get('label') if fixture is not None else None, 'n':n,'namespace':ns,'auc':A,'ties':ties,'denominator':n*n,'intervals':intervals,'spectra':spectra,'summary':summary},draws
if __name__=='__main__':
 path,n,ns,out,boots=sys.argv[1:];rows=[json.loads(s) for s in open(path)]; result,draws=process(rows,int(n),int(ns),int(boots));pathlib.Path(out).write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
