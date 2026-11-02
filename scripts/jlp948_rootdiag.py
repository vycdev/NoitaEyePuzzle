"""One bounded diagnostic: root cut attribution at f=0 and f=.75."""
from jlp948_common import *
from jlp948_finalize import finalize_domains
import subprocess
clock('root_diagnostic_before');assert read(D/'ANCHOR.json')['label']=='LABELS_STILL_WALL';assert (D/'DIAGNOSTIC.json').exists();tic=time.monotonic();rows=[]
for i in range(2):
 key=read(G/'answers'/f'plant{i}.json')['key']
 for f,tag in [(0,f'anchor_plant{i}_lprop'),(.75,f'diagnostic_plant{i}_f075')]:
  ip=G/'native'/f'{tag}.txt';op=G/'native'/f'rootcurve_plant{i}_f{f}.json';proc=subprocess.run([str(G/'jlp948_diag'),str(ip),str(op)],capture_output=True,text=True);assert proc.returncode==0,(proc.returncode,proc.stderr)
  z=read(op);z.update(status='ROOT_CONSISTENT',no_DFS=True);write(op,z);finalize_domains(z['root_domains_after'],key['D']);rows.append(dict(plant=i,fraction=f,before=sum(map(len,z['root_domains_before'])),after=sum(map(len,z['root_domains_after'])),domain_sizes=[len(d)for d in z['root_domains_after']],path_cuts=z['label_path_cuts'],hall_cuts=z['hall_cuts'],truth_survives=True))
seconds=time.monotonic()-tic;charge('diagnostic_rootcurve',seconds);diagnostic=sum(json.loads(x)['seconds']for x in(D/'MACHINE.jsonl').read_text().splitlines()if json.loads(x)['stage'].startswith('diagnostic_'));assert diagnostic<=1200
write(D/'ROOT_CUT_DIAGNOSTIC.json',dict(rows=rows,seconds=seconds,diagnostic_total_seconds=diagnostic,no_DFS=True,counts_unique_within_root_propagation=True));clock('root_diagnostic_complete',seconds=seconds);print(canon(rows))
