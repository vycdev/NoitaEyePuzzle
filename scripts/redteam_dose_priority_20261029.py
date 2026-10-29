"""One additional process, replacing itself with the batch counter after detection."""
import json,time,os
from redteam_detector_20261029 import OUT,checkpoint,save,detect
from redteam_run_counter_20261029 import AE
p=json.load(open(OUT/'STAGE5_PROTOCOL.json'));deadline=p['deadline_monotonic']
checkpoint('stage5_priority_start')
save('STAGE5_SCHEDULING.json',dict(reason='Dense serial queues reached perpacket time caps before untouched low-dose anchor cells. One additional process completes already-declared anchor doses0/1 first; it exec-replaces itself with a single batch counter, creates no child and retains/compares duplicates.',plants_changed=False,budget_changed=False,cap_s=1800,worker_limit='Priority launched only after memory replay finished. Two blocked Python queues + two native counters + priority process + blocked controller = six own processes total.'))
packets=[json.loads(l) for l in (OUT/'generated/DOSE_PACKETS.jsonl').open()];packets=[p for p in packets if p['law']=='cycle83_anchor_site' and p['dose']<2];lines=[]
for p in packets:
 start=time.monotonic();H=detect(p['S']);ds=time.monotonic()-start;off={}
 for h in H:off.setdefault((h['i'],h['j']),set()).add(h['offset'])
 extras=sum((h['i'],h['j'],h['start'],h['end'],h['other_start']) not in AE for h in H)
 lines.append(f"{p['cell']} {p['trial']} {len(H)} {extras} {max([len(s) for s in off.values()] or [0])} {ds}")
 lines.append(f"9 {len(H)}");lines += [str(len(b))+' '+' '.join(map(str,b)) for b in p['S']]
 for h in H:
  flag=int((h['i'],h['j'],h['start'],h['end'],h['other_start']) in AE);lines.append(' '.join(map(str,[h['i'],h['j'],h['start'],h['end'],h['offset'],flag,len(h['arrows'])]+[v for pair in h['arrows'] for v in pair])))
path=OUT/'generated/PRIORITY_INPUT.txt';path.write_text(f"{len(packets)} {time.time()+deadline-time.monotonic()}\n"+'\n'.join(lines)+'\n')
fd=os.open(path,os.O_RDONLY);os.dup2(fd,0);os.close(fd)
fd=os.open(OUT/'generated/DOSE_PRIORITY.jsonl',os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600);os.dup2(fd,1);os.close(fd)
os.execv(str(OUT/'generated/counter_batch'),[str(OUT/'generated/counter_batch')])
