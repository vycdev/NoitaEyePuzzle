from common879 import *
from observe879 import O
checkpoint('all_nine_cycle_audit_before');tic=time.monotonic();lib=C.CDLL(str(G/'nine879.dylib'));lib.full_cycles879.argtypes=[C.c_void_p,C.c_int,C.c_int];lib.full_cycles879.restype=C.c_uint64

def cycles(w,n):
 a=[v for h in w for v in h];return int(lib.full_cycles879((C.c_int*len(a))(*a),len(w),n))
# A physical nine-body equal-offset cycle can exist; distinguish8 from9 on a fixture.
w=[[i,i+1,0,30,60]for i in range(8)]+[[0,8,0,30,60]]
assert cycles(w,9)>cycles(w,8)
counts=collections.Counter();differences=[]
with(G/'all_nine_cycle_differences.jsonl').open('x')as f:
 for stage in ['pilotA','pilotB','grid','confirmation']:
  for pth in sorted((G/stage).glob('part*/packets.jsonl')):
   for p in lines(pth):
    r=p['row'];raw=cycles(r['windows'],9);merged=cycles(O.merge(r['windows']),9);counts[stage]+=1
    if(raw,merged)!=(r['closures'],r['closures_m']):
     z=dict(stage=stage,id=p['id'],trial=p['trial'],old_raw=r['closures'],old_merged=r['closures_m'],full_raw=raw,full_merged=merged);differences.append(z);f.write(canon(z)+'\n')
  print('nine_audit',stage,counts[stage],len(differences),flush=True)
write(D/'ALL_NINE_CYCLE_AUDIT.json',dict(passed=not differences,counts=dict(counts),differences=len(differences),examples=differences[:16],seconds=time.monotonic()-tic,definition='Inherited877 closures count simple cycles through at most8 bodies;explicitly check every observed raw/merged graph against all9 bodies. The synthetic9-cycle fixture proves the audit distinguishes the definitions.'))
checkpoint('all_nine_cycle_audit_complete',counts=dict(counts),differences=len(differences),seconds=time.monotonic()-tic)
