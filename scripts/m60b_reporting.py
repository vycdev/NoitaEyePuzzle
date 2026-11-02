"""Read-only scalar census statistics and top3 all-legal text reporting."""
from m60b_common import *
import ctypes as C,numpy as np
from m60b_readability import model
from m60b_recount import physical

def report(packet):
 lib=C.CDLL(str(G/'recount60.dylib'));lib.report938.argtypes=[C.c_int,C.c_void_p,C.c_void_p,C.c_int]+[C.c_void_p]*5
 arr=lambda x,d=np.int32:np.ascontiguousarray(x,dtype=d)
 xs=arr(flatten(packet['ciphertext']));ll=arr(list(map(len,packet['ciphertext'])));keys=np.empty((3,4),np.int32);pts=np.empty((3,len(xs)),np.int32);scores=np.empty(3);stats=np.zeros(12,np.uint64);lp=model()['lp']
 start=time.monotonic();n=lib.report938(int(packet['model'][1])+(10 if packet['model'][0]=='N' else 0),xs.ctypes.data,ll.ctypes.data,len(ll),lp.ctypes.data,keys.ctypes.data,pts.ctypes.data,scores.ctypes.data,stats.ctypes.data)
 assert n>=0 and not stats[5] and not stats[6]
 rows=[]
 for i in range(n):
  row=dict(key=keys[i].tolist(),plaintext=split(pts[i].tolist()),score=float(scores[i]));assert physical(packet['model'],row['key'],row['plaintext'])==packet['ciphertext'];rows.append(row)
 return dict(full_legal=int(stats[2]),affine_namings_admitting_full_legal_decode=int(stats[11]),internal_streams=int(stats[9]),top3_all_legal=rows,seconds=time.monotonic()-start,no_v3_selection_or_threshold_changes=True)

def controls():
 import subprocess,shutil
 from m60b_models import draw_key,encode
 from m60b_run import ORDER,random_packet,compare
 from m60b_search import solve
 checkpoint('stage1_before_report_audit_controls');start=time.monotonic();shutil.copyfile(G/'recount60.dylib',G/'recount_initial.dylib')
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/m60b_recount_native.cpp'),'-o',str(G/'recount60.dylib')],check=True,timeout=60)
 rows=[]
 for mi,m in enumerate(['E1']+ORDER):
  rng=random.Random(938011000+mi);pt=random_packet(rng);key=draw_key(m,rng);packet=dict(model=m,ciphertext=encode(m,key,pt));out=solve(packet,floor=-1e100,with_features=False);assert out['status']=='EXHAUSTIVE';rr=report(packet)
  want=sorted(out['candidates'],key=lambda c:(-c['native_score'],c['key']))[:3];assert [(c['key'],c['plaintext']) for c in want]==[(c['key'],c['plaintext']) for c in rr['top3_all_legal']];assert rr['full_legal']==out['stats']['full_legal']
  baseline=read(G/'controls'/f'{m}_full_control.json');compare(baseline['packet'],baseline['out'])
  rows.append(dict(model=m,fresh_source_key_seed=938011000+mi,full_legal=rr['full_legal'],top3_exact_key_text_order_agrees=True,baseline_full_recount_agrees=True))
 write(R/'REPORT_CONTROLS.json',dict(rows=rows,passes=True,binary_sha256=sha(G/'recount60.dylib'),code_sha256=sha(ROOT/'scripts/m60b_recount_native.cpp')));charge('stage1_report_controls',time.monotonic()-start);checkpoint('stage1_report_controls_complete')
if __name__=='__main__':controls()
