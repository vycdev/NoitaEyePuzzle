"""Whole finite M61 domain; two independent deck representations."""
from m61b_common import *
from m61b_models import SIZES,initial,action
from m61b_readability import model,features,independent_features
import ctypes as C
import numpy as np
LIB=None
def array(x,d=np.int32):return np.ascontiguousarray(x,dtype=d)
def tables(m,independent=False):
 prefix='INDEPENDENT_' if independent else ''
 return tuple(np.load(G/'tables'/f'{prefix}{m}_{s}.npy',mmap_mode='r') for s in ['A','Ai','nx'])
def build_tables():
 for m,ns in SIZES.items():
  A=np.empty((ns,27,83),np.uint8);Ai=np.empty_like(A);nx=np.empty((ns,27),np.int32)
  states=[initial(m,r) for r in range(ns)];ids={str(s):i for i,s in enumerate(states)}
  for r in range(ns):
   for b in range(27):
    a,new=action(m,r,states[r],b);A[r,b]=a;Ai[r,b]=np.argsort(a);nx[r,b]=r if m[0]=='A' else ids[str(new)]
  for s,v in [('A',A),('Ai',Ai),('nx',nx)]:np.save(G/'tables'/f'{m}_{s}.npy',v)
  print('tables',m,ns,flush=True)
def native():
 global LIB
 if LIB is None:
  LIB=C.CDLL(str(G/'census943.dylib'));p=C.c_void_p
  LIB.census943.argtypes=[p,p,C.c_int,C.c_int,p,p,p,C.c_int,p,C.c_double,C.c_int,p,p,p,C.c_int,C.c_double,p]
  LIB.profile943.argtypes=[p,p,C.c_int,C.c_int,p,p,C.c_int,C.c_int,p,C.c_double,p]
 return LIB
def solve(packet,reverse=False,seconds=120,floor=None):
 assert set(packet)<=set(['model','ciphertext'])
 allowance();m=packet['model'];ct=packet['ciphertext'];A,Ai,nx=tables(m,reverse and (G/'tables'/f'INDEPENDENT_{m}_A.npy').exists());xs=array(flatten(ct));ll=array(list(map(len,ct)));n=len(xs);cap=10000
 keys=np.empty((cap,4),np.int32);pts=np.empty((cap,n),np.int32);scores=np.empty(cap);st=np.zeros(12,np.uint64);lm=model();start=time.monotonic()
 num=native().census943(xs.ctypes.data,ll.ctypes.data,len(ll),SIZES[m],A.ctypes.data,Ai.ctypes.data,nx.ctypes.data,int(m in ['A1','A2']),lm['lp'].ctypes.data,lm['base']['ngram_floor'] if floor is None else floor,int(reverse),keys.ctypes.data,pts.ctypes.data,scores.ctypes.data,cap,seconds,st.ctypes.data)
 assert num>=0
 candidates=[]
 for j in range(num):
  pt=split(pts[j].tolist()) if len(ll)==9 else [pts[j].tolist()];f=(independent_features if reverse else features)(pt);assert abs(f['score']-scores[j])<1e-7
  candidates.append(dict(key=keys[j].tolist(),plaintext=pt,features=f))
 accepted=[i for i,c in enumerate(candidates) if c['features']['accepted_v3']];selected=min(accepted,key=lambda i:(-candidates[i]['features']['score'],candidates[i]['key'])) if accepted else None
 elapsed=time.monotonic()-start;charge('recount' if reverse else 'census',elapsed)
 return dict(model=m,status='INCOMPLETE' if st[5] or st[6] else 'EXHAUSTIVE',stats=dict(zip(['domain','trials','legal','ngram_rejected','ngram_passed','time_cap','capacity_cap','xor64','sum64','streams','reserved1','reserved2'],map(int,st))),candidates=candidates,accepted_indices=accepted,selected=selected,seconds=elapsed)
def compare(packet,out):
 r=solve(packet,True);assert out['status']==r['status']=='EXHAUSTIVE';assert out['stats']==r['stats'],(packet['model'],out['stats'],r['stats'])
 keyset=lambda cs:sorted((tuple(c['key']),digest(c['plaintext']),c['features']['accepted_v3']) for c in cs)
 assert keyset(out['candidates'])==keyset(r['candidates'])
 a=out['candidates'][out['selected']] if out['selected'] is not None else None;b=r['candidates'][r['selected']] if r['selected'] is not None else None
 assert (a is None)==(b is None)
 if a:assert (a['key'],a['plaintext'])==(b['key'],b['plaintext'])
 from m61b_models import encode
 for j in r['accepted_indices']:
  c=r['candidates'][j];assert encode(packet['model'],c['key'],c['plaintext'])==packet['ciphertext']
 return dict(label='PASS',seconds=r['seconds'],legal=r['stats']['legal'],admitted=len(r['accepted_indices']),counts_fingerprints_candidate_sets_selection_and_physical_replay=True)
