"""Relabelling-invariant step320 bank; no source/key/arm inputs."""
from collections import Counter,defaultdict
from itertools import combinations,groupby
import numpy as np
from scipy.stats import rankdata
from legacy_counters import OPEN,NAMES,measure

def ratio(a,b): return a/b if b else 0.
def hist(xs,bounds):
 c=np.zeros(len(bounds))
 for x in xs:c[next(i for i,b in enumerate(bounds) if x<=b)]+=1
 return c/max(len(xs),1)
def detect(S):
 """Python sliding-window replay of the published canonical isomorph detector."""
 cuts=[max([0]+[next((k for k,(a,b) in enumerate(zip(s,t)) if a!=b),min(len(s),len(t))) for t in S[:i]]) for i,s in enumerate(S)]
 hits=[]
 for i,j in combinations(range(9),2):
  x,y=S[i],S[j]
  for off in range(1-len(x),len(y)):
   lo=max(cuts[i],cuts[j]-off,0,-off);hi=min(len(x),len(y)-off)
   if hi-lo<24:continue
   e=lo;last=-1;distinct=ident=0;m={};rev={};cnt=Counter()
   for s in range(lo,hi):
    while e<hi:
     a,b=x[e],y[e+off]
     if (a in m and m[a]!=b) or (b in rev and rev[b]!=a):break
     if not cnt[a]:m[a]=b;rev[b]=a;distinct+=1
     cnt[a]+=1;ident+=a==b;e+=1
    L=e-s
    if e>last:
     if L>=24 and 4*ident<=L and L-distinct>=3:hits.append(dict(i=i,j=j,start=s,end=e,other_start=s+off,other_end=e+off))
     last=e
    a,b=x[s],y[s+off];cnt[a]-=1;ident-=a==b
    if not cnt[a]:del m[a];del rev[b];distinct-=1
 return hits

