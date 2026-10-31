print('771_REPORT_CAP_RECOVERY_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from campaign771 import *
def prefix(path):
 vals=[];tail=0
 with path.open('rb')as f:
  for b in f:
   try:vals.append(json.loads(b))
   except (ValueError,UnicodeDecodeError):tail+=len(b);assert not f.read(),'only a final torn line is admissible';break
 return vals,tail
def run():
 clock('report_cap_recovery_before');native();watch=load(G/'restore_reports.watch.json');assert watch['capped'];old=G/'report_low';archive=G/'time_capped_low';old.rename(archive);old.mkdir();qs,qt=prefix(archive/'packets.jsonl');rr,rt=prefix(archive/'rows.jsonl');ss,st=prefix(archive/'sources.jsonl');by={(r['trial'],r['id']):r for r in rr};assert len(by)==len(rr);kept=[];recovered=[]
 for q in qs:
  key=q['trial'],q['id'];r=by.pop(key,None)
  if r is None:r=measured(q);recovered.append(dict(trial=q['trial'],packet_hash=digest(q),row_hash=digest(r),reason='Packet is written only after measurement/physical roundtrip; lost row buffer restored from the identical committed packet.'))
  kept.append(r)
 assert not by,'no saved row without its packet'
 for name,vals in [('packets.jsonl',qs),('rows.jsonl',kept),('sources.jsonl',ss)]:
  with(old/name).open('w')as f:
   for x in vals:f.write(canon(x)+'\n')
 assert all(digest(a)==digest(b)for a,b in zip(qs,stream(old/'packets.jsonl')));assert all(any(digest(r)==digest(k)for k in kept if(k['trial'],k['id'])==(r['trial'],r['id']))for r in rr),'every saved measurement unchanged'
 counts=dict(collections.Counter(r['id']for r in kept));save('REPORT_LOW_TIMING.json',dict(seconds=watch['wall'],components={},rows=len(kept),counts=counts,complete=False,planned=1024,all_originals_physical_roundtrip=True,all_sources_independently_checked=True,unstarted=1024-len(kept)));save('REPORT_LOW_TABLES.json',tables(kept,[],'report_low'))
 lib=engine();aa={};tt={}
 for q in qs:
  a,t=count(q,lib)
  for key in [q['id'],q['id']+'/'+q['language']]:
   if key not in aa:aa[key]=np.zeros_like(a);tt[key]=np.zeros_like(t)
   aa[key]+=a;tt[key]+=t
 full={k:summarize(a,tt[k])for k,a in aa.items()};save('kernel_counts.json',full,old);save('REPORT_LOW_KERNEL_COUNTS.json',dict(role='LATE_DESCRIPTIVE',status='INCOMPLETE',full_path=str((old/'kernel_counts.json').relative_to(ROOT)),full_sha256=sha(old/'kernel_counts.json'),groups={k:{f:v[f]for f in ['pooled','lag_spreads','label']}for k,v in full.items()}))
 save('REPORT_TIME_SHRINK.json',dict(status='INCOMPLETE',reason='Measured LOW key-constructor throughput cannot finish1024 plus validation inside the remaining research budget. Attempted own-child SIGINT was sandbox-denied; native765 cap600 stopped its own child group.',watch=watch,completed_packets=len(qs),unstarted_NOT_RUN=1024-len(qs),sources=len(ss),preserved_archive=str(archive.relative_to(ROOT)),archive_hashes={f.name:sha(f)for f in archive.iterdir()if f.is_file()},trailing_incomplete_bytes=dict(packets=qt,rows=rt,sources=st),restored_rows=recovered,all_existing_values_unchanged=True,own_signal_attempt=dict(pid_source='lsof of exact task-owned report_low/rows.jsonl, no ps',pid=72874,signal='SIGINT',result='operation not permitted; no effect'),process_query=dict(command='pgrep exact own771 child argv',result='sysmond service unavailable; no list returned')))
 save('REPORT_ONLY_STATUS.json',dict(status='INCOMPLETE',overlap='DONE',overlap_n_per_machine=1024,low_completed=len(qs),low_planned=1024,low_remaining='NOT_RUN_TIME_LIMIT',reason='Optional LOW report cannot finish while retaining validation/delivery budget.'));s=load(P/'MAIN_STATUS.json');s['report_only']='OVERLAP_DONE_LOW_INCOMPLETE_TIME';save('MAIN_STATUS.json',s);clock('report_cap_recovery_checkpoint')
