from common882 import *
# Reuse the uncapped 876 observer with task-local compiled detector/storage.
sys.modules['common876']=sys.modules['common882']
O=relocated('observer876',ROOT/'results/marathon51_20261102/observer876.py')
RC=relocated('recount876',ROOT/'results/marathon51_20261102/recount876.py')
CL=C.CDLL(str(G/'closures870.dylib'));CL.closures870.argtypes=[C.c_void_p,C.c_int];CL.closures870.restype=C.c_uint64
def native_closures(w):
 v=[x for h in w for x in h];return int(CL.closures870((C.c_int*len(v))(*v),len(w)))
O.closures=native_closures
def observe(S):
 r=O.metrics(S);r['E8']=sum(r['bins'][:2])/r['S2']if r['S2']else None;r['Omega']=sum(r['gaps'][1::2])/sum(r['gaps'])if sum(r['gaps'])else None;r['doubles']=sum(a==b for s in S for a,b in zip(s,s[1:]));r['n5']=r['hist'].get(5,0)
 base=r['doubles']==0 and 45<=r['S2']<=95 and r['bins'][0]<=6 and r['bins'][1]>=8 and 327<=r['R']<=399 and 100<=r['J']<=122
 special={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
 r['extras']=sum((i,j,s,s+d,t-s)not in special for i,j,d,s,t in r['windows']);r['MF']=r['M']>=12 and r['closures_m']>=7 and r['noncommuting']>=119 and r['triangle']>=25 and r['triangle_fail']==0
 r['CMm']=base and r['MF'];r['CM']=base and r['passages']>=18 and r['extras']>=13 and r['closures']>=69 and r['noncommuting']>=119 and r['triangle']>=25 and r['triangle_fail']==0
 r['CM5F']=r['CM']and r['largest']<=5 and r['n5']>=12;r['LATE4']=r['bins'][3]>=28 and r['bins'][2]<=24
 b=r['bins'];r['LATE5_only_S2_high']=r['S2']>95 and b[0]<=6 and b[1]>=8 and b[2]<=24 and b[3]>=28 and b[4]<=24
 r['gap_box']=2<=r['gaps'][0]<=8 and 3<=r['gaps'][1]<=15 and 18<=r['gaps'][2]<=34
 r['box_LATE5']=r['gap_box']and r['LATE5'];r['JOINT51']=r['box_LATE5']and 45<=r['S2']<=95;r['gap2_le5']=r['gaps'][0]<=5;r['gap4_ge26']=r['gaps'][2]>=26
 return r

def recount(p):
 z=RC.recount_all(p['S']);r=p['row']
 for k,v in z.items():assert json.loads(canon(v))==json.loads(canon(r[k])),(p['id'],p['trial'],k,v,r[k])
 return True
