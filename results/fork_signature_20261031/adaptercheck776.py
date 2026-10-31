print('776_ADAPTER_CHECK_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from reference776 import *
clock('late_759_report_adapter_before');lib=C.CDLL(str(G/'adapter759_776.dylib'));lib.adapter759_776.argtypes=DLL.encrypt776.argtypes;lib.adapter759_776.restype=C.c_int

def via759(n,pt):
 p=I(pt);out=I([0]*len(pt));assert lib.adapter759_776(*n.args,p.ctypes.data,len(pt),out.ctypes.data)==0;return out.tolist()
bb=books();checked={};hitcounts={};rng=np.random.default_rng(776096000)
for m in PRIMARY+REPORT:
 kk=list(rows(G/(m+'_control_keys.jsonl')))
 if m=='TWIN41':
  for q in kk:q['key']=oddkey(q['key'],q['trial'])
 for i in range(10000):
  q=kk[i%40];n=Native(q['key']);b=bb[q['book_index']];at=int(rng.integers(0,len(b['tokens'])-49));pt=b['tokens'][at:at+49].tolist();assert via759(n,pt)==n.encode(pt)==inverse(n,pt),(m,i)
 checked[m]=10000
 if not(G/'main'/m/'hits.jsonl').exists():hitcounts[m]=None;continue
 # Main hit records are ordered by key, so stream keys rather than retaining whole report-arm key bulk.
 keys=iter(rows(G/'main'/m/'keys.jsonl'));current=None;count=0;pro=load(P/'PROTOCOL.json')
 for q in rows(G/'main'/m/'hits.jsonl'):
  while current is None or current['index']<q['index']:current=next(keys)
  assert current['index']==q['index'];k=current['key'];k=oddkey(k,current['trial'])if m=='TWIN41'else k;n=Native(k);assert digest(k)==q['key_hash'];ca=via759(n,q['left']);cb=via759(n,q['right']);assert scan(ca,cb,pro['masks'][q['mask']-1])[0];assert ca==n.encode(q['left'])and cb==n.encode(q['right']);count+=1
 hitcounts[m]=count
 clock('late_759_report_adapter_progress',machine=m,control_encryptions=10000,exact_hits_reencrypted=count)
save('ALL_MACHINE_759_REPLAY.json',dict(status='LATE_DESCRIPTIVE_PASS',why_late='The full759 codec supports the primary branches directly. This late reference adapter supplies dynamic reader/guard banks to unedited759 one tick at a time for LF4/QT/odd-orbit report arms; it does not change a census value or primary gate.',controls=checked,all_exact_hits_reencrypted_and_scanned=hitcounts,unmodified759_hash=sha(ROOT/'results/map_corner_redteam_20261031/core759.cpp'),adapter_hash=sha(P/'adapter759_776.cpp')))
clock('late_759_report_adapter_checkpoint')
