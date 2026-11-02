from common901 import *
import ctypes as C,ast
I=C.c_int; LL=C.c_int64
OBS=C.CDLL(str(G/'observer.dylib'));NAT=C.CDLL(str(G/'vendor.dylib'));SRC=C.CDLL(str(G/'source.dylib'))
for name in ('literal_map','returns899','depths899'):getattr(OBS,name).argtypes=[C.POINTER(I)]*3
SRC.windows901.argtypes=[C.POINTER(I),C.POINTER(I),C.POINTER(I),I]
class Hit(C.Structure):_fields_=[(n,I)for n in ['i','j','s','t','u','v','d','n','rich','literal']]+[('f',I*83)]
NAT.discover.argtypes=[C.POINTER(I),C.POINTER(Hit),I];NAT.algebra.argtypes=[C.POINTER(I),C.POINTER(Hit),I,C.POINTER(LL)]
NAT.closures770.argtypes=[C.POINTER(I),I,LL,C.POINTER(LL)]
# Execute the unchanged earliest complete CMm5 predicate, without legacy imports.
_tree=ast.parse((P/'vendor/common770.py').read_text());_node=next(n for n in _tree.body if isinstance(n,ast.FunctionDef)and n.name=='gates')
exec(compile(ast.Module(body=[_node],type_ignores=[]),'vendor/common770.py','exec'))
def pack(pt):return (I*1027)(*(v for row in pt for v in row)),(I*9)(*map(len,pt))
def windows(pt):
 a,n=pack(pt);v=(I*5000)();num=SRC.windows901(a,n,v,1000);assert num>=0
 return sorted(tuple(v[5*k+j]for j in range(5))for k in range(num))
def source(pt):
 a,n=pack(pt);o=(I*6)();OBS.literal_map(a,n,o);m,r,j,l,u,c=map(int,o);d=(I*5)();OBS.depths899(a,n,d)
 return dict(MAPW=m>=12 and l<=5 and u>=2 and bool(c)and 327<=r<=399 and 100<=j<=122,text_M=m,text_R=r,text_J=j,text_largest=l,deep4plus=list(d))
def observe(ct):
 a,n=pack(ct);o=(I*82)();OBS.returns899(a,n,o);lag=list(o)[:64];bins=[sum(lag[l-1:h])for l,h in BINS];s2=sum(lag[:32]);g=list(o)[64:75]
 tests=[(s2>=45,'S2<45'),(s2<=95,'S2>95'),(bins[0]<=6,'bin0>6'),(bins[1]>=8,'bin1<8'),(bins[2]<=24,'bin2>24'),(bins[3]>=28,'bin3<28'),(bins[4]<=24,'bin4>24')]
 why=next((v for ok,v in tests if not ok),'PASS');yes=why=='PASS'
 return dict(S2=s2,bins=bins,lag=lag,gap_counts=g,doubles=int(o[75]),LATE5=yes,first_fail=why,JOINT51=yes and 2<=g[0]<=8 and 3<=g[1]<=15 and 18<=g[2]<=34)
def cm(ct,o):
 # Exact logical short-circuit of unchanged770 predicate, never a CMm5 estimate.
 if o['doubles']or not 45<=o['S2']<=95 or o['bins'][0]>6 or o['bins'][1]<8:return False
 a,_=pack(ct);hits=(Hit*2000)();n=NAT.discover(a,hits,2000);assert n>=0
 uf=list(range(1027));sizes=[1]*1027;off=[sum(L[:i])for i in range(9)]
 def root(x):
  while uf[x]!=x:uf[x]=uf[uf[x]];x=uf[x]
  return x
 for h in hits[:n]:
  for p in range(h.s,h.t):
   x,y=root(off[h.i]+p),root(off[h.j]+p+h.d)
   if x!=y:uf[y]=x;sizes[x]+=sizes[y]
 ss=[sizes[i]for i in range(1027)if uf[i]==i and sizes[i]>1];r=sum(ss);j=len(ss)
 if not (327<=r<=399 and 100<=j<=122 and max(ss,default=1)<=5):return False
 grouped=collections.defaultdict(list)
 for h in hits[:n]:grouped[h.i,h.j,h.d].append((h.s,h.t))
 merged=[]
 for (i,k,d),vv in sorted(grouped.items()):
  cur=None
  for s,t in sorted(vv):
   if cur is not None and s<cur[1]:cur[1]=max(cur[1],t)
   else:
    if cur is not None:merged.append((i,k,cur[0],cur[1],d))
    cur=[s,t]
  if cur is not None:merged.append((i,k,cur[0],cur[1],d))
 if len(merged)<12:return False
 v=(I*(len(merged)*5))(*(x for w in merged for x in w));walk=(LL*3)();NAT.closures770(v,len(merged),10**7,walk);assert not walk[2]
 out=(LL*8)();NAT.algebra(a,hits,n,out)
 z=dict(M_merged=len(merged),closures_m=int(walk[0]),triangle_agreements=int(out[5]),triangle_failures=int(out[6]),noncommuting=int(out[4]),component_sizes=ss,R=r,J=j,CM=False,**{k:o[k]for k in ['doubles','S2','bins']})
 return bool(gates(z)['CMm5'])
