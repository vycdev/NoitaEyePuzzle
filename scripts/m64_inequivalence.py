from m64_pin_common import *
from m64_models import *
from m64_search import solve,compare,array
import ctypes as C,numpy as np
TABLES={};LIB62=None;LIB61=None

def previous62(m,ct):
 global LIB62
 import m64_old62_models as old
 if LIB62 is None:
  LIB62=C.CDLL(str(G/'old62.dylib'));LIB62.census945.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_int,C.c_int,C.c_double,C.c_void_p,C.c_void_p,C.c_void_p]
 if m not in TABLES:
  P=[];I=[]
  for u in range(27):
   for v in range(27):
    D=old.deck(m,u,v);P.append([D.index(y)for y in range(83)]);inv=[-1]*83
    if m[0]!='D':
     for a,delta in enumerate(old.increments(m,u,v)):inv[delta]=a
    I.append(inv)
  TABLES[m]=(array(P),array(I))
 P,I=TABLES[m];xs=array(flatten(ct));ll=array(L);rows=[];t=time.monotonic()
 for reverse in [0,1]:
  keys=np.empty((10000,3),np.int32);pt=np.empty((10000,1027),np.int32);st=np.zeros(4,np.uint64);n=LIB62.census945(xs.ctypes.data,ll.ctypes.data,9,old.IDS.index(m),P.ctypes.data,I.ctypes.data,reverse,10000,900.,keys.ctypes.data,pt.ctypes.data,st.ctypes.data);assert not st[3];rows.append(dict(domain=int(st[0]),visited=int(st[1]),legal=int(st[2]),keys=sorted(keys[:n].tolist())))
 assert rows[0]==rows[1];charge('inequivalence_old62_'+m,time.monotonic()-t);return dict(legal=rows[0]['legal'],audit=dict(label='PASS',**rows[0],separate_forward_deck_vs_reconstructed_inverse_positions=True))
def previous61(m,ct):
 global LIB61
 import m64_old61_models as old
 if LIB61 is None:
  LIB61=C.CDLL(str(G/'old61.dylib'));LIB61.census943.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_double,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_int,C.c_double,C.c_void_p]
 if '61'+m not in TABLES:
  states=[old.initial(m,r)for r in range(old.SIZES[m])];indices={str(s):i for i,s in enumerate(states)};A=[];NX=[]
  for r,s in enumerate(states):
   moves=[];nx=[]
   for a in range(27):
    p,new=old.action(m,r,s,a);moves.append(p);nx.append(r if m[0]=='A'else indices[str(new)])
   A.append(moves);NX.append(nx)
  A=np.ascontiguousarray(A,np.uint8);AI=np.ascontiguousarray(np.argsort(A,axis=-1),np.uint8);TABLES['61'+m]=(A,AI,array(NX))
 A,AI,NX=TABLES['61'+m];xs=array(flatten(ct));ll=array(L);lp=np.load(G/'lm27.npy');rows=[];t=time.monotonic()
 for reverse in [0,1]:
  keys=np.empty((10000,4),np.int32);pt=np.empty((10000,1027),np.int32);sc=np.empty(10000);st=np.zeros(12,np.uint64);n=LIB61.census943(xs.ctypes.data,ll.ctypes.data,9,old.SIZES[m],A.ctypes.data,AI.ctypes.data,NX.ctypes.data,0,lp.ctypes.data,1.e100,reverse,keys.ctypes.data,pt.ctypes.data,sc.ctypes.data,10000,900.,st.ctypes.data);assert not st[5]and not st[6];rows.append(st.tolist());assert n==0
 assert rows[0]==rows[1];charge('inequivalence_old61_'+m,time.monotonic()-t);return dict(legal=int(rows[0][2]),audit=dict(label='PASS',domain=old.SIZES[m]*27*6806,visited_streams=rows[0][1],legal=rows[0][2],reverse_independent_deck_representation=True,language_floor_irrelevant_to_zero_legal_count=True))
