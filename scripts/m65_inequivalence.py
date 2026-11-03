from m65_common import *
from m65_models import *
from m65_search import solve,compare,array
import ctypes as C,numpy as np
TABLES={};LIB62=None;LIB61=None

def previous62(m,ct):
 global LIB62
 import m65_hist945_models as old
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
 import m65_hist943_models as old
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
LIB938=None;LIB938R=None;LIB930=None;LIB930R=None

def previous938(m,ct):
 global LIB938,LIB938R
 import m65_hist938_models as old
 if LIB938 is None:
  LIB938=C.CDLL(str(G/'historical938.dylib'));LIB938.census60.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_int,C.c_int]+[C.c_void_p]*3+[C.c_int,C.c_void_p,C.c_double]+[C.c_int]*4+[C.c_void_p]*3+[C.c_int,C.c_double,C.c_void_p]
  LIB938R=C.CDLL(str(G/'historical938r.dylib'));LIB938R.recount60.argtypes=[C.c_int,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_double,C.c_void_p,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_int,C.c_double,C.c_void_p]
 xs=array(flatten(ct));ll=array(L);lp=np.load(G/'lm27.npy');em,nx,iv=old.tables(m);keys=np.empty((1,4),np.int32);pt=np.empty((1,1027),np.int32);sc=np.empty(1);st=np.zeros(12,np.uint64);sr=np.zeros(12,np.uint64);empty=array([]);t=time.monotonic()
 n=LIB938.census60(xs.ctypes.data,ll.ctypes.data,9,len(old.STATES[m]),old.shift_count(m),iv.ctypes.data,nx.ctypes.data,empty.ctypes.data,0,lp.ctypes.data,1.e100,0,6806,0,len(old.STATES[m]),keys.ctypes.data,pt.ctypes.data,sc.ctypes.data,1,900.,st.ctypes.data)
 nr=LIB938R.recount60(int(m[1])+(10 if m[0]=='N'else 0),xs.ctypes.data,ll.ctypes.data,9,lp.ctypes.data,1.e100,empty.ctypes.data,0,keys.ctypes.data,pt.ctypes.data,sc.ctypes.data,1,900.,sr.ctypes.data)
 assert n==nr==0 and not st[5]and not st[6]and not sr[5]and not sr[6];assert int(st[0])==len(old.STATES[m])*old.shift_count(m)*6806;assert st[2]==sr[2]==0,('NOT_ZERO_WITNESS',m,int(st[2]),int(sr[2]));charge('inequivalence_938_'+m,time.monotonic()-t)
 return dict(legal=0,audit=dict(label='PASS',domain=int(st[0]),production_legal=int(st[2]),independent_legal=int(sr[2]),separate_state_formulas=True))

def previous930(m,ct):
 global LIB930,LIB930R
 if LIB930 is None:
  LIB930=C.CDLL(str(G/'historical930.dylib'));LIB930.census930.argtypes=[C.c_int,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_double]+[C.c_int]*4+[C.c_void_p]*3+[C.c_int,C.c_double,C.c_void_p];LIB930.init930()
  LIB930R=C.CDLL(str(G/'historical930r.dylib'));LIB930R.recount930.argtypes=[C.c_int,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_double]+[C.c_void_p]*3+[C.c_int,C.c_double,C.c_void_p]
 xs=array(flatten(ct));ll=array(L);lp=np.load(G/'lm27.npy');keys=np.empty((1,5),np.int32);pt=np.empty((1,1027),np.int32);sc=np.empty(1);st=np.zeros(10,np.uint64);sr=np.zeros(6,np.uint64);bound=19683 if m=='K1'else 13122;t=time.monotonic()
 n=LIB930.census930(int(m=='K1'),xs.ctypes.data,ll.ctypes.data,9,lp.ctypes.data,1.e100,0,6806,0,bound,keys.ctypes.data,pt.ctypes.data,sc.ctypes.data,1,900.,st.ctypes.data)
 nr=LIB930R.recount930(int(m=='K1'),xs.ctypes.data,ll.ctypes.data,9,lp.ctypes.data,1.e100,keys.ctypes.data,pt.ctypes.data,sc.ctypes.data,1,900.,sr.ctypes.data)
 assert n==nr==0 and not st[5]and not st[6]and not sr[5];assert st[0]==bound*6806 and st[2]==sr[0]==0;charge('inequivalence_930_'+m,time.monotonic()-t)
 return dict(legal=0,audit=dict(label='PASS',domain=int(st[0]),production_legal=int(st[2]),independent_legal=int(sr[0]),separate_literal_state_tables=True))

