"""Mandatory full screen-size random-key positive controls, before freeze."""
from runtime896 import *
clock('positive_full_before');tic=time.monotonic();old=read(D/'CONTROLS.json');assert old['passed'];write(D/'CONTROLS_PREFLIGHT.json',old)
(G/'positive_packets.jsonl').rename(G/'positive_preflight_packets.jsonl')
keybatch(1024,896300000,'positive_full_keys');rows=[]
with(G/'positive_packets.jsonl').open('w')as f:
 for i in range(1024):
  assert machine_used()+time.monotonic()-tic<2700,'MACHINE_TOTAL_CAP'
  assert old['control_total_seconds']+time.monotonic()-tic<1800,'CONTROL_30MIN'
  s=source('REAL',896310000+i,i);sources={'REAL':s}
  if i<512:sources['NONE']=source('NONE',896320000+i,i,s)
  for m in ['I_ARC','K_N1']:
   k=parent(896300000+i,s['A'],m)
   for arm,src in sources.items():
    p=packet(src,k,m,i,'positive',arm,True);f.write(canon(p)+'\n');rows.append(p['row'])
  if i%32==31:f.flush();clock('positive_full_progress',n=i+1,seconds=time.monotonic()-tic)
pos={m:exact([r for r in rows if r['cell']==m+'__REAL'],[r for r in rows if r['cell']==m+'__NONE'])for m in ['I_ARC','K_N1']};passed=all(z['real']>z['null']and z['p']<.002 for z in pos.values());elapsed=time.monotonic()-tic
old.update(passed=passed,positive=pos,groups=groups(rows),seconds=old['seconds']+elapsed,control_total_seconds=old['control_total_seconds']+elapsed,full_screen_size_positive=True,positive_full_seconds=elapsed,preflight_controls_sha=sha(D/'CONTROLS_PREFLIGHT.json'))
write(D/'CONTROLS.json',old);checkpoint('positive_full_complete',seconds=elapsed,passed=passed,positive=pos);assert passed,'FAILED_FULL_POSITIVE_CONTROL'
