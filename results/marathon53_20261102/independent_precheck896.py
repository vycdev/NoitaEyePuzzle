from runtime896 import *
from rebuild896 import rebuild_key,physical_encrypt
clock('independent_precheck_before');tic=time.monotonic();out={}
for law in read(D/'SELECTION.json')['selected']:
 for i in range(64):
  A=27 if i%2==0 else 30;p=sample(law,896900000+i,A);k=rebuild_key(p);ref=expand(p);assert all(k[z]==ref[z]for z in k),'INDEPENDENT_EXPANSION'
  pt=[[(j*j+13*j+i)%A for j in range(n)]for n in L];assert physical_encrypt(pt,k)==cipher(pt,ref,True),'INDEPENDENT_PRODUCER'
 out[law]=dict(explicit_keys=64,full_packets=64,exact_native_matches=64,characters=65728)
write(D/'INDEPENDENT_BUILD_PRECHECK.json',dict(passed=True,proposals=out,seconds=time.monotonic()-tic));checkpoint('independent_precheck_complete',seconds=time.monotonic()-tic)