def features(S,drop=-1,H=None):
 out={};context={};keep=[i for i in range(9) if i!=drop]
 def emit(block,name,value):out[block+'.'+name]=float(value)
 bounds=[1,2,3,4,8,16,32,float('inf')]
 pairs=[];run=[];gap=[];lag_bins=[1,2,3,4,5,6,7,8,16,24,32,48,64,96,float('inf')]
 hits=np.zeros(len(lag_bins));den=np.zeros(len(lag_bins));halves=[[],[]];ew=[[],[]]
 for i,j in combinations(keep,2):
  n=min(len(S[i]),len(S[j]));d=next((t for t in range(n) if S[i][t]!=S[j][t]),n)
  r=np.array([S[i][t]==S[j][t] for t in range(d+1,n)],dtype=float);pairs.append((i,j,d,r))
  for k,v in enumerate(r,1):b=next(z for z,u in enumerate(lag_bins) if k<=u);hits[b]+=v;den[b]+=1
  for b,seq in enumerate(np.array_split(r,2)):halves[b].extend(seq)
  ew[int(i%2==j%2)].extend(r)
  run.extend(sum(1 for _ in g) for v,g in groupby(r) if v)
  ix=np.flatnonzero(r);gap.extend(np.diff(ix).tolist())
 for b in range(len(lag_bins)):emit('P','lagbin_%02d'%b,ratio(hits[b],den[b]))
 for l in range(1,17):
  tab=np.zeros((2,2))
  for _,_,_,r in pairs:
   for a,b in zip(r,r[l:]):tab[int(a),int(b)]+=1
  emit('P','autocorr_%02d'%l,(tab[1,1]+.5)/(sum(tab[1])+1)-(tab[0,1]+.5)/(sum(tab[0])+1))
 for name,xs,bb in [('run',run,[1,2,3,4,5,6,7,8,12,float('inf')]),('gap',gap,bounds)]:
  for k,v in enumerate(hist(xs,bb)):emit('P',name+'_%02d'%k,v)
 for k in range(2):emit('P','half_%d'%k,np.mean(halves[k]) if halves[k] else 0);emit('P','ew_%d'%k,np.mean(ew[k]) if ew[k] else 0)
 emit('P','max_run',max(run,default=0))
 # Categories: ABC, AAB, ABA, ABB, AAA. All are equality partitions.
 cats=[];tr=np.zeros((5,5));halfcat=[[],[]]
 for gidx,g in enumerate([(0,1,2),(6,7,8)]):
  seq=[]
  if all(i in keep for i in g):
   a,b,c=[S[i] for i in g];n=min(map(len,[a,b,c]));d=next((t for t in range(n) if len({a[t],b[t],c[t]})>1),n)
   for t in range(d+1,n):
    z=4 if a[t]==b[t]==c[t] else 1 if a[t]==b[t] else 2 if a[t]==c[t] else 3 if b[t]==c[t] else 0;seq.append(z)
  cats.append(seq)
  for k in range(5):emit('T','triple%d_cat%d'%(gidx,k),ratio(seq.count(k),len(seq)))
  for a,b in zip(seq,seq[1:]):tr[a,b]+=1
  for k,x in enumerate(np.array_split(np.array(seq,dtype=int),2)):halfcat[k].extend(x.tolist())
 both=sum(cats,[])
 for k in range(5):emit('T','pooled_cat%d'%k,ratio(both.count(k),len(both)))
 for a in range(5):
  for b in range(5):emit('T','transition%d%d'%(a,b),ratio(tr[a,b],sum(tr[a])))
 for l in range(1,9):
  eq=sum(sum(a==b for a,b in zip(s,s[l:])) for s in cats);n=sum(max(0,len(s)-l) for s in cats);emit('T','samecat_lag%d'%l,ratio(eq,n))
 for h in range(2):
  for k in range(5):emit('T','half%d_cat%d'%(h,k),ratio(halfcat[h].count(k),len(halfcat[h])))
 U=[S[i][OPEN[i]:] for i in keep];rec=[];count_h=np.zeros(8);ent=[];coll=[]
 for s in U:
  pos={}
  for t,x in enumerate(s):
   if x in pos:rec.append(t-pos[x])
   pos[x]=t
  c=Counter(s);p=np.array(list(c.values()),dtype=float)/len(s)
  ent.append(-sum(p*np.log(p)));coll.append(sum(p*p))
  for x in range(83):count_h[min(c[x],7)]+=1
 for k,v in enumerate(hist(rec,bounds)):emit('S','recurrence_bin%d'%k,v)
 for l in range(1,17):emit('S','lag%d'%l,ratio(sum(sum(a==b for a,b in zip(s,s[l:])) for s in U),sum(max(0,len(s)-l) for s in U)))
 for w in [4,8,16,32]:
  vals=[len(set(s[t:t+w]))/w for s in U for t in range(len(s)-w+1)]
  emit('S','distinct%d_mean'%w,np.mean(vals) if vals else 0);emit('S','distinct%d_std'%w,np.std(vals) if vals else 0)
 for n in [2,3]:
  total=repeated=pairsame=0
  for s in U:
   c=Counter(tuple(s[t:t+n]) for t in range(len(s)-n+1));total+=sum(c.values());repeated+=sum(v-1 for v in c.values());pairsame+=sum(v*(v-1)//2 for v in c.values())
  emit('S','ngram%d_excess'%n,ratio(repeated,total));emit('S','ngram%d_paircount'%n,pairsame)
 opp=consistent=0
 for s in U:
  ctx=defaultdict(list)
  for t in range(len(s)-3):ctx[tuple(s[t:t+3])].append(s[t+3])
  for vs in ctx.values():opp+=len(vs)*(len(vs)-1)//2;consistent+=sum(a==b for a,b in combinations(vs,2))
 context=dict(opportunities=opp,consistent_pairs=consistent,consistency=ratio(consistent,opp),has_opportunity=int(opp>0))
 for k,v in context.items():emit('S','context3_'+k,v)
 for k,v in enumerate(count_h/max(1,83*len(U))):emit('S','label_count_bin%d'%k,v)
 emit('S','entropy',np.mean(ent) if ent else 0);emit('S','collision',np.mean(coll) if coll else 0)
 # Card block: original312 E8/S2, chi-square b/bc and155 marginals.
 total=early=0;runs32=[];late=0;ewret=[[],[]]
 for i,j,d,r in pairs:
  short=r[:32];total+=sum(short);early+=sum(short[:8]);late+=sum(short[16:]);ewret[int(i%2==j%2)].extend(short)
  runs32.extend(sum(1 for _ in g) for v,g in groupby(short) if v)
 emit('C','E8',ratio(early,total));emit('C','S2',total)
 def flat(s):
  n=len(s);return ratio(83*sum(v*v for v in Counter(s).values())-n*n,n)
 pooled=sum(U,[]);b=flat(pooled)
 H=detect(S) if H is None else H
 masks=[set(range(o)) for o in OPEN]
 for h in H:
  if h['i'] not in keep or h['j'] not in keep:continue
  masks[h['i']].update(range(h['start'],h['end']));masks[h['j']].update(range(h['other_start'],h['other_end']))
 emit('C','b',b);emit('C','bc',flat([v for i in keep for t,v in enumerate(S[i]) if t not in masks[i]]));emit('C','flatness',flat(sum([S[i] for i in keep],[])))
 for name,mask in [('T_b',[set(range(o)) for o in OPEN]),('T_bc',masks)]:
  seq=[(s[t],s[t+1]) for i,s in enumerate(S) if i in keep for t in range(len(s)-1) if t not in mask[i] and t+1 not in mask[i]];n=len(seq)
  emit('C',name,ratio(6806*sum(v*v for v in Counter(seq).values())-n*n,n))
 E=Counter(sum([S[i][OPEN[i]:] for i in keep if i%2==0],[]));W=Counter(sum([S[i][OPEN[i]:] for i in keep if i%2],[]));er=rankdata([E[a] for a in range(83)]);wr=rankdata([W[a] for a in range(83)])
 emit('C','EW_b',np.corrcoef(er,wr)[0,1] if np.std(er)*np.std(wr) else 0)
 cc=np.zeros(4);oo=np.zeros(4);edges=[(0,4),(4,8),(8,16),(16,32)]
 for _,_,_,r in pairs:
  for k,(a,b) in enumerate(edges):cc[k]+=sum(r[a:b]);oo[k]+=len(r[a:b])
 x=np.array([2.5,6.5,12.5,24.5]);y=np.log((cc+.5)/np.maximum(oo,1));mx=ratio(sum(x*oo),sum(oo));my=ratio(sum(y*oo),sum(oo))
 slope=ratio(sum(oo*(x-mx)*(y-my)),sum(oo*(x-mx)**2))
 early_rate=ratio(cc[0],oo[0]);plateau=ratio(sum(cc[1:]),sum(oo[1:]));near=ratio(sum(cc[1:3]),sum(oo[1:3]));late_rate=ratio(cc[3],oo[3])
 # Finite convention: undefined or infinite canonical ratios map to0 plus indicator.
 ratio_defined=bool(plateau and near and late_rate)
 emit('C','F_early',ratio(cc[0],sum(cc)));emit('C','F_late',ratio(cc[3],sum(cc)));emit('C','log_rate_slope',slope)
 emit('C','R_early_over_R_flat',early_rate/plateau/(late_rate/near) if ratio_defined else 0);emit('C','R_ratio_defined',ratio_defined)
 for k,v in enumerate(hist(runs32,[1,2,3,4,8,float('inf')])):emit('C','run32_%d'%k,v)
 emit('C','max_run32',max(runs32,default=0))
 for k in ['AC6','SHORT_RUN','GAP_CV2','HAZARD_3_MINUS_1','EW_CONTRAST','AC4_EXCESS','PATTERN3']:
  emit('C','legacy_'+k,measure(S,[k],drop)['values'][k])
 assert all(np.isfinite(v) for v in out.values())
 return out,context

NAMES_FEATURES=list(features([[i%83 for i in range(n)] for n in [98,102,117,101,136,123,118,119,113]])[0])
BLOCKS={k:[i for i,n in enumerate(NAMES_FEATURES) if n.startswith(k+'.')] for k in 'PTSC'}
