"""Weighted count enumeration and labelled whole-vector permutation engines."""
import math,itertools,collections
from fractions import Fraction as F
import numpy as np
from scipy.stats import beta
from inputs267 import digest
B=131071
RESP=('corner','onset')
def cp(k,n,alpha=.05):return [0. if k==0 else float(beta.ppf(alpha/2,k,n-k+1)),1. if k==n else float(beta.ppf(1-alpha/2,k+1,n-k))]
def support(ns,k,cap=250000):
 ways=[1]+[0]*k
 for n in ns:
  ways=[min(cap+1,sum(ways[max(0,j-n):j+1])) for j in range(k+1)]
 return ways[k]
def allocations(ns,k,prefix=()):
 if len(ns)==1:
  if 0<=k<=ns[0]:yield prefix+(k,)
  return
 for a in range(max(0,k-sum(ns[1:])),min(ns[0],k)+1):yield from allocations(ns[1:],k-a,prefix+(a,))
def pearson(ns,x):
 N=sum(ns);K=sum(x)
 if len(ns)<2 or K==0 or K==N:return F(0)
 return sum(F((N*a-n*K)**2,n*K*(N-K)) for n,a in zip(ns,x))
def setup(nslist,ks):
 coef=[];constant=F(0)
 for ns,k in zip(nslist,ks):
  N=sum(ns)
  if len(ns)<2 or k in (0,N):coef.append([F(0)]*len(ns));continue
  coef.append([F(N*N,k*(N-k)*n) for n in ns]);constant-=F(N*k,N-k)
 scale=math.lcm(*(v.denominator for row in coef for v in row));weights=[[int(v*scale) for v in row] for row in coef]
 bound=sum(sum(w*n*n for w,n in zip(ws,ns)) for ws,ns in zip(weights,nslist))
 assert bound<2**63,(bound,nslist,ks)
 return scale,constant,weights
def score(xlist,weights):return sum(w*a*a for xs,ws in zip(xlist,weights) for a,w in zip(xs,ws))
def exact(nslist,xlist,limit=250000):
 ks=list(map(sum,xlist));supports=[support(ns,k,limit) for ns,k in zip(nslist,ks)]
 if math.prod(supports)>limit:return None
 scale,const,weights=setup(nslist,ks);observed=score(xlist,weights)
 tables=[];den=1
 for ns,k,ws in zip(nslist,ks,weights):
  table=[];den*=math.comb(sum(ns),k)
  for xs in allocations(ns,k):table.append((sum(w*a*a for w,a in zip(ws,xs)),math.prod(math.comb(n,a) for n,a in zip(ns,xs))))
  tables.append(table)
 numerator=0;maxscore=-1;topmass=0
 for joint in itertools.product(*tables):
  s=sum(z[0] for z in joint);mass=math.prod(z[1] for z in joint)
  if s>=observed:numerator+=mass
  if s>maxscore:maxscore=s;topmass=mass
  elif s==maxscore:topmass+=mass
 p=F(numerator,den)
 return dict(method='exact',p=float(p),p_fraction=str(p),support=math.prod(supports),attainable_tied_floor=str(F(topmass,den)),B=0,exceedances=None,MC_interval95=None,scale=scale,score=observed,constant=str(const),statistic=float(F(observed,scale)+const))
def design(rows,response):
 ns=[];xs=[];langs=[];books=[]
 for lang in sorted(set(r['language'] for r in rows)):
  rr=[r for r in rows if r['language']==lang];bs=sorted(set(r['book'] for r in rr));books.append(bs);langs.append(lang)
  ns.append([sum(r['book']==b for r in rr) for b in bs]);xs.append([sum(r[response] for r in rr if r['book']==b) for b in bs])
 return langs,books,ns,xs

