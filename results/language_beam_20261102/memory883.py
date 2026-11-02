"""Serial deterministic trace replay with own-child peak RSS receipts."""
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common883 import *
import subprocess,re
clock('memory_replay_before');rows=[]
for j in range(8):
 for k in (8,12,16,27):
  base=G/'traces'/f'pilot{j}_k{k}';op=G/'memory'/f'pilot{j}_k{k}.json';op.parent.mkdir(parents=True,exist_ok=True)
  proc=subprocess.Popen([str(G/"TRACE"),str(base.with_suffix(".txt")),str(base.with_suffix(".truth")),str(op),"unused"],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
  pid,status,usage=os.wait4(proc.pid,0);proc.returncode=os.waitstatus_to_exitcode(status)
  stdout,stderr=proc.communicate();assert proc.returncode==0,stderr
  raw=int(usage.ru_maxrss)
  assert raw<12*1024**3
  before=read(base.with_suffix('.json'));after=read(op)
  before.pop('seconds');after.pop('seconds');assert before==after
  (op.with_suffix('.rss.txt')).write_text(str(usage))
  rows.append(dict(id=f'pilot{j}',k=k,maximum_resident_set_bytes=raw,identical_trace=True))
write(D/'MEMORY_REPLAY.json',dict(passed=True,rows=rows,max_child_rss_bytes=max(r['maximum_resident_set_bytes'] for r in rows),simultaneous_children=1,unit_source='macOS os.wait4 own-child rusage',scope='All32true-path tracer children replayed serially; no beam/search built.'))
checkpoint('memory_replay_complete',maximum_child_rss_bytes=max(r['maximum_resident_set_bytes'] for r in rows))
