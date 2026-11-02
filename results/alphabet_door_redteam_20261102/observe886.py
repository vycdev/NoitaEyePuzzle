from common886 import *
# Use 881 read-only with local dependencies and storage, as directed.
sys.modules['common881']=sys.modules['common886']
O=relocated('observer_step886',ROOT/'results/k0_redteam_dose_20261102/observer881.py')
CL=C.CDLL(str(G/'cycles886.dylib'));CL.cycles886.argtypes=[C.c_void_p,C.c_int];CL.cycles886.restype=C.c_uint64
def all_cycles(w):
 v=sum((list(x)for x in w),[]);return int(CL.cycles886((C.c_int*len(v))(*v),len(w)))
O.cycles=all_cycles
def observe(S):
 r,H=O.measure(S);r['gaps']=r.pop('gap_counts');r['triangle']=r.pop('triangle_agreements');r['triangle_fail']=r.pop('triangle_failures')
 r['E8']=sum(r['bins'][:2])/r['S2']if r['S2']else 0.;r['Omega']=sum(r['gaps'][1::2])/sum(r['gaps'])if sum(r['gaps'])else 0.
 base=r['doubles']==0 and r['S2_band']and r['bins'][0]<=6 and r['bins'][1]>=8 and 327<=r['R']<=399 and 100<=r['J']<=122
 r['CMm']=bool(base and r['M']>=12 and r['closures_m']>=7 and r['noncommuting']>=119 and r['triangle']>=25 and r['triangle_fail']==0)
 r['gap_box']=2<=r['gaps'][0]<=8 and 3<=r['gaps'][1]<=15 and 18<=r['gaps'][2]<=34
 r['gap2_le5']=r['gaps'][0]<=5;r['gap4_ge26']=r['gaps'][2]>=26
 r['windows']=[[h['i'],h['j'],h['d'],h['s'],h['t']]for h in H]
 return r