def main():
 clock('inequivalence_before');t=time.monotonic();before=used()
 for name,src in [('old62','m64_old62_native.cpp'),('old61','m64_old61_native.cpp'),('base956','m64_pin_basenative.cpp'),('oldgx956','m64_pin_oldgxnative.cpp')]:subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib','scripts/'+src,'-o',str(G/(name+'.dylib'))],check=True)
 charge('inequivalence_build',time.monotonic()-t)
 from m64_pin_search import solve as cs,compare as cc
 from m64_pin_basesearch import solve as bs,compare as bc
 from m64_pin_oldgxsearch import solve as gs,compare as gc
 new=[r['model']for r in read(R/'PILOT_RESULTS.json')['rows']if r['label']=='PILOT_RECOVERS'];rows=[]
 # First disjointness among every pilot survivor; no Eye arrays used.
 for a,b in itertools.combinations(new,2):
  name=f'INEQ_{a}_TO_{b}';ct=read(G/'inputs'/f'HARD_{a}_0.json')['ciphertext'];inp=dict(model=b,ciphertext=ct);out=solve(inp);write(G/'inputs'/f'{name}.json',inp);write(G/'outputs'/f'{name}.json',out);audit=compare(inp,out);rows.append(dict(source=a,target=b,label='PROVABLY_INEQUIVALENT'if out['legal']==0 else'NOT_PROVED',source_key=read(G/'answers'/f'HARD_{a}_0.json')['key'],ciphertext_sha256=digest(ct),target_legal=out['legal'],audit=audit))
  write(R/'INEQUIVALENCE.json',dict(rows=rows));clock('pair_checkpoint',source=a,target=b,legal=out['legal'])
 # Closest historical deck, reciprocal and wheel machines; full-domain physical membership, no language criterion.
 targets=[('62',m)for m in ['K1','K2','R1','R2','D1','D2','D4']]+[('61',m)for m in ['A3','A4','N3','N6']]+[('953',m)for m in ['V1','V2','R1','DG','PN','D1','D2','G1','G2']]+[('GX',m)for m in ['GXV','GXW','GXR','GXH']]+[('956',m)for m in ['P27','P30','P41','PS','GA','GB','LI','BW']]
 for a in new:
  ct=read(G/'inputs'/f'HARD_{a}_0.json')['ciphertext']
  for family,b in targets:
   name=f'INEQ_{a}_TO_{family}_{b}';inp=dict(model=b,ciphertext=ct)
   if family=='62':out=previous62(b,ct)
   elif family=='61':out=previous61(b,ct)
   else:
    ss,co=(cs,cc)if family=='956'else(gs,gc)if family=='GX'else(bs,bc);o=ss(inp);write(G/'inputs'/f'{name}.json',inp);write(G/'outputs'/f'{name}.json',o);out=dict(legal=o['legal'],audit=co(inp,o))
   rows.append(dict(source=a,target=family+'-'+b,label='PROVABLY_INEQUIVALENT'if out['legal']==0 else'NOT_PROVED',target_legal=out['legal'],ciphertext_sha256=digest(ct),audit=out['audit']))
   write(R/'INEQUIVALENCE.json',dict(rows=rows));clock('historical_pair_checkpoint',source=a,target=family+'-'+b,legal=out['legal'])
 eligible=[m for m in new if all(r['label']=='PROVABLY_INEQUIVALENT'for r in rows if m in[r['source'],r['target']])];write(R/'INEQUIVALENCE.json',dict(rows=rows,eligible=eligible,historical_targets=targets,scope='Zero-preimage witnesses for complete legal synthetic ciphertexts over other whole finite key domains. Historical legal counts evaluated before language; closest preceding mechanisms covered, not a universal family exclusion.'))
 charge('inequivalence_overhead',max(0,time.monotonic()-t-(used()-before)));clock('stage2_checkpoint',eligible=eligible)
if __name__=='__main__':main()
