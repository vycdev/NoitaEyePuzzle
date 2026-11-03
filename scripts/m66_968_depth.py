from m66_968_common import *
import m66_968_models as M
import m66_968_search as S
import ctypes as C
LIB=None
def batch(m,bodies,dom=DOM,seconds=60.):
 global LIB
 if LIB is None:
  LIB=C.CDLL(str(G/'depth.dylib'));LIB.batchdepth968.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_double,C.c_void_p,C.c_void_p]
 assert len(set(map(len,bodies)))==1;t=time.monotonic();d=S.arr([0]*len(bodies));s=S.arr([0]*4,C.c_uint64);LIB.batchdepth968(S.arr(flatten(bodies)),len(bodies),len(bodies[0]),S.table(m),S.arr(dom),seconds,d,s);elapsed=time.monotonic()-t;charge('batch_depth_'+m,elapsed)
 if not s[2]:assert s[1]==math.prod(dom),('BATCH_DOMAIN',m,list(s))
 return dict(depths=list(d),nodes=int(s[0]),covered=int(s[1]),domain=math.prod(dom),capped=bool(s[2]),status='UNKNOWN'if s[2]else'EXHAUSTIVE',common_prefix=int(s[3]),seconds=elapsed)

def controls():
 clock('stage2_depth_controls_before');t=time.monotonic();subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib','scripts/m66_968_depth_engine.cpp','-o',str(G/'depth.dylib')],check=True);charge('depth_build',time.monotonic()-t)
 from m66_968_source import packet
 from m66_968_nulls import null904
 checks=[];old=read(R/'ENGINE_CHECK.json')['rows']
 for j,m in enumerate(M.IDS):
  key=M.drawkey(968100000+100*j,[3]*7);src=packet(m,20001,968110000+100*j);ct=M.encode(m,key,src['plaintext']);nn,cert=null904(ct,968120000+100*j,src['pairs']);assert nn is not None
  for b in range(9):
   z=batch(m,[ct[b],nn[b]],dom=[3]*7);expected=[old[j]['checks'][i]['per_body_depths'][b]for i in [0,1]];assert z['status']=='EXHAUSTIVE'and z['depths']==expected,('DEPTH_CONTROL',m,b,z,expected);checks.append(dict(machine=m,body=b,depths=z['depths'],expected=expected,agree=True))
 write(R/'DEPTH_ENGINE_CHECK.json',dict(rows=checks,cases=len(checks),key_domain=3**7,all_agree=True,compared_to_independent_full_deck_brute=True))
 rows=[]
 for m in M.IDS:
  names=[f'PILOT_{m}_{i}_NULL'for i in range(2)];cts=[read(G/'inputs'/f'{n}.json')['ciphertext']for n in names];ds=[]
  for b in range(9):ds.append(batch(m,[ct[b]for ct in cts],seconds=60.))
  rows.append(dict(machine=m,null_names=names,body_censuses=ds,null_depths=[[ds[b]['depths'][i]for b in range(9)]for i in range(2)],exact=[all(d['status']=='EXHAUSTIVE'for d in ds)]*2));write(R/'PILOT_DEPTH.json',dict(rows=rows,report_only=True,pilot_grades_not_changed=True));clock('pilot_exact_depth_checkpoint',machine=m,exact=all(d['status']=='EXHAUSTIVE'for d in ds))
 clock('stage2_depth_controls_checkpoint',cases=len(checks))
if __name__=='__main__':stage('stage2_depth',controls)