def sample_whole(rows,seed,B=B,record=True):
 """Uniform permutations of labelled rows; both response columns share every draw."""
 rr=sorted(rows,key=lambda r:r['uid']);rng=np.random.Generator(np.random.PCG64(np.random.SeedSequence(seed)))
 _,_,ns,_=design(rr,'corner');xs={r:design(rr,r)[3] for r in RESP}
 specs={r:setup(ns,list(map(sum,xs[r]))) for r in RESP};counts={r:0 for r in RESP};tied={r:0 for r in RESP};samples=[]
 histograms={r:collections.Counter() for r in RESP}
 groups=[]
 for lang in sorted(set(r['language'] for r in rr)):
  g=[r for r in rr if r['language']==lang];bs=sorted(set(r['book'] for r in g));slots=np.array([r['book'] for r in g]);ys=np.array([[int(r[v]) for v in RESP] for r in g],dtype=np.int64)
  groups.append((lang,g,bs,slots,ys))
 obs={r:score(xs[r],specs[r][2]) for r in RESP}
 for start in range(0,B,4096):
  m=min(4096,B-start);ss={r:np.zeros(m,dtype=np.int64) for r in RESP};saved=[[] for _ in range(min(m,4))] if start==0 and record else []
  for li,(lang,g,bs,slots,ys) in enumerate(groups):
   indices=rng.permuted(np.broadcast_to(np.arange(len(g)),(m,len(g))),axis=1);z=ys[indices]
   for bi,b in enumerate(bs):
    xx=z[:,slots==b,:].sum(axis=1)
    for ri,r in enumerate(RESP):ss[r]+=xx[:,ri]**2*specs[r][2][li][bi]
   for si,s in enumerate(saved):s.append(dict(language=lang,permutation=indices[si].tolist(),uids=[r['uid'] for r in g]))
  for r in RESP:
   counts[r]+=int(np.sum(ss[r]>=obs[r]));tied[r]+=int(np.sum(ss[r]==obs[r]));histograms[r].update(map(int,ss[r]))
  for si,s in enumerate(saved):samples.append(dict(draw=start+si,groups=s,scores={r:int(ss[r][si]) for r in RESP},tail={r:bool(ss[r][si]>=obs[r]) for r in RESP}))
 return {r:dict(method='Monte Carlo',p=(1+counts[r])/(B+1),p_fraction=str(F(1+counts[r],B+1)),B=B,exceedances=counts[r],ties=tied[r],MC_interval95=cp(counts[r],B),arithmetic_floor=1/(B+1),scale=specs[r][0],score=obs[r],constant=str(specs[r][1]),statistic=float(F(obs[r],specs[r][0])+specs[r][1])) for r in RESP},samples,{r:sorted(histograms[r].items()) for r in RESP}

def holm(tests):
 order=sorted(range(len(tests)),key=lambda i:(F(tests[i]['p_fraction']),tests[i]['cohort'],tests[i]['response']));last=F(0)
 for j,i in enumerate(order):
  last=max(last,min(F(1),F(tests[i]['p_fraction'])*(len(tests)-j)));tests[i]['holm_fraction']=str(last);tests[i]['holm_p']=float(last);tests[i]['reject_01']=last<=F(1,100)
 return tests

def instrument(ns,di,ei,control,prob,R=512,B=16383):
 rng=np.random.default_rng(np.random.SeedSequence([267000000,1,di,ei,int(control)]));x=[]
 for nn in ns:
  pp=np.full(len(nn),.01);pp[0]=prob
  if control:pp[:]=np.dot(pp,nn)/sum(nn)
  x.append(rng.binomial(np.array(nn),pp,size=(R,len(nn))))
 cache={};out=[];audits=[]
 for j in range(R):
  xx=[a[j].tolist() for a in x];ks=tuple(map(sum,xx));T=sum(pearson(nn,aa) for nn,aa in zip(ns,xx));ex=exact(ns,xx,10000)
  if ex:p=ex['p'];method='exact';pfrac=ex['p_fraction'];nex=None
  else:
   if ks not in cache:
    nr=np.random.default_rng(np.random.SeedSequence([267000000,2,di,*ks]));scale,const,ws=setup(ns,ks);s=np.zeros(B,dtype=np.int64);auds=[]
    for nn,k,w in zip(ns,ks,ws):
     # Count law differs from the production labelled-vector sampler.
     aa=nr.multivariate_hypergeometric(nn,k,size=B,method='marginals');s+=(aa**2*np.array(w)).sum(axis=1);auds.append(aa[:4].tolist())
    s.sort();cache[ks]=(s,scale,const,ws,auds)
   s,scale,const,ws,auds=cache[ks];obs=score(xx,ws);nex=int(B-np.searchsorted(s,obs,side='left'));p=(1+nex)/(B+1);pfrac=str(F(1+nex,B+1));method='Monte Carlo'
   if j<8:audits.append(dict(replicate=j,ns=ns,x=xx,ks=ks,observed=str(T),null_sorted=s.tolist(),scale=scale,constant=str(const),p_fraction=pfrac,first_allocations=auds))
  out.append(dict(design=di,effect=prob,control=control,replicate=j,x=xx,statistic=str(T),p_fraction=pfrac,p=p,reject=p<=.00025,method=method))
 hits=sum(a['reject'] for a in out);lower=0. if hits==0 else float(beta.ppf(.05,hits,R-hits+1))
 return dict(design=di,effect=prob,control=control,rejections=hits,n=R,power=hits/R,lower95_one_sided=lower),out,audits

def maximum_tie_floor(nslist,xlist):
 """Exact minimum attainable inclusive tail mass, even when full support is huge."""
 ks=list(map(sum,xlist));scale,c,ws=setup(nslist,ks);mass=1;den=1
 for ns,K,w in zip(nslist,ks,ws):
  D={0:(0,1)}
  for n,coef in zip(ns,w):
   E={}
   for used,(value,weight) in D.items():
    for a in range(min(n,K-used)+1):
     k=used+a;s=value+coef*a*a;m=weight*math.comb(n,a)
     if k not in E or s>E[k][0]:E[k]=(s,m)
     elif s==E[k][0]:E[k]=(s,E[k][1]+m)
   D=E
  mass*=D[K][1];den*=math.comb(sum(ns),K)
 return str(F(mass,den))
