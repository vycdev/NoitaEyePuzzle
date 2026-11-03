"""Commit/push and request an unchanged offline gate; collect finished slot read-only."""
from a30q954_common import *
import argparse,shutil
def request(rule):
 clock(rule+'_slot_request_before');b=Path('/Users/vycdev/eyeloop/longjob');assert(b/'state').read_text().strip()not in['running','starting'],'SLOT_BUSY'
 assert read(R/f'SLOT_HOST_TEST_{rule}.json')['label']=='PASS'
 target=ROOT/'results/longjob/generated/REQUEST.json';assert not target.exists(),'PENDING_REQUEST_EXISTS'
 draft=dict(name='a30_queue_954_20261103',step=954,rule=rule,command=[sys.executable,'-B','scripts/a30q954_slot.py','--rule',rule,'--resume'],max_hours=44,workers=2,purpose='Step954 unchanged942 '+rule+' A30R2 legality gate,offline pinned books; no Eye access; independent collector; durable exact chunk resume')
 write(R/f'REQUEST954_{rule}.json',draft);write(R/'REQUEST954.json',draft)
 files={str(p.relative_to(ROOT)):sha(p)for p in [ROOT/'scripts/a30q954_slot.py',ROOT/'scripts/a30q954_handoff.py',R/f'OFFLINE_FREEZE_{rule}.json',R/f'SLOT_HOST_TEST_{rule}.json']}
 write(R/f'SLOT_FREEZE_{rule}.json',dict(files=files,scientific_package_unchanged=True,progress_delivery='Top-level generated/PROGRESS.json mirrors original durable progress; RESULT.json contains original independently collected certificate',runtime='generated/runtime',host_own_child_interrupt_resume_pass=True))
 commit=commit_push('Request frozen step954 '+rule+' A30 gate in long-job slot',['scripts/a30q954_slot.py','scripts/a30q954_handoff.py',str(R.relative_to(ROOT))])
 write(target,draft);clock(rule+'_slot_requested',commit=commit,request_sha256=sha(target))
def collect(rule):
 clock(rule+'_slot_collect_before');b=Path('/Users/vycdev/eyeloop/longjob');current=read(b/'current.json');assert current['name']=='a30_queue_954_20261103'and(b/'state').read_text().strip()=='finished','SLOT_NOT_FINISHED'
 clone=Path(current['clone']);base=clone/'results/a30_queue_954_20261103/generated/runtime'/f'gate_{rule}';assert(base/'RESULT.json').exists()
 from a30q954_run import collector
 t=time.monotonic();out=collector.collect_job(rule,base);charged=out['charged_awake_seconds'];assert out['complete']
 target=G/f'gate_{rule}';assert not target.exists(),'OWN_GATE_ALREADY_EXISTS';shutil.copytree(base,target)
 own=collector.collect_job(rule,target)
 for f in['grades','manifest_sha256','seal_sha256','gate_pass','plant_passes','null_passes']:assert own[f]==out[f]
 source=read(ROOT/'results/a30_speed_20261102/FORECAST.json')['forecasts'][rule]
 write(R/f'GATE_{rule}.json',dict(result=out,wall_seconds=charged,forecast942_hours=source['gate8_two_worker_hours'],slot_clone=str(clone),slot_collected_read_only=True,copy_keeps_all_frozen_bytes=True))
 write(R/f'GATE_RECOUNT_{rule}.json',own)
 charge(rule+'_slot_gate_in_step',charged,2);charge(rule+'_slot_collection_and_copy',time.monotonic()-t)
 write(R/f'SLOT_COLLECTION_{rule}.json',dict(label=out['label'],clone=str(clone),collector_read_only=True,own_copy_independent_recount=True,charged_gate_seconds=charged,source_result_sha256=sha(base/'RESULT.json'),own_manifest_sha256=sha(target/'MANIFEST.json')))
 clock(rule+'_slot_collect_checkpoint',label=out['label'])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['request','collect']);p.add_argument('--rule',required=True);a=p.parse_args();globals()[a.mode](a.rule)
