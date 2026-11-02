"""Sixteen frozen label-invariant packet observables. No machine/key access."""
from runtime900 import np,collections,itertools,math,OPEN
NAMES=[f'O{i:02}'for i in range(1,17)]
def div(a,b):return float(a/b)if b else 0.
def canonical(w):
 d={};return tuple(d.setdefault(x,len(d))for x in w)
def measure(S):
 xs=[p[o:]for p,o in zip(S,OPEN)];arcs=[];inside=[];lens=[];serial=[];cross=nest=arc_pairs=0;tri=rev=flow=eligible=0;renew=[];outreuse=[];disc=[];windows=[]
 rcount=np.zeros((9,83),int);Z=np.zeros((9,83),float);H=np.zeros((83,83),float)
 lag_num=np.zeros(83);lag_den=np.zeros(83)
 for b,x in enumerate(xs):
  n=len(x);positions=collections.defaultdict(list)
  for t,c in enumerate(x):positions[c].append(t)
  aa=[]
  for c,ps in positions.items():
   rr=[(s,t)for s,t in zip(ps,ps[1:])if t-s>=13];aa.extend(rr);rcount[b,c]=len(rr)
   for s,t in rr:inside.append(len(set(x[s+1:t])));lens.append(t-s)
   for (s,t),(u,v)in zip(rr,rr[1:]):
    if t==u:serial.append((math.log(t-s),math.log(v-u)))
  aa.sort();arcs.append(aa)
  for j,(s,t)in enumerate(aa):
   for u,v in aa[j+1:]:cross+=int(s<u<t<v);nest+=int(s<u<v<t)
  arc_pairs+=len(aa)*(len(aa)-1)//2
  for s,t in aa:
   if t<n-1:outreuse.append(any(x[u:u+2]==x[t:t+2]for u in range(max(0,t-12))))
  for i in range(n-2):
   for j in range(i+13,n-2):tri+=int(x[i:i+3]==x[j:j+3]);rev+=int(x[i:i+3]==x[j:j+3][::-1])
  for i in range(n-1):
   for j in range(i+13,n-1):
    flow+=int(x[i:i+2]==x[j:j+2])-int(x[i:i+2]==x[j:j+2][::-1]);eligible+=1
  for a,c in zip(x,x[1:]):H[a,c]+=1;H[c,a]+=1
  Z[b]=np.bincount(x,minlength=83)-n/83
  seen=set()
  for m,c in enumerate(x,1):
   seen.add(c)
   if m>=13:disc.append(len(seen)/m)
  for i in range(n-23):
   pat=canonical(x[i:i+24])
   if 24-len(set(pat))>=3:windows.append((b,i,pat))
  for d in range(13,min(83,n)):
   lag_num[d]+=sum(a==c for a,c in zip(x,x[d:]));lag_den[d]+=n-d
 ZG=Z@Z.T;tr=float(np.trace(ZG));eig=float(np.linalg.eigvalsh(ZG)[-1]);cos=[]
 for i,j in itertools.combinations(range(9),2):cos.append(div(ZG[i,j],math.sqrt(ZG[i,i]*ZG[j,j])))
 H2=H@H;graph=div(float(np.sum(H2*H.T)),max(1,float(np.trace(H2)))**1.5)
 shared=sum(int(np.minimum(rcount[i],rcount[j]).sum())for i,j in itertools.combinations(range(9),2))
 wc=collections.defaultdict(list);coll=0
 for b,t,pat in windows:
  coll+=sum(a!=b or t-u>=24 for a,u in wc[pat]);wc[pat].append((b,t))
 corr=0.
 if len(serial)>1:
  z=np.asarray(serial);s=z.std(axis=0)
  if min(s)>0:corr=float(np.mean((z[:,0]-z[:,0].mean())*(z[:,1]-z[:,1].mean()))/np.prod(s))
 comb={13,14,26,28,39,42,52,56,65,70,78};rate=np.divide(lag_num,lag_den,out=np.zeros(83),where=lag_den>0)
 a=[rate[d]for d in range(13,83)if d in comb];b=[rate[d]for d in range(13,83)if d not in comb]
 return [float(np.mean(inside))if inside else 0.,div(float(np.var(lens)),float(np.mean(lens))**2)if lens else 0.,div(cross,arc_pairs),div(nest,arc_pairs),corr,float(tri),float(rev),div(flow,eligible),graph,div(eig,tr),float(np.var(cos)),float(shared),float(np.mean(outreuse))if outreuse else 0.,float(coll),float(np.mean(disc))if disc else 0.,float(np.mean(a)-np.mean(b))]
