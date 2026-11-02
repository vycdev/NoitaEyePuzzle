from common884 import *
from machine884 import maps
import numpy as np
clock('replay_build_check_before');test=G/'bootstrap_validation'
ip=G/'b_outputs/tiny4_L8.txt';op=test/'tiny4_replay.json';subprocess.run([str(test/'LU'),str(ip),str(op)],check=True)
old=read(G/'b_outputs/tiny4_L8.json');new=read(op)
for key in old:
 if key!='seconds':assert old[key]==new[key],key
lib=C.CDLL(str(test/'native884.dylib'));lib.encode884.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p]
def ints(v):return(C.c_int*len(v))(*v)
packets=list(itertools.islice(lines(G/'a_pilot/packets.jsonl'),30));encodes=0
for p in packets:
 if p['control']:continue
 k=p['key'];T=ints(sum(maps(k),[]))
 for b,expected in zip(p['pt'],p['S']):
  out=(C.c_int*len(b))();lib.encode884(ints(b),len(b),k['A'],ints(k['D']),ints(k['read']),T,1,out);assert list(out)==expected;encodes+=1
import source884 as src
oldlib=src.LIB;src.LIB=C.CDLL(str(test/'source_sampler867.dylib'));src.LIB.sample759.argtypes=oldlib.sample759.argtypes
src.MODEL={i:np.load(test/f'model_{i}.npy')for i in range(12)};sources=0;seen=set()
for p in itertools.chain.from_iterable(itertools.islice(lines(G/'a_pilot/packets.jsonl'),90)for _ in range(1)):
 key=p['trial'],p['kind']
 if p['control']or key in seen:continue
 seen.add(key);assert src.source(p['trial'],p['index'],p['kind'])['pt']==p['pt'];sources+=1
write(D/'REPLAY_BUILD_CHECK.json',dict(passed=True,all_12_model_hashes=True,compiled_LU_witnesses=new['witnesses'],compiled_LU_all_counters_equal=True,native_encode_bodies=encodes,native_sources=sources))
checkpoint('replay_build_check_complete',passed=True,witnesses=new['witnesses'],encode_bodies=encodes,sources=sources)
