"""Depth-only active-packet pruning; never changes joint legal-key search."""
from m66_968_common import *
import m66_968_models as M
import m66_968_search as S
import ctypes as C
LIB=None
def batch(m,bodies,dom=DOM,seconds=60.):
 global LIB
 if LIB is None:
  LIB=C.CDLL(str(G/'depth_fast.dylib'));LIB.batchdepth968.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_double,C.c_void_p,C.c_void_p]
 assert 1<=len(bodies)<=63 and len(set(map(len,bodies)))==1;t=time.monotonic();d=S.arr([0]*len(bodies));s=S.arr([0]*4,C.c_uint64);LIB.batchdepth968(S.arr(flatten(bodies)),len(bodies),len(bodies[0]),S.table(m),S.arr(dom),seconds,d,s);elapsed=time.monotonic()-t;charge('active_packet_depth_'+m,elapsed)
 if not s[2]:assert s[1]==math.prod(dom)
 return dict(depths=list(d),nodes=int(s[0]),covered=int(s[1]),domain=math.prod(dom),capped=bool(s[2]),status='UNKNOWN'if s[2]else'EXHAUSTIVE',common_prefix=int(s[3]),seconds=elapsed)

def main():
 clock('stage2_active_depth_before');t=time.monotonic();subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib','scripts/m66_968_depth_fast.cpp','-o',str(G/'depth_fast.dylib')],check=True);charge('active_depth_build',time.monotonic()-t)
 from m66_968_source import packet
 from m66_968_nulls import null904
 old=read(R/'ENGINE_CHECK.json')['rows'];wide=read(R/'PILOT_DEPTH.json')['rows'];small=[];full=[];highmask=[]
 for j,m in enumerate(M.IDS):
  k=M.drawkey(968100000+100*j,[3]*7);src=packet(m,20001,968110000+100*j);ct=M.encode(m,k,src['plaintext']);nn,c=null904(ct,968120000+100*j,src['pairs']);assert nn is not None
  for b in range(9):
   expected=[old[j]['checks'][i]['per_body_depths'][b]for i in [0,1]];o=batch(m,[ct[b],nn[b]],dom=[3]*7);assert o['status']=='EXHAUSTIVE'and o['depths']==expected;small.append(dict(machine=m,body=b,expected=expected,observed=o['depths'],agree=True))
  bodies=([ct[0],nn[0]]*10)+[ct[0]];o=batch(m,bodies,dom=[3]*7);expected=[old[j]['checks'][i%2]['per_body_depths'][0]for i in range(21)];assert o['depths']==expected and o['status']=='EXHAUSTIVE';highmask.append(dict(machine=m,packets=21,all_match=True))
  bodies=[read(G/'inputs'/f'PILOT_{m}_{i}_NULL.json')['ciphertext'][0]for i in range(2)];o=batch(m,bodies);expected=[d[0]for d in wide[j]['null_depths']];assert o['status']=='EXHAUSTIVE'and o['depths']==expected;full.append(dict(machine=m,observed=o['depths'],expected=expected,agree=True,seconds=o['seconds'],domain=DOMAIN,covered=o['covered']));write(R/'ACTIVE_DEPTH_CHECK.json',dict(reduced=small,twenty_one_packet_controls=highmask,full_width=full,all_agree=True,proof='A packet rejected under a partial key is impossible under every extension, so descendants may omit it. Full-body depth is an attained global upper bound and needs no further improvement. Every unexplored coordinate is still charged in the domain partition.'))
  clock('active_depth_machine_checkpoint',machine=m,seconds=o['seconds'])
 clock('stage2_active_depth_checkpoint',reduced=len(small),full_width=len(full),twenty_one_packet_cases=len(highmask))
if __name__=='__main__':stage('stage2_active_depth',main)
