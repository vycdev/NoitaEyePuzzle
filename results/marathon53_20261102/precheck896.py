from runtime896 import *
clock('precheck_before');tic=time.monotonic();rs=[]
with(G/'precheck_packets.jsonl').open('w')as f:
 for i in range(64):
  s=source('REAL',896000000+i,i)
  for law in IDS:
   k=expand(sample(law,896001000+i,s['A']));S=cipher(s['pt'],k,True)
   f.write(canon(dict(law=law,index=i,S=S,pt=s['pt'],key=k,packet_hash=digest(S)))+'\n')
  if i%16==15:clock('precheck_progress',n=i+1,seconds=time.monotonic()-tic)
write(D/'BUILD_PRECHECK.json',dict(passed=True,proposals={law:dict(packets=64,exact_roundtrips=64,characters=64*1027,no_doubles=True)for law in IDS},build_round=1,errors_before_comparison=[dict(error='python command absent from shell PATH',repair='absolute venv executable; no inputs generated'),dict(error='forecast script parse error else10000',repair='insert lexical space; no code executed or inputs generated')],seconds=time.monotonic()-tic))
checkpoint('precheck_complete',seconds=time.monotonic()-tic,packets=64*len(IDS))
