from common884 import *
import common884 as cm
sys.modules['common876']=cm
O=relocated('observer884',ROOT/'results/marathon51_20261102/observer876.py')
RC=relocated('recount884',ROOT/'results/marathon51_20261102/recount876.py')
CL=C.CDLL(str(G/'cycles884.dylib'));CL.closures870.argtypes=[C.c_void_p,C.c_int];CL.closures870.restype=C.c_uint64
def closures(w):
 v=[x for h in w for x in h];return int(CL.closures870((C.c_int*len(v))(*v),len(w)))
O.closures=closures
def observe(ct):
 z=O.metrics(ct);b=z['bins'];z.update(E8=sum(b[:2])/z['S2']if z['S2']else None,Omega=sum(z['gaps'][1::2])/sum(z['gaps'])if sum(z['gaps'])else None,doubles=sum(x==y for s in ct for x,y in zip(s,s[1:])))
 base=z['doubles']==0 and 45<=z['S2']<=95 and b[0]<=6 and b[1]>=8 and 327<=z['R']<=399 and 100<=z['J']<=122
 mf=z['M']>=12 and z['closures_m']>=7 and z['noncommuting']>=119 and z['triangle']>=25 and z['triangle_fail']==0
 z['CMm']=base and mf;z['JOINT51']=z['LATE5'] and 2<=z['gaps'][0]<=8 and 3<=z['gaps'][1]<=15 and 18<=z['gaps'][2]<=34
 clauses=[('S2',45<=z['S2']<=95),('bin0',b[0]<=6),('bin1',b[1]>=8),('bin2',b[2]<=24),('bin3',b[3]>=28),('bin4',b[4]<=24)]
 z['first_fail']=next((k for k,v in clauses if not v),'PASS');return z
def tiecounts(ct):
 n=d=0
 for a,b in itertools.combinations(ct,2):
  f=next((j for j,(x,y)in enumerate(zip(a,b))if x!=y),min(len(a),len(b)))
  for t in range(f+1,min(f+65,len(a),len(b))):n+=a[t]==b[t];d+=1
 return [n,d]