def main():
 clock('inequivalence_before');t=time.monotonic();before=used()
 build=[('old62',['m64_old62_native.cpp']),('old61',['m64_old61_native.cpp']),('base956',['m64_pin_basenative.cpp']),('oldgx956',['m64_pin_oldgxnative.cpp']),('census956',['m64_pin_native.cpp']),('historical958',['m64_native.cpp','m64_recount.cpp']),('historical938',['m60_native.cpp']),('historical938r',['m60b_recount_native.cpp']),('historical930',['c1k1_keygate930_native.cpp']),('historical930r',['c1k1_keygate930_recount.cpp'])]
 for name,src in build:subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',*['scripts/'+s for s in src],'-o',str(G/(name+'.dylib'))],check=True)
 charge('inequivalence_build',time.monotonic()-t)
 from m65_hist956_search import solve as cs,compare as cc
 from m65_hist953_search import solve as bs,compare as bc
 from m65_hist955_search import solve as gs,compare as gc
 from m65_hist958_search import solve as hs,compare as hc
 new=[r['model']for r in read(R/'COST.json')['rows']if r['label']=='COST_READY'];rows=[]
 targets=[('930',m)for m in['C1','K1']]+[('938',m)for m in['E1','E5','E3','E4','E2','N3','N7','N2','N6','N1']]+[('61',m)for m in['A1','A2','A3','A4','N1','N2','N3','N4','N5','N6']]+[('62',m)for m in['K1','K2','R1','R2']]+[('953',m)for m in['V1','V2','R1','DG','PN','D1','D2','G1','G2']]+[('GX',m)for m in['GXV','GXW','GXR','GXH']]+[('956',m)for m in['P27','P30','P41','PS','GA','GB','LI','BW']]+[('958',m)for m in['AL','BE','TR','WH','HE','EN','JE','VI','PF','BR']]
 assert len(targets)==57
 for a in new:
  ct=read(G/'inputs'/f'HARD_{a}_0.json')['ciphertext']
  for family,b in targets:
   name=f'INEQ_{a}_TO_{family}_{b}';inp=dict(model=b,ciphertext=ct)
   if family=='62':out=previous62(b,ct)
   elif family=='61':out=previous61(b,ct)
   elif family=='938':out=previous938(b,ct)
   elif family=='930':out=previous930(b,ct)
   else:
    ss,co=(cs,cc)if family=='956'else(gs,gc)if family=='GX'else(hs,hc)if family=='958'else(bs,bc);o=ss(inp);write(G/'outputs'/f'{name}.json',o);out=dict(legal=o['legal'],audit=co(inp,o))
   rows.append(dict(source=a,target=family+'-'+b,label='PROVABLY_INEQUIVALENT'if out['legal']==0 else'NOT_PROVED',target_legal=out['legal'],ciphertext_sha256=digest(ct),source_key=read(G/'answers'/f'HARD_{a}_0.json')['key'],audit=out['audit']))
  write(R/'INEQUIVALENCE.json',dict(rows=rows,targets=targets));clock('historical_witness_checkpoint',source=a,targets=len(targets))
 eligible=[m for m in new if all(r['label']=='PROVABLY_INEQUIVALENT'for r in rows if m==r['source'])];write(R/'INEQUIVALENCE.json',dict(rows=rows,eligible=eligible,historical_targets=targets,scope='Each new legal full-size synthetic packet has zero preimages under all57 historical finite named-key domains (including all nine main/rest M63 models and two conservative C1/K1 targets), before language. Two full censuses agree. This disproves emitter-class equality, not universal family membership; no prior Eye search is rerun.'))
 charge('inequivalence_overhead',max(0,time.monotonic()-t-(used()-before)));clock('stage2_checkpoint',eligible=eligible)
if __name__=='__main__':main()
