"""Owned copy of disclosed 299 direct/stream counters and inverse-location machine.
No historical runtime import. Physical replay is independent of JS encoders.
"""
import collections, hashlib, itertools, json
from scipy.stats import beta
def direct(a,b):
 n=min(len(a),len(b)); ds=[i for i in range(n) if a[i]!=b[i]]
 if not ds or ds[0]==0:return None
 d=ds[0]; eq=[a[i]==b[i] for i in range(d,min(n,d+65))]; hits={i for i in range(1,len(eq)) if eq[i]}; starts=sorted(i for i in hits if i-1 not in hits); runs=[[i,next((j-i for j in range(i+1,len(eq)+1) if j not in hits),None)] for i in starts]
 mask=len(eq)>=25 and eq[:25]==[False]*4+[True]*4+[False]*4+[True]*13
 return {'d':d,'opportunities':len(eq)-1,'mask_eligible':len(eq)>=25,'mask':mask,'strict24':mask and d==24,'d24_eligible':d==24 and len(eq)>=25,'extended':mask and len(eq)>25 and eq[25],'runs':runs,'Lmax':max((n for _,n in runs),default=0),'N4':sum(n>=4 for _,n in runs),'N8':sum(n>=8 for _,n in runs),'returns':len(hits),'RF_numerator':sum(n for _,n in runs if n>=2)}
def streaming(a,b):
 d=None; prefix=0
 for x,y in zip(a,b):
  if x!=y:d=prefix;break
  prefix+=1
 if d is None or d==0:return None
 runs=[]; open_at=None; returns=0; opp=0; mask=True; eligible=False; extended=False
 pattern=[0]*4+[1]*4+[0]*4+[1]*13
 for lag in range(65):
  idx=d+lag
  if idx>=min(len(a),len(b)):break
  hit=a[idx]==b[idx]
  if lag<25:mask &= hit==bool(pattern[lag]);eligible=lag==24
  if lag==25:extended=hit
  if lag==0:continue
  opp+=1;returns+=hit
  if hit and open_at is None:open_at=lag
  if not hit and open_at is not None:runs.append([open_at,lag-open_at]);open_at=None
 if open_at is not None:runs.append([open_at,opp+1-open_at])
 mask=bool(eligible and mask)
 return {'d':d,'opportunities':opp,'mask_eligible':eligible,'mask':mask,'strict24':mask and d==24,'d24_eligible':d==24 and eligible,'extended':bool(mask and extended),'runs':runs,'Lmax':max([v for _,v in runs],default=0),'N4':sum(v>=4 for _,v in runs),'N8':sum(v>=8 for _,v in runs),'returns':returns,'RF_numerator':sum(v for _,v in runs if v>=2)}
def row(q,i,j):
 x=direct(q['S'][i],q['S'][j]); assert x==streaming(q['S'][i],q['S'][j]);return dict(cell=q['cell'],trial=q['trial'],arm=q['id'],language=q['language'],i=i,j=j,eligible=x is not None,**(x or {}))
# Deterministic chart RNG implements the pinned JS arithmetic and salt; no old engine is imported.
class Rand:
 def __init__(self,*tags):self.s=int.from_bytes(hashlib.sha256(json.dumps([271000000,*tags],separators=(',',':')).encode()).digest()[:4],'little')
 def below(self,n):
  mask=0xffffffff;self.s=(self.s+0x6d2b79f5)&mask;t=((self.s^(self.s>>15))*(self.s|1))&mask;t=((t+(((t^(t>>7))*(t|61))&mask))&mask)^t;return (((t^(t>>14))&mask)*n)>>32
def inverse(seq):
 x=[0]*len(seq)
 for i,v in enumerate(seq):x[v]=i
 return x
def chart(k,tag):
 r=Rand('chart',k['id'],k['trial'],tag);p=list(range(83))
 for region in (k['regionF'],k['regionN']):
  sh=region[:]
  for i in range(len(sh)-1,0,-1):
   j=r.below(i+1);sh[i],sh[j]=sh[j],sh[i]
  for x,y in zip(region,sh):p[x]=y
 return inverse(p)
def physical(q):
 k=q['key'];arm=q['id']; A=len(k['read']);reads=k['read']; invact=[inverse(p) for p in k['actions']];base=inverse(k['deck']);assert sorted(k['deck'])==list(range(83)) and len(set(reads))==A; spare=min(set(range(83))-set(reads)); cache={}; traces=[]
 for pt,ct,decl in zip(q['pt'],q['S'],q['trace']):
  state=base[:]; hist=[A]*12 if arm=='SR12' else []; last=None; tr=[];guards=0
  for a,c in zip(pt,ct):
   if arm=='TB3':loc=state[:]
   elif arm=='RP16':
    loc=base[:]
    for h in hist:loc=[invact[h][p] for p in loc]
   elif arm=='FA16':
    aa,bb=1,0
    for h in hist:bb=(bb+aa*k['beta'][h])%83;aa=aa*k['alpha'][h]%83
    z=pow(aa,-1,83);loc=[z*(p-bb)%83 for p in base]
   elif arm=='SR12':
    tag=sum((1<<i)*h for i,h in enumerate(hist))%83
    if tag not in cache:cache[tag]=chart(k,tag)
    loc=[cache[tag][p] for p in base]
   else:raise ValueError(arm)
   provisional_chart=loc[:]
   guard=last is not None and loc[last] in reads
   guard_site=loc[last] if guard else None
   if guard:
    other=loc.index(spare);loc[last],loc[other]=loc[other],loc[last];guards+=1
   assert 0<=a<A and loc[c]==reads[a] and loc.index(reads[a])==c and c!=last
   # retained machine state at onset: TB3 deck; others FIFO; previous output for every arm.
   tr.append({'chart':provisional_chart, 'guard_operation':[guard_site,spare,last,other] if guard else None, 'history':hist[:],'last':last,'deck':state[:] if arm=='TB3' else None,'guard':bool(guard),'guard_site':guard_site})
   last=c
   if arm=='TB3':state=[invact[a][p] for p in state]
   elif arm in ('RP16','FA16'):hist=(hist+[a])[-16:]
   else:hist=(hist+[a])[-12:]
  assert len(pt)==len(ct) and guards==decl['guards'];traces.append(tr)
 return traces
def cp(k,n):return [0.0 if not k else float(beta.ppf(.025,k,n-k+1)),1.0 if k==n else float(beta.ppf(.975,k+1,n-k))]
def controls():
 count=0
 for n in range(1,12):
  for bits in itertools.product((0,1),repeat=n):
   a=[0]*(n+2);b=[0,1]+list(bits);assert direct(a,b)==streaming(a,b);count+=1
 assert direct([0,1],[1,1]) is None and direct([0,0],[0,0]) is None
 for n in (13,17):
  a=[0]*80;b=[0,1]+[0]*n+[1]*(78-n);r=direct(a,b);assert r['runs']==[[1,n]];b[8]=1;assert direct(a,b)['Lmax']<n
 a=[0]*90;b=[0]+[1]*4+[0]*4+[1]*4+[0]*13+[1]*64;r=direct(a,b);assert r['mask'] and r['runs']==[[4,4],[12,13]];b[14]=1;assert not direct(a,b)['mask']
 a=[0]*80;b=[0,1]+[0]*78;assert direct(a,b)['runs']==[[1,64]]
 assert not direct([0]*5,[0,1,1,1,1])['mask_eligible'];assert direct([0,1],[0,2])['opportunities']==0
 for aa,bb in [([0,1],[1,1]),([0,0],[0,0]),([0]*5,[0,1,1,1,1]),([0,1],[0,2]),([0]*80,[0,1]+[0]*78)]:assert direct(aa,bb)==streaming(aa,bb)
 return {'binary_strings':count,'boundary_13_17_mask_broken_clipping_missing':'PASS'}
